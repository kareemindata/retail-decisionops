"""P6: decision-focused recalibration of the forecast distribution.

The LightGBM quantile model stays fixed. On top of it we learn a small, global,
feature-conditioned correction of each SKU's protection-period demand scenarios:

    D'_i = m_i + b_i (D_i - m_i) + a_i,    a_i = s_i (z_i . alpha),   b_i = exp(z_i . beta)

with m_i the scenario median, s_i = m_i + 1 a level scale and z_i standardized
SKU features (plus an intercept). theta = (alpha, beta) has 2k parameters and
theta = 0 is the identity, i.e. plain P4.

Two ways to fit theta, on a validation window that precedes the test window:

* ``loss="decision"`` (P6, decision-focused). The training loss is the realized
  newsvendor cost of the orders produced by a differentiable surrogate of the
  ordering problem: the budget-coupled critical-fractile layer.  By the KKT
  conditions of  min E[cost]  s.t.  sum_i c_i q_i <= B,  the optimal order-up-to
  level is  S_i(mu) = F_i^{-1}((p_i - mu c_i) / (p_i + h_i)),  with the multiplier
  mu >= 0 set so that the budget holds.  Gradients flow through mu by the
  implicit function theorem.
* ``loss="pinball"`` (P6p, prediction-focused control). Same parameterization,
  same data, fit to the average pinball loss of the recalibrated quantiles.

P6 - P6p therefore isolates the value of the decision-focused *loss*; P6p - P4
measures plain recalibration. At deployment both feed the same SAA MILP as P4.

Surrogate simplifications (the simulator still scores the real policy):
continuous quantities, budget as the only coupling constraint, no fixed order
cost, MOQ or case pack, and inventory positions recorded from a P4s run on the
validation window rather than re-simulated under each candidate theta.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize

from retail_decisionops.optimization.newsvendor import critical_ratio
from retail_decisionops.simulation.policies import SAAPolicy, SeparableQuantilePolicy
from retail_decisionops.simulation.simulator import Context, simulate
from retail_decisionops.uncertainty import scenarios as scen
from retail_decisionops.uncertainty.operational import Operations

FEATURES = ("log_level", "rel_spread", "zero_frac_28", "logit_tau", "cost_to_penalty")
TAU_LO, TAU_HI = 1e-3, 1.0 - 1e-3


def raw_features(history: np.ndarray, D: np.ndarray, ops: Operations) -> tuple[np.ndarray, np.ndarray]:
    """Unstandardized SKU features (n, len(FEATURES)) and scenario medians (n,).

    history: Y[:, :day] (demand strictly before the decision); D: (S, n) scenarios.
    """
    lo, m, hi = np.quantile(D, [0.1, 0.5, 0.9], axis=0)
    recent = np.nan_to_num(history[:, -28:], nan=0.0)
    tau = np.clip(critical_ratio(ops.shortage_penalty, ops.holding_daily * ops.review_days), TAU_LO, TAU_HI)
    feats = np.column_stack([
        np.log1p(m),
        (hi - lo) / (m + 1.0),
        (recent == 0).mean(axis=1),
        np.log(tau / (1.0 - tau)),
        ops.unit_cost / ops.shortage_penalty,
    ])
    return feats, m


@dataclass
class Epoch:
    """One review period of the validation window."""
    G: np.ndarray       # (n, S) sorted base scenarios
    m: np.ndarray       # (n,) scenario median
    raw: np.ndarray     # (n, k_raw) unstandardized features
    x: np.ndarray       # (n,) inventory position before ordering
    d: np.ndarray       # (n,) realized demand over the realized protection period
    budget: float


@dataclass
class Economics:
    c: np.ndarray       # unit cost
    p: np.ndarray       # shortage penalty per unit
    h: np.ndarray       # holding cost per unit per review period

    @classmethod
    def of(cls, ops: Operations) -> Economics:
        return cls(ops.unit_cost.astype(float), ops.shortage_penalty.astype(float),
                   (ops.holding_daily * ops.review_days).astype(float))


@dataclass
class Recalibration:
    theta: np.ndarray
    z_mean: np.ndarray
    z_std: np.ndarray
    loss: str
    objective_start: float
    objective_end: float
    n_epochs: int
    converged: bool
    l2: float = 0.0
    selection: dict | None = None     # holdout loss per l2 (and for the identity), when selected

    @property
    def k(self) -> int:
        return len(self.z_mean) + 1

    def design(self, raw: np.ndarray) -> np.ndarray:
        return _design(raw, self.z_mean, self.z_std)

    def coefficients(self, raw: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        z = self.design(raw)
        return (m + 1.0) * (z @ self.theta[:self.k]), np.exp(z @ self.theta[self.k:])

    def transform(self, D: np.ndarray, history: np.ndarray, ops: Operations) -> np.ndarray:
        raw, m = raw_features(history, D, ops)
        a, b = self.coefficients(raw, m)
        return np.maximum(m + b * (D - m) + a, 0.0)

    def as_dict(self) -> dict:
        k = self.k
        names = ("intercept", *FEATURES)
        return {"loss": self.loss, "n_epochs": self.n_epochs, "converged": self.converged,
                "l2": self.l2, "selection": self.selection, "identity": bool(not self.theta.any()),
                "objective_start": self.objective_start, "objective_end": self.objective_end,
                "alpha": dict(zip(names, self.theta[:k].round(4).tolist(), strict=True)),
                "beta": dict(zip(names, self.theta[k:].round(4).tolist(), strict=True))}


def _design(raw: np.ndarray, mean: np.ndarray, std: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(raw)), (raw - mean) / std])


# --------------------------------------------------------------------------- layer

def _interp(G: np.ndarray, tau: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Piecewise-linear quantile of sorted scenarios at plotting positions (s + 0.5) / S.

    Returns the value and its derivative with respect to tau (0 outside the knots).
    """
    n, S = G.shape
    pos = tau * S - 0.5
    inside = (pos > 0) & (pos < S - 1)
    pos = np.clip(pos, 0, S - 1)
    j = np.minimum(np.floor(pos).astype(int), S - 2)
    w = pos - j
    r = np.arange(n)
    g0, g1 = G[r, j], G[r, j + 1]
    return g0 + w * (g1 - g0), np.where(inside, (g1 - g0) * S, 0.0)


