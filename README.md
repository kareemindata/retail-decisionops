# Retail DecisionOps

**Uncertainty-Aware, Learning-Augmented Inventory Optimization**

Retail DecisionOps is a research and engineering platform for multi-item inventory replenishment under demand uncertainty, supplier lead-time variability, and shared operational constraints (budget, storage, MOQ, case packs, fixed ordering costs).

It asks whether decision-aware demand forecasting, probabilistic uncertainty estimation, and stochastic optimization improve the **decisions** that follow from forecasts, compared with conventional predict-then-optimize pipelines.

> Models are evaluated by the quality of the operational decisions they produce, not only by their predictive accuracy.

## Research questions

1. Does minimizing forecast error necessarily minimize realized inventory cost?
2. Do probabilistic forecasts improve replenishment decisions under uncertain lead times?
3. When, if ever, does decision-focused learning beat a critical-fractile quantile model? (Theory says: only when constraints couple SKUs; see [docs/problem_formulation.md](docs/problem_formulation.md) §5.)
4. How robust are policies to demand shifts and shared supplier disruptions?

Hypotheses, falsification criteria and positioning: [docs/research_questions.md](docs/research_questions.md).

## What v0.1 contains

| Component | Module | Status |
|---|---|---|
| Unified data contract + strict validation | `data/schema.py` | done |
| M5 loader (subset, leading-zero trim, prices, events, SNAP, checksums) | `data/m5.py` | done |
| Synthetic M5-format generator (tests/CI only) | `data/synthetic.py` | done |
| Synthetic operations from scenario YAML (costs, suppliers, budget, capacity) | `uncertainty/operational.py` | done |
| Joint demand × lead-time scenarios, copula dependence, shared supplier disruptions | `uncertainty/scenarios.py` | done |
| Leak-free direct multi-horizon features | `features/build.py` | done |
| Baselines: seasonal naive, moving average, Croston, SBA, empirical quantiles | `forecasting/baselines.py` | done |
| LightGBM point + quantile models, rolling-origin refits | `forecasting/lgbm.py`, `evaluation/backtest.py` | done |
| Closed-form newsvendor + SAA MILP with budget, capacity, MOQ, case pack, fixed cost, CVaR (HiGHS) | `optimization/` | done |
| Daily lost-sales simulator with conservation checks and common random numbers | `simulation/simulator.py` | done |
| Policies P1–P5, separable ablation P4s, hindsight reference | `simulation/policies.py` | done |
| Forecast + decision metrics, demand classes, paired block bootstrap | `evaluation/metrics.py` | done |
| Decision-focused recalibration (P6) + pinball control (P6p), holdout-gated | `learning/dfl.py` | done |
| Budget sweep (joint vs separable, P6 vs P6p) | `cli.py: rdo-sweep` | done |
| Stress tests, sweeps, ablations | — | milestone M6 |
| FastAPI + dashboard + Docker | — | milestone M7 |

## Quick start

```bash
pip install -e ".[dev]"
pytest                      # validation gates: leakage, conservation, MILP exactness, constraints
rdo-demo                    # full pipeline on synthetic M5-format data (no download needed)
rdo-sweep                   # budget sweep on the same synthetic data
```

`rdo-demo` writes `docs/results/smoke_test_synthetic.{md,json}`. Those numbers are a **smoke test, not research results**.

### Running on M5

1. Download `sales_train_evaluation.csv`, `calendar.csv`, `sell_prices.csv` from the M5 Forecasting – Accuracy competition (Kaggle; accept its rules) into `data/raw/m5/`.
2. `rdo-prepare` builds `data/processed/m5/daily_demand.csv.gz` and a `manifest.json` with checksums.
3. `rdo-demo --m5` runs the pipeline on the configured subset (`configs/data/m5.yaml`).
4. `rdo-sweep --m5` runs the budget sweep (`configs/experiments/budget_sweep.yaml`): joint (P4) vs separable (P4s) ordering as the shared budget tightens. Forecasts are cached under `data/processed/m5/forecast_cache/` and reused across levels.

Raw data is never committed. Code is MIT-licensed; datasets keep their own terms.

## Experimental framework

The benchmark uses M5 demand. Inventory states, procurement costs, storage volumes, budgets and supplier lead times are **explicitly documented synthetic scenarios** (`configs/scenarios/`), never treated as observed M5 data. See [docs/assumptions_and_limits.md](docs/assumptions_and_limits.md) and [docs/experiment_protocol.md](docs/experiment_protocol.md).

Three scenario families: `base` (nominal), `constrained` (60% budget and capacity), `disrupted` (volatile lead times, frequent delays, shared supplier shocks, stronger cross-SKU dependence).

## Repository layout

```
configs/        data, forecasting, optimizer and scenario YAMLs (single source of every assumption)
docs/           research spec, formulation, protocol, assumptions, literature, results/
src/retail_decisionops/
  data/ features/ forecasting/ uncertainty/ optimization/ simulation/ evaluation/ cli.py
tests/          unit + integration gates
```

## Status and first results (M5)

Research prototype. First runs on M5 store CA_1, the 200 highest-volume items, 26 weekly review periods held out (2015-11-23 to 2016-05-22); operational parameters are the documented synthetic scenarios. Every run passes inventory conservation with zero budget or capacity violations. Full tables, confidence intervals and config hashes: [docs/results/m5_run.md](docs/results/m5_run.md) and [docs/results/m5_budget_sweep.md](docs/results/m5_budget_sweep.md).

1. **Joint stochastic optimization (P4) beats every baseline in every scenario**: −49% total cost vs. base-stock with safety stock (P2) at the reference budget, −49% under supplier disruptions, −32% with budget and storage at 60%.
2. **The value of coupling appears only when the budget binds hard, as the KKT argument predicts.** With the budget slack, P4 beats per-SKU critical-fractile ordering (P4s) by 190 per period, which comes from fixed-cost-aware lot sizing (0.60 vs 0.89 order lines per SKU-period). The extra gain from joint allocation is zero up to budget pressure ≈ 1.5 and then grows: 57, 143, 416 and 690 per period at pressure 1.8, 2.7, 3.6 and 4.9. Under the tightest budgets P4 has a *lower* fill rate than P4s but lower cost: it spends scarce budget on high-penalty items.
3. **Forecast accuracy does not transfer to decisions under tight budgets.** LightGBM improves MASE by 6–12% over seasonal naive and pinball loss by about 28% over empirical quantiles, yet the point-forecast newsvendor (P3) goes from 21% cheaper than P2 at a slack budget to 1–4% *more* expensive at budget fractions ≤ 0.6.
4. **Decision-focused recalibration (P6) did not help in this setting.** Its holdout gate rejected the learned correction at 8 of 9 budget levels (P6 = P4 exactly). At the one level where it was accepted (1.25) it raised cost by 27 per period, CI [15, 48]; with a 90% one-sided gate, one false acceptance in nine is consistent with chance. The pinball-recalibrated control (P6p) was slightly worse than P4 at most levels (+6 to +15 per period). Likely causes, to be tested next: the surrogate omits fixed order costs, which drive a large part of P4's advantage, and its inventory positions come from a P4s trajectory rather than P4's.

Not yet done: de-censoring of stockout zeros (M5 records sales, not demand), other stores and departments, distribution-shift tests, and a decision-focused method that differentiates through the MILP itself.

## Citation

See [CITATION.cff](CITATION.cff).
