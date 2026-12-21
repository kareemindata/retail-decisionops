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
>
> **It replicates.** Joint stochastic optimization (P4) is cheaper than base stock in all 30 store–scenario combinations across the ten M5 stores (significant in 28, median −39%). Correcting for stockout-censored demand leaves the result unchanged. A Lagrangian decomposition finds plans at least as good as the MILP's, certified within 0.2% of optimal, 180× faster at 200 items and 480× faster at 1,000.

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
| P4L | P4's problem by Lagrangian decomposition | same plan quality, certified gap, far faster |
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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig5_cost_breakdown_dark.png">
  <img alt="Total cost split into lost sales, holding and ordering for P2, P3, P4s and P4. At the reference budget P4 totals 14.5k against 28.2k for P2, with less lost sales and less ordering cost. With budget and storage at 60%, lost sales dominate every policy and P4 totals 47.9k against 70.8k to 80.6k for the others." src="docs/figures/fig5_cost_breakdown_light.png">
</picture>

Where the saving comes from: P4 loses fewer sales *and* places fewer orders. When budget and storage drop to 60%, lost sales dominate every policy, and P4 is the only one that keeps them well below the others.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig6_inventory_one_item_dark.png">
  <img alt="Day-by-day on-hand stock of item FOODS_3_362 under P2 and P4. P2 runs out three times in late March and April and loses 201 units, 17% of demand, over 10 orders. P4 never runs out and places 7 orders." src="docs/figures/fig6_inventory_one_item_light.png">
</picture>

One item, day by day. Base stock (P2) runs dry three times in spring and loses 17% of the item's demand. P4 orders earlier and larger, never stocks out, and places fewer orders.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig7_store_stock_and_lost_sales_dark.png">
  <img alt="Store-level view across 200 items. Left: stock value on hand, about 15k for P2, 21k for P4s and 24k for P4. Right: cumulative lost sales reach 16.1k units for P2, 7.7k for P4 and 6.7k for P4s." src="docs/figures/fig7_store_stock_and_lost_sales_light.png">
</picture>

Across all 200 items, P4 carries more stock than P2 and loses half as many sales. P4s loses slightly fewer units than P4 but costs 32% more (19.1k vs 14.5k): it pays for that service with extra orders and stock on items where a stockout is cheap.

### 2. Coupling pays only when the budget binds hard

With a slack budget, P4 already beats per-SKU ordering by 190 per week. That gain comes from fixed-cost-aware lot sizing: 0.60 vs 0.89 order lines per SKU-week. The *extra* gain from allocating the budget jointly is zero up to budget pressure ≈ 1.5. It then grows to 57, 143, 416 and 690 per week at pressure 1.8, 2.7, 3.6 and 4.9 (figure at the top). Under the tightest budgets P4 has a *lower* fill rate than P4s but a lower cost, because it spends scarce money on the items where a stockout costs most.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig8_fill_rate_vs_cost_dark.png">
  <img alt="Fill rate against total cost for P4 and P4s at each budget level, log cost scale. P4 sits below P4s at every budget level; at 40% budget P4 serves 57% of demand for 112k against 59% for 135k with P4s. From 80% of reference upward the points overlap because the budget no longer binds." src="docs/figures/fig8_fill_rate_vs_cost_light.png">
</picture>

Each point is a budget level. P4's curve lies below P4s everywhere: at the same budget it costs less, even where it serves a little less demand. From 80% of reference upward the budget no longer binds and the points stack on top of each other.

### 3. Better forecasts do not mean better decisions

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig3_accuracy_vs_decisions_dark.png">
  <img alt="Left: LightGBM has lower forecast error than seasonal naive and a 28-day average at every horizon. Right: the point-forecast policy P3 is about 20% cheaper than P2 at slack budgets but 1 to 4% more expensive at budgets of 60% or less, while P4 stays 14 to 50% cheaper." src="docs/figures/fig3_accuracy_vs_decisions_light.png">
</picture>

LightGBM lowers MASE by 6–12% against seasonal naive and pinball loss by about 28% against empirical quantiles. Yet the point-forecast newsvendor (P3) goes from **21% cheaper** than P2 at a slack budget to **1–4% more expensive** at budgets of 60% or less. The same forecasts used through the stochastic optimizer (P4) stay 14–50% cheaper than P2 at every budget level.

CA_1 is one of the point forecast's best stores. Across all ten stores, P3 is significantly *more* expensive than base stock in 16 of 30 store–scenario combinations and cheaper in only 8 (section 5). P4 is cheaper than base stock in all 30.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig4_forecast_fan_dark.png">
  <img alt="One-week-ahead quantile forecasts for item FOODS_3_362 with 50% and 80% intervals against actual weekly sales from December 2015 to May 2016." src="docs/figures/fig4_forecast_fan_light.png">
