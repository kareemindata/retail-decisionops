"""Synthetic operational tables (product_master, supplier_master) from a scenario config.

These are ASSUMPTIONS, not data. They are derived from the scenario YAML plus
statistics of the TRAINING window only (mean demand, prices), so nothing from
the test period leaks into costs, budgets or capacities.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from retail_decisionops.data.schema import PRODUCT_MASTER, SUPPLIER_MASTER, validate


@dataclass
class Operations:
    """Array view of the operational tables, aligned to a fixed SKU order."""
    sku_ids: list[str]
    unit_cost: np.ndarray
    sell_price: np.ndarray
    holding_daily: np.ndarray
    shortage_penalty: np.ndarray
    volume: np.ndarray
    moq: np.ndarray
    case_pack: np.ndarray
    fixed_cost: np.ndarray
    supplier_idx: np.ndarray          # index into supplier arrays
    planned_lt: np.ndarray            # per supplier
    lt_cv: np.ndarray
    delay_prob: np.ndarray
    delay_min: np.ndarray
    delay_max: np.ndarray
    budget_per_period: float
    capacity: float
    review_days: int
    lost_sales: bool
    initial_on_hand: np.ndarray
    disruption_prob: float
    disruption_extra_days: int
    copula_rho: float

    @property
    def n(self) -> int:
        return len(self.sku_ids)

    def sku_lead_time(self) -> np.ndarray:
        return self.planned_lt[self.supplier_idx]


def build_operations(panel: pd.DataFrame, scenario: dict, train_end: pd.Timestamp,
                     sku_order: list[str]) -> tuple[Operations, pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(int(scenario["seed"]))
    train = panel[panel["date"] <= train_end]
    stats = train.groupby("sku_id").agg(
        mean_daily_demand=("units_sold", "mean"), sell_price=("sell_price", "median"),
        item_id=("item_id", "first"), store_id=("store_id", "first"),
        dept_id=("dept_id", "first"), cat_id=("cat_id", "first"),
    ).reindex(sku_order)
    if stats["mean_daily_demand"].isna().any():
        missing = list(stats.index[stats["mean_daily_demand"].isna()][:3])
        raise ValueError(f"SKUs without training history: {missing}")
    n = len(stats)

    # --- suppliers
    sup_cfg = scenario["suppliers"]
    n_sup = int(sup_cfg["n_suppliers"])
    lt_lo, lt_hi = sup_cfg["planned_lead_time_days"]
    d_lo, d_hi = sup_cfg["delay_days"]
    suppliers = pd.DataFrame({
        "supplier_id": [f"SUP_{k:02d}" for k in range(n_sup)],
        "planned_lead_time": rng.integers(int(lt_lo), int(lt_hi) + 1, n_sup),
        "lead_time_cv": float(sup_cfg["lead_time_cv"]),
        "delay_prob": float(sup_cfg["delay_prob"]),
        "delay_min": int(d_lo), "delay_max": int(d_hi),
    })
    validate(suppliers, SUPPLIER_MASTER)
    if sup_cfg.get("assignment", "by_dept") == "by_dept":
        depts = sorted(stats["dept_id"].unique())
        sup_idx = stats["dept_id"].map({d: i % n_sup for i, d in enumerate(depts)}).to_numpy()
    else:
        sup_idx = rng.integers(0, n_sup, n)

    # --- costs
    c_cfg = scenario["costs"]
    lo, hi = c_cfg["unit_cost_price_ratio"]
    price = stats["sell_price"].to_numpy(float)
    unit_cost = price * rng.uniform(lo, hi, n)
    holding = float(c_cfg["holding_rate_annual"]) * unit_cost / 365.0
    shortage = (price - unit_cost) * float(c_cfg["shortage_margin_multiplier"])

    s_cfg = scenario["storage"]
    mus = s_cfg["volume_lognormal_mu"]
    mu_v = stats["cat_id"].map(lambda c: mus.get(c, mus["default"])).to_numpy(float)
    volume = rng.lognormal(mu_v, float(s_cfg["volume_lognormal_sigma"]))

    o_cfg = scenario["order"]
    R = int(scenario["review"]["period_days"])
    mean_d = stats["mean_daily_demand"].to_numpy(float)
    lt_sku = suppliers["planned_lead_time"].to_numpy()[sup_idx]

    # References are sized so fraction=1.0 is mildly slack (see configs/scenarios/base.yaml)
    budget_ref = float(np.sum(unit_cost * mean_d * R)) * float(scenario["budget"].get("reference_multiplier", 1.25))
    cap_ref = float(np.sum(volume * mean_d * (lt_sku + R))) * float(s_cfg.get("reference_multiplier", 1.5))

    products = pd.DataFrame({
        "sku_id": sku_order, "item_id": stats["item_id"].to_numpy(), "store_id": stats["store_id"].to_numpy(),
        "dept_id": stats["dept_id"].to_numpy(), "cat_id": stats["cat_id"].to_numpy(),
        "unit_cost": unit_cost, "sell_price": price, "holding_cost_daily": holding,
        "shortage_penalty": shortage, "storage_volume": volume,
        "minimum_order_qty": int(o_cfg["moq"]), "case_pack": int(o_cfg["case_pack"]),
        "fixed_order_cost": float(c_cfg["fixed_order_cost"]),
        "supplier_id": suppliers["supplier_id"].to_numpy()[sup_idx],
        "mean_daily_demand": mean_d,
    })
    validate(products, PRODUCT_MASTER)

    sh = scenario["shocks"]
    ops = Operations(
        sku_ids=list(sku_order), unit_cost=unit_cost, sell_price=price, holding_daily=holding,
        shortage_penalty=shortage, volume=volume,
        moq=products["minimum_order_qty"].to_numpy(int), case_pack=np.maximum(1, products["case_pack"].to_numpy(int)),
        fixed_cost=products["fixed_order_cost"].to_numpy(float), supplier_idx=sup_idx.astype(int),
        planned_lt=suppliers["planned_lead_time"].to_numpy(int), lt_cv=suppliers["lead_time_cv"].to_numpy(float),
        delay_prob=suppliers["delay_prob"].to_numpy(float), delay_min=suppliers["delay_min"].to_numpy(int),
        delay_max=suppliers["delay_max"].to_numpy(int),
        budget_per_period=budget_ref * float(scenario["budget"]["fraction"]),
        capacity=cap_ref * float(s_cfg["capacity_fraction"]),
        review_days=R, lost_sales=bool(scenario["inventory"]["lost_sales"]),
        initial_on_hand=np.round(mean_d * float(scenario["inventory"]["initial_on_hand_days"])),
        disruption_prob=float(sh.get("supplier_disruption_prob", 0.0)),
        disruption_extra_days=int(sh.get("disruption_extra_days", 0)),
        copula_rho=float(sh.get("demand_copula_rho", 0.0)),
    )
    return ops, products, suppliers
