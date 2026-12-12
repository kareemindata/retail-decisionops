"""Statistical baselines for cumulative demand over horizon h at origin t.

All functions take the full matrix Y but read only columns <= t.
"""

from __future__ import annotations

import numpy as np


def seasonal_naive(Y: np.ndarray, t: int, h: int) -> np.ndarray:
    """Demand over the last h days (h is a multiple of 7 on our grid, so weekly seasonality is preserved)."""
    w = np.nan_to_num(Y[:, max(t - h + 1, 0): t + 1])
    return w.sum(axis=1)


def moving_average(Y: np.ndarray, t: int, h: int, window: int = 28) -> np.ndarray:
    w = Y[:, max(t - window + 1, 0): t + 1]
    return np.nan_to_num(np.nanmean(w, axis=1)) * h


def croston_rates(Y: np.ndarray, alpha: float = 0.1, sba: bool = False) -> np.ndarray:
    """Online Croston / SBA daily-rate estimate after observing each day.

    Returns R with R[:, t] = rate forecast using days <= t (NaN before the first sale).
    SBA = Syntetos-Boylan bias correction (1 - alpha/2).
    """
    n, T = Y.shape
    R = np.full((n, T), np.nan)
    for i in range(n):
        z = p = None
        q = 1
        for t in range(T):
            y = Y[i, t]
            if np.isnan(y):
                continue
            if y > 0:
                if z is None:
                    z, p = y, float(q)
                else:
                    z = z + alpha * (y - z)
                    p = p + alpha * (q - p)
                q = 1
            else:
                q += 1
            if z is not None:
                R[i, t] = z / p * ((1 - alpha / 2) if sba else 1.0)
    return R


def empirical_quantiles(Y: np.ndarray, t: int, h: int, taus: list[float], window: int = 182) -> np.ndarray:
    """Quantiles of past rolling h-day sums whose windows end at or before t. Shape (n, len(taus))."""
    start = max(t - window + 1, 0)
    seg = np.nan_to_num(Y[:, start: t + 1])
    if seg.shape[1] < h:
        return np.repeat(seg.sum(axis=1, keepdims=True), len(taus), axis=1)
    c = np.concatenate([np.zeros((seg.shape[0], 1)), np.cumsum(seg, axis=1)], axis=1)
    sums = c[:, h:] - c[:, :-h]
    return np.quantile(sums, taus, axis=1).T
