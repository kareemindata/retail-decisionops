"""Rolling-origin forecast backtest.

At each retrain point (cutoff c), LightGBM is fit ONLY on rows whose target
window ends at or before c (origin + h <= c). It then forecasts every origin in
[c, next retrain). Baselines are recomputed at each origin from data <= origin.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from retail_decisionops.features.build import Panel, build_features
from retail_decisionops.forecasting import baselines as bl
from retail_decisionops.forecasting.lgbm import LGBMForecaster
from retail_decisionops.forecasting.store import ForecastStore


def rolling_forecasts(p: Panel, fcfg: dict, origins: list[int], retrain_every: int = 4,
                      train_stride: int = 2, min_history: int = 28) -> tuple[ForecastStore, pd.DataFrame]:
    horizons = list(fcfg["horizons"])
    taus = np.array(fcfg["quantiles"], float)
    store = ForecastStore(horizons=np.array(horizons), taus=taus)
    first = min(origins)
    train_origins = np.arange(min_history, first, train_stride)
    feats_train = build_features(p, train_origins, horizons, fcfg, min_history)
    feats_test = build_features(p, np.array(origins), horizons, fcfg, min_history)
    if feats_test.empty:
        raise ValueError("no test feature rows")
    # SKUs eligible at every origin (simplifies policy alignment)
    eligible_rows = feats_test.groupby("origin")["sku_idx"].nunique()
    if (eligible_rows < p.n).any():
        raise ValueError("some SKUs lack min_history at a test origin; filter SKUs before simulating")

    rows = []
    croston = bl.croston_rates(p.Y, sba=False)
    sba = bl.croston_rates(p.Y, sba=True)
    for b0 in range(0, len(origins), retrain_every):
        block = origins[b0:b0 + retrain_every]
        cutoff = block[0]
        # all origins < cutoff whose targets have been observed by the cutoff
        extra = build_features(p, np.arange(first, cutoff, train_stride), horizons, fcfg, min_history) \
            if cutoff > first else pd.DataFrame()
        tr = pd.concat([feats_train, extra], ignore_index=True)
        tr = tr[(tr["origin"] + tr["h"]) <= cutoff]
        model = LGBMForecaster({**fcfg, "quantiles": list(taus)}).fit(tr)
        for o in block:
            f = feats_test[feats_test["origin"] == o].sort_values(["sku_idx", "h"])
            pt = model.predict_point(f)
            qs = model.predict_quantiles(f)
            n, H = p.n, len(horizons)
            store.point[o] = pt.reshape(n, H)
            store.quantiles[o] = qs.reshape(n, H, len(taus))
            for k, h in enumerate(horizons):
                fh = f[f["h"] == h]
                emp = bl.empirical_quantiles(p.Y, o, h, list(taus))
                rows.append(pd.DataFrame({
                    "sku_idx": fh["sku_idx"].to_numpy(), "origin": o, "h": h, "y": fh["target"].to_numpy(),
                    "seasonal_naive": bl.seasonal_naive(p.Y, o, h),
                    "moving_avg_28": bl.moving_average(p.Y, o, h),
                    "croston": np.nan_to_num(croston[:, o]) * h,
                    "sba": np.nan_to_num(sba[:, o]) * h,
                    "lgbm_point": store.point[o][:, k],
                    **{f"emp_q{t:g}": emp[:, j] for j, t in enumerate(taus)},
                    **{f"lgbm_q{t:g}": store.quantiles[o][:, k, j] for j, t in enumerate(taus)},
                }))
    return store, pd.concat(rows, ignore_index=True)
