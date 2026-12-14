"""Render the README figures (light and dark variants) from committed results.

    python scripts/make_figures.py            # figures 1-3 from docs/results/*.json
    python scripts/make_figures.py --fan      # also figure 4 (needs local M5 data + forecast cache)

Outputs PNGs to docs/figures/. Colors: validated categorical slots (blue, orange,
aqua) plus a neutral gray for de-emphasized series; every series is direct-labeled.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "results"
OUT = ROOT / "docs" / "figures"

THEMES = {
    "light": {"surface": "#ffffff", "ink": "#191919", "ink2": "#666666", "grid": "#e7e7e7",
              "axis": "#c2c2c2", "blue": "#257de0", "orange": "#f47230", "aqua": "#00b894",
              "gray": "#b0b0b0", "band1": "#cce3fd", "band2": "#84b9f3"},
    "dark": {"surface": "#0d1117", "ink": "#efefef", "ink2": "#9c9c9c", "grid": "#262c36",
             "axis": "#474747", "blue": "#338ced", "orange": "#e76624", "aqua": "#00a888",
             "gray": "#5c6370", "band1": "#0f3a6e", "band2": "#1b64be"},
}
FONT = ["Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"]
WIDTH = 9.0
DPI = 200


def _style(t: dict) -> None:
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": FONT, "font.size": 10,
        "figure.facecolor": t["surface"], "axes.facecolor": t["surface"], "savefig.facecolor": t["surface"],
        "axes.edgecolor": t["axis"], "axes.labelcolor": t["ink2"], "axes.titlecolor": t["ink"],
        "xtick.color": t["ink2"], "ytick.color": t["ink2"], "text.color": t["ink"],
        "axes.grid": True, "grid.color": t["grid"], "grid.linewidth": 0.8, "grid.linestyle": "-",
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0,
        "legend.frameon": False,
    })


def _header(fig, title: str, subtitle: str, t: dict) -> None:
    fig.text(0.012, 0.975, title, ha="left", va="top", fontsize=13.5, fontweight="bold", color=t["ink"])
    fig.text(0.012, 0.915, subtitle, ha="left", va="top", fontsize=9.5, color=t["ink2"])


def _save(fig, name: str, mode: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}_{mode}.png"
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


# --------------------------------------------------------------------------- figure 1

def fig_coupling(sweep: dict, t: dict, mode: str) -> Path:
    d = pd.DataFrame(sweep["decisions"])
    c = pd.DataFrame(sweep["comparisons"])
    g = c[(c.a == "P4_saa_milp") & (c.b == "P4s_separable_quantile")].sort_values("budget_fraction")
    pres = d.dropna(subset=["budget_pressure_median"]).groupby("budget_fraction").budget_pressure_median.first()
    fr = g.budget_fraction.to_numpy()
    save, lo, hi = -g.mean_diff.to_numpy(), -g.ci_high.to_numpy(), -g.ci_low.to_numpy()
    slack = save[-1]
    x = np.arange(len(fr))

    fig, ax = plt.subplots(figsize=(WIDTH, 4.9))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.80, bottom=0.19)
    _header(fig, "Weekly cost saved by joint optimization over per-SKU ordering, by budget level",
            "P4 (joint stochastic MILP) minus P4s (per-SKU critical fractile), same scenarios. "
            "M5 store CA_1, 200 SKUs, 26 held-out weeks.", t)
    ax.fill_between(x, lo, hi, color=t["band1"], lw=0, zorder=1)
    ax.axhline(slack, color=t["ink2"], lw=1.0, zorder=2)
    ax.fill_between(x, slack, save, where=save > slack + 1, color=t["blue"], alpha=0.12, lw=0, zorder=1,
                    interpolate=True)
    ax.plot(x, save, color=t["blue"], lw=2, zorder=3)
    ax.scatter(x, save, s=46, color=t["blue"], edgecolor=t["surface"], linewidth=2, zorder=4)

    ax.text(len(x) - 1, slack + 22, f"Lot-sizing gain alone (slack budget): {slack:.0f}/week",
            ha="right", va="bottom", fontsize=9, color=t["ink2"])
    ax.text(0.12, slack + 110, f"+{save[0] - slack:.0f}/week from allocating\nthe shared budget jointly",
            fontsize=9.5, color=t["ink"], va="center")
    ax.text(0.08, save[0] + 30, f"{save[0]:.0f}", fontsize=9.5, color=t["ink"], fontweight="bold", va="bottom")
    ax.text(2.12, hi[2] + 25, "95% CI (block bootstrap)", fontsize=8.5, color=t["ink2"], va="bottom")

    ax.set_xticks(x, [f"{f:.0%}\n×{pres[f]:.1f}" for f in fr])
    ax.set_xlim(-0.3, len(x) - 0.7)
    ax.set_ylim(0, max(hi) * 1.12)
    ax.set_ylabel("Cost saved per week")
    ax.text(-0.075, -0.115, "Budget\npressure", transform=ax.transAxes, fontsize=8.5, color=t["ink2"],
            ha="left", va="top")
    fig.text(0.012, 0.02, "Budget pressure = spend of the unconstrained per-SKU plan / budget "
             "(median over weeks); above 1 the budget binds.", fontsize=8.5, color=t["ink2"])
    return _save(fig, "fig1_coupling_value", mode)


# --------------------------------------------------------------------------- figure 2

POLICY_LABELS = {
    "P2_base_stock_ss": "P2  Base stock + safety stock",
    "P3_point_newsvendor": "P3  Point forecast + newsvendor",
    "P4s_separable_quantile": "P4s Per-SKU quantile",
    "P4_saa_milp": "P4  Joint stochastic MILP",
}
SCENARIOS = {"base": "Reference budget", "constrained": "Budget and storage at 60%",
             "disrupted": "Supplier disruptions"}


def fig_policies(run: dict, t: dict, mode: str) -> Path:
    d = pd.DataFrame(run["decisions"])
    order = list(POLICY_LABELS)
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 3.9), sharey=True)
    fig.subplots_adjust(left=0.27, right=0.985, top=0.74, bottom=0.12, wspace=0.12)
    _header(fig, "Total cost over 26 test weeks, by policy and scenario",
            "Same demand, lead-time draws and constraints for every policy. Thousands of cost units; "
            "zero constraint violations in every run.", t)
    y = np.arange(len(order))[::-1]
    for ax, (key, title) in zip(axes, SCENARIOS.items(), strict=True):
        s = d[d.scenario == key].set_index("policy").loc[order, "total_cost"] / 1000
        colors = [t["blue"] if p == "P4_saa_milp" else t["gray"] for p in order]
        ax.barh(y, s.to_numpy(), height=0.62, color=colors, edgecolor=t["surface"], linewidth=2, zorder=2)
        p4, p2 = s["P4_saa_milp"], s["P2_base_stock_ss"]
        ax.text(p4 + s.max() * 0.03, y[order.index("P4_saa_milp")], f"{p4:.1f}k  ({p4 / p2 - 1:+.0%} vs P2)",
                va="center", fontsize=9, color=t["ink"], fontweight="bold")
        for p in order[:-1]:
            ax.text(s[p] + s.max() * 0.03, y[order.index(p)], f"{s[p]:.1f}k", va="center", fontsize=8.5,
                    color=t["ink2"])
        ax.set_title(title, fontsize=10.5, loc="left", pad=8)
        ax.set_xlim(0, s.max() * 1.55)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="x", labelsize=8.5)
    axes[0].set_yticks(y, [POLICY_LABELS[p] for p in order], fontsize=9.5)
    for lab in axes[0].get_yticklabels():
        lab.set_color(t["ink"])
    return _save(fig, "fig2_policy_costs", mode)


# --------------------------------------------------------------------------- figure 3

def fig_accuracy_vs_decisions(run: dict, sweep: dict, t: dict, mode: str) -> Path:
    f = pd.DataFrame(run["forecast"])
    f = f[f["class"] == "all"]
    d = pd.DataFrame(sweep["decisions"])
    piv = d.pivot_table(index="budget_fraction", columns="policy", values="total_cost")
    rel = (piv.div(piv["P2_base_stock_ss"], axis=0) - 1) * 100

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(WIDTH, 4.3), gridspec_kw={"width_ratios": [1, 1.25]})
    fig.subplots_adjust(left=0.07, right=0.88, top=0.76, bottom=0.15, wspace=0.32)
    _header(fig, "Forecast accuracy and decision cost, side by side",
            "Left: forecast error on the test weeks (MASE, lower is better). "
            "Right: total cost relative to base stock P2 (lower is better).", t)

    models = [("seasonal_naive", "Seasonal naive", t["gray"]), ("moving_avg_28", "28-day average", t["gray"]),
              ("lgbm_q0.5", "LightGBM (median)", t["blue"])]
    for m, label, col in models:
        s = f[f.model == m].sort_values("h")
        a1.plot(s.h, s.MASE, color=col, lw=2, marker="o", ms=6, mec=t["surface"], mew=1.5)
        if col == t["blue"]:
            a1.text(29.2, s.MASE.iloc[-1], label, va="center", fontsize=8.5, color=t["ink"])
        else:  # the baselines meet at h=28, so label them where they start, above or below the line
            above = m == "seasonal_naive"
            a1.text(7.6, s.MASE.iloc[0] + (0.006 if above else -0.006), label, fontsize=8.5,
                    color=t["ink2"], va="bottom" if above else "top")
    a1.set_xticks([7, 14, 21, 28], ["7", "14", "21", "28"])
    a1.set_xlabel("Forecast horizon (days)")
    a1.set_xlim(5, 39)
    a1.set_ylim(0.78, 0.94)
    a1.set_title("Forecast error", fontsize=10.5, loc="left", pad=8)

    x = rel.index.to_numpy()
    a2.axhline(0, color=t["ink2"], lw=1)
    a2.text(x[-1] + 0.06, 1.5, "P2 base stock", fontsize=8.5, color=t["ink2"], va="bottom")
    for col_name, label, col in [("P3_point_newsvendor", "P3 point forecast", t["orange"]),
                                 ("P4_saa_milp", "P4 joint stochastic", t["blue"])]:
        a2.plot(x, rel[col_name], color=col, lw=2, marker="o", ms=6, mec=t["surface"], mew=1.5)
        a2.text(x[-1] + 0.06, rel[col_name].iloc[-1], label, va="center", fontsize=8.5, color=t["ink"])
    a2.axvspan(x[0] - 0.05, 0.65, color=t["orange"], alpha=0.07, lw=0)
    a2.text(0.38, 13, "Tight budgets: point forecast loses to P2", fontsize=8.5, color=t["ink"], va="center")
    a2.set_ylim(top=18)
    a2.set_xticks([0.4, 0.6, 0.8, 1.0, 1.5, 2.0], ["40%", "60%", "80%", "100%", "150%", "200%"])
    a2.set_xlabel("Budget (% of reference)")
    a2.set_xlim(0.35, 2.05)
    a2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:+.0f}%"))
    a2.set_title("Decision cost vs P2", fontsize=10.5, loc="left", pad=8)
    return _save(fig, "fig3_accuracy_vs_decisions", mode)


# --------------------------------------------------------------------------- figure 4

def fig_fan(t: dict, mode: str, sku: str = "FOODS_3_362|CA_1") -> Path:
    from retail_decisionops.cli import prepare
    from retail_decisionops.config import load_config
    from retail_decisionops.data.m5 import read_processed

    cfg = load_config("configs/data/m5.yaml")
    pr = prepare(read_processed(cfg), 26, ROOT / cfg["processed_dir"] / "forecast_cache", 24)
    i = pr.panel.sku_ids.index(sku)
    fc = pr.forecasts
    allw = fc[(fc.h == 7) & (fc.origin >= pr.start - 1)]
    cover_all = ((allw.y >= allw["lgbm_q0.1"]) & (allw.y <= allw["lgbm_q0.9"])).mean()
    s = allw[allw.sku_idx == i].sort_values("origin")
    dates = pd.to_datetime([pr.panel.dates[o + 1] for o in s.origin])
    cover = ((s.y >= s["lgbm_q0.1"]) & (s.y <= s["lgbm_q0.9"])).mean()

    fig, ax = plt.subplots(figsize=(WIDTH, 4.2))
    fig.subplots_adjust(left=0.07, right=0.83, top=0.78, bottom=0.12)
    _header(fig, f"One-week-ahead demand forecast vs actual sales, {sku.split('|')[0]} (store CA_1)",
            f"LightGBM quantile forecasts, refit on a rolling origin. 80% interval covers {cover:.0%} of weeks "
            f"for this item ({cover_all:.0%} across all 200).", t)
    ax.fill_between(dates, s["lgbm_q0.1"], s["lgbm_q0.9"], color=t["band1"], lw=0, step=None)
    ax.fill_between(dates, s["lgbm_q0.25"], s["lgbm_q0.75"], color=t["band2"], lw=0, alpha=0.55)
    ax.plot(dates, s["lgbm_q0.5"], color=t["blue"], lw=2)
    ax.plot(dates, s.y, color=t["ink"], lw=0, marker="o", ms=5.5, mec=t["surface"], mew=1.5)
    last = dates[-1] + pd.Timedelta(days=3)
    lab = [("Actual weekly sales", s.y.iloc[-1], t["ink"]), ("Median forecast", s["lgbm_q0.5"].iloc[-1], t["ink"]),
           ("50% interval", s["lgbm_q0.75"].iloc[-1], t["ink2"]), ("80% interval", s["lgbm_q0.9"].iloc[-1], t["ink2"])]
    ys = _spread([v for _, v, _ in lab], gap=(ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.07)
    for (text, _, col), yv in zip(lab, ys, strict=True):
        ax.text(last, yv, text, fontsize=8.5, color=col, va="center")
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Units per week")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %Y"))
    return _save(fig, "fig4_forecast_fan", mode)


def _spread(values: list[float], gap: float) -> list[float]:
    """Nudge label y-positions apart so direct labels never overlap."""
    order = np.argsort(values)
    out = np.array(values, float)
    for a, b in zip(order[:-1], order[1:], strict=True):
        if out[b] - out[a] < gap:
            out[b] = out[a] + gap
    return out.tolist()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fan", action="store_true", help="also render figure 4 (needs local M5 data)")
    a = ap.parse_args()
    run = json.loads((RESULTS / "m5_run.json").read_text(encoding="utf-8"))
    sweep = json.loads((RESULTS / "m5_budget_sweep.json").read_text(encoding="utf-8"))
    for mode, t in THEMES.items():
        _style(t)
        print(fig_coupling(sweep, t, mode))
        print(fig_policies(run, t, mode))
        print(fig_accuracy_vs_decisions(run, sweep, t, mode))
        if a.fan:
            print(fig_fan(t, mode))


if __name__ == "__main__":
    main()
