# Research Questions and Hypotheses (Research Specification v1)

## Central question

**Can decision-aware demand forecasting improve multi-item replenishment decisions under uncertain demand, uncertain supplier lead times, and shared operational constraints, compared with conventional predict-then-optimize pipelines?**

The evaluation target is **realized operational cost at a fixed service level and feasible budget/capacity**, measured by a simulator on held-out demand. Forecast accuracy is secondary.

## Positioning (what is and is not new)

None of these ideas is new by itself:
- predict-then-optimize vs. decision-focused learning (Elmachtoub & Grigas; Mandi et al. survey),
- data-driven and feature-based newsvendor (Ban & Rudin; Bertsimas & Kallus),
- multi-item newsvendor with resource constraints (an established OR problem),
- CVaR via Rockafellar–Uryasev.

Combining forecasting and optimization is therefore **not** claimed as novel. The possible contribution is narrower and testable:

1. A controlled, reproducible study of **when** decision-focused training adds value **beyond the critical-fractile quantile**: the theory says it should add value only when constraints couple SKUs (budget, capacity, MOQ, fixed costs) or when the forecast model is misspecified (see `problem_formulation.md` §5).
2. Joint **demand × lead-time** uncertainty with **shared supplier disruptions** and cross-SKU demand dependence, evaluated by rolling-horizon simulation rather than a single-period proxy.
3. An open benchmark harness on M5 that keeps observed data and synthetic operational assumptions strictly separate.

## Hypotheses (to be tested, not assumed)

| ID | Hypothesis | Test | What would falsify it |
|----|-----------|------|------------------------|
| H1 | Lower forecast error does not imply lower decision cost | Rank correlation between forecast-metric rank and realized-cost rank across models (Exp. 1 vs. 2) | Rankings agree across all scenarios |
| H2 | Probabilistic forecasts improve decisions over point forecasts + parametric safety stock | P4s/P4 vs. P3 at equal budget/capacity | P3 is not significantly worse |
| H3 | Decision-focused training improves on the critical-fractile quantile **only when constraints bind** | P6 vs. P4 in `base` (slack) vs. `constrained` | P6 wins in `base`, or loses in `constrained` |
| H4 | Risk-averse (CVaR) policies trade expected cost for lower tail cost under disruption | P5 vs. P4: mean and CVaR of per-period cost in `disrupted` | No tail-cost reduction |
| H5 (added) | Joint optimization beats separable fractiles + proportional repair when budget/capacity bind | P4 vs. P4s | No difference in `constrained` |

H1 is already well supported in the literature; here it is a **replication** that validates the harness, not a contribution.
H3 is phrased so that a clean negative result in the unconstrained case is the *expected* outcome. That expected negative result is part of the evidence.

## Out of scope for v1
- True demand de-censoring (M5 records sales; see `assumptions_and_limits.md`).
- Multi-echelon networks, transshipment, pricing decisions.
- Automatic purchase-order execution (recommendations are reviewed by a person and exported).
