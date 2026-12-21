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
| P4L | P4's problem solved by Lagrangian decomposition | same scenarios as P4; certified optimality gap per decision |
| P5 | Same as P4 with CVaR (λ>0) | risk-averse |
| P6p | P4 fed with scenarios recalibrated by **pinball loss** | control for P6: same model class, prediction-focused loss |
| P6 | P4 fed with scenarios recalibrated by **decision loss** through a budget-coupled newsvendor layer | decision-focused learning |
| REF | Hindsight order-up-to | reference, not a bound |

**P6 in detail** (`learning/dfl.py`, `configs/learning/dfl.yaml`). The LightGBM quantile model is frozen. A global, feature-conditioned affine correction of each SKU's scenario distribution, D' = m + b(D − m) + a with a = (m + 1)(z·α) and b = exp(z·β), is fit on a validation window of 24 review periods immediately before the test window (θ = 0 is plain P4). P6 minimizes the realized newsvendor cost of the orders produced by a differentiable surrogate: the budget-coupled critical-fractile layer S_i(μ) = F_i⁻¹((p_i − μc_i)/(p_i + h_i)), with μ set so the budget holds and gradients through μ by implicit differentiation (checked against finite differences in `tests/unit/test_dfl.py`). P6p fits the same parameters to pinball loss. L2 strength is chosen on the last third of the validation window; the correction is kept only if its holdout gain over θ = 0 is positive at 90% one-sided confidence (bootstrap over SKUs), otherwise the policy falls back to P4. P6 − P6p isolates the decision-focused loss; P6p − P4 isolates plain recalibration. Surrogate simplifications (the simulator still scores the real policy): continuous quantities, budget as the only coupling constraint, no fixed cost, MOQ or case pack, and inventory positions recorded from a P4s run on the validation window.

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
4. Budget sweep (H5): budget fraction in {0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.25, 1.5, 2.0} of reference, capacity held at 1.0 so the budget is the only constraint that changes. One set of forecasts is shared by every level, and every level uses common random numbers across policies. Reported per level: cost and fill rate for P2, P3, P4s, P4; *budget pressure* (spend of the unconstrained separable plan / budget, median over periods); paired bootstrap CI for P4 − P4s. Prediction from the KKT argument in `problem_formulation.md`: the P4 − P4s gap is near zero where pressure ≤ 1 and grows as pressure rises. Config: `configs/experiments/budget_sweep.yaml`; command: `rdo-sweep --m5`.
5. Distribution shift: +20% level, ×1.5 volatility, seasonal phase shift, demand spike, longer lead times. Implemented via `simulate(..., demand_override=...)` so the policy sees the shifted demand only as it happens.
6. Ablation (A–F in the plan) by switching off one component at a time.
7. Replication across stores: the main comparison (P1–P4, P4s, REF in base, constrained, disrupted) on the other nine M5 stores. Each store uses the same item rule (top 200 by volume), configs and test window. Command: `rdo-stores --jobs 3`; summary: `scripts/summarize_stores.py` → `docs/results/m5_stores.md`.
8. Censored demand: the same comparison on CA_1 after stockout days are replaced with imputed demand (`data/censoring.py`, rule below). Forecasts are retrained on the de-censored history, and policies are scored on de-censored demand. Command: `rdo-demo --m5 --decensor --policies P1,P2,P3,P4s,P4,REF`.
9. Scale: decomposition vs MILP on the same decisions (`scripts/benchmark_lagrangian.py`), first on P4's own 200-item trajectory, then at larger item counts where the MILP time limit binds.

**De-censoring rule.** For each run of k zero-sales days, p0 is the item's zero-day rate over the previous 56 valid days. The run is a stockout if p0^k < 10⁻³ and k ≤ 28. Stockout days are set to the item's mean over the 28 days before the run. Runs over 28 days are treated as the item being off the shelf and stay at zero. On CA_1 this flags 2.9% of item-days on 158 of 200 items and adds 3.1% to total demand. False-flag rates on simulated items that never stock out are 0.02% for a fast mover and about 1.4% for an item with 75% zero days (`tests/unit/test_censoring.py`).

## Gates before results count

| Gate | Check | Where |
|---|---|---|
| Data | Same raw files + config → identical panel; checksums in `manifest.json` | `tests/unit/test_data.py` |
| Forecast | Perturbing the future does not change features or baselines | `tests/unit/test_features.py` |
| Simulator | Inventory conservation for every policy and scenario | `tests/integration/test_simulation.py` |
| Optimization | MILP equals the closed-form SAA newsvendor when unconstrained; constraints hold | `tests/unit/test_optimization.py` |
| Decomposition | Feasible plan; bound below and plan above the MILP optimum; exact when unconstrained | `tests/unit/test_lagrangian.py` |
| Censoring | Imputed level uses only pre-run data; low false-flag rate on simulated never-stockout items | `tests/unit/test_censoring.py` |
| Research | All policies on identical scenarios and lead-time draws | common random numbers in `lead_time_table` |
| Deployment | Full stack from Docker Compose | milestone M7 |
