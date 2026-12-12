"""Forecast metrics, demand classification, and paired block-bootstrap comparisons."""

from __future__ import annotations

import numpy as np


def mae(y, yhat) -> float:
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(yhat))))


def wape(y, yhat) -> float:
    y = np.asarray(y, float)
    d = np.sum(np.abs(y))
    return float(np.sum(np.abs(y - np.asarray(yhat))) / d) if d > 0 else np.nan


def pinball(y, qhat, taus) -> float:
    """Mean pinball loss. qhat: (rows, n_tau)."""
    y = np.asarray(y, float)[:, None]
    e = y - np.asarray(qhat)
    t = np.asarray(taus)[None, :]
    return float(np.mean(np.maximum(t * e, (t - 1) * e)))


def coverage(y, lo, hi) -> float:
    y = np.asarray(y)
    return float(np.mean((y >= lo) & (y <= hi)))


def mase_scale(Y_train: np.ndarray, h: int) -> np.ndarray:
    """Per-SKU in-sample MAE of the h-day seasonal-naive forecast of h-day sums (training data only)."""
    Y0 = np.nan_to_num(Y_train)
    c = np.concatenate([np.zeros((Y0.shape[0], 1)), np.cumsum(Y0, axis=1)], axis=1)
    s = c[:, h:] - c[:, :-h]                   # all rolling h-day sums
    if s.shape[1] <= h:
        return np.full(Y0.shape[0], np.nan)
    err = np.abs(s[:, h:] - s[:, :-h])
    scale = err.mean(axis=1)
    return np.where(scale > 0, scale, np.nan)


def mase(y, yhat, sku_idx, scale: np.ndarray) -> float:
    e = np.abs(np.asarray(y) - np.asarray(yhat)) / scale[np.asarray(sku_idx)]
    return float(np.nanmean(e))


def classify_demand(Y_train: np.ndarray) -> np.ndarray:
    """Syntetos-Boylan-Croston classes from training data: smooth / erratic / intermittent / lumpy.

    ADI = mean interval between nonzero demands (cutoff 1.32); CV^2 of nonzero sizes (cutoff 0.49).
    """
    out = []
    for row in Y_train:
        r = row[~np.isnan(row)]
        nz = r[r > 0]
        if len(nz) < 2:
            out.append("lumpy")
            continue
        adi = len(r) / len(nz)
        cv2 = (nz.std() / nz.mean()) ** 2
        if adi < 1.32:
            out.append("smooth" if cv2 < 0.49 else "erratic")
        else:
            out.append("intermittent" if cv2 < 0.49 else "lumpy")
    return np.array(out)


def paired_block_bootstrap(a: np.ndarray, b: np.ndarray, block: int = 4, n_boot: int = 5000,
                           seed: int = 0, level: float = 0.95) -> dict:
    """CI for mean(a - b) over time-ordered periods using a moving-block bootstrap.

    Periods are serially dependent (inventory carries over), so an i.i.d. bootstrap
    would understate the variance; blocks of consecutive periods preserve it.
    """
    d = np.asarray(a, float) - np.asarray(b, float)
    n = len(d)
    block = max(1, min(block, n))
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=(n_boot, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n_boot, -1)[:, :n]
    means = d[idx].mean(axis=1)
    lo, hi = np.quantile(means, [(1 - level) / 2, 1 - (1 - level) / 2])
    return {"mean_diff": float(d.mean()), "ci_low": float(lo), "ci_high": float(hi),
            "p_a_better": float(np.mean(means < 0)), "n_periods": n, "block": block}
