# Data

Nothing in `raw/` or `processed/` is committed (see `.gitignore`).

| Dataset | Role | Access | License / terms |
|---|---|---|---|
| M5 Forecasting – Accuracy (Walmart, 2011–2016) | Primary benchmark | Kaggle competition page; accept the rules, then download | Competition terms; not redistributed here |
| UCI Online Retail II (2009–2011) | Transfer check of the pipeline (later) | UCI ML Repository, dataset 502 | CC BY 4.0 |
| Operational retail data (e.g., a partner store) | Operational validation (later) | Only with written consent of the data owner, aggregated and de-identified | Never committed; reported separately from M5 |

## Layout

```
raw/m5/            sales_train_evaluation.csv, calendar.csv, sell_prices.csv
raw/synthetic/     written by `rdo-demo` (synthetic, M5 format)
processed/m5/      daily_demand.csv.gz + manifest.json (row counts, SHA-256 of inputs and output, config)
```

`manifest.json` makes every processed panel traceable to the exact raw files and config that produced it.
