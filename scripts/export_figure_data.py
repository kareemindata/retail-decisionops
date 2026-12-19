"""Export the small derived tables behind the README figures that need the local M5 data.

    python scripts/export_figure_data.py            # about 5 minutes (P4 solves one MILP per week)

Writes, to docs/results/ (aggregates only, no raw M5 rows):
  m5_demand_classes.csv    per-SKU ADI, CV^2 of nonzero demand, Syntetos-Boylan class (training window)
  m5_inventory_trace.csv   daily on-hand, lost sales and orders for one example SKU and for the
                           whole store, under P2, P4s and P4 in the base scenario
The simulated totals are checked against docs/results/m5_run.json before anything is written.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from retail_decisionops.cli import _policies, prepare
from retail_decisionops.config import load_config
from retail_decisionops.data.m5 import read_processed
from retail_decisionops.simulation.simulator import lead_time_table, simulate
from retail_decisionops.uncertainty.operational import build_operations

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "results"
EXAMPLE_SKU = "FOODS_3_362|CA_1"
POLICIES = {"P2": "P2_base_stock_ss", "P4s": "P4s_separable_quantile", "P4": "P4_saa_milp"}


def demand_classes(Y: np.ndarray, sku_ids: list[str], start: int) -> pd.DataFrame:
    rows = []
    for sku, row in zip(sku_ids, Y[:, :start], strict=True):
        r = row[~np.isnan(row)]
        nz = r[r > 0]
        adi = len(r) / len(nz) if len(nz) else np.inf
        cv2 = float((nz.std() / nz.mean()) ** 2) if len(nz) > 1 else np.nan
        if len(nz) < 2:
            cls = "lumpy"
        elif adi < 1.32:
            cls = "smooth" if cv2 < 0.49 else "erratic"
        else:
            cls = "intermittent" if cv2 < 0.49 else "lumpy"
        rows.append({"sku_id": sku, "adi": adi, "cv2": cv2, "mean_daily": float(r.mean()), "class": cls})
    return pd.DataFrame(rows)


def main() -> None:
    cfg = load_config("configs/data/m5.yaml")
    pr = prepare(read_processed(cfg), 26, ROOT / cfg["processed_dir"] / "forecast_cache", 24)
    p = pr.panel
    classes = demand_classes(p.Y, p.sku_ids, pr.start)

    scen = load_config("configs/scenarios/base.yaml")
    ops, _, _ = build_operations(pr.df, scen, p.dates[pr.start - 1], p.sku_ids)
    lt = lead_time_table(ops, pr.test_days, seed=int(scen["seed"]))
    published = {r["policy"]: r for r in json.loads((RESULTS / "m5_run.json").read_text(encoding="utf-8"))["decisions"]
                 if r["scenario"] == "base"}
    i = p.sku_ids.index(EXAMPLE_SKU)
    dates = p.dates[pr.start:pr.start + pr.test_days]
    frames = []
    for key, policy in zip(POLICIES, _policies(pr, lt, list(POLICIES), seed=0), strict=True):
        r = simulate(policy, ops, p.Y, pr.start, pr.test_days, lt, trace=True)
        ref = published[POLICIES[key]]["total_cost"]
        print(f"{key}: total cost {r.totals['total_cost']:.1f} (published {ref:.1f})", flush=True)
        if not np.isclose(r.totals["total_cost"], ref, rtol=0.01):
            raise SystemExit(f"{key} does not reproduce the published run; not writing figure data")
        tr = r.diagnostics["trace"]
        value = ops.unit_cost @ tr["on_hand"]
        frames.append(pd.DataFrame({"date": dates, "policy": key, "scope": "sku",
                                    "on_hand": tr["on_hand"][i], "lost": tr["lost"][i], "ordered": tr["ordered"][i],
                                    "demand": np.nan_to_num(p.Y[i, pr.start:pr.start + pr.test_days])}))
        frames.append(pd.DataFrame({"date": dates, "policy": key, "scope": "store",
                                    "on_hand": value, "lost": tr["lost"].sum(axis=0),
                                    "ordered": ops.unit_cost @ tr["ordered"],
                                    "demand": np.nan_to_num(p.Y[:, pr.start:pr.start + pr.test_days]).sum(axis=0)}))
    classes.to_csv(RESULTS / "m5_demand_classes.csv", index=False, float_format="%.6g")
    pd.concat(frames).to_csv(RESULTS / "m5_inventory_trace.csv", index=False, float_format="%.6g")
    print("wrote m5_demand_classes.csv and m5_inventory_trace.csv")


if __name__ == "__main__":
    main()