</picture>

The quantile forecasts are what the scenario engine consumes. The 80% intervals cover 77% of test weeks across all 200 items, so they are slightly narrow. The item above is representative: its coverage is 77% too.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig9_demand_map_dark.png">
  <img alt="The 200 items on the Syntetos-Boylan map of average days between sales against variability of sale sizes. 106 items are smooth, 30 erratic, 23 intermittent and 41 lumpy." src="docs/figures/fig9_demand_map_light.png">
</picture>

Half the items are not smooth: 94 of 200 are erratic, intermittent or lumpy, the cases where point forecasts and normal safety stock are weakest.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig10_error_by_demand_type_dark.png">
  <img alt="Forecast error (MASE, averaged over 7- to 28-day horizons) by demand class for seasonal naive, SBA and LightGBM median. LightGBM is lowest in every class, between 0.76 and 0.84. SBA is worst on intermittent and lumpy items, at 1.68 and 1.21." src="docs/figures/fig10_error_by_demand_type_light.png">
</picture>

LightGBM has the lowest error in every demand class. The classic intermittent-demand method (SBA) does worst exactly on the intermittent and lumpy items, most likely because SBA forecasts a flat rate and misses the weekly pattern that seasonal naive and LightGBM capture.

### 4. Decision-focused recalibration (P6): a documented negative result

P6 learns a feature-conditioned correction of the forecast distribution, trained through a budget-coupled newsvendor layer with implicit gradients ([details](docs/experiment_protocol.md)). A holdout gate keeps the correction only if it beats plain P4 at 90% confidence. The gate rejected it at 8 of 9 budget levels, so P6 equals P4 there. At the one level where it was accepted (125%), it raised cost by 27 per week, CI [15, 48]: one false acceptance in nine is what a 90% gate allows. The pinball-trained control (P6p) was slightly worse than P4 at most levels. The likely cause is that the surrogate omits fixed order costs, which drive much of P4's advantage. **Next:** differentiate through the MILP itself.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig11_p6_vs_p4_dark.png">
  <img alt="Weekly cost of P6 and P6p minus P4 at nine budget levels with 95% intervals. P6 is exactly P4 (hollow, zero) at eight levels where the gate rejected it and 27 per week more expensive at 125%. P6p is 6 to 15 per week more expensive at every level." src="docs/figures/fig11_p6_vs_p4_light.png">
</picture>

### 5. Does it hold up? Ten stores and censored demand

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig12_store_replication_dark.png">
  <img alt="Mean cost difference of P4 against P2 and against P4s, as a percentage, with 95% intervals, for each of the ten M5 stores in three scenarios. Every point is below zero. Against P2 the saving ranges from 14% to 58%; two intervals in the 60% budget scenario (TX_1, TX_2) cross zero. Against P4s every interval is below zero." src="docs/figures/fig12_store_replication_light.png">
</picture>

The whole comparison was rerun on the other nine M5 stores (California, Texas, Wisconsin) with the same item rule, configs and test window. **P4 beats base stock in all 30 store–scenario combinations**, significantly in 28. The median saving is 39%, ranging from 14% to 58%. The two exceptions are both Texas stores under the 60% budget, where the interval crosses zero. **P4 beats per-SKU ordering (P4s) significantly in all 30.** Every run conserves inventory with zero constraint violations. Table: [`m5_stores.md`](docs/results/m5_stores.md).

**Censored demand.** M5 records sales, not demand, so a stockout looks like zero demand. [`data/censoring.py`](src/retail_decisionops/data/censoring.py) flags zero runs that are implausible given the item's recent zero-day rate (p₀ᵏ < 10⁻³, runs of up to 28 days), and replaces them with the item's demand level just before the run. On CA_1 this flags 2.9% of item-days on 158 of 200 items and adds 3.1% to total demand. Forecasts are retrained and policies scored on the de-censored demand. P4 vs base stock moves from −49 / −32 / −49% to **−49 / −31 / −50%** in the three scenarios ([`m5_run_decensored.md`](docs/results/m5_run_decensored.md)).

### 6. Solving it at scale: Lagrangian decomposition with a certified gap

