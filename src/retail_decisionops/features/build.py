"""Leak-free features for DIRECT forecasts of cumulative demand over a horizon.

Row = (sku, origin t, horizon h). Target = demand summed over days t+1 .. t+h.
All demand/price features use days <= t only. Calendar features for the target
window (event and SNAP day counts) are allowed because the retail calendar is
known in advance. `tests/unit/test_features.py` verifies that perturbing any
value after t leaves the features unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from retail_decisionops.data.schema import to_matrix


@dataclass
class Panel:
    """Dense matrix view of the daily_demand panel."""
    Y: np.ndarray            # (n_sku, T) units; NaN before launch
    price: np.ndarray        # (n_sku, T)
    snap: np.ndarray         # (n_sku, T)
    event: np.ndarray        # (T,) 1 if any event that day
    dates: pd.DatetimeIndex
    sku_ids: list[str]
    dept_code: np.ndarray
    cat_code: np.ndarray
    store_code: np.ndarray
    launch: np.ndarray       # index of first observed day per SKU

    @property
    def n(self) -> int:
        return self.Y.shape[0]

    @property
    def T(self) -> int:
        return self.Y.shape[1]


def make_panel(df: pd.DataFrame) -> Panel:
    Y, skus, dates = to_matrix(df, "units_sold")
    price, _, _ = to_matrix(df, "sell_price")
    snap, _, _ = to_matrix(df, "snap") if "snap" in df else (np.zeros_like(Y), None, None)
    ev = df.groupby("date")["event_type"].apply(lambda s: float((s != "none").any())) \
        if "event_type" in df else pd.Series(0.0, index=dates)
    event = ev.reindex(dates).fillna(0).to_numpy()
    meta = df.groupby("sku_id")[["dept_id", "cat_id", "store_id"]].first().reindex(skus)
    codes = {c: pd.Categorical(meta[c]).codes.astype(int) for c in meta.columns}
    launch = np.argmax(~np.isnan(Y), axis=1)
    return Panel(Y=Y, price=price, snap=np.nan_to_num(snap), event=event, dates=dates, sku_ids=skus,
                 dept_code=codes["dept_id"], cat_code=codes["cat_id"], store_code=codes["store_id"],
                 launch=launch)


def _csum(a: np.ndarray) -> np.ndarray:
    """Cumulative sum along time with a leading zero column: S(a..b) = C[b+1] - C[a]."""
    z = np.zeros((a.shape[0], 1)) if a.ndim == 2 else np.zeros(1)
    return np.concatenate([z, np.cumsum(a, axis=-1)], axis=-1)


def window_sum(C: np.ndarray, start: np.ndarray, end_incl: np.ndarray, rows: np.ndarray | None = None) -> np.ndarray:
    if C.ndim == 1:
        return C[end_incl + 1] - C[start]
    return C[rows, end_incl + 1] - C[rows, start]


def build_features(p: Panel, origins: np.ndarray, horizons: list[int], cfg: dict,
                   min_history: int = 28) -> pd.DataFrame:
    """One row per (sku, origin, horizon). Target is NaN when the window runs past the data."""
    lags, windows = list(cfg["lags"]), list(cfg["rolling_windows"])
    Y0 = np.nan_to_num(p.Y)
    valid = (~np.isnan(p.Y)).astype(float)
    C, C2, CV = _csum(Y0), _csum(Y0 ** 2), _csum(valid)
    Cz = _csum(((Y0 == 0) & (valid > 0)).astype(float))
    CP = _csum(np.nan_to_num(p.price))
    CE, CS = _csum(p.event), _csum(p.snap)

    # index of last positive sale at or before each day (-1 if none)
    pos = np.where(Y0 > 0, np.arange(p.T)[None, :], -1)
    last_pos = np.maximum.accumulate(pos, axis=1)

    frames = []
    for t in np.asarray(origins, int):
        ok = (t - p.launch + 1) >= min_history
        rows = np.nonzero(ok)[0]
        if len(rows) == 0:
            continue
        tt = np.full(len(rows), t)
        base = {
            "sku_idx": rows, "origin": tt,
            "dept": p.dept_code[rows], "cat": p.cat_code[rows], "store": p.store_code[rows],
            "age": t - p.launch[rows],
            "dow_next": np.full(len(rows), (p.dates[0] + pd.Timedelta(days=t + 1)).dayofweek),
            "month_next": np.full(len(rows), (p.dates[0] + pd.Timedelta(days=t + 1)).month),
            "days_since_sale": np.where(last_pos[rows, t] >= 0, t - last_pos[rows, t], t - p.launch[rows] + 1),
            "price_t": np.nan_to_num(p.price[rows, t]),
        }
        w28 = np.maximum(t - 27, 0)
        mean_price_28 = window_sum(CP, np.full(len(rows), w28), tt, rows) / np.maximum(
            window_sum(CV, np.full(len(rows), w28), tt, rows), 1)
        base["price_ratio_28"] = np.divide(base["price_t"], mean_price_28,
                                           out=np.ones(len(rows)), where=mean_price_28 > 0)
        for k in lags:
            s = np.maximum(t - k + 1, 0)
            base[f"sum_last_{k}"] = window_sum(C, np.full(len(rows), s), tt, rows)
        for w in windows:
            s = np.full(len(rows), np.maximum(t - w + 1, 0))
            cnt = np.maximum(window_sum(CV, s, tt, rows), 1)
            m = window_sum(C, s, tt, rows) / cnt
            m2 = window_sum(C2, s, tt, rows) / cnt
            base[f"mean_{w}"] = m
            base[f"std_{w}"] = np.sqrt(np.maximum(m2 - m ** 2, 0))
        base["zero_frac_28"] = window_sum(Cz, np.full(len(rows), w28), tt, rows) / np.maximum(
            window_sum(CV, np.full(len(rows), w28), tt, rows), 1)
        base_df = pd.DataFrame(base)
        for h in horizons:
            f = base_df.copy()
            f["h"] = h
            # seasonal-naive-style feature: the last h days (past only)
            s = np.maximum(t - h + 1, 0)
            f["sum_last_h"] = window_sum(C, np.full(len(rows), s), tt, rows)
            # same window one year (364 days) earlier -- strictly in the past
            ly_s, ly_e = t + 1 - 364, t + h - 364
            f["sum_last_year_h"] = (window_sum(C, np.full(len(rows), ly_s), np.full(len(rows), ly_e), rows)
                                    if ly_s >= 0 else np.nan)
            # known-in-advance calendar over the target window (clipped to data range)
            e_end = min(t + h, p.T - 1)
            f["events_in_h"] = (CE[e_end + 1] - CE[t + 1]) if t + 1 <= p.T - 1 else 0.0
            f["snap_in_h"] = (window_sum(CS, np.full(len(rows), t + 1), np.full(len(rows), e_end), rows)
                              if t + 1 <= p.T - 1 else 0.0)
            # target
            if t + h <= p.T - 1:
                tgt = window_sum(C, np.full(len(rows), t + 1), np.full(len(rows), t + h), rows)
            else:
                tgt = np.full(len(rows), np.nan)
            f["target"] = tgt
            frames.append(f)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


FEATURE_EXCLUDE = {"sku_idx", "origin", "target"}
CATEGORICAL = ["dept", "cat", "store"]


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in FEATURE_EXCLUDE]
