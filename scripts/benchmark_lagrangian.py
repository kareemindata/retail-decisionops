"""Benchmark the Lagrangian decomposition against the MILP on the decisions P4 actually faces.

    python scripts/benchmark_lagrangian.py --scenarios base,constrained
    python scripts/benchmark_lagrangian.py --items 1000 --epochs 6 --follow lag --milp-time-limit 120

At every review day the same SAA problem (same scenarios, same inventory state) is solved
twice: by `stochastic.solve` (HiGHS MILP) and by `lagrangian.solve_lagrangian`. Recorded per
decision: each method's expected cost of its own plan, run time, the MILP's proven bound
(from HiGHS's reported gap) and the decomposition's certified gap.

--follow milp keeps the state trajectory identical to P4 (the comparison is on P4's own
decisions). --follow lag drives the simulation with the decomposition, which is needed at
sizes where the MILP does not finish.

With --items N other than 200, the store's top-N items by volume are prepared under
data/processed/m5/scale/ (same rule and window as the main study).

Writes docs/results/lagrangian/decisions_<label>.csv and appends a summary to the console.
"""

from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

from retail_decisionops.cli import prepare
from retail_decisionops.config import REPO_ROOT, deep_merge, load_config
from retail_decisionops.data.m5 import load_m5, read_processed, write_processed
from retail_decisionops.optimization import stochastic
from retail_decisionops.optimization.lagrangian import solve_lagrangian
from retail_decisionops.simulation.policies import SAAPolicy
from retail_decisionops.simulation.simulator import lead_time_table, simulate
from retail_decisionops.uncertainty.operational import build_operations

OUT = REPO_ROOT / "docs" / "results" / "lagrangian"


class PairedPolicy(SAAPolicy):
    """Solves each review's problem with both methods; acts on one of them."""

    def __init__(self, store, n_scenarios, seed, time_limit, mip_rel_gap, follow, scenario):
        super().__init__(store, n_scenarios=n_scenarios, seed=seed, time_limit=time_limit, mip_rel_gap=mip_rel_gap)
        self.name = f"paired_follow_{follow}"
        self.follow, self.scenario, self.records = follow, scenario, []

    def decide(self, ctx):
        pr = self.problem(ctx)
        m = stochastic.solve(pr, time_limit=self.time_limit, mip_rel_gap=self.mip_rel_gap)
        lag = solve_lagrangian(pr)
        milp_ok = np.isfinite(m.objective)
        self.records.append({
            "scenario": self.scenario, "day": ctx.day, "n_items": pr.D.shape[1], "n_scenarios": pr.D.shape[0],
            "milp_status": m.status, "milp_cost": m.expected_cost if milp_ok else np.nan,
            "milp_bound": m.objective * (1 - (m.mip_gap or 0.0)) if milp_ok else np.nan,
            "milp_gap": m.mip_gap if milp_ok else np.nan, "milp_s": m.runtime_s,
            "lag_cost": lag.expected_cost, "lag_bound": lag.expected_cost * (1 - lag.mip_gap),
            "lag_gap": lag.mip_gap, "lag_s": lag.runtime_s,
            "budget_spend_milp": m.spend, "budget_spend_lag": lag.spend, "budget": pr.budget})
        self.last_diag = {"day": ctx.day, "status": "paired"}
        if self.follow == "lag" or not milp_ok:
            return lag.q
        return m.q


def _panel(items: int) -> pd.DataFrame:
    cfg = load_config("configs/data/m5.yaml")
    if items == int(cfg["subset"]["max_items"]):
        return read_processed(cfg), REPO_ROOT / cfg["processed_dir"] / "forecast_cache"
    cfg = deep_merge(cfg, {"subset": {"max_items": items}})
    cfg["processed_dir"] = f"{cfg['processed_dir']}/scale/CA_1_top{items}"
    path = REPO_ROOT / cfg["processed_dir"] / "daily_demand.csv.gz"
    if not path.exists():
        write_processed(load_m5(cfg), cfg)
    return read_processed(cfg), REPO_ROOT / cfg["processed_dir"] / "forecast_cache"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=int, default=200)
    ap.add_argument("--scenarios", default="base,constrained")
    ap.add_argument("--epochs", type=int, default=26, help="review periods to benchmark (from the test start)")
    ap.add_argument("--follow", choices=["milp", "lag"], default="milp")
    ap.add_argument("--milp-time-limit", type=float, default=None, help="default: configs/optimizer")
    ap.add_argument("--test-periods", type=int, default=26)
    a = ap.parse_args(argv)

    df, cache = _panel(a.items)
    pr = prepare(df, a.test_periods, cache)
    ocfg = pr.ocfg
    tl = a.milp_time_limit or float(ocfg["solver"]["time_limit_s"])
    rows = []
    for name in a.scenarios.split(","):
        scen = load_config(f"configs/scenarios/{name}.yaml")
        ops, _, _ = build_operations(pr.df, scen, pr.panel.dates[pr.start - 1], pr.panel.sku_ids)
        lt = lead_time_table(ops, pr.test_days, seed=int(scen["seed"]))
        policy = PairedPolicy(pr.store, int(ocfg["n_scenarios"]), 0, tl, float(ocfg["solver"]["mip_rel_gap"]),
                              a.follow, name)
        t0 = time.perf_counter()
        r = simulate(policy, ops, pr.panel.Y, pr.start, a.epochs * pr.review_days, lt)
        print(f"{name}: {len(policy.records)} decisions in {time.perf_counter() - t0:.0f}s, "
              f"total cost {r.totals['total_cost']:.1f}", flush=True)
        rows += policy.records

    d = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    label = f"n{a.items}_follow_{a.follow}"
    d.to_csv(OUT / f"decisions_{label}.csv", index=False)
    d["cost_ratio"] = d.lag_cost / d.milp_cost
    d["speedup"] = d.milp_s / d.lag_s
    print(d.groupby("scenario")[["cost_ratio", "lag_gap", "milp_gap", "milp_s", "lag_s", "speedup"]]
          .median().round(4).to_string())
    print(f"wrote {OUT / f'decisions_{label}.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
