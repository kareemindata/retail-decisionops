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

1. **Sales ≠ demand (censoring).** M5 has no inventory records, so zero sales can be stockouts. The simulator treats recorded sales as demand. This understates true demand variance and can favor policies that stock less. Mitigation: report results separately for SKUs with long zero runs; de-censoring is future work.
2. **Leading zeros** before a SKU's first sale are trimmed as "not yet listed." Later zero runs are kept.
3. **Synthetic cost structure drives absolute numbers.** Only *relative* comparisons under the same scenario are interpretable, and conclusions must hold across `base`, `constrained`, `disrupted`.
4. **Single-epoch optimizer in a multi-period system.** Orders are chosen with a protection-period approximation; end-of-horizon effects are not optimized.
5. **Lost sales only** in v0.1. Backorder mode raises `NotImplementedError` rather than running a half-supported model.
6. **Capacity constraint is conservative** (applies to inventory position, as if all on-order stock were present at once).
7. **Hindsight reference is not a lower bound.** It orders up to realized demand until the next order lands; it is not the clairvoyant multi-period optimum.
8. **Prices in the target window** are not used as features (only the price at the origin), to avoid assuming promotions are known in advance.
9. **Calendar features over the target window** (events, SNAP days) *are* used: the retail calendar is known in advance.
