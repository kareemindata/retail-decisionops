"""Gate: no temporal leakage. Features at origin t must not change when the future changes."""

import numpy as np

from retail_decisionops.features.build import build_features, feature_columns, make_panel
from retail_decisionops.forecasting import baselines as bl

CFG = {"lags": [7, 14, 28], "rolling_windows": [7, 28, 56]}


def test_features_ignore_the_future(synthetic_panel):
    df, _ = synthetic_panel
    p = make_panel(df)
    t = 300
    a = build_features(p, np.array([t]), [7, 14], CFG)
    rng = np.random.default_rng(0)
    p.Y[:, t + 1:] = rng.integers(0, 500, size=p.Y[:, t + 1:].shape)
    p.price[:, t + 1:] = 999.0
    b = build_features(p, np.array([t]), [7, 14], CFG)
    cols = feature_columns(a)
    assert np.allclose(a[cols].to_numpy(float), b[cols].to_numpy(float), equal_nan=True)
    assert not np.allclose(a["target"], b["target"])     # only the target sees the future


def test_target_is_future_sum(synthetic_panel):
    df, _ = synthetic_panel
    p = make_panel(df)
    t, h = 250, 14
    f = build_features(p, np.array([t]), [h], CFG)
    for _, r in f.iterrows():
        i = int(r["sku_idx"])
        assert r["target"] == np.nansum(p.Y[i, t + 1:t + h + 1])


def test_baselines_ignore_the_future(synthetic_panel):
    df, _ = synthetic_panel
    p = make_panel(df)
    t = 300
    before = (bl.seasonal_naive(p.Y, t, 7), bl.empirical_quantiles(p.Y, t, 7, [0.5, 0.9]),
              bl.croston_rates(p.Y)[:, t])
    p.Y[:, t + 1:] = 1000
    after = (bl.seasonal_naive(p.Y, t, 7), bl.empirical_quantiles(p.Y, t, 7, [0.5, 0.9]),
             bl.croston_rates(p.Y)[:, t])
    for x, y in zip(before, after, strict=True):
        assert np.allclose(x, y, equal_nan=True)


def test_croston_constant_series():
    Y = np.array([[0, 4, 0, 4, 0, 4, 0, 4, 0, 4.0]])
    r = bl.croston_rates(Y, alpha=0.5)
    assert np.isclose(r[0, -1], 2.0)
