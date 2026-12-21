# Assumptions and Limitations

Every result produced by this project must be read with this page.

## Observed vs. synthetic

| Quantity | Source | Status |
|---|---|---|
| Daily unit sales, calendar, events, SNAP, weekly prices | M5 | **Observed** |
| Unit cost | price × U(0.55, 0.75) per SKU | **Synthetic** (`costs.unit_cost_price_ratio`) |
| Holding cost | 25%/yr of unit cost | **Synthetic** |
| Shortage penalty | 1.5 × unit margin | **Synthetic** |
| Fixed order cost, MOQ, case pack | config | **Synthetic** |
| Storage volume per unit | lognormal by category | **Synthetic** |
| Suppliers, lead times, delays, disruptions | config | **Synthetic** |
| Budget and capacity | sized from TRAINING-window mean demand × multiplier | **Synthetic** |
| Initial inventory | 7 days of training mean demand | **Synthetic** |

All synthetic values are generated from `configs/scenarios/*.yaml` with a fixed seed and recorded by config hash in every result file.

## Known limitations

1. **Sales ≠ demand (censoring).** M5 has no inventory records, so zero sales can be stockouts. The main results treat recorded sales as demand, which understates demand and can favor policies that stock less. Robustness check: `data/censoring.py` flags zero runs that are implausible given the item's recent zero-day rate and imputes the pre-run demand level. The main CA_1 comparison is rerun on that de-censored demand (`m5_run_decensored.md`). The rule only sees zero runs. It cannot detect partial stockouts (a shelf that empties mid-day), so the correction is a lower bound on the censoring. Runs over 28 days are treated as the item being off the shelf, not as lost demand.
2. **Leading zeros** before a SKU's first sale are trimmed as "not yet listed." Later zero runs are kept.
3. **Synthetic cost structure drives absolute numbers.** Only *relative* comparisons under the same scenario are interpretable, and conclusions must hold across `base`, `constrained`, `disrupted`.
4. **Single-epoch optimizer in a multi-period system.** Orders are chosen with a protection-period approximation; end-of-horizon effects are not optimized.
5. **Lost sales only** in v0.1. Backorder mode raises `NotImplementedError` rather than running a half-supported model.
6. **Capacity constraint is conservative** (applies to inventory position, as if all on-order stock were present at once).
7. **Hindsight reference is not a lower bound.** It orders up to realized demand until the next order lands; it is not the clairvoyant multi-period optimum.
8. **Prices in the target window** are not used as features (only the price at the origin), to avoid assuming promotions are known in advance.
9. **Calendar features over the target window** (events, SNAP days) *are* used: the retail calendar is known in advance.
