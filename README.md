<div align="center">

# Retail DecisionOps

**Uncertainty-aware, learning-augmented inventory optimization**

*Models are judged by the decisions they produce, not only by how accurate their forecasts are.*

[![tests](https://github.com/kareemindata/retail-decisionops/actions/workflows/tests.yml/badge.svg)](https://github.com/kareemindata/retail-decisionops/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![Solver](https://img.shields.io/badge/solver-HiGHS%20MILP-2370cd)
![Data](https://img.shields.io/badge/data-M5%20(Walmart)-f47230)
[![License: MIT](https://img.shields.io/badge/license-MIT-00b894)](LICENSE)

</div>

Retail DecisionOps is a research platform for **multi-item replenishment** under demand uncertainty, random supplier lead times and **shared constraints** (budget, storage, MOQ, case packs, fixed ordering costs). It couples probabilistic forecasting, a scenario engine, stochastic and CVaR optimization, and a daily inventory simulator. Every policy is scored on the **realized cost of its decisions** on held-out Walmart demand.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig1_coupling_value_dark.png">
  <img alt="Weekly cost saved by joint optimization over per-SKU ordering, by budget level. The saving is flat at about 190 per week while the budget is slack, then rises to 880 per week when the budget is at 40% of reference." src="docs/figures/fig1_coupling_value_light.png">
</picture>

> **Headline result.** Coordinating order decisions across products is worth *nothing extra* until the shared budget is about 1.5× overcommitted. Beyond that, the gain grows steadily, reaching **690 per week** on top of the lot-sizing gain when the budget is at 40%. This is the pattern the KKT conditions of the budget-coupled newsvendor predict ([formulation, §5](docs/problem_formulation.md)).

---

## How it works

```mermaid
flowchart LR
    A[("M5 daily sales<br/>prices, events, SNAP")] --> B["Leak-free features<br/>direct multi-horizon"]
    B --> C["LightGBM quantile models<br/>rolling-origin refits"]
    C --> D["Scenario engine<br/>demand × lead time<br/>copula + supplier shocks"]
    S[("Scenario YAML<br/>costs, budget, capacity,<br/>suppliers")] --> D
    D --> E["Stochastic MILP (HiGHS)<br/>budget · capacity · MOQ<br/>case pack · fixed cost · CVaR"]
    E --> F["Daily lost-sales simulator<br/>common random numbers<br/>conservation checks"]
    F --> G["Decision metrics<br/>+ paired block bootstrap"]
    D -. "decision-focused<br/>recalibration (P6)" .-> D
```

| ID | Policy | Idea |
|---|---|---|
| P1 / P2 | Min-max, base stock with safety stock | classical heuristics |
| P3 | Point forecast + normal newsvendor | predict-then-optimize |
| P4s | Quantile scenarios, per-SKU critical fractile | ablation: no coupling |
| **P4** | **Quantile scenarios, joint SAA MILP** | stochastic optimization |
| P5 | P4 + CVaR | risk-averse |
| P6 / P6p | P4 fed with scenarios recalibrated by decision loss / pinball loss | decision-focused learning and its control |
| REF | Hindsight order-up-to | reference point, not a bound |

## Results on M5

Walmart store CA_1, the 200 highest-volume items, 26 weekly review periods held out (2015-11-23 to 2016-05-22). Operational parameters are documented synthetic scenarios, never presented as observed data. **Every run passes inventory conservation with zero budget or capacity violations.** Full tables, confidence intervals and config hashes: [`m5_run.md`](docs/results/m5_run.md) · [`m5_budget_sweep.md`](docs/results/m5_budget_sweep.md).

### 1. Joint stochastic optimization wins in every scenario

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig2_policy_costs_dark.png">
  <img alt="Total cost by policy in three scenarios. P4 is lowest in all three: 49% below P2 at the reference budget, 32% below with budget and storage at 60%, 49% below under supplier disruptions." src="docs/figures/fig2_policy_costs_light.png">
</picture>

P4 cuts total cost by **49%** against base stock with safety stock at the reference budget, by **32%** with budget and storage at 60%, and by **49%** under supplier disruptions. All differences have 95% block-bootstrap intervals that exclude zero.

### 2. Coupling pays only when the budget binds hard

With a slack budget, P4 already beats per-SKU ordering by 190 per week. That gain comes from fixed-cost-aware lot sizing: 0.60 vs 0.89 order lines per SKU-week. The *extra* gain from allocating the budget jointly is zero up to budget pressure ≈ 1.5. It then grows to 57, 143, 416 and 690 per week at pressure 1.8, 2.7, 3.6 and 4.9 (figure at the top). Under the tightest budgets P4 has a *lower* fill rate than P4s but a lower cost, because it spends scarce money on the items where a stockout costs most.

### 3. Better forecasts do not mean better decisions

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig3_accuracy_vs_decisions_dark.png">
  <img alt="Left: LightGBM has lower forecast error than seasonal naive and a 28-day average at every horizon. Right: the point-forecast policy P3 is about 20% cheaper than P2 at slack budgets but 1 to 4% more expensive at budgets of 60% or less, while P4 stays 14 to 50% cheaper." src="docs/figures/fig3_accuracy_vs_decisions_light.png">
</picture>

LightGBM lowers MASE by 6–12% against seasonal naive and pinball loss by about 28% against empirical quantiles. Yet the point-forecast newsvendor (P3) goes from **21% cheaper** than P2 at a slack budget to **1–4% more expensive** at budgets of 60% or less. The same forecasts used through the stochastic optimizer (P4) stay 14–50% cheaper than P2 at every budget level.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig4_forecast_fan_dark.png">
  <img alt="One-week-ahead quantile forecasts for item FOODS_3_362 with 50% and 80% intervals against actual weekly sales from December 2015 to May 2016." src="docs/figures/fig4_forecast_fan_light.png">
</picture>

The quantile forecasts are what the scenario engine consumes. The 80% intervals cover 77% of test weeks across all 200 items, so they are slightly narrow. The item above is representative: its coverage is 77% too.

### 4. Decision-focused recalibration (P6): a documented negative result

P6 learns a feature-conditioned correction of the forecast distribution, trained through a budget-coupled newsvendor layer with implicit gradients ([details](docs/experiment_protocol.md)). A holdout gate keeps the correction only if it beats plain P4 at 90% confidence. The gate rejected it at 8 of 9 budget levels, so P6 equals P4 there. At the one level where it was accepted (125%), it raised cost by 27 per week, CI [15, 48]: one false acceptance in nine is what a 90% gate allows. The pinball-trained control (P6p) was slightly worse than P4 at most levels. The likely cause is that the surrogate omits fixed order costs, which drive much of P4's advantage. **Next:** differentiate through the MILP itself.

## Quick start

```bash
pip install -e ".[dev]"
pytest              # 39 gates: leakage, conservation, MILP exactness, gradients, constraints
rdo-demo            # full pipeline on synthetic M5-format data, no download needed
rdo-sweep           # budget sweep on the same synthetic data
```

Synthetic outputs are labeled **smoke test, not research results**.

<details>
<summary><b>Reproduce the M5 results</b></summary>

1. Download `sales_train_evaluation.csv`, `calendar.csv` and `sell_prices.csv` from the M5 Forecasting – Accuracy competition (Kaggle; accept its rules) into `data/raw/m5/`.
2. `rdo-prepare` builds `data/processed/m5/daily_demand.csv.gz` and a `manifest.json` with checksums.
3. `rdo-demo --m5` runs all policies in the `base`, `constrained` and `disrupted` scenarios.
4. `rdo-sweep --m5 --jobs 9` runs the budget sweep (`configs/experiments/budget_sweep.yaml`). Forecasts are cached and shared by every budget level, and levels run in parallel.
5. `python scripts/make_figures.py --fan` redraws the figures in this README.

Raw data is never committed. Code is MIT-licensed; datasets keep their own terms.

</details>

<details>
<summary><b>What is implemented</b></summary>

| Component | Module |
|---|---|
| Data contract with strict validation; M5 loader with checksums | `data/` |
| Synthetic operations from scenario YAML (costs, suppliers, budget, capacity) | `uncertainty/operational.py` |
| Joint demand × lead-time scenarios, Gaussian copula, shared supplier disruptions | `uncertainty/scenarios.py` |
| Leak-free direct multi-horizon features | `features/build.py` |
| Seasonal naive, moving average, Croston, SBA, empirical quantiles; LightGBM point + quantile | `forecasting/` |
| Closed-form newsvendor; SAA MILP with budget, capacity, MOQ, case pack, fixed cost, CVaR | `optimization/` |
| Daily lost-sales simulator with conservation checks and common random numbers | `simulation/` |
| Forecast and decision metrics, demand classes, paired block bootstrap | `evaluation/` |
| Decision-focused recalibration (P6) with pinball control and holdout gate | `learning/dfl.py` |
| Budget sweep with forecast caching and parallel levels | `cli.py` |

</details>

## Research questions

1. Does minimizing forecast error minimize realized inventory cost?
2. Do probabilistic forecasts improve replenishment under uncertain lead times?
3. When, if ever, does decision-focused learning beat a critical-fractile quantile model? Theory says only when constraints couple SKUs.
4. How robust are policies to demand shifts and shared supplier disruptions?

Hypotheses, falsification criteria and positioning: [research questions](docs/research_questions.md) · [problem formulation](docs/problem_formulation.md) · [experiment protocol](docs/experiment_protocol.md) · [assumptions and limits](docs/assumptions_and_limits.md) · [literature](docs/literature_review.md).

**Not yet done:** de-censoring of stockout zeros (M5 records sales, not demand), other stores and departments, distribution-shift tests, and decision-focused learning through the MILP.

## Repository layout

```
configs/      data, forecasting, optimizer, scenario, learning and experiment YAMLs
docs/         research spec, formulation, protocol, assumptions, literature, results/, figures/
scripts/      make_figures.py
src/retail_decisionops/
  data/ features/ forecasting/ uncertainty/ optimization/ simulation/ evaluation/ learning/ cli.py
tests/        unit + integration gates
```

## Citation

See [CITATION.cff](CITATION.cff).