def budget_layer(theta: np.ndarray, z: np.ndarray, ep: Epoch, econ: Economics,
                 bisection_steps: int = 80) -> tuple[np.ndarray, np.ndarray, float]:
    """Orders q (n,), their Jacobian dq/dtheta (n, 2k) and the budget multiplier mu."""
    k = z.shape[1]
    c, p, h = econ.c, econ.p, econ.h
    a = (ep.m + 1.0) * (z @ theta[:k])
    b = np.exp(z @ theta[k:])
    denom = p + h

    def levels(mu: float):
        raw_tau = (p - mu * c) / denom
        tau = np.clip(raw_tau, TAU_LO, TAU_HI)
        g, dg = _interp(ep.G, tau)
        free = (raw_tau > TAU_LO) & (raw_tau < TAU_HI)
        return ep.m + b * (g - ep.m) + a, g, dg, free

    def spend(mu: float) -> float:
        return float(c @ np.maximum(levels(mu)[0] - ep.x, 0.0))

    mu, scaled = 0.0, False
    if spend(0.0) > ep.budget:
        hi = float(np.max(p / c))           # every tau at its lower clip
        if spend(hi) > ep.budget:
            mu, scaled = hi, True
        else:
            lo = 0.0
            for _ in range(bisection_steps):
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if spend(mid) > ep.budget else (lo, mid)
            mu = hi

    S_lvl, g, dg, free = levels(mu)
    active = S_lvl > ep.x
    q = np.where(active, S_lvl - ep.x, 0.0)
    dS = np.hstack([(ep.m + 1.0)[:, None] * z, (b * (g - ep.m))[:, None] * z])     # (n, 2k)
    dS_dmu = np.where(free, b * dg * (-c / denom), 0.0)
    if mu > 0 and not scaled:
        den = float(c[active] @ dS_dmu[active])
        if den < 0:
            dmu = -(c[active] @ dS[active]) / den
            dS = dS + np.outer(dS_dmu, dmu)
    dq = dS * active[:, None]
    if scaled:                                # proportional scale-down, like repair()
        total = float(c @ q)
        kappa = ep.budget / total
        dq = kappa * dq - np.outer(q, (kappa / total) * (c @ dq))
        q = kappa * q
    return q, dq, mu


# --------------------------------------------------------------------------- losses

