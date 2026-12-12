"""Scenario-based (SAA) multi-item replenishment MILP with optional CVaR.

    min   sum_i f_i y_i + (1/S) sum_s sum_i (h_i o_is + p_i u_is)
          + lambda * [ eta + 1/((1-alpha) S) sum_s z_s ]
          [+ sum_i c_i q_i            if include_purchase_cost]
    s.t.  o_is >= x_i + q_i - d_is,   u_is >= d_is - x_i - q_i      (over/under-stock)
          sum_i c_i q_i <= B                                         (budget, per period)
          sum_i v_i q_i <= Cap - sum_i v_i x_i                       (storage on inventory position)
          q_i <= M_i y_i,   q_i >= moq_i y_i                          (activation, MOQ)
          q_i = pack_i k_i,  k_i in Z>=0,  y_i in {0,1}               (case pack, integrality)
          z_s >= C_s - eta,  z_s >= 0                                 (Rockafellar-Uryasev CVaR)
          o, u >= 0

C_s is the scenario cost (fixed + overage + underage). Solved with HiGHS via
scipy.optimize.milp. Purchase cost is off by default: in a multi-period
lost-sales system leftover stock is sold later, so purchase cost is not an
overage cost (see optimization/newsvendor.py); cash limits enter through B.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix, csr_matrix


@dataclass
class Problem:
    D: np.ndarray            # (S, n) demand over the protection period, per scenario
    x: np.ndarray            # (n,) inventory position (on hand + on order)
    h: np.ndarray            # (n,) overage cost per unit per review period
    p: np.ndarray            # (n,) shortage penalty per unit
    c: np.ndarray            # (n,) unit purchase cost
    v: np.ndarray            # (n,) unit volume
    f: np.ndarray            # (n,) fixed cost per order line
    moq: np.ndarray          # (n,) int
    pack: np.ndarray         # (n,) int >= 1
    budget: float = np.inf
    capacity: float = np.inf # total capacity on inventory position
    cvar_alpha: float = 0.9
    cvar_lambda: float = 0.0
    integer: bool = True
    include_purchase_cost: bool = False


@dataclass
class Solution:
    q: np.ndarray
    status: str
    objective: float
    expected_cost: float
    cvar: float | None
    spend: float
    runtime_s: float
    mip_gap: float | None


class _ConstraintBuilder:
    """Accumulates sparse rows of the form  sum_j a_rj x_j <= ub_r."""

    def __init__(self) -> None:
        self.rows: list[np.ndarray] = []
        self.cols: list[np.ndarray] = []
        self.vals: list[np.ndarray] = []
        self.ub: list[np.ndarray] = []
        self.n_rows = 0

    def add(self, ub, *terms) -> None:
        """Add len(ub) rows. Each term is (row offsets within this block, column indices, coefficients)."""
        ub = np.asarray(ub, float)
        for rel_rows, cols, coef in terms:
            rel_rows = np.asarray(rel_rows)
            self.rows.append(self.n_rows + rel_rows)
            self.cols.append(np.asarray(cols))
            self.vals.append(np.broadcast_to(np.asarray(coef, float), rel_rows.shape))
        self.ub.append(ub)
        self.n_rows += len(ub)

    def build(self, n_vars: int) -> tuple[csr_matrix, np.ndarray]:
        A = coo_matrix((np.concatenate(self.vals), (np.concatenate(self.rows), np.concatenate(self.cols))),
                       shape=(self.n_rows, n_vars))
        return csr_matrix(A), np.concatenate(self.ub)


def solve(pr: Problem, time_limit: float = 60.0, mip_rel_gap: float = 1e-3) -> Solution:
    t0 = time.perf_counter()
    S, n = pr.D.shape
    pack = np.maximum(pr.pack.astype(int), 1)
    # Ordering beyond the largest scenario need only adds holding cost
    need = np.maximum(pr.D.max(axis=0) - pr.x, 0.0)
    k_ub = np.ceil(need / pack)
    # honor MOQ in the upper bound so ordering remains possible
    k_ub = np.maximum(k_ub, np.where(need > 0, np.ceil(pr.moq / pack), 0))
    M = k_ub * pack

    use_cvar = pr.cvar_lambda > 0
    # variable layout: [k (n) | y (n) | o (n*S) | u (n*S) | eta (1) | z (S)]
    no = n * S
    i_k, i_y, i_o, i_u = 0, n, 2 * n, 2 * n + no
    i_eta = i_u + no
    i_z = i_eta + 1
    nvar = i_z + S if use_cvar else i_eta   # eta/z exist only with a CVaR term

    cost = np.zeros(nvar)
    cost[i_y:i_y + n] = pr.f
    h_rep = np.tile(pr.h, S) / S          # o index = s*n + i
    p_rep = np.tile(pr.p, S) / S
    cost[i_o:i_o + no] = h_rep
    cost[i_u:i_u + no] = p_rep
    if pr.include_purchase_cost:
        cost[i_k:i_k + n] += pr.c * pack
    if use_cvar:
        cost[i_eta] = pr.cvar_lambda
        cost[i_z:i_z + S] = pr.cvar_lambda / ((1 - pr.cvar_alpha) * S)

    con = _ConstraintBuilder()
    m = S * n
    scen_rows = np.arange(m)                 # one row per (scenario, SKU), index s * n + i
    sku_of_row = np.tile(np.arange(n), S)
    pack_of_row = pack[sku_of_row].astype(float)
    d_flat = pr.D.reshape(-1)
    x_flat = pr.x[sku_of_row]
    skus = np.arange(n)
    single_row = np.zeros(n, int)

    # overage:   pack_i k_i - o_is <= d_is - x_i
    con.add(d_flat - x_flat, (scen_rows, i_k + sku_of_row, pack_of_row), (scen_rows, i_o + scen_rows, -1.0))
    # underage: -pack_i k_i - u_is <= x_i - d_is
    con.add(x_flat - d_flat, (scen_rows, i_k + sku_of_row, -pack_of_row), (scen_rows, i_u + scen_rows, -1.0))
    if np.isfinite(pr.budget):
        con.add([max(pr.budget, 0.0)], (single_row, i_k + skus, pr.c * pack))
    if np.isfinite(pr.capacity):
        con.add([max(pr.capacity - float(pr.v @ pr.x), 0.0)], (single_row, i_k + skus, pr.v * pack))
    # activation: pack_i k_i - M_i y_i <= 0
    con.add(np.zeros(n), (skus, i_k + skus, pack.astype(float)), (skus, i_y + skus, -M))
    # MOQ: moq_i y_i - pack_i k_i <= 0
    con.add(np.zeros(n), (skus, i_y + skus, pr.moq.astype(float)), (skus, i_k + skus, -pack.astype(float)))
    if use_cvar:
        # C_s - eta - z_s <= 0, with C_s = sum_i f_i y_i + sum_i (h_i o_is + p_i u_is)
        sc = np.repeat(np.arange(S), n)
        con.add(np.zeros(S),
                (sc, i_y + sku_of_row, pr.f[sku_of_row]),
                (sc, i_o + scen_rows, pr.h[sku_of_row]),
                (sc, i_u + scen_rows, pr.p[sku_of_row]),
                (np.arange(S), np.full(S, i_eta), -1.0),
                (np.arange(S), i_z + np.arange(S), -1.0))
    A, ub_rows = con.build(nvar)

    lb = np.zeros(nvar)
    ub = np.full(nvar, np.inf)
    ub[i_k:i_k + n] = k_ub
    ub[i_y:i_y + n] = 1.0
    if use_cvar:
        lb[i_eta] = -np.inf
    integrality = np.zeros(nvar)
    integrality[i_y:i_y + n] = 1
    if pr.integer:
        integrality[i_k:i_k + n] = 1
    # without fixed costs or MOQ, y is not needed as a binary
    if not np.any(pr.f > 0) and not np.any(pr.moq > 0):
        integrality[i_y:i_y + n] = 0

    res = milp(cost, constraints=LinearConstraint(A, np.full(len(ub_rows), -np.inf), ub_rows),
               bounds=Bounds(lb, ub), integrality=integrality,
               options={"time_limit": time_limit, "mip_rel_gap": mip_rel_gap, "disp": False})
    rt = time.perf_counter() - t0
    if res.x is None:
        return Solution(q=np.zeros(n), status=f"failed: {res.message}", objective=np.nan,
                        expected_cost=np.nan, cvar=None, spend=0.0, runtime_s=rt, mip_gap=None)
    k = res.x[i_k:i_k + n]
    if pr.integer:
        k = np.rint(k)
    q = k * pack
    level = pr.x + q
    scen = (np.maximum(level - pr.D, 0) @ pr.h + np.maximum(pr.D - level, 0) @ pr.p
            + float(pr.f @ (q > 0)))
    # empirical Rockafellar-Uryasev CVaR of the chosen decision (reported always)
    var = np.quantile(scen, pr.cvar_alpha)
    cvar = float(var + np.mean(np.maximum(scen - var, 0)) / (1 - pr.cvar_alpha))
    return Solution(q=q, status=res.message, objective=float(res.fun), expected_cost=float(scen.mean()),
                    cvar=cvar, spend=float(pr.c @ q), runtime_s=rt,
                    mip_gap=getattr(res, "mip_gap", None))
