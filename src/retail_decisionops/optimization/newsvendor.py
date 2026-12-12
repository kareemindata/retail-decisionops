"""Closed-form newsvendor.

Periodic-review, lost-sales approximation: at a review epoch, inventory
position x is raised to an order-up-to level S that covers demand over the
protection period P = L + R. Leftover units are carried to the next period
(not scrapped), so the overage cost is holding over one review period,
h_R = h_daily * R, and purchase cost is NOT an overage cost. The underage cost
is the shortage penalty p. The critical ratio is tau* = p / (p + h_R).

This is also the key fact behind H3 (decision-focused learning): for the
UNCONSTRAINED separable problem, the decision-optimal forecast is exactly the
tau*-quantile of protection-period demand, so a quantile model trained at
tau* is already "decision-focused". DFL can only add value where constraints
couple the SKUs (budget, capacity, MOQ, fixed costs) or the model is
misspecified. See docs/problem_formulation.md section 5.
"""

from __future__ import annotations

import numpy as np


def critical_ratio(shortage: np.ndarray, holding_per_period: np.ndarray) -> np.ndarray:
    return shortage / (shortage + holding_per_period)


def saa_order_up_to(demand_scenarios: np.ndarray, tau: np.ndarray) -> np.ndarray:
    """Empirical tau-quantile per SKU (inverted CDF, i.e. the SAA-optimal order-up-to level).

    demand_scenarios: (S, n). tau: (n,).
    """
    D = np.sort(demand_scenarios, axis=0)
    S = D.shape[0]
    k = np.clip(np.ceil(tau * S).astype(int) - 1, 0, S - 1)
    return D[k, np.arange(D.shape[1])]


def saa_cost(q: np.ndarray, x: np.ndarray, D: np.ndarray, h_R: np.ndarray, p: np.ndarray) -> float:
    """Average over scenarios of sum_i h_R (x+q-D)^+ + p (D-x-q)^+."""
    level = x + q
    over = np.maximum(level[None, :] - D, 0)
    under = np.maximum(D - level[None, :], 0)
    return float(np.mean(over @ h_R + under @ p))


def order_quantity(order_up_to: np.ndarray, inventory_position: np.ndarray) -> np.ndarray:
    return np.maximum(order_up_to - inventory_position, 0.0)
