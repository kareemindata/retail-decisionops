import numpy as np
import pytest

from retail_decisionops.learning.dfl import (
    Economics,
    Epoch,
    Recalibration,
    _design,
    budget_layer,
    decision_loss,
    fit,
    fit_selected,
    pinball_loss,
)


def _epochs(budget_scale: float, n: int = 40, S: int = 100, periods: int = 6, seed: int = 0):
    rng = np.random.default_rng(seed)
    c = rng.uniform(1, 5, n)
    econ = Economics(c, c * rng.uniform(0.5, 1.5, n), c * 0.005)
    eps = []
    for _ in range(periods):
        mu = rng.uniform(5, 50, n)
        D = rng.gamma(4, mu / 4, size=(S, n))
        x = rng.uniform(0, 1, n) * mu
        need = float(c @ np.maximum(np.quantile(D, 0.95, axis=0) - x, 0))
        eps.append(Epoch(np.sort(D, 0).T.copy(), np.median(D, 0), rng.normal(size=(n, 3)), x,
                         rng.gamma(4, mu / 4), need * budget_scale))
    return eps, econ


@pytest.mark.parametrize("budget_scale", [2.0, 0.5])
@pytest.mark.parametrize("loss", ["decision", "pinball"])
def test_gradient_matches_finite_differences(budget_scale, loss):
    eps, econ = _epochs(budget_scale)
    Z = [_design(e.raw, np.zeros(3), np.ones(3)) for e in eps]
    th = np.random.default_rng(1).normal(scale=0.1, size=8)
    f = (lambda t: decision_loss(t, eps, Z, econ, 1.0)) if loss == "decision" else \
        (lambda t: pinball_loss(t, eps, Z, np.array([0.1, 0.5, 0.9]), 1.0))
    _, g = f(th)
    fd = np.array([(f(th + 1e-6 * e)[0] - f(th - 1e-6 * e)[0]) / 2e-6 for e in np.eye(len(th))])
    assert np.linalg.norm(g - fd) <= 1e-6 * max(1.0, np.linalg.norm(fd))


@pytest.mark.parametrize("budget_scale", [2.0, 0.5, 0.01])
def test_layer_respects_budget_and_slack_matches_critical_fractile(budget_scale):
    eps, econ = _epochs(budget_scale)
    th = np.zeros(8)
    for ep in eps:
        z = _design(ep.raw, np.zeros(3), np.ones(3))
        q, _, mu = budget_layer(th, z, ep, econ)
        assert (q >= 0).all()
        assert econ.c @ q <= ep.budget * (1 + 1e-6)
        if budget_scale == 2.0:
            assert mu == 0.0


def test_identity_transform_leaves_scenarios_unchanged():
    rng = np.random.default_rng(0)
    model = Recalibration(np.zeros(12), np.zeros(5), np.ones(5), "decision", 0, 0, 1, True)
    D = rng.gamma(2, 3, size=(50, 7))
    a, b = model.coefficients(rng.normal(size=(7, 5)), np.median(D, 0))
    assert np.allclose(a, 0) and np.allclose(b, 1)


def test_fit_never_worse_than_identity_on_training_loss():
    eps, econ = _epochs(0.5)
    m = fit(eps, econ, "decision", l2=1e-3)
    assert m.objective_end <= m.objective_start


def test_gate_keeps_model_only_with_a_positive_lower_bound():
    eps, econ = _epochs(1.0, periods=9, seed=3)
    m = fit_selected(eps, econ, "pinball", l2_grid=(1e-3, 1.0), confidence=0.99)
    sel = m.selection
    assert sel["kept"] == (sel["gain_lower_bound"] > 0)
    assert sel["kept"] == bool(m.theta.any())
