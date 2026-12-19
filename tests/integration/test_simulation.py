"""Gate: inventory conservation, constraint compliance, and reproducibility across all policies."""

import numpy as np
import pytest

from retail_decisionops.config import load_config
from retail_decisionops.evaluation.backtest import rolling_forecasts
from retail_decisionops.features.build import make_panel
from retail_decisionops.simulation import policies as pol
from retail_decisionops.simulation.simulator import lead_time_table, simulate
from retail_decisionops.uncertainty.operational import build_operations


@pytest.fixture(scope="module")
def setup(synthetic_panel):
    df, _ = synthetic_panel
    fcfg = load_config("configs/forecasting/lightgbm.yaml")
    fcfg = {**fcfg, "params": {**fcfg["params"], "n_estimators": 40}}
    p = make_panel(df)
    R, periods = 7, 6
    start = p.T - R * periods
    keep = [s for s, day0 in zip(p.sku_ids, p.launch, strict=True) if day0 <= start - 112]
    df = df[df["sku_id"].isin(keep)]
    p = make_panel(df)
    origins = [start + k * R - 1 for k in range(periods)]
    store, fc = rolling_forecasts(p, fcfg, origins, retrain_every=3, train_stride=4)
    return df, p, store, fc, start, R * periods


@pytest.mark.parametrize("scenario", ["base", "constrained", "disrupted"])
def test_all_policies_conserve_and_comply(setup, scenario):
    df, p, store, fc, start, days = setup
    scen = load_config(f"configs/scenarios/{scenario}.yaml")
    ops, _, _ = build_operations(df, scen, p.dates[start - 1], p.sku_ids)
    lt = lead_time_table(ops, days, seed=1)
    policies = [pol.MinMaxPolicy(), pol.BaseStockSSPolicy(), pol.PointNewsvendorPolicy(store),
                pol.SeparableQuantilePolicy(store, n_scenarios=60),
                pol.SAAPolicy(store, n_scenarios=60), pol.SAAPolicy(store, n_scenarios=60, cvar_lambda=0.5),
                pol.HindsightPolicy(p.Y, lt)]
    for policy in policies:
        r = simulate(policy, ops, p.Y, start, days, lt)
        assert r.conservation_ok, policy.name
        assert r.violations == {"budget": 0, "capacity": 0, "negative_or_fractional": 0}, policy.name
        assert 0 <= r.totals["fill_rate"] <= 1


def test_simulation_is_deterministic(setup):
    df, p, store, fc, start, days = setup
    scen = load_config("configs/scenarios/disrupted.yaml")
    ops, _, _ = build_operations(df, scen, p.dates[start - 1], p.sku_ids)
    a = simulate(pol.SAAPolicy(store, n_scenarios=40, seed=5), ops, p.Y, start, days,
                 lead_time_table(ops, days, seed=9))
    b = simulate(pol.SAAPolicy(store, n_scenarios=40, seed=5), ops, p.Y, start, days,
                 lead_time_table(ops, days, seed=9))
    assert a.totals == b.totals


def test_operations_use_training_window_only(setup):
    df, p, store, fc, start, days = setup
    scen = load_config("configs/scenarios/base.yaml")
    ops1, _, _ = build_operations(df, scen, p.dates[start - 1], p.sku_ids)
    df2 = df.copy()
    df2.loc[df2["date"] >= p.dates[start], "units_sold"] *= 10
    ops2, _, _ = build_operations(df2, scen, p.dates[start - 1], p.sku_ids)
    assert np.isclose(ops1.budget_per_period, ops2.budget_per_period)
    assert np.isclose(ops1.capacity, ops2.capacity)


def test_forecast_rows_have_no_future_training(setup):
    _, p, store, fc, start, _ = setup
    assert set(store.point) == set(fc["origin"].unique())
    assert all(o >= start - 1 for o in store.point)


def test_trace_is_consistent_and_does_not_change_totals(setup):
    """The optional daily trace matches the totals and leaves the run unchanged."""
    df, p, store, fc, start, days = setup
    ops, _, _ = build_operations(df, load_config("configs/scenarios/base.yaml"), p.dates[start - 1], p.sku_ids)
    lt = lead_time_table(ops, days, seed=1)
    plain = simulate(pol.BaseStockSSPolicy(), ops, p.Y, start, days, lt)
    traced = simulate(pol.BaseStockSSPolicy(), ops, p.Y, start, days, lt, trace=True)
    assert plain.totals == traced.totals
    tr = traced.diagnostics["trace"]
    assert tr["on_hand"].shape == (ops.n, days)
    assert np.isclose(tr["lost"].sum(), traced.totals["stockout_units"])
    assert np.allclose(tr["on_hand"][:, -1], traced.per_sku["final_on_hand"])
