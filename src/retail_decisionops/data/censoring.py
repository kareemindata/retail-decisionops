"""Stockout detection and demand de-censoring for sales data.

M5 records sales, not demand: a run of zero-sales days can be a stockout rather than
zero demand. This module classifies zero runs and replaces stockout days with an
estimate of the demand that went unserved.

For each maximal run of k zero-sales days that starts on day a:

* p0 is the item's zero-day rate on the valid days in [a - window, a), excluding days
  already classified as stockouts. Laplace smoothing is applied.
* The run is a **stockout** if p0 ** k < alpha and k <= max_run. Under independent days, a
  genuine run of k zeros would have probability p0 ** k.
* Every day of a stockout run is set to the mean of the valid, non-stockout days in
  [a - level_window, a). That is the item's demand level just before the run.
* Runs longer than `max_run` are classified as **unavailable**: the item was off the
  shelf (delisted, seasonal or not ranged), so there was no demand to serve. They stay
  at zero.
* A run is not judged until the window holds at least `min_history` valid days.

Classifying a run uses its full length, which is information a retailer has from its
own stock records: it knows whether an item was out of stock or not ranged. The
imputed level uses only data from before the run. Days before an item's first sale
(NaN in the panel) are left untouched.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class CensoringConfig:
    alpha: float = 1e-3
    window: int = 56
    level_window: int = 28
    min_history: int = 28
    max_run: int = 28


def decensor_series(y: np.ndarray, cfg: CensoringConfig = CensoringConfig()) -> tuple[np.ndarray, np.ndarray]:
    """Return (de-censored series, stockout mask) for one item's daily sales."""
    y = np.asarray(y, dtype=float)
    out = y.copy()
    flag = np.zeros(len(y), dtype=bool)
    t, T = 0, len(y)
    while t < T:
        if np.isnan(y[t]) or y[t] != 0:
            t += 1
            continue
        a = t
        while t < T and y[t] == 0:
            t += 1
        k = t - a
        if k > cfg.max_run:
            continue
        lo = max(0, a - cfg.window)
        valid = ~np.isnan(y[lo:a]) & ~flag[lo:a]
        n = int(valid.sum())
        if n < cfg.min_history:
            continue
        p0 = (float((y[lo:a][valid] == 0).sum()) + 1.0) / (n + 2.0)
        if k * np.log(p0) >= np.log(cfg.alpha):
            continue
        lv = slice(max(0, a - cfg.level_window), a)
        lvalid = ~np.isnan(y[lv]) & ~flag[lv]
        level = float(y[lv][lvalid].mean()) if lvalid.any() else 0.0
        if level > 0:
            flag[a:t] = True
            out[a:t] = level
    return out, flag


def decensor_panel(df: pd.DataFrame, cfg: CensoringConfig = CensoringConfig()) -> tuple[pd.DataFrame, dict]:
    """De-censor `units_sold` per SKU in a daily_demand table.

    Returns the table with de-censored `units_sold` and a boolean `stockout_flag`
    column, plus summary statistics.
    """
    df = df.sort_values(["sku_id", "date"]).reset_index(drop=True)
    new = np.empty(len(df))
    flags = np.zeros(len(df), dtype=bool)
    for _, idx in df.groupby("sku_id", sort=False).indices.items():
        out, f = decensor_series(df["units_sold"].to_numpy()[idx], cfg)
        new[idx], flags[idx] = out, f
    added = new - df["units_sold"].to_numpy()
    stats = {**cfg.__dict__,
             "flagged_days": int(flags.sum()), "flagged_share": float(flags.mean()),
             "skus_with_flags": int(df.loc[flags, "sku_id"].nunique()), "skus": int(df["sku_id"].nunique()),
             "demand_added_share": float(added.sum() / df["units_sold"].sum())}
    out = df.assign(units_sold=new, stockout_flag=flags)
    return out, stats
