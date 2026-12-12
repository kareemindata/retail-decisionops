"""Gate: the MILP reproduces exactly solvable cases and respects every constraint."""

import numpy as np

from retail_decisionops.optimization import stochastic
from retail_decisionops.optimization.newsvendor import critical_ratio, saa_cost, saa_order_up_to


def _problem(n=5, S=300, seed=0, **kw):
    rng = np.random.default_rng(seed)
    D = rng.gamma(2.0, rng.uniform(5, 20, n), size=(S, n)).round()
    base = dict(D=D, x=rng.integers(0, 10, n).astype(float), h=rng.uniform(0.2, 1.0, n),
                p=rng.uniform(2, 6, n), c=rng.uniform(1, 5, n), v=rng.uniform(0.5, 2, n),
                f=np.zeros(n), moq=np.zeros(n, int), pack=np.ones(n, int))
    base.update(kw)
    return stochastic.Problem(**base)


def test_unconstrained_matches_closed_form():
    pr = _problem(integer=False)
    sol = stochastic.solve(pr)
    tau = critical_ratio(pr.p, pr.h)
    q_cf = np.maximum(saa_order_up_to(pr.D, tau) - pr.x, 0)
    assert np.isclose(sol.objective, saa_cost(q_cf, pr.x, pr.D, pr.h, pr.p), rtol=1e-6)
    assert np.isclose(sol.expected_cost, sol.objective, rtol=1e-6)


def test_integer_unconstrained_matches_closed_form():
    # demand scenarios are integers, so the SAA quantile is integral and optimal
    pr = _problem(integer=True)
    sol = stochastic.solve(pr)
    tau = critical_ratio(pr.p, pr.h)
    q_cf = np.maximum(saa_order_up_to(pr.D, tau) - pr.x, 0)
    assert np.isclose(sol.objective, saa_cost(q_cf, pr.x, pr.D, pr.h, pr.p), rtol=1e-4)


def test_budget_and_capacity_hold_and_bind():
    free = stochastic.solve(_problem())
    B = 0.5 * free.spend
    pr = _problem(budget=B)
    sol = stochastic.solve(pr)
    assert sol.spend <= B + 1e-6
    assert sol.objective >= free.objective - 1e-9      # tightening cannot help
    cap = float(pr.v @ (pr.x + free.q)) * 0.7
    pr2 = _problem(capacity=cap)
    sol2 = stochastic.solve(pr2)
    assert float(pr2.v @ (pr2.x + sol2.q)) <= cap + 1e-6


def test_case_pack_moq_and_fixed_cost():
    n = 5
    pr = _problem(pack=np.full(n, 6), moq=np.full(n, 12), f=np.full(n, 3.0))
    sol = stochastic.solve(pr)
    assert np.all(sol.q % 6 == 0)
    assert np.all((sol.q == 0) | (sol.q >= 12))
    assert np.all(sol.q == np.rint(sol.q))


def test_cvar_term_lowers_tail_risk():
    pr0 = _problem(n=4, S=200, seed=3)
    s0 = stochastic.solve(pr0)
    pr1 = _problem(n=4, S=200, seed=3, cvar_lambda=2.0, cvar_alpha=0.9)
    s1 = stochastic.solve(pr1)
    assert s1.cvar <= s0.cvar + 1e-6
    assert s1.expected_cost >= s0.expected_cost - 1e-6


def test_infeasible_capacity_orders_nothing():
    pr = _problem(capacity=0.0)
    sol = stochastic.solve(pr)
    assert np.all(sol.q == 0)
