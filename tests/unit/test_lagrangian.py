import numpy as np
import pytest

from retail_decisionops.optimization import stochastic
from retail_decisionops.optimization.lagrangian import solve_lagrangian


def _problem(n=30, S=60, seed=0, budget_frac=0.5, cap_frac=None, fixed=2.0, moq=0, pack=None):
    rng = np.random.default_rng(seed)
    mean = rng.gamma(2.0, 6.0, n)
    D = rng.poisson(mean[None, :] * rng.lognormal(0, 0.3, (S, 1)), (S, n)).astype(float)
    x = np.floor(rng.uniform(0, 0.5, n) * mean)
    c = rng.uniform(1, 5, n)
    v = rng.uniform(0.5, 2, n)
    pack = rng.integers(1, 4, n) if pack is None else np.full(n, pack)
    free_spend = float(c @ np.maximum(np.quantile(D, 0.8, axis=0) - x, 0))
    free_vol = float(v @ (x + np.maximum(np.quantile(D, 0.8, axis=0) - x, 0)))
    return stochastic.Problem(
        D=D, x=x, h=0.05 * c, p=0.6 * c, c=c, v=v, f=np.full(n, fixed), moq=np.full(n, moq),
        pack=pack, budget=budget_frac * free_spend,
        capacity=np.inf if cap_frac is None else cap_frac * free_vol)


def _cost(pr, q):
    L = pr.x + q
    return float((np.maximum(L - pr.D, 0) @ pr.h + np.maximum(pr.D - L, 0) @ pr.p).mean() + pr.f @ (q > 0))


@pytest.mark.parametrize("kw", [dict(budget_frac=0.5), dict(budget_frac=0.3, cap_frac=0.7),
                                dict(budget_frac=2.0), dict(budget_frac=0.6, moq=4, pack=2)])
@pytest.mark.parametrize("seed", [0, 1])
def test_feasible_and_bracketed_by_exact_milp(kw, seed):
    pr = _problem(seed=seed, **kw)
    lag = solve_lagrangian(pr)
    exact = stochastic.solve(pr, time_limit=20, mip_rel_gap=1e-6)
    milp_bound = exact.objective * (1 - (exact.mip_gap or 0.0))   # HiGHS may stop at the time limit
    pack = np.maximum(pr.pack, 1)
    assert lag.spend <= pr.budget + 1e-6
    if np.isfinite(pr.capacity):
        assert pr.v @ (pr.x + lag.q) <= pr.capacity + 1e-6
    assert np.allclose(lag.q % pack, 0)
    ordered = lag.q > 0
    assert np.all(lag.q[ordered] >= pr.moq[ordered])
    assert np.isclose(lag.objective, _cost(pr, lag.q))
    bound = lag.objective * (1 - lag.mip_gap)
    assert bound <= exact.objective + 1e-6           # valid lower bound
    assert lag.objective >= milp_bound - 1e-6        # cannot beat the optimum
    assert lag.objective <= exact.objective * 1.05   # and is close to it at this small size


def test_unconstrained_is_exact():
    pr = _problem(budget_frac=50.0)
    lag = solve_lagrangian(pr)
    exact = stochastic.solve(pr, time_limit=20, mip_rel_gap=1e-6)
    assert lag.mip_gap < 1e-9
    assert np.isclose(lag.objective, exact.objective, rtol=1e-6)


def test_gap_shrinks_with_more_items():
    small = np.mean([solve_lagrangian(_problem(n=20, seed=s, budget_frac=0.4)).mip_gap for s in range(5)])
    large = np.mean([solve_lagrangian(_problem(n=800, seed=s, budget_frac=0.4)).mip_gap for s in range(5)])
    assert large < small


def test_cvar_is_rejected():
    pr = _problem()
    pr.cvar_lambda = 0.5
    with pytest.raises(NotImplementedError):
        solve_lagrangian(pr)


def test_fast_item_minimizer_matches_full_scan():
    from retail_decisionops.optimization import lagrangian as lg
    rng = np.random.default_rng(0)
    for pr in [_problem(seed=s, moq=4, pack=2) for s in range(2)] + [_problem(seed=3), _problem(budget_frac=50.0)]:
        t = lg._tables(pr)
        for _ in range(200):
            mu, nu = (float(rng.choice([0.0, rng.exponential(0.3), rng.exponential(5)])) for _ in range(2))
            priced = t.G + mu * t.spend + nu * t.vol
            k, val = lg._best(t, mu, nu)
            assert np.isclose(val, priced.min(axis=1).sum(), rtol=1e-9, atol=1e-7)
            assert np.allclose(priced[np.arange(len(k)), k], priced.min(axis=1), rtol=1e-9, atol=1e-9)


@pytest.mark.parametrize("seed", range(4))
def test_close_to_milp_when_budget_and_space_both_bind(seed):
    pr = _problem(n=60, S=80, seed=seed, budget_frac=0.5, cap_frac=0.6, fixed=3.0)
    lag = solve_lagrangian(pr)
    exact = stochastic.solve(pr, time_limit=30, mip_rel_gap=1e-4)
    assert lag.objective <= exact.objective * 1.02
