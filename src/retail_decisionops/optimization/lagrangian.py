"""Lagrangian decomposition of the joint replenishment problem, with a certified gap.

The SAA problem in `stochastic.py` (risk-neutral case) couples items only through two
constraints: the per-period budget and the storage capacity. Pricing both with
multipliers (mu, nu) >= 0 splits it into one problem per item:

    min_k  g_i(k) + (mu c_i + nu v_i) pack_i k,   k in {0} U {kmin_i, ..., K_i}

where g_i(k) = f_i 1[k > 0] + (1/S) sum_s [h_i (L - d_is)^+ + p_i (d_is - L)^+] at
inventory level L = x_i + pack_i k. Each item problem is solved exactly by enumerating
k, using sorted scenarios and prefix sums.

* Dual bound. For any (mu, nu) >= 0, sum_i min_k(...) - mu B - nu Cap is a lower bound
  on the optimal cost (weak duality). The best bound seen is reported.
* Multipliers. The dual is concave; it is maximized by golden-section search on the
  storage price, with the budget price found by bisection inside.
* Primal plan. The item-wise plan at those prices, raised just enough to respect both
  limits, is improved by local search: add moves, then pairwise swaps that move budget
  or space from one item to another where it cuts more expected cost.
* Certified gap. (primal - bound) / primal. With only two coupling constraints, the
  duality gap is bounded by a constant number of items' worth of cost (Shapley-Folkman),
  so the relative gap shrinks as the number of items grows.

The decision space, the bounds K_i on order size, and the objective match `stochastic.solve`.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from retail_decisionops.optimization.stochastic import Problem, Solution


@dataclass
class _Tables:
    G: np.ndarray        # (n, Kmax+1) expected cost of each order size; inf where not allowed
    spend: np.ndarray    # (n, Kmax+1) purchase spend of each order size
    vol: np.ndarray      # (n, Kmax+1) storage volume of each order size
    a: np.ndarray        # (n,) spend per step of k
    b: np.ndarray        # (n,) volume per step of k
    kmin: np.ndarray     # (n,) smallest positive step allowed (MOQ)
    has_pos: np.ndarray  # (n,) any positive order allowed
    flat: np.ndarray     # sorted marginal costs of each row, rows offset so one searchsorted serves all
    width: int
    off: np.ndarray      # (n,) row offsets inside `flat`


def _tables(pr: Problem) -> _Tables:
    S, n = pr.D.shape
    pack = np.maximum(pr.pack.astype(int), 1)
    need = np.maximum(pr.D.max(axis=0) - pr.x, 0.0)
    K = np.ceil(need / pack)
    K = np.maximum(K, np.where(need > 0, np.ceil(pr.moq / pack), 0)).astype(int)
    kmin = np.maximum(np.ceil(pr.moq / pack), 1).astype(int)
    Kmax = int(K.max()) if n else 0
    k = np.arange(Kmax + 1)
    L = pr.x[:, None] + pack[:, None] * k[None, :]                    # (n, Kmax+1) inventory levels

    Ds = np.sort(pr.D.T, axis=1)                                      # (n, S)
    csum = np.concatenate([np.zeros((n, 1)), np.cumsum(Ds, axis=1)], axis=1)
    # number of scenarios with d < L, per row: offset rows so one searchsorted covers all
    span = float(max(Ds.max(initial=0.0), L.max(initial=0.0))) + 1.0
    off = np.arange(n)[:, None] * span
    m = np.searchsorted((Ds + off).ravel(), (L + off).ravel(), side="left").reshape(n, -1) - np.arange(n)[:, None] * S
    below = np.take_along_axis(csum, m, axis=1)
    over = (m * L - below) / S                                        # E[(L - D)^+]
    under = over - L + Ds.mean(axis=1, keepdims=True)                 # E[(D - L)^+]
    G = pr.h[:, None] * over + pr.p[:, None] * np.maximum(under, 0.0) + pr.f[:, None] * (k[None, :] > 0)
    allowed = (k[None, :] == 0) | ((k[None, :] >= kmin[:, None]) & (k[None, :] <= K[:, None]))
    G = np.where(allowed, G, np.inf)
    a, b = pr.c * pack, pr.v * pack
    spend = a[:, None] * k[None, :]
    vol = b[:, None] * k[None, :]

    # On k in [kmin, K] the expected cost is convex in k (the SAA newsvendor cost is convex in
    # the inventory level), so its marginal costs increase. The best positive order at a
    # per-unit price lam is kmin + #{marginals < -lam}, found by binary search.
    has_pos = kmin <= K
    width = max(int((K - kmin).max(initial=0)), 0)
    cols = kmin[:, None] + np.arange(width)[None, :]
    inside = has_pos[:, None] & (cols + 1 <= K[:, None])
    c0 = np.minimum(cols, Kmax)
    c1 = np.minimum(cols + 1, Kmax)
    rows = np.arange(n)[:, None]
    with np.errstate(invalid="ignore"):   # inf - inf outside the allowed range, masked next
        marg = np.where(inside, G[rows, c1] - G[rows, c0], np.inf) if width else np.zeros((n, 0))
    finite = marg[np.isfinite(marg)]
    lo_v, hi_v = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 0.0)
    big = max(hi_v, 0.0) + 1.0          # sentinel above any -lam (lam >= 0), so padding is never counted
    marg = np.where(np.isfinite(marg), marg, big)
    span = (big - lo_v) + 1.0           # rows occupy disjoint ranges of `flat`
    off = (np.arange(n) * span) - lo_v
    flat = (marg + off[:, None]).ravel()
    return _Tables(G, spend, vol, a, b, kmin, has_pos, flat, width, off)


def _best(t: _Tables, mu: float, nu: float) -> tuple[np.ndarray, float]:
    """Per-item minimizers and the summed priced objective at multipliers (mu, nu)."""
    n = len(t.a)
    rows = np.arange(n)
    lam = mu * t.a + nu * t.b
    if t.width:
        # marginals are capped at `big`, so -lam below the row's range counts nothing
        target = -lam + t.off
        pos = np.searchsorted(t.flat, target, side="left") - rows * t.width
        cnt = np.clip(pos, 0, t.width)
    else:
        cnt = np.zeros(n, int)
    kpos = np.minimum(t.kmin + cnt, t.G.shape[1] - 1)
    val_pos = np.where(t.has_pos, t.G[rows, kpos] + lam * kpos, np.inf)
    val0 = t.G[:, 0]
    use_pos = val_pos < val0
    k = np.where(use_pos, kpos, 0)
    return k, float(np.where(use_pos, val_pos, val0).sum())


def _usage(t: _Tables, k: np.ndarray) -> tuple[float, float]:
    rows = np.arange(len(k))
    return float(t.spend[rows, k].sum()), float(t.vol[rows, k].sum())


def _bisect(t: _Tables, fixed: float, which: int, limit: float, hi0: float = 1.0) -> float:
    """Smallest multiplier (on budget if which == 0, else capacity) whose plan respects `limit`."""
    def use(m):
        mu, nu = (m, fixed) if which == 0 else (fixed, m)
        return _usage(t, _best(t, mu, nu)[0])[which]

    if use(0.0) <= limit:
        return 0.0
    hi = hi0
    while use(hi) > limit:
        hi *= 4.0
        if hi > 1e12:
            return hi
    lo = 0.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if use(mid) > limit:
            lo = mid
        else:
            hi = mid
    return hi


def _steps(t: _Tables, k: np.ndarray, first: np.ndarray):
    """One-step up and down moves for every item: (new k, cost change, spend change, volume change)."""
    n, kmax1 = t.G.shape
    rows = np.arange(n)
    up = np.where(k == 0, first, k + 1)
    up_ok = (up < kmax1) & (k < kmax1 - 1)
    up = np.minimum(up, kmax1 - 1)
    dn = np.where(k == first, 0, k - 1)
    dn_ok = k > 0
    dn = np.maximum(dn, 0)
    g_now = t.G[rows, k]

    def delta(nk, ok):
        g = t.G[rows, nk]
        ok = ok & np.isfinite(g)
        return (nk, np.where(ok, g - g_now, np.inf), t.spend[rows, nk] - t.spend[rows, k],
                t.vol[rows, nk] - t.vol[rows, k], ok)

    return delta(up, up_ok), delta(dn, dn_ok)


def _local_search(t: _Tables, k: np.ndarray, budget: float, cap: float, top: int = 60) -> np.ndarray:
    """Improve a feasible plan with add moves, then pairwise swaps (one item up, another down).

    Each step takes the single best improving move. Swaps let resources flow from items where
    they are worth little to items where they cut more cost, which add moves alone cannot do
    once the budget or the space is used up.
    """
    k = k.copy()
    n, kmax1 = t.G.shape
    first = np.argmax(np.isfinite(t.G[:, 1:]), axis=1) + 1 if kmax1 > 1 else np.ones(n, int)
    first = np.minimum(first, kmax1 - 1)
    spend, vol = _usage(t, k)
    tol = 1e-9
    for _ in range(100 * n):
        (uk, uc, us, uv, uok), (dk, dc, ds, dv, dok) = _steps(t, k, first)
        add = uok & (uc < -1e-12) & (spend + us <= budget + tol) & (vol + uv <= cap + tol)
        best_gain, move = 0.0, None
        if add.any():
            i = int(np.argmin(np.where(add, uc, np.inf)))
            best_gain, move = uc[i], (i, None)
        # swaps among the most promising candidates on each side
        cu = np.flatnonzero(uok & (uc < -1e-12))
        cd = np.flatnonzero(dok)
        if len(cu) and len(cd):
            cu = cu[np.argsort(uc[cu])[:top]]
            cd = cd[np.argsort(dc[cd])[:top]]
            gain = uc[cu][:, None] + dc[cd][None, :]
            feas = (spend + us[cu][:, None] + ds[cd][None, :] <= budget + tol) \
                & (vol + uv[cu][:, None] + dv[cd][None, :] <= cap + tol) & (cu[:, None] != cd[None, :])
            gain = np.where(feas, gain, np.inf)
            a, b = np.unravel_index(np.argmin(gain), gain.shape)
            if gain[a, b] < best_gain - 1e-12:
                best_gain, move = gain[a, b], (int(cu[a]), int(cd[b]))
        if move is None:
            break
        i, j = move
        spend += us[i]
        vol += uv[i]
        k[i] = uk[i]
        if j is not None:
            spend += ds[j]
            vol += dv[j]
            k[j] = dk[j]
    return k


def _max_dual(t: _Tables, budget: float, cap: float, dual) -> tuple[float, float, float]:
    """Maximize the concave dual over (mu, nu): golden section on nu, budget price by bisection inside.

    For a fixed nu, the best mu is the smallest one whose plan fits the budget, so
    h(nu) = dual(mu(nu), nu) is the dual maximized over mu, which is concave in nu.
    """
    def mu_of(nu):
        return _bisect(t, nu, 0, budget) if np.isfinite(budget) else 0.0

    if not np.isfinite(cap):
        mu = mu_of(0.0)
        return mu, 0.0, dual(mu, 0.0)
    nu_hi = _bisect(t, 0.0, 1, cap)
    if nu_hi == 0.0:
        mu = mu_of(0.0)
        return mu, 0.0, dual(mu, 0.0)
    g = (np.sqrt(5) - 1) / 2
    lo, hi = 0.0, nu_hi
    x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
    f1, f2 = dual(mu_of(x1), x1), dual(mu_of(x2), x2)
    for _ in range(30):
        if f1 < f2:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + g * (hi - lo)
            f2 = dual(mu_of(x2), x2)
        else:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - g * (hi - lo)
            f1 = dual(mu_of(x1), x1)
    cands = [(f, x) for f, x in ((f1, x1), (f2, x2), (dual(mu_of(0.0), 0.0), 0.0), (dual(mu_of(nu_hi), nu_hi), nu_hi))]
    f, nu = max(cands)
    return mu_of(nu), nu, f


def _feasible_plan(t: _Tables, mu: float, nu: float, budget: float, cap: float) -> np.ndarray:
    """Item-wise plan at prices near (mu, nu), raised just enough to respect both limits."""
    for _ in range(6):
        k, _ = _best(t, mu, nu)
        s, v = _usage(t, k)
        if s <= budget + 1e-9 and v <= cap + 1e-9:
            return k
        if v > cap + 1e-9:
            nu = _bisect(t, mu, 1, cap, hi0=max(nu, 1e-6))
        k, _ = _best(t, mu, nu)
        if _usage(t, k)[0] > budget + 1e-9:
            mu = _bisect(t, nu, 0, budget, hi0=max(mu, 1e-6))
    k, _ = _best(t, mu, nu)
    s, v = _usage(t, k)
    return k if (s <= budget + 1e-9 and v <= cap + 1e-9) else np.zeros_like(k)


def solve_lagrangian(pr: Problem) -> Solution:
    """Solve the risk-neutral SAA problem by decomposition; mip_gap holds the certified gap."""
    if pr.cvar_lambda > 0:
        raise NotImplementedError("the decomposition covers the risk-neutral objective (P4), not CVaR")
    t0 = time.perf_counter()
    t = _tables(pr)
    pack = np.maximum(pr.pack.astype(int), 1)
    budget = max(pr.budget, 0.0)
    cap = max(pr.capacity - float(pr.v @ pr.x), 0.0) if np.isfinite(pr.capacity) else np.inf

    def dual(mu, nu):
        _, val = _best(t, mu, nu)
        return val - (mu * budget if mu > 0 else 0.0) - (nu * cap if nu > 0 else 0.0)

    mu, nu, bound = _max_dual(t, budget, cap, dual)
    bound = max(bound, dual(0.0, 0.0))
    k = _local_search(t, _feasible_plan(t, mu, nu, budget, cap), budget, cap)

    rows = np.arange(len(k))
    cost = float(t.G[rows, k].sum())
    q = k * pack
    gap = max(cost - bound, 0.0) / cost if cost > 0 else 0.0
    return Solution(q=q.astype(float), status="lagrangian", objective=cost, expected_cost=cost, cvar=None,
                    spend=float(pr.c @ q), runtime_s=time.perf_counter() - t0, mip_gap=gap)
