"""Command-line entry points.

  rdo-prepare   build the processed M5 panel from raw files (configs/data/m5.yaml)
  rdo-demo      run the full pipeline end-to-end; on synthetic M5-format data by
                default (no download needed), or on the processed M5 panel with --m5
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from retail_decisionops import __version__
from retail_decisionops.config import REPO_ROOT, config_hash, load_config
from retail_decisionops.data.m5 import load_m5, read_processed, write_processed
from retail_decisionops.data.synthetic import write_m5_like
from retail_decisionops.evaluation import metrics as M
from retail_decisionops.evaluation.backtest import rolling_forecasts
from retail_decisionops.features.build import make_panel
from retail_decisionops.simulation import policies as pol
from retail_decisionops.simulation.simulator import lead_time_table, simulate
from retail_decisionops.uncertainty.operational import build_operations

DOWNLOAD_HELP = """\
M5 raw files not found in {raw}.
Download them from the official M5 Forecasting - Accuracy competition page on Kaggle
(accept the competition rules first), then place these files in {raw}:
  sales_train_evaluation.csv, calendar.csv, sell_prices.csv
With the Kaggle CLI configured:  kaggle competitions download -c m5-forecasting-accuracy
"""


def prepare_main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the processed M5 daily_demand panel")
    ap.add_argument("--config", default="configs/data/m5.yaml")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    raw = REPO_ROOT / cfg["raw_dir"]
    if not all((raw / f).exists() for f in cfg["files"].values()):
        print(DOWNLOAD_HELP.format(raw=raw))
        return 2
    df = load_m5(cfg)
    path = write_processed(df, cfg)
    print(f"wrote {path}  rows={len(df):,}  skus={df['sku_id'].nunique()}")
    return 0


def _forecast_table(fc: pd.DataFrame, p, start: int, taus) -> pd.DataFrame:
    fc = fc.dropna(subset=["y"])
    classes = M.classify_demand(p.Y[:, :start])
    point_models = ["seasonal_naive", "moving_avg_28", "croston", "sba", "lgbm_point", "lgbm_q0.5"]
    out = []
    for h, g in fc.groupby("h"):
        scale = M.mase_scale(p.Y[:, :start], int(h))
        for cls in ["all"] + sorted(set(classes)):
            gg = g if cls == "all" else g[classes[g["sku_idx"].to_numpy()] == cls]
            if gg.empty:
                continue
            for m in point_models:
                out.append({"h": h, "class": cls, "model": m, "n": len(gg), "MAE": M.mae(gg["y"], gg[m]),
                            "WAPE": M.wape(gg["y"], gg[m]), "MASE": M.mase(gg["y"], gg[m], gg["sku_idx"], scale)})
            for fam in ("emp", "lgbm"):
                Q = gg[[f"{fam}_q{t:g}" for t in taus]].to_numpy()
                out.append({"h": h, "class": cls, "model": f"{fam}_quantiles", "n": len(gg),
                            "pinball": M.pinball(gg["y"], Q, taus),
                            "coverage_80": M.coverage(gg["y"], gg[f"{fam}_q0.1"], gg[f"{fam}_q0.9"])})
    return pd.DataFrame(out)


def run_pipeline(df: pd.DataFrame, test_periods: int, scenario_names: list[str], label: str,
                 out_dir: Path, seed: int = 0) -> dict:
    fcfg = load_config("configs/forecasting/lightgbm.yaml")
    ocfg = load_config("configs/optimizer/stochastic.yaml")
    base = load_config("configs/scenarios/base.yaml")
    R = int(base["review"]["period_days"])
    test_days = test_periods * R

    p = make_panel(df)
    start = p.T - test_days
    keep = [s for s, day0 in zip(p.sku_ids, p.launch, strict=True) if day0 <= start - 2 * max(fcfg["rolling_windows"])]
    if len(keep) < p.n:
        df = df[df["sku_id"].isin(keep)]
        p = make_panel(df)
    origins = [start + k * R - 1 for k in range(test_periods)]
    t0 = time.perf_counter()
    store, fc = rolling_forecasts(p, fcfg, origins, retrain_every=int(fcfg["retrain_every_periods"]),
                                  train_stride=int(fcfg["train_origin_stride"]))
    t_fc = time.perf_counter() - t0
    taus = list(fcfg["quantiles"])
    ftab = _forecast_table(fc, p, start, taus)

    results, comparisons = [], []
    for name in scenario_names:
        scen = load_config(f"configs/scenarios/{name}.yaml")
        ops, products, suppliers = build_operations(df, scen, p.dates[start - 1], p.sku_ids)
        lt = lead_time_table(ops, test_days, seed=int(scen["seed"]))
        S = int(ocfg["n_scenarios"])
        solver = {"time_limit": float(ocfg["solver"]["time_limit_s"]),
                  "mip_rel_gap": float(ocfg["solver"]["mip_rel_gap"]),
                  "integer": bool(ocfg["integer_quantities"])}
        policies = [
            pol.MinMaxPolicy(), pol.BaseStockSSPolicy(), pol.PointNewsvendorPolicy(store),
            pol.SeparableQuantilePolicy(store, n_scenarios=S, seed=seed),
            pol.SAAPolicy(store, n_scenarios=S, seed=seed, **solver),
            pol.SAAPolicy(store, n_scenarios=S, seed=seed, cvar_lambda=float(ocfg["cvar"]["lambda_risk_averse"]),
                          cvar_alpha=float(ocfg["cvar"]["alpha"]), **solver),
            pol.HindsightPolicy(p.Y, lt),
        ]
        sims = {}
        for policy in policies:
            t1 = time.perf_counter()
            r = simulate(policy, ops, p.Y, start, test_days, lt)
            sims[r.policy] = r
            diag = [d for d in r.diagnostics["decisions"] if "runtime_s" in d]
            results.append({"scenario": name, "policy": r.policy, **r.totals,
                            "conservation_ok": r.conservation_ok, **{f"viol_{k}": v for k, v in r.violations.items()},
                            "solver_mean_s": float(np.mean([d["runtime_s"] for d in diag])) if diag else None,
                            "solver_non_optimal": sum("ptimal" not in str(d["status"]) for d in diag),
                            "sim_wall_s": time.perf_counter() - t1})
        for a, b in [("P4_saa_milp", "P2_base_stock_ss"), ("P4_saa_milp", "P4s_separable_quantile"),
                     ("P3_point_newsvendor", "P2_base_stock_ss"), ("P5_cvar_milp_l0.5", "P4_saa_milp")]:
            bs = M.paired_block_bootstrap(sims[a].per_period["cost"].to_numpy(),
                                          sims[b].per_period["cost"].to_numpy(), block=4, seed=seed)
            comparisons.append({"scenario": name, "a": a, "b": b, **bs})

    res = pd.DataFrame(results)
    cmp_ = pd.DataFrame(comparisons)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {"version": __version__, "label": label, "n_sku": p.n, "test_periods": test_periods,
            "review_days": R, "test_start": str(p.dates[start].date()), "test_end": str(p.dates[-1].date()),
            "forecast_wall_s": round(t_fc, 1), "scenarios": scenario_names,
            "config_hashes": {"forecasting": config_hash(fcfg), "optimizer": config_hash(ocfg),
                              **{n: config_hash(load_config(f"configs/scenarios/{n}.yaml")) for n in scenario_names}}}
    (out_dir / f"{label}.json").write_text(json.dumps({"meta": meta, "forecast": ftab.to_dict("records"),
                                                       "decisions": res.to_dict("records"),
                                                       "comparisons": cmp_.to_dict("records")},
                                                      indent=2, default=str), encoding="utf-8")
    _write_markdown(out_dir / f"{label}.md", meta, ftab, res, cmp_)
    return {"meta": meta, "forecast": ftab, "decisions": res, "comparisons": cmp_}


def _write_markdown(path: Path, meta, ftab, res, cmp_) -> None:
    synthetic = "synthetic" in meta["label"]
    lines = [f"# {meta['label']}", ""]
    if synthetic:
        lines += ["> **SYNTHETIC SMOKE TEST: NOT RESEARCH RESULTS.** Demand is generated by",
                  "> `data/synthetic.py`; numbers only show that the pipeline runs end to end.", ""]
    lines += [f"- version {meta['version']}, {meta['n_sku']} SKUs, {meta['test_periods']} review periods "
              f"of {meta['review_days']} days ({meta['test_start']} to {meta['test_end']})",
              f"- config hashes: `{meta['config_hashes']}`", "",
              "## Forecast quality (all SKUs)", ""]
    f_all = ftab[ftab["class"] == "all"].round(3)
    lines += [f_all.to_markdown(index=False) if _has_tabulate() else f_all.to_string(index=False), "",
              "## Decision quality (simulated on held-out demand)", ""]
    cols = ["scenario", "policy", "total_cost", "holding_cost", "shortage_cost", "fixed_cost", "fill_rate",
            "cycle_service_level", "order_lines_per_sku_period", "conservation_ok", "viol_budget",
            "viol_capacity", "solver_mean_s", "solver_non_optimal"]
    r = res[cols].round(3)
    lines += [r.to_markdown(index=False) if _has_tabulate() else r.to_string(index=False), "",
              "## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)", ""]
    c = cmp_.round(3)
    lines += [c.to_markdown(index=False) if _has_tabulate() else c.to_string(index=False), ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def _has_tabulate() -> bool:
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


def demo_main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Run the end-to-end pipeline")
    ap.add_argument("--m5", action="store_true", help="use the processed M5 panel instead of synthetic data")
    ap.add_argument("--items", type=int, default=24)
    ap.add_argument("--days", type=int, default=730)
    ap.add_argument("--test-periods", type=int, default=26)
    ap.add_argument("--scenarios", default="base,constrained,disrupted")
    ap.add_argument("--out", default="docs/results")
    a = ap.parse_args(argv)
    if a.m5:
        cfg = load_config("configs/data/m5.yaml")
        df = read_processed(cfg)
        label = "m5_run"
    else:
        raw = REPO_ROOT / "data/raw/synthetic"
        write_m5_like(raw, n_items=a.items, n_days=a.days, seed=0)
        cfg = {"raw_dir": str(raw), "processed_dir": str(REPO_ROOT / "data/processed/synthetic"),
               "files": {"sales": "sales_train_evaluation.csv", "calendar": "calendar.csv",
                         "prices": "sell_prices.csv"}, "subset": {}, "trim_leading_zeros": True}
        df = load_m5(cfg)
        label = "smoke_test_synthetic"
    out = run_pipeline(df, a.test_periods, a.scenarios.split(","), label, REPO_ROOT / a.out)
    pd.set_option("display.width", 200)
    print(out["decisions"][["scenario", "policy", "total_cost", "fill_rate", "conservation_ok",
                            "viol_budget", "viol_capacity"]].round(3).to_string(index=False))
    print(f"\nwrote {REPO_ROOT / a.out / (label + '.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(demo_main())
