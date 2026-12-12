# Experiment Protocol

## Evaluation loop (rolling origin)

For each review epoch in the test window:
1. Forecast models are refit only on rows whose **target window ends at or before** the refit cutoff (`origin + h <= cutoff`); refit every `retrain_every_periods`.
2. Forecast cumulative demand on the horizon grid at origin = day before the decision.
3. Generate joint demand × lead-time scenarios.
4. Each policy chooses orders under the **same** budget and capacity.
5. The simulator plays the held-out demand forward with **pre-drawn realized lead times shared by all policies** (common random numbers).
6. Record per-period costs and service metrics.

## Policies

| ID | Policy | Notes |
|---|---|---|
| P1 | Min-max on trailing 28-day mean | heuristic + repair |
| P2 | Order-up-to with normal safety stock (CSL 95%) | heuristic + repair |
| P3 | Point forecast (LightGBM L2) + normal newsvendor at τ* | classical predict-then-optimize |
| P4s | Quantile forecast → scenarios → per-SKU critical fractile, then repair | ablation: separable |
| P4 | Quantile forecast → scenarios → joint MILP (λ=0) | stochastic optimization |
| P5 | Same as P4 with CVaR (λ>0) | risk-averse |
| P6 | Decision-focused learning + optimization | milestone M5 |
| REF | Hindsight order-up-to | reference, not a bound |

**Fairness rule.** Heuristic policies pass through the same `repair()` step (case-pack rounding, MOQ, proportional scale-down to budget and capacity). The simulator counts any constraint violation; every reported run must show zero.

## Metrics

Forecast: MAE, WAPE, MASE (scaled by in-sample seasonal-naive error of h-day sums), pinball loss, 80% interval coverage; reported overall and by Syntetos–Boylan class (smooth / erratic / intermittent / lumpy).

Decision: total cost (holding + shortage + fixed), each component, stockout units, fill rate, cycle service level, order lines per SKU-period, inventory turnover, purchase spend, ending inventory value, solver runtime.

## Statistics

Per-period total costs are serially dependent (inventory carries over), so comparisons use a **paired moving-block bootstrap** over periods (block = 4) for the mean cost difference with 95% CIs. Across multiple seeds and rolling windows, report the distribution of differences, not just the mean. A policy is called better only if the CI excludes zero in the stated scenario.

## Experiments

1. Forecast quality (Exp. 1) by demand class and horizon.
2. Decision quality (Exp. 2), P1–P5 (+P6) at fixed costs and constraints.
3. Supply uncertainty: lead-time regimes S1 fixed, S2 normal noise, S3 frequent delays, S4 shared supplier shock.
4. Budget/capacity sweep at 60/80/100% of reference.
5. Distribution shift: +20% level, ×1.5 volatility, seasonal phase shift, demand spike, longer lead times. Implemented via `simulate(..., demand_override=...)` so the policy sees the shifted demand only as it happens.
6. Ablation (A–F in the plan) by switching off one component at a time.

## Gates before results count

| Gate | Check | Where |
|---|---|---|
| Data | Same raw files + config → identical panel; checksums in `manifest.json` | `tests/unit/test_data.py` |
| Forecast | Perturbing the future does not change features or baselines | `tests/unit/test_features.py` |
| Simulator | Inventory conservation for every policy and scenario | `tests/integration/test_simulation.py` |
| Optimization | MILP equals the closed-form SAA newsvendor when unconstrained; constraints hold | `tests/unit/test_optimization.py` |
| Research | All policies on identical scenarios and lead-time draws | common random numbers in `lead_time_table` |
| Deployment | Full stack from Docker Compose | milestone M7 |
