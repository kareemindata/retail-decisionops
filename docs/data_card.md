# Data Card: M5 subset used by Retail DecisionOps

- **Source:** M5 Forecasting – Accuracy (Walmart). 3,049 products × 10 stores = 30,490 daily series, 3 states, 2011-01-29 onward; calendar with events and SNAP days; weekly selling prices.
- **Default subset** (`configs/data/m5.yaml`): store `CA_1`, top 200 items by total volume, from 2014-01-01. Changing the subset changes the config hash recorded with results.
- **Unit of analysis:** SKU = item × store, daily units sold.
- **Preprocessing:** leading zeros before first sale removed; prices forward/back-filled within SKU; events collapsed to `event_type`; state-specific SNAP flag.
- **What it is:** point-of-sale unit sales.
- **What it is not:** demand (censored by stockouts), inventory, orders, receipts, costs or lead times. Those are synthetic scenario inputs (see `assumptions_and_limits.md`).
- **Known quirks:** strong intermittency in HOBBIES/HOUSEHOLD; price records start when the item is listed; holiday closures (Christmas) appear as zero-sales days.
- **Validation:** `data/schema.py` contract (types, non-null keys, uniqueness, non-negativity) plus a no-gap panel check.
