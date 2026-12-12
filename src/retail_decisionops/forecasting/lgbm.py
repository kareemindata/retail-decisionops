"""LightGBM point (L2) and quantile (pinball) forecasters on the direct-horizon features."""

from __future__ import annotations

import lightgbm as lgb
import numpy as np
import pandas as pd

from retail_decisionops.features.build import CATEGORICAL, feature_columns


class LGBMForecaster:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.taus = list(cfg["quantiles"])
        self.models: dict = {}
        self.cols: list[str] = []

    def _model(self, **kw) -> lgb.LGBMRegressor:
        params = dict(self.cfg["params"])
        params.update(kw)
        return lgb.LGBMRegressor(random_state=int(self.cfg.get("seed", 0)), **params)

    def fit(self, train: pd.DataFrame) -> LGBMForecaster:
        train = train.dropna(subset=["target"])
        if train.empty:
            raise ValueError("no training rows")
        self.cols = feature_columns(train)
        X, y = train[self.cols], train["target"].to_numpy()
        cat = [c for c in CATEGORICAL if c in self.cols]
        self.models["point"] = self._model(objective="regression").fit(X, y, categorical_feature=cat)
        for tau in self.taus:
            self.models[tau] = self._model(objective="quantile", alpha=tau).fit(X, y, categorical_feature=cat)
        return self

    def predict_point(self, df: pd.DataFrame) -> np.ndarray:
        return np.maximum(self.models["point"].predict(df[self.cols]), 0.0)

    def predict_quantiles(self, df: pd.DataFrame) -> np.ndarray:
        """Shape (rows, n_tau). Crossing quantiles are fixed by sorting (monotone rearrangement)."""
        Q = np.column_stack([self.models[t].predict(df[self.cols]) for t in self.taus])
        return np.sort(np.maximum(Q, 0.0), axis=1)
