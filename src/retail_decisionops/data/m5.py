"""M5 (Walmart) loader -> unified `daily_demand` panel.

Raw files are NOT shipped. Download them from the official competition page
(Kaggle terms apply) into `configs/data/m5.yaml: raw_dir`. See data/README.md.

Known limitation recorded in docs/assumptions_and_limits.md: M5 records SALES,
not DEMAND. Zero sales may be a stockout (censored demand). We do not de-censor
in v0.1; the simulator treats recorded sales as demand and that is disclosed.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from retail_decisionops.config import REPO_ROOT
from retail_decisionops.data.schema import DAILY_DEMAND, check_panel_complete, validate

ID_COLS = ["id", "item_id", "dept_id", "cat_id", "store_id", "state_id"]


def _resolve(p: str | Path) -> Path:
    p = Path(p)
    return p if p.is_absolute() else REPO_ROOT / p


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def load_m5(cfg: dict) -> pd.DataFrame:
    """Read raw M5 files per `cfg` (configs/data/m5.yaml) and return a validated daily_demand panel."""
    raw = _resolve(cfg["raw_dir"])
    files = cfg["files"]
    sub = cfg.get("subset") or {}

    sales = pd.read_csv(raw / files["sales"])
    if "id" not in sales.columns:  # some redistributed copies drop the official id column
        ids = sales["item_id"] + "_" + sales["store_id"] + "_evaluation"
        sales = pd.concat([ids.rename("id"), sales], axis=1)
    if sub.get("store_ids"):
        sales = sales[sales["store_id"].isin(sub["store_ids"])]
    if sub.get("dept_ids"):
        sales = sales[sales["dept_id"].isin(sub["dept_ids"])]
    day_cols = [c for c in sales.columns if c.startswith("d_")]
    if sub.get("max_items"):
        vol = sales[day_cols].sum(axis=1)
        # deterministic: volume desc, then id asc for ties
        order = pd.DataFrame({"id": sales["id"], "vol": vol}).sort_values(["vol", "id"], ascending=[False, True])
        sales = sales[sales["id"].isin(order["id"].head(int(sub["max_items"])))]
    if sales.empty:
        raise ValueError("M5 subset is empty; check configs/data/m5.yaml subset")

    long = sales.melt(id_vars=ID_COLS, value_vars=day_cols, var_name="d", value_name="units_sold")

    cal = pd.read_csv(raw / files["calendar"], parse_dates=["date"])
    if "d" not in cal.columns:  # some redistributed copies drop it; d_1 is the calendar's first day
        offset = (cal["date"] - cal["date"].min()).dt.days
        if not offset.sort_values().reset_index(drop=True).equals(pd.Series(range(len(cal)))):
            raise ValueError("calendar.csv has gaps or duplicate dates; cannot derive the day index")
        cal["d"] = "d_" + (offset + 1).astype(str)
    cal_cols = ["d", "date", "wm_yr_wk", "event_type_1", "event_type_2", "snap_CA", "snap_TX", "snap_WI"]
    long = long.merge(cal[cal_cols], on="d", how="left")
    if long["date"].isna().any():
        raise ValueError("calendar.csv does not cover all sales days")

    ev = long["event_type_1"].fillna("")
    ev2 = long["event_type_2"].fillna("")
    long["event_type"] = np.where(ev2 != "", ev + "|" + ev2, ev)
    long.loc[long["event_type"] == "", "event_type"] = "none"
    snap_map = {"CA": "snap_CA", "TX": "snap_TX", "WI": "snap_WI"}
    long["snap"] = 0
    for state, col in snap_map.items():
        m = long["state_id"] == state
        long.loc[m, "snap"] = long.loc[m, col]
    long["snap"] = long["snap"].astype(int)

    prices = pd.read_csv(raw / files["prices"])
    long = long.merge(prices, on=["store_id", "item_id", "wm_yr_wk"], how="left")

    out = _finalize(long, cfg)
    return out


def _finalize(long: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    sub = cfg.get("subset") or {}
    long["sku_id"] = long["item_id"] + "|" + long["store_id"]
    long["units_sold"] = long["units_sold"].astype(float)
    if sub.get("start_date"):
        long = long[long["date"] >= pd.Timestamp(sub["start_date"])]
    long = long.sort_values(["sku_id", "date"]).reset_index(drop=True)
    if cfg.get("trim_leading_zeros", True):
        # M5 encodes "not yet listed" as 0 sales with no price; drop rows before
        # the first sale so they are not mistaken for zero demand.
        first_sale = long[long["units_sold"] > 0].groupby("sku_id")["date"].min()
        long = long.merge(first_sale.rename("first_sale"), on="sku_id", how="inner")
        long = long[long["date"] >= long["first_sale"]].drop(columns="first_sale")
    # Prices: forward-fill within SKU (weekly prices; gaps are unlisted weeks)
    long["sell_price"] = long.groupby("sku_id")["sell_price"].transform(lambda s: s.ffill().bfill())
    cols = ["date", "sku_id", "item_id", "store_id", "dept_id", "cat_id", "units_sold",
            "sell_price", "event_type", "snap"]
    out = long[cols].reset_index(drop=True)
    validate(out, DAILY_DEMAND)
    check_panel_complete(out)
    return out


def write_processed(df: pd.DataFrame, cfg: dict) -> Path:
    """Write the panel + a manifest (row counts, raw checksums) for reproducibility."""
    raw = _resolve(cfg["raw_dir"])
    out_dir = _resolve(cfg["processed_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "daily_demand.csv.gz"
    df.to_csv(path, index=False, compression="gzip")
    manifest = {
        "rows": int(len(df)),
        "skus": int(df["sku_id"].nunique()),
        "date_min": str(df["date"].min().date()),
        "date_max": str(df["date"].max().date()),
        "raw_sha256": {name: sha256(raw / fname) for name, fname in cfg["files"].items()
                       if (raw / fname).exists()},
        "processed_sha256": sha256(path),
        "config": cfg,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")
    return path


def read_processed(cfg: dict) -> pd.DataFrame:
    path = _resolve(cfg["processed_dir"]) / "daily_demand.csv.gz"
    df = pd.read_csv(path, parse_dates=["date"])
    return validate(df, DAILY_DEMAND)