def decision_loss(theta: np.ndarray, epochs: list[Epoch], Z: list[np.ndarray], econ: Economics,
                  norm: float) -> tuple[float, np.ndarray]:
    total, grad = 0.0, np.zeros_like(theta)
    for ep, z in zip(epochs, Z, strict=True):
        q, dq, _ = budget_layer(theta, z, ep, econ)
        y = ep.x + q
        over = y > ep.d
        total += float(np.where(over, econ.h * (y - ep.d), econ.p * (ep.d - y)).sum())
        grad += np.where(over, econ.h, -econ.p) @ dq
    return total / norm, grad / norm


def pinball_loss(theta: np.ndarray, epochs: list[Epoch], Z: list[np.ndarray], taus: np.ndarray,
                 norm: float) -> tuple[float, np.ndarray]:
    total, grad = 0.0, np.zeros_like(theta)
    for ep, z in zip(epochs, Z, strict=True):
        k = z.shape[1]
        a = (ep.m + 1.0) * (z @ theta[:k])
        b = np.exp(z @ theta[k:])
        for t in taus:
            g, _ = _interp(ep.G, np.full(len(ep.m), t))
            Q = ep.m + b * (g - ep.m) + a
            under = ep.d > Q
            total += float(np.where(under, t * (ep.d - Q), (1 - t) * (Q - ep.d)).sum())
            dQ = np.hstack([(ep.m + 1.0)[:, None] * z, (b * (g - ep.m))[:, None] * z])
            grad += np.where(under, -t, 1 - t) @ dQ
    return total / norm, grad / norm


def _base_loss(loss: str, epochs: list[Epoch], Z: list[np.ndarray], econ: Economics, taus):
    if loss == "decision":
        norm = float(sum(econ.p @ ep.d for ep in epochs)) + 1e-9
        return lambda th: decision_loss(th, epochs, Z, econ, norm)
    if loss == "pinball":
        taus = np.asarray(taus if taus is not None else (0.1, 0.25, 0.5, 0.75, 0.9, 0.95), float)
        norm = float(sum(ep.d.sum() for ep in epochs)) * len(taus) + 1e-9
        return lambda th: pinball_loss(th, epochs, Z, taus, norm)
    raise ValueError(f"unknown loss {loss!r}")


def fit(epochs: list[Epoch], econ: Economics, loss: str = "decision", l2: float = 1e-3,
        maxiter: int = 300, taus=None) -> Recalibration:
    """Fit theta on all `epochs` at a fixed L2 strength."""
    raw = np.vstack([ep.raw for ep in epochs])
    mean, std = raw.mean(axis=0), np.maximum(raw.std(axis=0), 1e-6)
    Z = [_design(ep.raw, mean, std) for ep in epochs]
    base = _base_loss(loss, epochs, Z, econ, taus)

    def objective(th):
        f, g = base(th)
        return f + l2 * float(th @ th), g + 2 * l2 * th

    theta0 = np.zeros(2 * Z[0].shape[1])
    f0 = objective(theta0)[0]
    res = minimize(objective, theta0, jac=True, method="L-BFGS-B", options={"maxiter": maxiter})
    theta = res.x if res.fun <= f0 else theta0      # never worse than the identity on the training loss
    return Recalibration(theta, mean, std, loss, float(f0), float(min(res.fun, f0)), len(epochs),
                         bool(res.success), l2)


def per_sku_loss(model: Recalibration, epochs: list[Epoch], econ: Economics, taus=None) -> np.ndarray:
    """Unregularized, unnormalized loss of `model` summed over `epochs`, per SKU (n,)."""
    k = model.k
    out = np.zeros(len(epochs[0].m))
    tgrid = np.asarray(taus if taus is not None else (0.1, 0.25, 0.5, 0.75, 0.9, 0.95), float)
    for ep in epochs:
        z = model.design(ep.raw)
        if model.loss == "decision":
            q, _, _ = budget_layer(model.theta, z, ep, econ)
            y = ep.x + q
            out += np.where(y > ep.d, econ.h * (y - ep.d), econ.p * (ep.d - y))
        else:
            a = (ep.m + 1.0) * (z @ model.theta[:k])
            b = np.exp(z @ model.theta[k:])
            for t in tgrid:
                Q = ep.m + b * (_interp(ep.G, np.full(len(ep.m), t))[0] - ep.m) + a
                out += np.where(ep.d > Q, t * (ep.d - Q), (1 - t) * (Q - ep.d))
    return out