The items interact only through the shared budget and storage. Pricing both turns the MILP into one small problem per item, solved exactly with sorted scenarios and binary search over marginal costs. The prices are chosen to maximize the dual, which gives a **lower bound** on the optimal cost at every decision. A local search with pairwise swaps then repairs the plan to fit both limits ([formulation, §2b](docs/problem_formulation.md), [`optimization/lagrangian.py`](src/retail_decisionops/optimization/lagrangian.py)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/fig13_decomposition_vs_milp_dark.png">
  <img alt="For 78 ordering decisions at 200 items and 26 at 999 items, the decomposition's plan cost relative to the MILP's: every one between minus 2.6% and zero. Solve time per decision: 0.02 to 0.4 seconds for the decomposition, against 6 to 35 seconds for the MILP at 200 items and 47 to 133 seconds at 999 items." src="docs/figures/fig13_decomposition_vs_milp_light.png">
</picture>

Both methods solved the same 78 decisions along P4's own trajectory (200 items, three scenarios, identical scenarios and inventory state). The decomposition's plan was **as cheap or cheaper on every decision**, 0.5% cheaper on average. The MILP stops at a 1% optimality gap and hit its 30 s time limit on 21 of the 78. Every decomposition plan is certified within **0.09%** of a proven lower bound. Total solve time was **8.6 s against 1,547 s**.

**At five times the size** (the store's top 1,000 items, 999 after the history filter; reference and 60% budget; 13 review periods each, along the decomposition's own trajectory, MILP time limit 120 s), the MILP hit its time limit on 14 of 26 decisions. The decomposition's plan was cheaper on all 26, by 0.2% to 2.6%, and certified within **0.17%** of the bound. Solve time was **5.6 s against 2,674 s**, about 480× faster. The speed-up grows with size because the MILP's variables scale with items × scenarios, while the decomposition solves items independently. Data: [`docs/results/lagrangian/`](docs/results/lagrangian/).

## Quick start

```bash
pip install -e ".[dev]"
pytest              # 62 gates: leakage, conservation, MILP exactness, decomposition bounds, gradients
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
5. `python scripts/export_figure_data.py` re-simulates the base scenario with daily traces and writes the inventory-trace and demand-class CSVs in `docs/results/` (it checks the totals against `m5_run.json`).
6. `rdo-stores --jobs 5` reruns the main comparison on the other nine stores; `python scripts/summarize_stores.py` writes `m5_stores.md`.
7. `rdo-demo --m5 --decensor --policies P1,P2,P3,P4s,P4,REF` reruns CA_1 on de-censored demand.
8. `python scripts/benchmark_lagrangian.py --scenarios base,constrained,disrupted` solves P4's decisions with both the MILP and the decomposition; add `--items 1000 --scenarios base,constrained --epochs 13 --follow lag --milp-time-limit 120` for the scale test.
9. `python scripts/make_figures.py --fan` redraws the figures in this README. Without `--fan` it needs only the committed JSON and CSV files.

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
| Lagrangian decomposition of the MILP with a certified optimality gap (P4L) | `optimization/lagrangian.py` |
| Stockout detection and demand de-censoring | `data/censoring.py` |
| Daily lost-sales simulator with conservation checks and common random numbers | `simulation/` |
| Forecast and decision metrics, demand classes, paired block bootstrap | `evaluation/` |
| Decision-focused recalibration (P6) with pinball control and holdout gate | `learning/dfl.py` |
| Budget sweep with forecast caching and parallel levels; ten-store replication | `cli.py` |

</details>

## Research questions

1. Does minimizing forecast error minimize realized inventory cost?
2. Do probabilistic forecasts improve replenishment under uncertain lead times?
3. When, if ever, does decision-focused learning beat a critical-fractile quantile model? Theory says only when constraints couple SKUs.
4. How robust are policies to demand shifts and shared supplier disruptions?

Hypotheses, falsification criteria and positioning: [research questions](docs/research_questions.md) · [problem formulation](docs/problem_formulation.md) · [experiment protocol](docs/experiment_protocol.md) · [assumptions and limits](docs/assumptions_and_limits.md) · [literature](docs/literature_review.md).

**Not yet done:** partial-day stockouts (the de-censoring rule sees only zero runs), distribution-shift tests, decision-focused learning through the MILP, and learning to warm-start the decomposition across review periods.

## Repository layout

```
configs/      data, forecasting, optimizer, scenario, learning and experiment YAMLs
docs/         research spec, formulation, protocol, assumptions, literature, results/, figures/
scripts/      export_figure_data.py, make_figures.py, summarize_stores.py, benchmark_lagrangian.py
src/retail_decisionops/
  data/ features/ forecasting/ uncertainty/ optimization/ simulation/ evaluation/ learning/ cli.py
tests/        unit + integration gates
```

## Citation

See [CITATION.cff](CITATION.cff).
