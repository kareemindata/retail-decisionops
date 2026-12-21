import numpy as np
import pandas as pd

from retail_decisionops.data.censoring import CensoringConfig, decensor_panel, decensor_series


def _fast_mover(seed=0, T=200, rate=6.0):
    return np.random.default_rng(seed).poisson(rate, T).astype(float)


def test_short_zero_run_in_fast_mover_is_a_stockout_and_imputed_at_pre_run_level():
    y = _fast_mover()
    y[120:135] = 0.0
    out, flag = decensor_series(y)
    assert flag[120:135].all()
    assert not flag[:120].any() and not flag[135:].any()
    assert np.allclose(out[120:135], y[92:120].mean())
    assert np.array_equal(out[~flag], y[~flag])


def test_run_longer_than_max_run_is_unavailable_not_demand():
    y = _fast_mover(T=300)
    y[120:200] = 0.0
    out, flag = decensor_series(y, CensoringConfig(max_run=28))
    assert not flag.any()
    assert np.array_equal(out, y)


def test_false_flag_rate_is_small():
    # an item that never stocks out: every flag is a false positive
    fast = np.mean([decensor_series(_fast_mover(seed=s, T=1000, rate=3.0))[1].mean() for s in range(10)])
    assert fast < 0.002
    # a slow mover with 75% zero days has long natural zero runs; the 56-day zero-rate estimate is noisy
    rng = np.random.default_rng(1)
    slow = [decensor_series(np.where(rng.random(2000) < 0.25, rng.poisson(2.0, 2000) + 1.0, 0.0))[1].mean()
            for _ in range(10)]
    assert np.mean(slow) < 0.02


def test_imputed_level_uses_only_data_before_the_run():
    y = _fast_mover(seed=2)
    y[120:135] = 0.0
    z = y.copy()
    z[135:] = _fast_mover(seed=3)[135:] * 3     # change everything after the run
    out_a, flag_a = decensor_series(y)
    out_b, flag_b = decensor_series(z)
    assert np.array_equal(flag_a[:135], flag_b[:135])
    assert np.array_equal(out_a[:135], out_b[:135])


def test_prelaunch_nan_and_short_history_are_left_alone():
    y = np.r_[np.full(10, np.nan), np.zeros(20), _fast_mover(T=50)]
    out, flag = decensor_series(y)
    assert not flag.any()
    assert np.array_equal(np.isnan(out), np.isnan(y))


def test_panel_wrapper_reports_added_demand():
    dates = pd.date_range("2020-01-01", periods=200)
    y = _fast_mover()
    y[150:170] = 0.0
    df = pd.DataFrame({"date": dates, "sku_id": "A|S", "item_id": "A", "store_id": "S", "units_sold": y})
    out, stats = decensor_panel(df)
    assert stats["flagged_days"] == int(out["stockout_flag"].sum()) == 20
    assert stats["skus_with_flags"] == 1
    assert np.isclose(stats["demand_added_share"], (out["units_sold"].sum() - y.sum()) / y.sum())
