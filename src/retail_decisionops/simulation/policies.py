"""Replenishment policies P1-P5 (+ separable ablation and hindsight reference).

Fairness rule: every policy must respect the SAME budget and capacity. The
optimization policies do so by construction; heuristic policies pass through
`repair()`, which rounds to case packs, applies MOQ and scales orders down
proportionally until both constraints hold. The repair is part of the
baseline, documented in docs/experiment_protocol.md.

  P1  MinMaxPolicy             fixed min-max on trailing mean demand
  P2  BaseStockSSPolicy        order-up-to with normal safety stock
  P3  PointNewsvendorPolicy    point forecast + normal newsvendor (critical ratio)
  P4s SeparableQuantilePolicy  quantile forecast, per-SKU critical fractile, then repair
  P4  SAAPolicy(lambda=0)      quantile forecast -> joint scenarios -> MILP
  P4L LagrangianSAAPolicy      P4's problem solved by decomposition, with a certified gap
  P5  SAAPolicy(lambda>0)      same with CVaR risk term
  P6  decision-focused recalibration of P4's scenarios (learning/dfl.py)
  REF HindsightPolicy          knows future demand and realized lead times (reference, NOT a bound)
"""

from __future__ import annotations

import numpy as np
from scipy.stats import norm

from retail_decisionops.forecasting.store import ForecastStore
from retail_decisionops.optimization import lagrangian, stochastic
from retail_decisionops.optimization.newsvendor import critical_ratio, saa_order_up_to
from retail_decisionops.simulation.simulator import Context
from retail_decisionops.uncertainty import scenarios as scen


def repair(q: np.ndarray, ctx: Context) -> np.ndarray:
    ops = ctx.ops
    pack = ops.case_pack
    q = np.ceil(np.maximum(q, 0) / pack) * pack
    q = np.where((q > 0) & (q < ops.moq), np.ceil(ops.moq / pack) * pack, q)
    spend = float(ops.unit_cost @ q)
    vol = float(ops.volume @ q)
    cap_rhs = max(ops.capacity - float(ops.volume @ (ctx.on_hand + ctx.on_order)), 0.0)
    scale = 1.0
    if spend > ops.budget_per_period:
        scale = min(scale, ops.budget_per_period / spend)
    if vol > cap_rhs:
        scale = min(scale, cap_rhs / vol if vol > 0 else 0.0)
    if scale < 1.0:
        q = np.floor(q * scale / pack) * pack
        q = np.where(q < ops.moq, 0, q)
    return q


def _trailing(ctx: Context, window: int) -> tuple[np.ndarray, np.ndarray]:
    w = ctx.history[:, -window:]
    return np.nan_to_num(np.nanmean(w, axis=1)), np.nan_to_num(np.nanstd(w, axis=1))


class MinMaxPolicy:
    def __init__(self, max_mult: float = 1.5, window: int = 28):
        self.name, self.max_mult, self.window = "P1_min_max", max_mult, window

    def decide(self, ctx: Context) -> np.ndarray:
        mu, _ = _trailing(ctx, self.window)
        P = ctx.ops.sku_lead_time() + ctx.ops.review_days
        s, S = mu * P, mu * P * self.max_mult
        ip = ctx.inventory_position
        return repair(np.where(ip <= s, S - ip, 0.0), ctx)


class BaseStockSSPolicy:
    def __init__(self, target_csl: float = 0.95, window: int = 56):
        self.name, self.z, self.window = "P2_base_stock_ss", norm.ppf(target_csl), window

    def decide(self, ctx: Context) -> np.ndarray:
        mu, sd = _trailing(ctx, self.window)
        P = ctx.ops.sku_lead_time() + ctx.ops.review_days
        S = mu * P + self.z * sd * np.sqrt(P)
        return repair(S - ctx.inventory_position, ctx)


def _protection(ctx: Context) -> np.ndarray:
    return (ctx.ops.sku_lead_time() + ctx.ops.review_days).astype(float)


def _tau(ops) -> np.ndarray:
    return critical_ratio(ops.shortage_penalty, ops.holding_daily * ops.review_days)


class PointNewsvendorPolicy:
    """Classical predict-then-optimize: point forecast as the mean, normal errors with
    sigma from the empirical spread of past protection-period sums."""

    def __init__(self, store: ForecastStore, window: int = 182):
        self.name, self.store, self.window = "P3_point_newsvendor", store, window

    def decide(self, ctx: Context) -> np.ndarray:
        P = _protection(ctx)
        mean = self.store.point_at(ctx.day - 1, P)
        hist = np.nan_to_num(ctx.history[:, -self.window:])
        c = np.concatenate([np.zeros((hist.shape[0], 1)), np.cumsum(hist, axis=1)], axis=1)
        sd = np.empty(len(P))
        for i, p in enumerate(P.astype(int)):
            sums = c[i, p:] - c[i, :-p] if p < c.shape[1] else np.array([c[i, -1]])
            sd[i] = sums.std()
        S = mean + norm.ppf(_tau(ctx.ops)) * sd
        return repair(S - ctx.inventory_position, ctx)


