"""Forecasts indexed by origin, with horizon interpolation for protection periods."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class ForecastStore:
    horizons: np.ndarray                     # (H,) e.g. [7, 14, 21, 28]
    taus: np.ndarray                         # (n_tau,)
    point: dict[int, np.ndarray] = field(default_factory=dict)      # origin -> (n, H)
    quantiles: dict[int, np.ndarray] = field(default_factory=dict)  # origin -> (n, H, n_tau)

    def _interp_h(self, grid_vals: np.ndarray, P: np.ndarray) -> np.ndarray:
        """grid_vals (n, H[, ...]) -> values at per-SKU horizon P (n,), proportional outside the grid."""
        h = self.horizons.astype(float)
        P = np.asarray(P, float)
        out = np.empty((grid_vals.shape[0],) + grid_vals.shape[2:])
        for i in range(grid_vals.shape[0]):
            if P[i] <= h[0]:
                out[i] = grid_vals[i, 0] * P[i] / h[0]
            elif P[i] >= h[-1]:
                out[i] = grid_vals[i, -1] * P[i] / h[-1]
            else:
                j = int(np.searchsorted(h, P[i], side="right") - 1)
                w = (P[i] - h[j]) / (h[j + 1] - h[j])
                out[i] = (1 - w) * grid_vals[i, j] + w * grid_vals[i, j + 1]
        return out

    def point_at(self, origin: int, P: np.ndarray) -> np.ndarray:
        return self._interp_h(self.point[origin], P)

    def quantiles_at(self, origin: int, P: np.ndarray) -> np.ndarray:
        return self._interp_h(self.quantiles[origin], P)
