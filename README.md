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
| Decision-focused learning (P6) | — | milestone M5 |
| Stress tests, sweeps, ablations | — | milestone M6 |
| FastAPI + dashboard + Docker | — | milestone M7 |

## Quick start

```bash
pip install -e ".[dev]"
pytest                      # validation gates: leakage, conservation, MILP exactness, constraints
rdo-demo                    # full pipeline on synthetic M5-format data (no download needed)
```

`rdo-demo` writes `docs/results/smoke_test_synthetic.{md,json}`. Those numbers are a **smoke test, not research results**.

### Running on M5

1. Download `sales_train_evaluation.csv`, `calendar.csv`, `sell_prices.csv` from the M5 Forecasting – Accuracy competition (Kaggle; accept its rules) into `data/raw/m5/`.
2. `rdo-prepare` builds `data/processed/m5/daily_demand.csv.gz` and a `manifest.json` with checksums.
3. `rdo-demo --m5` runs the pipeline on the configured subset (`configs/data/m5.yaml`).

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

## Status

Research prototype, v0.1. No research results yet.

## Citation

See [CITATION.cff](CITATION.cff).