def _identity_like(model: Recalibration) -> Recalibration:
    return Recalibration(np.zeros_like(model.theta), model.z_mean, model.z_std, model.loss,
                         model.objective_start, model.objective_start, model.n_epochs, True, model.l2)


def fit_selected(epochs: list[Epoch], econ: Economics, loss: str = "decision",
                 l2_grid=(1e-3, 1e-2, 1e-1, 1.0), holdout_frac: float = 1 / 3, maxiter: int = 300,
                 taus=None, confidence: float = 0.9, n_boot: int = 2000, seed: int = 0) -> Recalibration:
    """Choose L2 on a time holdout (the LAST periods of the validation window), then refit on all.

    Gate: the chosen model is kept only if its holdout improvement over the identity
    (theta = 0, plain P4) is positive at the given one-sided `confidence`, by a bootstrap over
    SKUs of per-SKU holdout loss differences. Otherwise the identity is returned, so the
    recalibration is used only when it helps out of sample with some confidence.
    """
    n_hold = max(1, int(round(len(epochs) * holdout_frac)))
    train, hold = epochs[:-n_hold], epochs[-n_hold:]
    if len(train) < 2:
        raise ValueError("validation window too short for holdout selection")
    cands = {float(l2): fit(train, econ, loss, l2, maxiter, taus) for l2 in l2_grid}
    base_loss = per_sku_loss(_identity_like(next(iter(cands.values()))), hold, econ, taus)
    gains = {l2: base_loss - per_sku_loss(m, hold, econ, taus) for l2, m in cands.items()}  # > 0 is better
    best = max(gains, key=lambda l2: gains[l2].sum())
    g = gains[best]
    rng = np.random.default_rng(seed)
    boot = g[rng.integers(0, len(g), size=(n_boot, len(g)))].sum(axis=1)
    lower = float(np.quantile(boot, 1 - confidence))
    keep = lower > 0
    selection = {"holdout_periods": n_hold, "identity_loss": float(base_loss.sum()),
                 **{f"gain_l2={k:g}": float(v.sum()) for k, v in gains.items()},
                 "chosen_l2": best, "gain_lower_bound": lower, "confidence": confidence, "kept": bool(keep)}
    model = fit(epochs, econ, loss, best, maxiter, taus)
    if not keep:
        model = _identity_like(model)
    model.selection = selection
    return model


# --------------------------------------------------------------------------- data + policy

class _Recorder:
    """Wraps a policy and records the state it saw at every review."""

    def __init__(self, inner):
        self.inner, self.name, self.states = inner, inner.name, []

    def decide(self, ctx: Context) -> np.ndarray:
        self.states.append((ctx.day, ctx.sim_day, ctx.inventory_position.copy()))
        return self.inner.decide(ctx)


def build_epochs(store, ops: Operations, Y: np.ndarray, val_start: int, val_days: int,
                 lt_table: np.ndarray, n_scenarios: int, seed: int) -> list[Epoch]:
    """Validation-window training data. Uses only demand before the test window."""
    rec = _Recorder(SeparableQuantilePolicy(store, n_scenarios=n_scenarios, seed=seed))
    simulate(rec, ops, Y, val_start, val_days, lt_table)
    R, T = ops.review_days, Y.shape[1]
    Yz = np.nan_to_num(Y, nan=0.0)
    epochs = []
    for day, sim_day, x in rec.states:
        sc = scen.generate(ops, store.quantiles[day - 1], store.horizons, store.taus, n_scenarios,
                           seed=seed * 100_003 + day)
        D = sc["demand"]
        L = lt_table[:, sim_day]
        d = np.array([Yz[i, day:min(day + int(L[i]) + R, T)].sum() for i in range(ops.n)])
        raw, m = raw_features(Y[:, :day], D, ops)
        epochs.append(Epoch(np.sort(D, axis=0).T.copy(), m, raw, x, d, float(ops.budget_per_period)))
    return epochs


class RecalibratedSAAPolicy(SAAPolicy):
    """P4's SAA MILP fed with recalibrated scenarios (P6 or P6p)."""

    def __init__(self, store, model: Recalibration, name: str, **kw):
        super().__init__(store, **kw)
        self.model, self.name = model, name

    def scenarios(self, ctx: Context) -> dict:
        sc = dict(super().scenarios(ctx))
        sc["demand"] = self.model.transform(sc["demand"], ctx.history, ctx.ops)
        return sc
