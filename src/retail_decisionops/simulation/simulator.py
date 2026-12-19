"""Daily periodic-review inventory simulator.

This is the arbiter of every decision-quality claim: the optimizer's internal
cost model is an approximation; realized cost is what the simulator measures on
held-out demand.

Day loop (all quantities per SKU):
  1. receive orders due today (on_hand += due, on_order -= due)
  2. on review days, the policy sees state + demand history up to YESTERDAY and
     places orders; each order's realized lead time comes from a pre-drawn table
     (common random numbers: every policy faces the same supply realizations)
  3. demand arrives; sales = min(on_hand, demand); the rest is lost
     (v0.1 is lost-sales only; backorders are a later extension)
  4. holding cost accrues on end-of-day on_hand

Invariants checked after every run (inventory conservation):
  initial + received - sales == final on_hand
  ordered == received + still on order
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from retail_decisionops.uncertainty.operational import Operations
from retail_decisionops.uncertainty.scenarios import sample_lead_times


@dataclass
class Context:
    day: int                 # absolute day index into the panel (decision made at start of this day)
    sim_day: int             # day index within the simulation
    on_hand: np.ndarray
    on_order: np.ndarray
    backorders: np.ndarray
    history: np.ndarray      # Y[:, :day] -- demand strictly before `day`
    ops: Operations

    @property
    def inventory_position(self) -> np.ndarray:
        return self.on_hand + self.on_order - self.backorders


@dataclass
class SimResult:
    policy: str
    per_sku: pd.DataFrame
    per_period: pd.DataFrame
    totals: dict
    conservation_ok: bool
    violations: dict = field(default_factory=dict)
    diagnostics: dict = field(default_factory=dict)


def lead_time_table(ops: Operations, n_days: int, seed: int) -> np.ndarray:
    """(n_sku, n_days) realized lead time for an order placed on each sim day.

    Supplier disruptions are drawn per review period and shared by every SKU of
    the supplier, so a disrupted supplier delays all its items together.
    """
    rng = np.random.default_rng(seed)
    lt = sample_lead_times(_no_disruption(ops), n_days, rng).T.copy()
    if ops.disruption_prob > 0:
        n_periods = int(np.ceil(n_days / ops.review_days))
        hit = rng.random((n_periods, len(ops.planned_lt))) < ops.disruption_prob
        per_day = np.repeat(hit, ops.review_days, axis=0)[:n_days]       # (n_days, n_sup)
        lt = lt + per_day[:, ops.supplier_idx].T * ops.disruption_extra_days
    return lt.astype(int)


def _no_disruption(ops: Operations) -> Operations:
    from dataclasses import replace
    return replace(ops, disruption_prob=0.0)


def simulate(policy, ops: Operations, Y: np.ndarray, start: int, n_days: int,
             lt_table: np.ndarray, demand_override: np.ndarray | None = None, trace: bool = False) -> SimResult:
    """Simulate `policy` over panel days [start, start + n_days).

    trace=True also records, per SKU and day, end-of-day on-hand, lost sales and units ordered
    (diagnostics["trace"], arrays of shape (n_sku, n_days)). Off by default; totals are unchanged.
    """
    if not ops.lost_sales:
        raise NotImplementedError("v0.1 simulates lost sales only; set inventory.lost_sales: true")
    n = ops.n
    demand = np.nan_to_num(Y[:, start:start + n_days]) if demand_override is None else demand_override
    if demand.shape != (n, n_days):
        raise ValueError(f"demand shape {demand.shape} != {(n, n_days)}")
    R = ops.review_days
    horizon_pad = int(lt_table.max()) + 1
    due = np.zeros((n, n_days + horizon_pad))
    on_hand = ops.initial_on_hand.astype(float).copy()
    on_order = np.zeros(n)
    backorders = np.zeros(n)
    init = on_hand.copy()

    tot = {k: np.zeros(n) for k in ("demand", "sales", "lost", "holding", "shortage", "fixed", "spend",
                                    "orders", "received", "ordered", "onhand_sum", "periods_with_short")}
    n_periods = int(np.ceil(n_days / R))
    per = {k: np.zeros(n_periods) for k in ("holding", "shortage", "fixed", "demand", "lost", "spend")}
    short_in_period = np.zeros(n, bool)
    violations = {"budget": 0, "capacity": 0, "negative_or_fractional": 0}
    diag: list = []
    hist = Y if demand_override is None else _overlay(Y, demand, start)
    tr = {k: np.zeros((n, n_days)) for k in ("on_hand", "lost", "ordered")} if trace else None

    for d in range(n_days):
        k = d // R
        arr = due[:, d]
        on_hand += arr
        on_order -= arr
        tot["received"] += arr
        if d % R == 0:
            if d > 0:
                tot["periods_with_short"] += short_in_period
            short_in_period[:] = False
            ctx = Context(day=start + d, sim_day=d, on_hand=on_hand.copy(), on_order=on_order.copy(),
                          backorders=backorders.copy(), history=hist[:, :start + d], ops=ops)
            q = np.asarray(policy.decide(ctx), float)
            if np.any(q < 0) or np.any(np.abs(q - np.rint(q)) > 1e-6):
                violations["negative_or_fractional"] += 1
                q = np.maximum(np.rint(q), 0)
            spend = float(ops.unit_cost @ q)
            if spend > ops.budget_per_period * (1 + 1e-6) + 1e-6:
                violations["budget"] += 1
            pos = on_hand + on_order + q
            if q.sum() > 0 and float(ops.volume @ pos) > ops.capacity * (1 + 1e-6) + 1e-6 \
                    and float(ops.volume @ q) > 1e-9:
                violations["capacity"] += 1
            lt = lt_table[:, d]
            np.add.at(due, (np.arange(n), d + lt), q)
            on_order += q
            placed = q > 0
            tot["ordered"] += q
            tot["orders"] += placed
            tot["fixed"] += ops.fixed_cost * placed
            tot["spend"] += ops.unit_cost * q
            per["fixed"][k] += float(ops.fixed_cost @ placed)
            per["spend"][k] += spend
            if tr is not None:
                tr["ordered"][:, d] = q
            if hasattr(policy, "last_diag"):
                diag.append(policy.last_diag)
        dem = demand[:, d]
        sales = np.minimum(on_hand, dem)
        lost = dem - sales
        on_hand -= sales
        short_in_period |= lost > 1e-9
        tot["demand"] += dem
        tot["sales"] += sales
        tot["lost"] += lost
        tot["holding"] += ops.holding_daily * on_hand
        tot["shortage"] += ops.shortage_penalty * lost
        tot["onhand_sum"] += on_hand
        per["holding"][k] += float(ops.holding_daily @ on_hand)
        per["shortage"][k] += float(ops.shortage_penalty @ lost)
        per["demand"][k] += float(dem.sum())
        per["lost"][k] += float(lost.sum())
        if tr is not None:
            tr["on_hand"][:, d] = on_hand
            tr["lost"][:, d] = lost
    tot["periods_with_short"] += short_in_period

    cons1 = np.allclose(init + tot["received"] - tot["sales"], on_hand, atol=1e-6)
    cons2 = np.allclose(tot["ordered"], tot["received"] + on_order, atol=1e-6)
    per_sku = pd.DataFrame({"sku_id": ops.sku_ids, **{k: v for k, v in tot.items()}})
    per_sku["final_on_hand"] = on_hand
    per_period = pd.DataFrame(per)
    per_period["cost"] = per_period["holding"] + per_period["shortage"] + per_period["fixed"]
    D = tot["demand"].sum()
    totals = {
        "total_cost": float(per_period["cost"].sum()),
        "holding_cost": float(tot["holding"].sum()),
        "shortage_cost": float(tot["shortage"].sum()),
        "fixed_cost": float(tot["fixed"].sum()),
        "stockout_units": float(tot["lost"].sum()),
        "fill_rate": float(1 - tot["lost"].sum() / D) if D > 0 else np.nan,
        "cycle_service_level": float(1 - tot["periods_with_short"].sum() / (n * n_periods)),
        "order_lines_per_sku_period": float(tot["orders"].sum() / (n * n_periods)),
        "inventory_turnover": float(tot["sales"].sum() / max(tot["onhand_sum"].sum() / n_days, 1e-9)),
        "purchase_spend": float(tot["spend"].sum()),
        "ending_inventory_value": float(ops.unit_cost @ (on_hand + on_order)),
    }
    diagnostics = {"decisions": diag}
    if tr is not None:
        diagnostics["trace"] = tr
    return SimResult(policy=getattr(policy, "name", type(policy).__name__), per_sku=per_sku,
                     per_period=per_period, totals=totals, conservation_ok=bool(cons1 and cons2),
                     violations=violations, diagnostics=diagnostics)


def _overlay(Y: np.ndarray, demand: np.ndarray, start: int) -> np.ndarray:
    """History seen by policies under a demand override (stress tests): past = panel, sim window = override."""
    H = Y.copy()
    H[:, start:start + demand.shape[1]] = demand
    return H
