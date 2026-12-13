import pandas as pd

from retail_decisionops.cli import run_budget_sweep

SWEEP = {
    "base_scenario": "configs/scenarios/base.yaml",
    "budget_fractions": [0.5, 1.5],
    "capacity_fraction": 1.0,
    "policies": ["P3", "P4s", "P4", "P6"],
    "comparisons": [["P4_saa_milp", "P4s_separable_quantile"]],
}


def test_budget_sweep_integrity_and_cache(synthetic_panel, tmp_path):
    df, _ = synthetic_panel
    cache = tmp_path / "cache"
    first = run_budget_sweep(df, 4, SWEEP, "t_sweep", tmp_path / "out", cache_dir=cache)
    assert len(list(cache.glob("forecasts_*.pkl"))) == 1
    second = run_budget_sweep(df, 4, SWEEP, "t_sweep", tmp_path / "out", cache_dir=cache)

    res = first["decisions"]
    assert res["conservation_ok"].all()
    assert res["viol_budget"].sum() == 0 and res["viol_capacity"].sum() == 0
    assert set(res["budget_fraction"]) == {0.5, 1.5}
    assert len(first["comparisons"]) == 2
    # tighter budget -> higher pressure
    pres = res.dropna(subset=["budget_pressure_median"]).set_index("budget_fraction")["budget_pressure_median"]
    assert pres[0.5] > pres[1.5]
    # cached forecasts reproduce the run exactly
    cols = ["budget_fraction", "policy", "total_cost", "fill_rate"]
    pd.testing.assert_frame_equal(res[cols], second["decisions"][cols])
    assert (tmp_path / "out" / "t_sweep.md").exists()
    # P6 was trained on the validation window and reported per level
    assert set(first["meta"]["p6"]) == {"budget_0.5", "budget_1.5"}
    assert "P6_dfl_recalibrated" in set(res["policy"])
    assert first["meta"]["validation_periods"] > 0