class SAAPolicy:
    def __init__(self, store: ForecastStore, n_scenarios: int = 200, cvar_lambda: float = 0.0,
                 cvar_alpha: float = 0.9, seed: int = 0, integer: bool = True, time_limit: float = 60.0,
                 mip_rel_gap: float = 0.01):
        self.name = "P4_saa_milp" if cvar_lambda == 0 else f"P5_cvar_milp_l{cvar_lambda:g}"
        self.store, self.S, self.lam, self.alpha = store, n_scenarios, cvar_lambda, cvar_alpha
        self.seed, self.integer, self.time_limit, self.mip_rel_gap = seed, integer, time_limit, mip_rel_gap
        self.last_diag: dict = {}

    def scenarios(self, ctx: Context) -> dict:
        return scen.generate(ctx.ops, self.store.quantiles[ctx.day - 1], self.store.horizons,
                             self.store.taus, self.S, seed=self.seed * 100_003 + ctx.day)

    def problem(self, ctx: Context) -> stochastic.Problem:
        ops = ctx.ops
        sc = self.scenarios(ctx)
        return stochastic.Problem(
            D=sc["demand"], x=ctx.inventory_position, h=ops.holding_daily * ops.review_days,
            p=ops.shortage_penalty, c=ops.unit_cost, v=ops.volume, f=ops.fixed_cost, moq=ops.moq,
            pack=ops.case_pack, budget=ops.budget_per_period, capacity=ops.capacity,
            cvar_alpha=self.alpha, cvar_lambda=self.lam, integer=self.integer)

    def decide(self, ctx: Context) -> np.ndarray:
        ops = ctx.ops
        pr = self.problem(ctx)
        sol = stochastic.solve(pr, time_limit=self.time_limit, mip_rel_gap=self.mip_rel_gap)
        self.last_diag = {"day": ctx.day, "status": sol.status, "runtime_s": sol.runtime_s,
                          "expected_cost": sol.expected_cost, "cvar": sol.cvar, "spend": sol.spend}
        if not np.isfinite(sol.objective):
            return np.zeros(ops.n)     # solver failure: order nothing, recorded in diagnostics
        return sol.q


class LagrangianSAAPolicy(SAAPolicy):
    """P4 by decomposition: same scenarios and objective, solved per item with priced budget
    and capacity (optimization/lagrangian.py). Records the certified optimality gap."""

    def __init__(self, store: ForecastStore, n_scenarios: int = 200, seed: int = 0, integer: bool = True):
        super().__init__(store, n_scenarios=n_scenarios, seed=seed, integer=integer)
        self.name = "P4L_lagrangian"

    def decide(self, ctx: Context) -> np.ndarray:
        sol = lagrangian.solve_lagrangian(self.problem(ctx))
        self.last_diag = {"day": ctx.day, "status": sol.status, "runtime_s": sol.runtime_s,
                          "expected_cost": sol.expected_cost, "certified_gap": sol.mip_gap, "spend": sol.spend}
        return sol.q


class SeparableQuantilePolicy(SAAPolicy):
    """Ablation: same scenarios as P4, but each SKU takes its own critical-fractile
    order-up-to level independently; constraints are handled by repair(), not
    jointly. P4 - P4s isolates the value of JOINT optimization under shared constraints."""

    def __init__(self, store: ForecastStore, n_scenarios: int = 200, seed: int = 0):
        super().__init__(store, n_scenarios=n_scenarios, seed=seed)
        self.name = "P4s_separable_quantile"

    def decide(self, ctx: Context) -> np.ndarray:
        ops = ctx.ops
        sc = self.scenarios(ctx)
        S = saa_order_up_to(sc["demand"], _tau(ops))
        q = S - ctx.inventory_position
        # how hard the budget binds: spend of the unconstrained plan relative to the budget
        spend = float(ops.unit_cost @ np.maximum(np.ceil(q), 0))
        self.last_diag = {"day": ctx.day, "budget_pressure": spend / ops.budget_per_period
                          if ops.budget_per_period > 0 else np.inf}
        return repair(q, ctx)


class HindsightPolicy:
    """Knows realized demand and lead times; orders up to the demand that will occur until
    the NEXT order can arrive. A reference point, not a true lower bound (it is not the
    optimal clairvoyant multi-period policy)."""

    def __init__(self, Y: np.ndarray, lt_table: np.ndarray):
        """Y: full panel matrix (absolute day index); lt_table: the simulation's lead-time table."""
        self.name, self.Y, self.lt = "REF_hindsight", np.nan_to_num(Y), lt_table

    def decide(self, ctx: Context) -> np.ndarray:
        d = ctx.sim_day
        R = ctx.ops.review_days
        nxt = min(d + R, self.lt.shape[1] - 1)
        lt_next = self.lt[:, nxt]
        T = self.Y.shape[1]
        need = np.empty(ctx.ops.n)
        for i in range(ctx.ops.n):
            end = min(ctx.day + R + lt_next[i], T)           # until the next order lands
            need[i] = self.Y[i, ctx.day:end].sum()
        # on-hand + on-order already covers part of it; order the gap
        return repair(np.ceil(need - ctx.inventory_position), ctx)
