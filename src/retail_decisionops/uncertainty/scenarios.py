"""Scenario engine: joint demand x lead-time scenarios for the optimizer.

Demand marginals come from quantile forecasts on a horizon grid (e.g. 7/14/21/28
days). For each scenario we draw a lead time per SKU (supplier-level disruption
is shared by all SKUs of that supplier), set the protection period
P = L + R, and read demand over P from the forecast quantile function,
interpolated in both probability level and horizon. Cross-SKU dependence comes
from a one-factor Gaussian copula (rho), so holiday-like shocks move many SKUs
together instead of averaging out.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import norm

from retail_decisionops.uncertainty.operational import Operations


def quantile_function(taus: np.ndarray, qvals: np.ndarray, u: np.ndarray) -> np.ndarray:
    """Piecewise-linear inverse CDF through (tau, q) knots.

    Lower tail interpolates to 0 at tau=0 (demand is nonnegative); upper tail
    extends the last segment's slope to tau=1. `qvals` must be nondecreasing.
    """
    taus = np.asarray(taus, float)
    qvals = np.maximum.accumulate(np.maximum(np.asarray(qvals, float), 0.0))
    has_slope = len(taus) >= 2 and taus[-1] > taus[-2]
    slope = (qvals[-1] - qvals[-2]) / (taus[-1] - taus[-2]) if has_slope else 0.0
    xs = np.concatenate([[0.0], taus, [1.0]])
    ys = np.concatenate([[min(0.0, qvals[0])], qvals, [qvals[-1] + slope * (1.0 - taus[-1])]])
    return np.interp(u, xs, ys)


def sample_lead_times(ops: Operations, n_draws: int, rng: np.random.Generator,
                      shared_disruption: bool = True) -> np.ndarray:
    """Realized lead times, shape (n_draws, n_sku). Integer days >= 1."""
    sidx = ops.supplier_idx
    L = ops.planned_lt[sidx].astype(float)
    cv = ops.lt_cv[sidx]
    base = np.maximum(1, np.rint(rng.normal(L, cv * L, size=(n_draws, ops.n)))).astype(int)
    delayed = rng.random((n_draws, ops.n)) < ops.delay_prob[sidx]
    extra = rng.integers(ops.delay_min[sidx], ops.delay_max[sidx] + 1, size=(n_draws, ops.n))
    lt = base + delayed * extra
    if ops.disruption_prob > 0:
        n_sup = len(ops.planned_lt)
        if shared_disruption:
            hit = rng.random((n_draws, n_sup)) < ops.disruption_prob
            lt = lt + hit[:, sidx] * ops.disruption_extra_days
        else:
            lt = lt + (rng.random((n_draws, ops.n)) < ops.disruption_prob) * ops.disruption_extra_days
    return lt


def demand_scenarios(qgrid: np.ndarray, horizons: np.ndarray, taus: np.ndarray,
                     protection: np.ndarray, rho: float, rng: np.random.Generator) -> np.ndarray:
    """Draw protection-period demand scenarios.

    qgrid: (n_sku, n_h, n_tau) quantile forecasts of cumulative demand over each horizon.
    protection: (S, n_sku) protection-period length in days per scenario.
    Returns (S, n_sku) demand.
    """
    S, n = protection.shape
    horizons = np.asarray(horizons, float)
    z_common = rng.standard_normal((S, 1))
    z = np.sqrt(rho) * z_common + np.sqrt(1.0 - rho) * rng.standard_normal((S, n))
    u = norm.cdf(z)
    out = np.empty((S, n))
    for i in range(n):
        # value of the quantile function at u for each grid horizon: (S, n_h)
        at_h = np.stack([quantile_function(taus, qgrid[i, k], u[:, i]) for k in range(len(horizons))], axis=1)
        P = protection[:, i].astype(float)
        if len(horizons) == 1:
            out[:, i] = np.maximum(at_h[:, 0] * P / horizons[0], 0.0)
            continue
        # interpolate in horizon; proportional extrapolation outside the grid
        val = np.empty(S)
        lo, hi = horizons[0], horizons[-1]
        below, above = lo > P, hi < P
        mid = ~(below | above)
        if mid.any():
            idx = np.clip(np.searchsorted(horizons, P[mid], side="right") - 1, 0, len(horizons) - 2)
            h0, h1 = horizons[idx], horizons[idx + 1]
            w = (P[mid] - h0) / (h1 - h0)
            rows = np.nonzero(mid)[0]
            val[mid] = (1 - w) * at_h[rows, idx] + w * at_h[rows, idx + 1]
        val[below] = at_h[below, 0] * P[below] / lo
        val[above] = at_h[above, -1] * P[above] / hi
        out[:, i] = np.maximum(val, 0.0)
    return out


def generate(ops: Operations, qgrid: np.ndarray, horizons, taus, n_scenarios: int, seed: int) -> dict:
    """Joint scenarios for one decision epoch."""
    rng = np.random.default_rng(seed)
    lt = sample_lead_times(ops, n_scenarios, rng)
    P = lt + ops.review_days
    D = demand_scenarios(qgrid, np.asarray(horizons), np.asarray(taus), P, ops.copula_rho, rng)
    return {"demand": D, "lead_time": lt, "protection": P}
