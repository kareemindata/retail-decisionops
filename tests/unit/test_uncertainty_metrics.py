import numpy as np

from retail_decisionops.evaluation import metrics as M
from retail_decisionops.uncertainty.scenarios import demand_scenarios, quantile_function


def test_quantile_function_hits_knots_and_is_monotone():
    taus = np.array([0.1, 0.5, 0.9])
    q = np.array([2.0, 5.0, 11.0])
    assert np.allclose(quantile_function(taus, q, taus), q)
    u = np.linspace(0, 1, 101)
    v = quantile_function(taus, q, u)
    assert np.all(np.diff(v) >= -1e-12) and v.min() >= 0


def test_copula_controls_cross_sku_dependence():
    n, S = 6, 4000
    qgrid = np.tile(np.array([[2.0, 5.0, 11.0]]), (n, 1, 1))     # (n, H=1, tau=3)
    P = np.full((S, n), 7)
    rng = np.random.default_rng(0)
    d0 = demand_scenarios(qgrid, np.array([7]), np.array([0.1, 0.5, 0.9]), P, 0.0, rng)
    d1 = demand_scenarios(qgrid, np.array([7]), np.array([0.1, 0.5, 0.9]), P, 0.8, rng)
    c0 = np.corrcoef(d0.T)[np.triu_indices(n, 1)].mean()
    c1 = np.corrcoef(d1.T)[np.triu_indices(n, 1)].mean()
    assert abs(c0) < 0.05 and c1 > 0.5


def test_pinball_and_coverage():
    y = np.array([10.0])
    assert np.isclose(M.pinball(y, np.array([[8.0]]), [0.9]), 0.9 * 2)
    assert np.isclose(M.pinball(y, np.array([[12.0]]), [0.9]), 0.1 * 2)
    assert M.coverage(np.array([1, 5, 9]), 2, 8) == 1 / 3


def test_block_bootstrap_constant_difference():
    a = np.arange(20, dtype=float) + 3
    b = np.arange(20, dtype=float)
    r = M.paired_block_bootstrap(a, b, block=4, n_boot=500)
    assert np.isclose(r["mean_diff"], 3) and np.isclose(r["ci_low"], 3) and np.isclose(r["ci_high"], 3)


def test_demand_classes():
    Y = np.array([[5, 5, 5, 6, 5, 5.0] * 10, [0, 0, 0, 9, 0, 0.0] * 10])
    assert list(M.classify_demand(Y)) == ["smooth", "intermittent"]
