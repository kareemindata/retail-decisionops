"""Synthetic data in the exact M5 file format.

Used ONLY for tests, CI and the smoke-test demo, so the full pipeline runs
without the Kaggle download. Nothing produced from these files is a research
result; outputs are labeled SYNTHETIC.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

CATS = {"FOODS": ["FOODS_1", "FOODS_2"], "HOUSEHOLD": ["HOUSEHOLD_1"], "HOBBIES": ["HOBBIES_1"]}


def write_m5_like(out_dir: str | Path, n_items: int = 24, n_days: int = 730,
                  stores: tuple[str, ...] = ("CA_1",), seed: int = 0,
                  start: str = "2014-01-01") -> Path:
    """Write sales_train_evaluation.csv, calendar.csv, sell_prices.csv in M5 format.

    Half the items are smooth (negative binomial with weekly + annual seasonality),
    half are intermittent (Bernoulli occurrence x Poisson size).
    """
    rng = np.random.default_rng(seed)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    dates = pd.date_range(start, periods=n_days, freq="D")

    # calendar
    wm_yr_wk = 11100 + (np.arange(n_days) // 7)
    events = np.full(n_days, "", dtype=object)
    ev_days = rng.choice(n_days, size=max(1, n_days // 60), replace=False)
    events[ev_days] = rng.choice(["National", "Religious", "Cultural", "Sporting"], size=len(ev_days))
    cal = pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"), "wm_yr_wk": wm_yr_wk,
        "weekday": dates.day_name(), "wday": ((dates.dayofweek + 2) % 7) + 1,
        "month": dates.month, "year": dates.year, "d": [f"d_{i + 1}" for i in range(n_days)],
        "event_name_1": np.where(events != "", "Event", ""), "event_type_1": events,
        "event_name_2": "", "event_type_2": "",
        "snap_CA": (dates.day <= 10).astype(int), "snap_TX": 0, "snap_WI": 0,
    })
    cal = cal.replace("", np.nan)
    cal.to_csv(out / "calendar.csv", index=False)

    dept_list = [(c, d) for c, ds in CATS.items() for d in ds]
    rows, price_rows = [], []
    dow = dates.dayofweek.to_numpy()
    doy = dates.dayofyear.to_numpy()
    ev_mult = np.where(events != "", 1.6, 1.0)
    for store in stores:
        for j in range(n_items):
            cat, dept = dept_list[j % len(dept_list)]
            item_id = f"{dept}_{j:03d}"
            weekly = 1 + 0.25 * np.sin(2 * np.pi * (dow + j) / 7)
            annual = 1 + 0.2 * np.sin(2 * np.pi * (doy + 30 * j) / 365)
            base_price = round(float(rng.uniform(1.0, 12.0)), 2)
            n_weeks = int(wm_yr_wk[-1] - wm_yr_wk[0] + 1)
            promo = rng.random(n_weeks) < 0.08
            wk_price = np.where(promo, base_price * 0.8, base_price)
            price_by_day = wk_price[wm_yr_wk - wm_yr_wk[0]]
            price_eff = (base_price / price_by_day) ** 1.5
            if j % 2 == 0:  # smooth
                mu = rng.uniform(3, 25) * weekly * annual * ev_mult * price_eff
                r = 4.0
                y = rng.negative_binomial(r, r / (r + mu))
            else:           # intermittent
                p_occ = rng.uniform(0.1, 0.4)
                occ = rng.random(n_days) < np.clip(p_occ * weekly * ev_mult, 0, 1)
                y = occ * (1 + rng.poisson(rng.uniform(0.5, 3.0), n_days))
            launch = int(rng.integers(0, 60)) if j % 5 == 0 else 0
            y[:launch] = 0
            rows.append({"id": f"{item_id}_{store}_evaluation", "item_id": item_id, "dept_id": dept,
                         "cat_id": cat, "store_id": store, "state_id": store.split("_")[0],
                         **{f"d_{i + 1}": int(v) for i, v in enumerate(y)}})
            first_wk = int(wm_yr_wk[launch])
            for k in range(n_weeks):
                wk = int(wm_yr_wk[0] + k)
                if wk >= first_wk:
                    price_rows.append((store, item_id, wk, float(round(wk_price[k], 2))))
    pd.DataFrame(rows).to_csv(out / "sales_train_evaluation.csv", index=False)
    pd.DataFrame(price_rows, columns=["store_id", "item_id", "wm_yr_wk", "sell_price"]) \
        .to_csv(out / "sell_prices.csv", index=False)
    return out
