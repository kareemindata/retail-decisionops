"""Unified data contract.

Every source (M5, UCI Online Retail II, operational data) is converted into
these tables before anything downstream touches it. Validation is strict and
fails loudly: a silent schema drift is how inventory results go wrong.

Provenance matters here: in the public benchmark, `daily_demand` is OBSERVED
(sales), while `product_master`, `supplier_master` and `inventory_state` are
SYNTHETIC scenario tables generated from configs/scenarios/*.yaml.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


class SchemaError(ValueError):
    pass


@dataclass(frozen=True)
class TableContract:
    name: str
    required: dict[str, str]          # column -> kind: "datetime" | "str" | "num" | "int" | "bool"
    optional: dict[str, str]
    key: tuple[str, ...]
    nonnegative: tuple[str, ...] = ()


DAILY_DEMAND = TableContract(
    name="daily_demand",
    required={"date": "datetime", "sku_id": "str", "item_id": "str", "store_id": "str", "units_sold": "num"},
    optional={"sell_price": "num", "event_type": "str", "promotion": "num",
              "dept_id": "str", "cat_id": "str", "snap": "int"},
    key=("sku_id", "date"),
    nonnegative=("units_sold", "sell_price"),
)

PRODUCT_MASTER = TableContract(
    name="product_master",
    required={"sku_id": "str", "unit_cost": "num", "sell_price": "num", "holding_cost_daily": "num",
              "shortage_penalty": "num", "storage_volume": "num", "minimum_order_qty": "int",
              "case_pack": "int", "fixed_order_cost": "num", "supplier_id": "str"},
    optional={"item_id": "str", "store_id": "str", "dept_id": "str", "cat_id": "str", "mean_daily_demand": "num"},
    key=("sku_id",),
    nonnegative=("unit_cost", "holding_cost_daily", "shortage_penalty", "storage_volume",
                 "minimum_order_qty", "fixed_order_cost"),
)

SUPPLIER_MASTER = TableContract(
    name="supplier_master",
    required={"supplier_id": "str", "planned_lead_time": "int", "lead_time_cv": "num",
              "delay_prob": "num", "delay_min": "int", "delay_max": "int"},
    optional={"capacity": "num"},
    key=("supplier_id",),
    nonnegative=("planned_lead_time", "lead_time_cv", "delay_prob", "delay_min", "delay_max"),
)

INVENTORY_STATE = TableContract(
    name="inventory_state",
    required={"snapshot_date": "datetime", "sku_id": "str", "on_hand": "num", "on_order": "num", "backorders": "num"},
    optional={},
    key=("sku_id", "snapshot_date"),
    nonnegative=("on_hand", "on_order", "backorders"),
)

REPLENISHMENT_DECISIONS = TableContract(
    name="replenishment_decisions",
    required={"decision_date": "datetime", "sku_id": "str", "recommended_qty": "num",
              "policy_version": "str"},
    optional={"expected_arrival": "datetime", "predicted_shortage_risk": "num", "estimated_total_cost": "num"},
    key=("sku_id", "decision_date", "policy_version"),
    nonnegative=("recommended_qty",),
)

CONTRACTS = {c.name: c for c in (DAILY_DEMAND, PRODUCT_MASTER, SUPPLIER_MASTER, INVENTORY_STATE,
                                 REPLENISHMENT_DECISIONS)}


def _check_kind(series: pd.Series, kind: str) -> bool:
    if kind == "datetime":
        return pd.api.types.is_datetime64_any_dtype(series)
    if kind == "str":
        return pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series) \
            or isinstance(series.dtype, pd.CategoricalDtype)
    if kind in ("num", "int"):
        return pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series)
    if kind == "bool":
        return pd.api.types.is_bool_dtype(series)
    raise ValueError(kind)


def validate(df: pd.DataFrame, contract: TableContract | str) -> pd.DataFrame:
    """Validate `df` against a contract. Returns df unchanged or raises SchemaError."""
    if isinstance(contract, str):
        contract = CONTRACTS[contract]
    problems: list[str] = []
    missing = [c for c in contract.required if c not in df.columns]
    if missing:
        raise SchemaError(f"{contract.name}: missing required columns {missing}")
    for col, kind in {**contract.required, **contract.optional}.items():
        if col in df.columns and not _check_kind(df[col], kind):
            problems.append(f"column '{col}' has dtype {df[col].dtype}, expected {kind}")
    for col in contract.required:
        n_null = int(df[col].isna().sum())
        if n_null:
            problems.append(f"column '{col}' has {n_null} nulls")
    dup = int(df.duplicated(list(contract.key)).sum())
    if dup:
        problems.append(f"{dup} duplicate rows on key {contract.key}")
    for col in contract.nonnegative:
        if col in df.columns:
            vals = pd.to_numeric(df[col], errors="coerce")
            n_neg = int((vals < 0).sum())
            if n_neg:
                problems.append(f"column '{col}' has {n_neg} negative values")
    if problems:
        raise SchemaError(f"{contract.name}: " + "; ".join(problems))
    return df


def check_panel_complete(df: pd.DataFrame) -> None:
    """Each SKU must have one row per day, without gaps, between its first and last date."""
    g = df.groupby("sku_id")["date"]
    span = (g.max() - g.min()).dt.days + 1
    counts = g.size()
    bad = span[span != counts]
    if len(bad):
        raise SchemaError(f"daily_demand: {len(bad)} SKUs have date gaps, e.g. {list(bad.index[:3])}")


def to_matrix(df: pd.DataFrame, value: str = "units_sold") -> tuple[np.ndarray, list[str], pd.DatetimeIndex]:
    """Pivot the long panel into a dense (n_sku, n_days) matrix. Days before a SKU's first row are NaN."""
    wide = df.pivot(index="sku_id", columns="date", values=value).sort_index()
    dates = pd.DatetimeIndex(wide.columns)
    full = pd.date_range(dates.min(), dates.max(), freq="D")
    wide = wide.reindex(columns=full)
    return wide.to_numpy(dtype=float, copy=True), list(wide.index), full
