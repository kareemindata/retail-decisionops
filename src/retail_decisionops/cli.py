"""Command-line entry points.

  rdo-prepare   build the processed M5 panel from raw files (configs/data/m5.yaml)
  rdo-demo      run the full pipeline end-to-end; on synthetic M5-format data by
                default (no download needed), or on the processed M5 panel with --m5
  rdo-sweep     budget sweep (configs/experiments/budget_sweep.yaml): joint vs separable
                ordering as the shared budget tightens; forecasts are cached and reused
  rdo-stores    replicate the main comparison on other M5 stores (same item rule, same configs)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

from retail_decisionops import __version__
from retail_decisionops.config import REPO_ROOT, config_hash, deep_merge, load_config
from retail_decisionops.data.censoring import CensoringConfig, decensor_panel
from retail_decisionops.data.m5 import load_m5, read_processed, write_processed
from retail_decisionops.data.synthetic import write_m5_like
from retail_decisionops.evaluation import metrics as M
from retail_decisionops.evaluation.backtest import rolling_forecasts
from retail_decisionops.features.build import Panel, make_panel
from retail_decisionops.forecasting.store import ForecastStore
from retail_decisionops.learning import dfl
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


@dataclass
class Prepared:
    """Everything the policies need that does not depend on the scenario."""
    df: pd.DataFrame
    panel: Panel
    start: int
    test_days: int
    review_days: int
    store: ForecastStore
    forecasts: pd.DataFrame
    forecast_wall_s: float
    fcfg: dict
    ocfg: dict
    val_periods: int = 0

    @property
    def val_start(self) -> int:
        return self.start - self.val_periods * self.review_days


def _panel_hash(p: Panel) -> str:
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(np.nan_to_num(p.Y, nan=-1.0)).tobytes())
    h.update("|".join(p.sku_ids).encode())
    h.update(str(p.dates[0]).encode() + str(p.dates[-1]).encode())
    return h.hexdigest()[:12]


def prepare(df: pd.DataFrame, test_periods: int, cache_dir: Path | None = None, val_periods: int = 0) -> Prepared:
    """Filter SKUs, then run (or load cached) rolling-origin forecasts.

    Forecasts cover `val_periods` review periods before the test window (training data for
    P6) and the `test_periods` of the test window.
    """
    fcfg = load_config("configs/forecasting/lightgbm.yaml")
    ocfg = load_config("configs/optimizer/stochastic.yaml")
    base = load_config("configs/scenarios/base.yaml")
    R = int(base["review"]["period_days"])
    test_days = test_periods * R

    p = make_panel(df)
    start = p.T - test_days
    first = start - val_periods * R
    keep = [s for s, day0 in zip(p.sku_ids, p.launch, strict=True) if day0 <= first - 2 * max(fcfg["rolling_windows"])]
    if len(keep) < p.n:
        df = df[df["sku_id"].isin(keep)]
        p = make_panel(df)
    origins = [first + k * R - 1 for k in range(val_periods + test_periods)]

    key = f"forecasts_{__version__}_{_panel_hash(p)}_{config_hash(fcfg)}_{val_periods}_{test_periods}.pkl"
    cache = cache_dir / key if cache_dir else None
    if cache and cache.exists():
        with open(cache, "rb") as fh:
            store, fc, t_fc = pickle.load(fh)
        print(f"loaded cached forecasts {cache.name}")
    else:
        t0 = time.perf_counter()
        store, fc = rolling_forecasts(p, fcfg, origins, retrain_every=int(fcfg["retrain_every_periods"]),
                                      train_stride=int(fcfg["train_origin_stride"]))
        t_fc = time.perf_counter() - t0
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            with open(cache, "wb") as fh:
                pickle.dump((store, fc, t_fc), fh)
    return Prepared(df, p, start, test_days, R, store, fc, t_fc, fcfg, ocfg, val_periods)


def _policies(pr: Prepared, lt: np.ndarray, which: list[str] | None, seed: int,
              models: dict | None = None) -> list:
    ocfg = pr.ocfg
    S = int(ocfg["n_scenarios"])
    solver = {"time_limit": float(ocfg["solver"]["time_limit_s"]),
              "mip_rel_gap": float(ocfg["solver"]["mip_rel_gap"]),
              "integer": bool(ocfg["integer_quantities"])}
    all_policies = {
        "P1": lambda: pol.MinMaxPolicy(),
        "P2": lambda: pol.BaseStockSSPolicy(),
        "P3": lambda: pol.PointNewsvendorPolicy(pr.store),
        "P4s": lambda: pol.SeparableQuantilePolicy(pr.store, n_scenarios=S, seed=seed),
        "P4": lambda: pol.SAAPolicy(pr.store, n_scenarios=S, seed=seed, **solver),
        "P4L": lambda: pol.LagrangianSAAPolicy(pr.store, n_scenarios=S, seed=seed, integer=solver["integer"]),
        "P5": lambda: pol.SAAPolicy(pr.store, n_scenarios=S, seed=seed,
                                    cvar_lambda=float(ocfg["cvar"]["lambda_risk_averse"]),
                                    cvar_alpha=float(ocfg["cvar"]["alpha"]), **solver),
        "P6": lambda: dfl.RecalibratedSAAPolicy(pr.store, models["P6"], "P6_dfl_recalibrated",
                                                n_scenarios=S, seed=seed, **solver),
        "P6p": lambda: dfl.RecalibratedSAAPolicy(pr.store, models["P6p"], "P6p_pinball_recalibrated",
                                                 n_scenarios=S, seed=seed, **solver),
        "REF": lambda: pol.HindsightPolicy(pr.panel.Y, lt),
    }
    default = [k for k in all_policies if (k not in ("P6", "P6p") or models) and k != "P4L"]
    return [all_policies[k]() for k in (which or default)]


def train_p6(pr: Prepared, ops, scen_cfg: dict, seed: int = 0) -> tuple[dict, dict]:
    """Fit P6 (decision loss) and P6p (pinball loss) on the validation window of this scenario."""
    if pr.val_periods <= 0:
        raise ValueError("P6 needs a validation window: prepare(..., val_periods > 0)")
    dcfg = load_config("configs/learning/dfl.yaml")
    val_days = pr.val_periods * pr.review_days
    lt_val = lead_time_table(ops, val_days, seed=int(scen_cfg["seed"]) + int(dcfg["seed_offset"]))
    t0 = time.perf_counter()
    epochs = dfl.build_epochs(pr.store, ops, pr.panel.Y, pr.val_start, val_days, lt_val,
                              int(pr.ocfg["n_scenarios"]), seed)
    econ = dfl.Economics.of(ops)
    kw = {"l2_grid": tuple(float(x) for x in dcfg["l2_grid"]), "holdout_frac": float(dcfg["holdout_frac"]),
          "maxiter": int(dcfg["maxiter"]), "confidence": float(dcfg["confidence"]), "seed": seed}
    models = {"P6": dfl.fit_selected(epochs, econ, loss="decision", **kw),
              "P6p": dfl.fit_selected(epochs, econ, loss="pinball", taus=pr.store.taus, **kw)}
    info = {k: {**m.as_dict(), "train_wall_s": round(time.perf_counter() - t0, 1)} for k, m in models.items()}
    return models, info


def simulate_scenario(pr: Prepared, scen_cfg: dict, name: str, which: list[str] | None = None,
                      seed: int = 0) -> tuple[list[dict], dict]:
    """Simulate the selected policies under one scenario with common random numbers."""
    ops, _, _ = build_operations(pr.df, scen_cfg, pr.panel.dates[pr.start - 1], pr.panel.sku_ids)
    lt = lead_time_table(ops, pr.test_days, seed=int(scen_cfg["seed"]))
    wants_p6 = pr.val_periods > 0 and (which is None or bool({"P6", "P6p"} & set(which)))
    models, p6_info = train_p6(pr, ops, scen_cfg, seed) if wants_p6 else (None, {})
    rows, sims = [], {}
    for policy in _policies(pr, lt, which, seed, models):
        t1 = time.perf_counter()
        identity = isinstance(policy, dfl.RecalibratedSAAPolicy) and not policy.model.theta.any()
        if identity and "P4_saa_milp" in sims:
            # theta = 0 leaves every scenario unchanged, so the trajectory is exactly P4's
            r = replace(sims["P4_saa_milp"], policy=policy.name)
        else:
            r = simulate(policy, ops, pr.panel.Y, pr.start, pr.test_days, lt)
        sims[r.policy] = r
        decisions = r.diagnostics["decisions"]
        diag = [d for d in decisions if "runtime_s" in d]
        pressure = [d["budget_pressure"] for d in decisions if "budget_pressure" in d]
        rows.append({"scenario": name, "policy": r.policy, **r.totals,
                     "conservation_ok": r.conservation_ok, **{f"viol_{k}": v for k, v in r.violations.items()},
                     "solver_mean_s": float(np.mean([d["runtime_s"] for d in diag])) if diag else None,
                     "solver_non_optimal": sum("ptimal" not in str(d["status"]) and d["status"] != "lagrangian"
                                               for d in diag),
                     "certified_gap_mean": float(np.mean([d["certified_gap"] for d in diag]))
                     if diag and "certified_gap" in diag[0] else None,
                     "budget_pressure_median": float(np.median(pressure)) if pressure else None,
                     "budget_binding_share": float(np.mean(np.array(pressure) > 1.0)) if pressure else None,
                     "sim_wall_s": time.perf_counter() - t1})
    sims["_p6_info"] = p6_info
    return rows, sims


def _compare(sims: dict, pairs, name: str, seed: int, **extra) -> list[dict]:
    out = []
    sims = {k: v for k, v in sims.items() if not k.startswith("_")}
    for a, b in pairs:
        if a in sims and b in sims:
            bs = M.paired_block_bootstrap(sims[a].per_period["cost"].to_numpy(),
                                          sims[b].per_period["cost"].to_numpy(), block=4, seed=seed)
            out.append({"scenario": name, **extra, "a": a, "b": b, **bs})
    return out


MAIN_PAIRS = [("P4_saa_milp", "P2_base_stock_ss"), ("P4_saa_milp", "P4s_separable_quantile"),
              ("P3_point_newsvendor", "P2_base_stock_ss"), ("P5_cvar_milp_l0.5", "P4_saa_milp"),
              ("P6_dfl_recalibrated", "P4_saa_milp"), ("P6_dfl_recalibrated", "P6p_pinball_recalibrated"),
              ("P6p_pinball_recalibrated", "P4_saa_milp"), ("P4L_lagrangian", "P4_saa_milp"),
              ("P4L_lagrangian", "P4s_separable_quantile"), ("P4L_lagrangian", "P2_base_stock_ss")]


def run_pipeline(df: pd.DataFrame, test_periods: int, scenario_names: list[str], label: str,
                 out_dir: Path, seed: int = 0, cache_dir: Path | None = None, val_periods: int = 0,
                 which: list[str] | None = None, extra_meta: dict | None = None) -> dict:
    pr = prepare(df, test_periods, cache_dir, val_periods)
    taus = list(pr.fcfg["quantiles"])
    test_fc = pr.forecasts[pr.forecasts["origin"] >= pr.start - 1]
    ftab = _forecast_table(test_fc, pr.panel, pr.start, taus)

    results, comparisons, p6 = [], [], {}
    for name in scenario_names:
        scen = load_config(f"configs/scenarios/{name}.yaml")
        rows, sims = simulate_scenario(pr, scen, name, which=which, seed=seed)
        results += rows
        comparisons += _compare(sims, MAIN_PAIRS, name, seed)
        if sims["_p6_info"]:
            p6[name] = sims["_p6_info"]

    res = pd.DataFrame(results)
    cmp_ = pd.DataFrame(comparisons)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {**_meta(pr, label, test_periods), "scenarios": scenario_names, "p6": p6,
            "store_ids": sorted(pr.df["store_id"].unique().tolist()), **(extra_meta or {}),
            "config_hashes": {**_core_hashes(pr),
                              **{n: config_hash(load_config(f"configs/scenarios/{n}.yaml")) for n in scenario_names}}}
    (out_dir / f"{label}.json").write_text(json.dumps({"meta": meta, "forecast": ftab.to_dict("records"),
                                                       "decisions": res.to_dict("records"),
                                                       "comparisons": cmp_.to_dict("records")},
                                                      indent=2, default=str), encoding="utf-8")
    _write_markdown(out_dir / f"{label}.md", meta, ftab, res, cmp_)
    return {"meta": meta, "forecast": ftab, "decisions": res, "comparisons": cmp_}


def _meta(pr: Prepared, label: str, test_periods: int) -> dict:
    p = pr.panel
    return {"version": __version__, "label": label, "n_sku": p.n, "test_periods": test_periods,
            "review_days": pr.review_days, "test_start": str(p.dates[pr.start].date()),
            "test_end": str(p.dates[-1].date()), "forecast_wall_s": round(pr.forecast_wall_s, 1),
            "validation_periods": pr.val_periods}


def _core_hashes(pr: Prepared) -> dict:
    return {"forecasting": config_hash(pr.fcfg), "optimizer": config_hash(pr.ocfg)}


def _sweep_level(task) -> tuple[str, list[dict], list[dict], dict, float]:
    """One budget level; module-level so it can run in a worker process."""
    pr, base, frac, sweep_cfg, pairs, seed = task
    scen = deep_merge(base, {"budget": {"fraction": frac},
                             "storage": {"capacity_fraction": float(sweep_cfg["capacity_fraction"])}})
    name = f"budget_{frac:g}"
    t0 = time.perf_counter()
    rows, sims = simulate_scenario(pr, scen, name, which=list(sweep_cfg["policies"]), seed=seed)
    for r in rows:
        r["budget_fraction"] = frac
    return name, rows, _compare(sims, pairs, name, seed, budget_fraction=frac), sims["_p6_info"], \
        time.perf_counter() - t0


def run_budget_sweep(df: pd.DataFrame, test_periods: int, sweep_cfg: dict, label: str, out_dir: Path,
                     seed: int = 0, cache_dir: Path | None = None, jobs: int = 1) -> dict:
    """Vary the per-period budget (capacity held fixed) and measure the value of joint optimization.

    The forecasts are computed once and shared by every budget level, so differences across
    levels come from the constraint alone. At each level the same lead-time table (common
    random numbers) is used for every policy. Levels are independent and seeded, so
    `jobs > 1` runs them in parallel processes.
    """
    wants_p6 = bool({"P6", "P6p"} & set(sweep_cfg["policies"]))
    val = int(load_config("configs/learning/dfl.yaml")["validation_periods"]) if wants_p6 else 0
    pr = prepare(df, test_periods, cache_dir, val)
    base = load_config(sweep_cfg["base_scenario"])
    pairs = [tuple(x) for x in sweep_cfg["comparisons"]]
    results, comparisons, p6 = [], [], {}
    tasks = [(pr, base, float(frac), sweep_cfg, pairs, seed) for frac in sweep_cfg["budget_fractions"]]
    if jobs > 1:
        with ProcessPoolExecutor(max_workers=min(jobs, len(tasks))) as ex:
            outputs = list(ex.map(_sweep_level, tasks))
    else:
        outputs = [_sweep_level(t) for t in tasks]
    for name, rows, cmps, info, wall in outputs:
        results += rows
        comparisons += cmps
        if info:
            p6[name] = info
        print(f"  {name}: {wall:.0f}s", flush=True)

    res = pd.DataFrame(results)
    cmp_ = pd.DataFrame(comparisons)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {**_meta(pr, label, test_periods), "sweep": sweep_cfg, "p6": p6,
            "config_hashes": {**_core_hashes(pr), "sweep": config_hash(sweep_cfg), "base": config_hash(base)}}
    (out_dir / f"{label}.json").write_text(json.dumps({"meta": meta, "decisions": res.to_dict("records"),
                                                       "comparisons": cmp_.to_dict("records")},
                                                      indent=2, default=str), encoding="utf-8")
    _write_sweep_markdown(out_dir / f"{label}.md", meta, res, cmp_)
    return {"meta": meta, "decisions": res, "comparisons": cmp_}


def _p6_lines(p6: dict) -> list[str]:
    if not p6:
        return []
    lines = ["## P6 training (validation window before the test period)", "",
             "Objective is the training loss relative to the identity transform (theta = 0, i.e. plain P4).", "",
             "L2 is chosen on the last third of the validation window. The model is kept only if its holdout",
             "gain over the identity is positive at 90% one-sided confidence (bootstrap over SKUs);",
             "otherwise it falls back to the identity, i.e. plain P4.", "",
             "| scenario | model | loss | selected L2 | identity fallback | objective start | objective end |",
             "|---|---|---|---:|---|---:|---:|"]
    for scen_name, models in p6.items():
        for key, m in models.items():
            lines.append(f"| {scen_name} | {key} | {m['loss']} | {m['l2']:g} | {m['identity']} | "
                         f"{m['objective_start']:.5f} | {m['objective_end']:.5f} |")
    return [*lines, ""]


def _write_sweep_markdown(path: Path, meta, res: pd.DataFrame, cmp_: pd.DataFrame) -> None:
    synthetic = "synthetic" in meta["label"]
    lines = [f"# {meta['label']}", ""]
    if synthetic:
        lines += ["> **SYNTHETIC SMOKE TEST: NOT RESEARCH RESULTS.**", ""]
    lines += [f"- version {meta['version']}, {meta['n_sku']} SKUs, {meta['test_periods']} review periods "
              f"of {meta['review_days']} days ({meta['test_start']} to {meta['test_end']})",
              f"- capacity fraction held at {meta['sweep']['capacity_fraction']}; "
              "budget pressure = unconstrained separable spend / budget (median over periods; >1 means binding)",
              f"- config hashes: `{meta['config_hashes']}`", "",
              "## Total cost by budget level", ""]
    piv = res.pivot_table(index="budget_fraction", columns="policy", values="total_cost").round(1)
    fill = res.pivot_table(index="budget_fraction", columns="policy", values="fill_rate").round(3)
    pres = res.dropna(subset=["budget_pressure_median"]).groupby("budget_fraction")[
        ["budget_pressure_median", "budget_binding_share"]].first().round(3)
    md = _has_tabulate()
    lines += [piv.to_markdown() if md else piv.to_string(), "", "## Fill rate by budget level", "",
              fill.to_markdown() if md else fill.to_string(), "", "## Budget pressure", "",
              pres.to_markdown() if md else pres.to_string(), "",
              "## Paired comparisons (moving-block bootstrap, 95% CI of mean per-period cost a - b)", ""]
    c = cmp_.round(3)
    lines += [c.to_markdown(index=False) if md else c.to_string(index=False), "", *_p6_lines(meta.get("p6", {})),
              "## Integrity", "",
              f"- conservation_ok for all runs: {bool(res['conservation_ok'].all())}",
              f"- budget violations: {int(res['viol_budget'].sum())}, "
              f"capacity violations: {int(res['viol_capacity'].sum())}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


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
    lines += [c.to_markdown(index=False) if _has_tabulate() else c.to_string(index=False), "",
              *_p6_lines(meta.get("p6", {}))]
    path.write_text("\n".join(lines), encoding="utf-8")


def _has_tabulate() -> bool:
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


def _load_panel(use_m5: bool, items: int, days: int) -> tuple[pd.DataFrame, str, Path]:
    """Return (daily_demand panel, label prefix, forecast cache dir)."""
    if use_m5:
        cfg = load_config("configs/data/m5.yaml")
        return read_processed(cfg), "m5", REPO_ROOT / cfg["processed_dir"] / "forecast_cache"
    raw = REPO_ROOT / "data/raw/synthetic"
    write_m5_like(raw, n_items=items, n_days=days, seed=0)
    processed = REPO_ROOT / "data/processed/synthetic"
    cfg = {"raw_dir": str(raw), "processed_dir": str(processed),
           "files": {"sales": "sales_train_evaluation.csv", "calendar": "calendar.csv",
                     "prices": "sell_prices.csv"}, "subset": {}, "trim_leading_zeros": True}
    return load_m5(cfg), "smoke_test_synthetic", processed / "forecast_cache"


def _common_args(ap: argparse.ArgumentParser) -> None:
    ap.add_argument("--m5", action="store_true", help="use the processed M5 panel instead of synthetic data")
    ap.add_argument("--items", type=int, default=24, help="synthetic only")
    ap.add_argument("--days", type=int, default=730, help="synthetic only")
    ap.add_argument("--test-periods", type=int, default=26)
    ap.add_argument("--out", default="docs/results")
    ap.add_argument("--no-cache", action="store_true", help="recompute forecasts even if cached")


def demo_main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Run the end-to-end pipeline")
    _common_args(ap)
    ap.add_argument("--scenarios", default="base,constrained,disrupted")
    ap.add_argument("--with-p6", action="store_true", help="train and evaluate P6/P6p (adds a validation window)")
    ap.add_argument("--policies", default=None, help="comma-separated subset, e.g. P1,P2,P3,P4s,P4,REF")
    ap.add_argument("--decensor", action="store_true",
                    help="replace likely stockout days with imputed demand (data/censoring.py) before everything")
    ap.add_argument("--alpha", type=float, default=CensoringConfig.alpha, help="stockout test level for --decensor")
    a = ap.parse_args(argv)
    df, prefix, cache = _load_panel(a.m5, a.items, a.days)
    label = "m5_run" if a.m5 else prefix
    extra = None
    if a.decensor:
        df, stats = decensor_panel(df, CensoringConfig(alpha=a.alpha))
        df = df.drop(columns="stockout_flag")
        label += "_decensored" if a.alpha == CensoringConfig.alpha else f"_decensored_a{a.alpha:g}"
        extra = {"censoring": stats}
        print(f"de-censored: {stats['flagged_share']:.1%} of SKU-days flagged, "
              f"{stats['demand_added_share']:.1%} demand added")
    val = int(load_config("configs/learning/dfl.yaml")["validation_periods"]) if a.with_p6 else 0
    out = run_pipeline(df, a.test_periods, a.scenarios.split(","), label, REPO_ROOT / a.out,
                       cache_dir=None if a.no_cache else cache, val_periods=val,
                       which=a.policies.split(",") if a.policies else None, extra_meta=extra)
    pd.set_option("display.width", 200)
    print(out["decisions"][["scenario", "policy", "total_cost", "fill_rate", "conservation_ok",
                            "viol_budget", "viol_capacity"]].round(3).to_string(index=False))
    print(f"\nwrote {REPO_ROOT / a.out / (label + '.md')}")
    return 0


def sweep_main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Budget sweep: value of joint optimization as the budget tightens")
    _common_args(ap)
    ap.add_argument("--config", default="configs/experiments/budget_sweep.yaml")
    ap.add_argument("--budgets", default=None, help="comma-separated override, e.g. 0.6,0.8,1.0")
    ap.add_argument("--jobs", type=int, default=1, help="budget levels run in parallel processes")
    a = ap.parse_args(argv)
    sweep_cfg = load_config(a.config)
    if a.budgets:
        sweep_cfg["budget_fractions"] = [float(x) for x in a.budgets.split(",")]
    df, prefix, cache = _load_panel(a.m5, a.items, a.days)
    label = f"{prefix}_budget_sweep"
    out = run_budget_sweep(df, a.test_periods, sweep_cfg, label, REPO_ROOT / a.out,
                           cache_dir=None if a.no_cache else cache, jobs=a.jobs)
    pd.set_option("display.width", 200)
    print(out["decisions"].pivot_table(index="budget_fraction", columns="policy", values="total_cost").round(1))
    print(f"\nwrote {REPO_ROOT / a.out / (label + '.md')}")
    return 0


ALL_STORES = ["CA_1", "CA_2", "CA_3", "CA_4", "TX_1", "TX_2", "TX_3", "WI_1", "WI_2", "WI_3"]


def store_config(store: str) -> dict:
    """configs/data/m5.yaml with the store swapped; same item rule and window."""
    cfg = load_config("configs/data/m5.yaml")
    cfg = deep_merge(cfg, {"subset": {"store_ids": [store]}})
    if store != "CA_1":
        cfg["processed_dir"] = f"{cfg['processed_dir']}/stores/{store}"
    return cfg


def _store_task(task) -> tuple[str, float]:
    store, test_periods, scenarios, which, out_dir = task
    cfg = store_config(store)
    t0 = time.perf_counter()
    run_pipeline(read_processed(cfg), test_periods, scenarios, f"m5_store_{store}", out_dir,
                 cache_dir=REPO_ROOT / cfg["processed_dir"] / "forecast_cache", which=which)
    return store, time.perf_counter() - t0


def stores_main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Replicate the main M5 comparison on other stores")
    ap.add_argument("--stores", default=",".join(s for s in ALL_STORES if s != "CA_1"))
    ap.add_argument("--scenarios", default="base,constrained,disrupted")
    ap.add_argument("--policies", default="P1,P2,P3,P4s,P4,REF")
    ap.add_argument("--test-periods", type=int, default=26)
    ap.add_argument("--out", default="docs/results/stores")
    ap.add_argument("--jobs", type=int, default=1, help="stores run in parallel processes")
    ap.add_argument("--threads", type=int, default=4, help="LightGBM threads per process")
    a = ap.parse_args(argv)
    stores = a.stores.split(",")
    unknown = set(stores) - set(ALL_STORES)
    if unknown:
        ap.error(f"unknown stores: {sorted(unknown)}")
    for store in stores:  # build missing panels first, one at a time (the raw files are large)
        cfg = store_config(store)
        if not (REPO_ROOT / cfg["processed_dir"] / "daily_demand.csv.gz").exists():
            path = write_processed(load_m5(cfg), cfg)
            print(f"prepared {store}: {path}", flush=True)
    out_dir = REPO_ROOT / a.out
    os.environ["OMP_NUM_THREADS"] = str(a.threads)  # inherited by the worker processes
    tasks = [(s, a.test_periods, a.scenarios.split(","), a.policies.split(","), out_dir) for s in stores]
    if a.jobs > 1:
        with ProcessPoolExecutor(max_workers=min(a.jobs, len(tasks))) as ex:
            for store, wall in ex.map(_store_task, tasks):
                print(f"  {store}: {wall / 60:.1f} min", flush=True)
    else:
        for t in tasks:
            store, wall = _store_task(t)
            print(f"  {store}: {wall / 60:.1f} min", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(demo_main())
