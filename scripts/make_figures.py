"""Render the README figures (light and dark variants) from committed results.

    python scripts/make_figures.py            # every figure except 4, from committed docs/results/ files
    python scripts/make_figures.py --fan      # also figure 4 (needs local M5 data + forecast cache)

Figures 6, 7 and 9 read CSVs written by scripts/export_figure_data.py; figure 12 reads
m5_stores.json from scripts/summarize_stores.py; figure 13 reads docs/results/lagrangian/
from scripts/benchmark_lagrangian.py.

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


def _header(fig, title: str, subtitle: str, t: dict, fixed: bool = False) -> None:
    # fixed=True keeps constant distances from the top edge, for figures whose height varies with the data
    h = fig.get_figheight()
    y1, y2 = (1 - 0.11 / h, 1 - 0.37 / h) if fixed else (0.975, 0.915)
    fig.text(0.012, y1, title, ha="left", va="top", fontsize=13.5, fontweight="bold", color=t["ink"])
    fig.text(0.012, y2, subtitle, ha="left", va="top", fontsize=9.5, color=t["ink2"])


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


# --------------------------------------------------------------------------- figure 5

def fig_cost_breakdown(run: dict, t: dict, mode: str) -> Path:
    d = pd.DataFrame(run["decisions"])
    order = list(POLICY_LABELS)
    parts = [("shortage_cost", "Lost sales", t["orange"]), ("holding_cost", "Holding", t["aqua"]),
             ("fixed_cost", "Ordering (fixed)", t["blue"])]
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.9), sharey=True)
    fig.subplots_adjust(left=0.27, right=0.985, top=0.70, bottom=0.12, wspace=0.10)
    _header(fig, "Where the cost goes: lost sales, holding and ordering",
            "Total cost over 26 test weeks split into its three parts. Thousands of cost units.", t)
    y = np.arange(len(order))[::-1]
    for ax, key in zip(axes, ["base", "constrained"], strict=True):
        s = d[d.scenario == key].set_index("policy").loc[order]
        left = np.zeros(len(order))
        for col, _, color in parts:
            v = s[col].to_numpy() / 1000
            ax.barh(y, v, left=left, height=0.62, color=color, edgecolor=t["surface"], linewidth=2, zorder=2)
            left += v
        for yi, tot in zip(y, left, strict=True):
            ax.text(tot + left.max() * 0.02, yi, f"{tot:.1f}k", va="center", fontsize=8.5, color=t["ink2"])
        ax.set_title(SCENARIOS[key], fontsize=10.5, loc="left", pad=8)
        ax.set_xlim(0, left.max() * 1.18)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="x", labelsize=8.5)
    axes[0].set_yticks(y, [POLICY_LABELS[p] for p in order], fontsize=9.5)
    for lab in axes[0].get_yticklabels():
        lab.set_color(t["ink"])
    x0 = 0.27
    for _, label, color in parts:
        fig.patches.append(plt.Rectangle((x0, 0.785), 0.012, 0.03, transform=fig.transFigure, color=color))
        fig.text(x0 + 0.017, 0.80, label, fontsize=9, color=t["ink"], va="center")
        x0 += 0.017 + 0.0085 * len(label) + 0.03
    return _save(fig, "fig5_cost_breakdown", mode)


# --------------------------------------------------------------------------- figure 6

def fig_inventory_sku(trace: pd.DataFrame, t: dict, mode: str) -> Path:
    s = trace[trace.scope == "sku"]
    p2, p4 = s[s.policy == "P2"], s[s.policy == "P4"]
    dem = p2.demand.sum()
    fig, ax = plt.subplots(figsize=(WIDTH, 4.2))
    fig.subplots_adjust(left=0.07, right=0.80, top=0.74, bottom=0.11)
    _header(fig, "On-hand inventory of one item, day by day: base stock (P2) vs joint optimization (P4)",
            "FOODS_3_362, base scenario, 26 held-out weeks. Shaded days: P2 ran out and lost sales.\n"
            "Mid-Dec to early Mar the item recorded no sales, so stock sat unchanged.", t)
    out = p2.lost.to_numpy() > 0
    for d0, isout in zip(p2.date, out, strict=True):
        if isout:
            ax.axvspan(d0 - pd.Timedelta(hours=12), d0 + pd.Timedelta(hours=12), color=t["orange"], alpha=0.14, lw=0)
    ax.step(p2.date, p2.on_hand, where="mid", color=t["orange"], lw=2)
    ax.step(p4.date, p4.on_hand, where="mid", color=t["blue"], lw=2)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Units on hand (end of day)")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %Y"))
    last = p2.date.iloc[-1] + pd.Timedelta(days=3)
    labels = [(f"P2 base stock: lost {p2.lost.sum():.0f} units\n({p2.lost.sum() / dem:.0%} of demand), "
               f"{(p2.ordered > 0).sum()} orders", p2.on_hand.iloc[-1], t["ink"]),
              (f"P4 joint stochastic: lost {p4.lost.sum():.0f} units,\n{(p4.ordered > 0).sum()} orders",
               p4.on_hand.iloc[-1], t["ink"])]
    ys = _spread([v for _, v, _ in labels], gap=(ax.get_ylim()[1]) * 0.16)
    for (text, _, col), yv in zip(labels, ys, strict=True):
        ax.text(last, yv, text, fontsize=8.5, color=col, va="center")
    ax.plot([], [])
    return _save(fig, "fig6_inventory_one_item", mode)


# --------------------------------------------------------------------------- figure 7

def fig_store_trace(trace: pd.DataFrame, t: dict, mode: str) -> Path:
    s = trace[trace.scope == "store"]
    series = [("P2", "P2 base stock", t["orange"]), ("P4s", "P4s per-SKU quantile", t["gray"]),
              ("P4", "P4 joint stochastic", t["blue"])]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(WIDTH, 4.0))
    fig.subplots_adjust(left=0.075, right=0.89, top=0.70, bottom=0.12, wspace=0.30)
    _header(fig, "Across all 200 items: stock carried and sales lost",
            "Base scenario, 26 held-out weeks. Left: value of stock on hand. Right: cumulative units of "
            "demand lost to stockouts.", t)
    ends = []
    for key, _label, col in series:
        g = s[s.policy == key]
        a1.plot(g.date, g.on_hand / 1000, color=col, lw=1.6)
        cum = g.lost.cumsum() / 1000
        a2.plot(g.date, cum, color=col, lw=2)
        ends.append((f"{key}: {cum.iloc[-1]:.1f}k", float(cum.iloc[-1]), g.date.iloc[-1]))
    for (text, _, d_end), yv in zip(ends, _spread([e[1] for e in ends], gap=1.1), strict=True):
        a2.text(d_end + pd.Timedelta(days=3), yv, text, fontsize=8.5, color=t["ink"], va="center")
    x0 = 0.075
    for _, label, col in series:
        fig.add_artist(matplotlib.lines.Line2D([x0, x0 + 0.025], [0.835, 0.835], transform=fig.transFigure,
                                               color=col, lw=2.5))
        fig.text(x0 + 0.032, 0.835, label, fontsize=9, color=t["ink"], va="center")
        x0 += 0.032 + 0.0085 * len(label) + 0.04
    a1.set_title("Stock on hand (thousand cost units)", fontsize=10.5, loc="left", pad=8)
    a2.set_title("Lost sales, cumulative (thousand units)", fontsize=10.5, loc="left", pad=8)
    for a in (a1, a2):
        a.set_ylim(bottom=0)
        a.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b"))
    return _save(fig, "fig7_store_stock_and_lost_sales", mode)


# --------------------------------------------------------------------------- figure 8

def fig_fill_vs_cost(sweep: dict, t: dict, mode: str) -> Path:
    d = pd.DataFrame(sweep["decisions"])
    fig, ax = plt.subplots(figsize=(WIDTH, 4.4))
    fig.subplots_adjust(left=0.085, right=0.83, top=0.79, bottom=0.12)
    _header(fig, "Fill rate and total cost at each budget level",
            "Each point is one budget level (40% to 200% of reference). Lower is cheaper; further right serves "
            "more demand. Log cost scale.", t)
    for key, label, col in [("P4s_separable_quantile", "P4s per-SKU quantile", t["orange"]),
                            ("P4_saa_milp", "P4 joint stochastic", t["blue"])]:
        g = d[d.policy == key].sort_values("budget_fraction")
        ax.plot(g.fill_rate, g.total_cost / 1000, color=col, lw=2, marker="o", ms=6.5, mec=t["surface"], mew=1.5)
        ax.text(g.fill_rate.iloc[-1] + 0.006, g.total_cost.iloc[-1] / 1000, label, fontsize=8.5,
                color=t["ink"], va="center")
        offsets = {0.4: (8, -14, "left"), 0.6: (-8, -14, "right"), 1.0: (-10, -4, "right")}
        for f, (dx, dy, ha) in offsets.items():
            r = g[g.budget_fraction == f].iloc[0]
            if key == "P4_saa_milp":
                ax.annotate(f"{f:.0%} budget", (r.fill_rate, r.total_cost / 1000), xytext=(dx, dy),
                            textcoords="offset points", fontsize=8, color=t["ink2"], ha=ha)
    ax.set_yscale("log")
    ax.set_yticks([15, 25, 50, 100, 150], ["15k", "25k", "50k", "100k", "150k"])
    ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.set_xlabel("Fill rate (share of demand served)")
    ax.set_ylabel("Total cost, 26 weeks")
    ax.text(0.665, 182, "At tight budgets P4 serves slightly less demand than P4s but costs far less:\n"
            "it spends the scarce budget on items whose stockouts cost most.", fontsize=8.5, color=t["ink"],
            va="top")
    ax.set_ylim(12, 200)
    ax.set_xlim(0.55, 1.0)
    return _save(fig, "fig8_fill_rate_vs_cost", mode)


# --------------------------------------------------------------------------- figure 9

def fig_demand_map(classes: pd.DataFrame, t: dict, mode: str) -> Path:
    fig, ax = plt.subplots(figsize=(WIDTH, 4.4))
    fig.subplots_adjust(left=0.085, right=0.97, top=0.79, bottom=0.12)
    _header(fig, "The 200 items on the Syntetos-Boylan demand map",
            "Training window. ADI: average days between sales. CV²: variability of sale sizes when a sale "
            "happens. Cutoffs 1.32 and 0.49.", t)
    ax.axvline(1.32, color=t["axis"], lw=1)
    ax.axhline(0.49, color=t["axis"], lw=1)
    ax.scatter(classes.adi, classes.cv2, s=34, color=t["blue"], alpha=0.75, edgecolor=t["surface"], linewidth=1,
               zorder=3)
    counts = classes["class"].value_counts()
    xmax, ymax = classes.adi.max() * 1.05, classes.cv2.max() * 1.1
    pos = {"smooth": (1.0, 0.02), "erratic": (1.0, ymax - 0.03), "intermittent": (xmax, 0.02),
           "lumpy": (xmax, ymax - 0.03)}
    for cls, (x, yv) in pos.items():
        ha = "left" if x < 1.32 else "right"
        va = "bottom" if yv < 0.49 else "top"
        ax.text(x + (0.01 if ha == "left" else -0.01), yv, f"{cls.capitalize()}  ·  {counts.get(cls, 0)} items",
                fontsize=9.5, color=t["ink"], ha=ha, va=va, fontweight="bold", zorder=4,
                bbox={"boxstyle": "round,pad=0.3", "facecolor": t["surface"], "edgecolor": "none", "alpha": 0.9})
    ax.set_xlim(0.98, xmax)
    ax.set_ylim(0, ymax)
    ax.set_xlabel("ADI (average days between sales)")
    ax.set_ylabel("CV² of nonzero daily sales")
    return _save(fig, "fig9_demand_map", mode)


# --------------------------------------------------------------------------- figure 10

def fig_error_by_class(run: dict, t: dict, mode: str) -> Path:
    f = pd.DataFrame(run["forecast"])
    f = f[f.model.isin(["seasonal_naive", "sba", "lgbm_q0.5"])].groupby(["class", "model"]).MASE.mean().unstack()
    classes = ["smooth", "erratic", "intermittent", "lumpy", "all"]
    names = {"smooth": "Smooth", "erratic": "Erratic", "intermittent": "Intermittent", "lumpy": "Lumpy",
             "all": "All 200 items"}
    models = [("seasonal_naive", "Seasonal naive", t["gray"]), ("sba", "SBA (intermittent-demand method)",
                                                               t["orange"]),
              ("lgbm_q0.5", "LightGBM median", t["blue"])]
    fig, ax = plt.subplots(figsize=(WIDTH, 3.9))
    fig.subplots_adjust(left=0.15, right=0.97, top=0.70, bottom=0.13)
    _header(fig, "Forecast error by demand type",
            "MASE averaged over the 7-, 14-, 21- and 28-day horizons on the test weeks (lower is better).", t)
    y = np.arange(len(classes))[::-1]
    for yi, c in zip(y, classes, strict=True):
        vals = f.loc[c, [m for m, _, _ in models]]
        ax.plot([vals.min(), vals.max()], [yi, yi], color=t["grid"], lw=3, zorder=1)
    for m, _label, col in models:
        ax.scatter(f.loc[classes, m], y, s=70, color=col, edgecolor=t["surface"], linewidth=1.5, zorder=3)
    ax.set_yticks(y, [names[c] for c in classes], fontsize=9.5)
    for lab in ax.get_yticklabels():
        lab.set_color(t["ink"])
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("MASE")
    x0 = 0.15
    for _, label, col in models:
        fig.patches.append(matplotlib.patches.Circle((x0 + 0.006, 0.80), 0.0065, transform=fig.transFigure,
                                                     color=col))
        fig.text(x0 + 0.017, 0.80, label, fontsize=9, color=t["ink"], va="center")
        x0 += 0.017 + 0.0085 * len(label) + 0.035
    return _save(fig, "fig10_error_by_demand_type", mode)


# --------------------------------------------------------------------------- figure 11

def fig_p6(sweep: dict, t: dict, mode: str) -> Path:
    c = pd.DataFrame(sweep["comparisons"])
    info = sweep["meta"]["p6"]
    pairs = [("P6_dfl_recalibrated", "P6 decision-focused", t["blue"], -0.13),
             ("P6p_pinball_recalibrated", "P6p accuracy-trained (control)", t["orange"], 0.13)]
    levels = sorted(c.budget_fraction.unique())
    fig, ax = plt.subplots(figsize=(WIDTH, 4.6))
    fig.subplots_adjust(left=0.10, right=0.97, top=0.73, bottom=0.12)
    _header(fig, "Decision-focused learning (P6) vs plain P4, at each budget level",
            "Mean weekly cost difference against P4 with 95% block-bootstrap CI; above zero is worse than P4. "
            "Hollow: the holdout gate rejected\nthe learned correction, so the policy is exactly P4.", t)
    x = np.arange(len(levels))
    ax.axhline(0, color=t["ink2"], lw=1)
    for key, label, col, off in pairs:
        g = c[(c.a == key) & (c.b == "P4_saa_milp")].set_index("budget_fraction").loc[levels]
        model = "P6" if key.startswith("P6_") else "P6p"
        kept = np.array([not info[f"budget_{f:g}"][model]["identity"] for f in levels])
        ax.vlines(x + off, g.ci_low, g.ci_high, color=col, lw=2, zorder=2)
        ax.scatter((x + off)[kept], g.mean_diff[kept], s=52, color=col, edgecolor=t["surface"], lw=1.5, zorder=3)
        ax.scatter((x + off)[~kept], g.mean_diff[~kept], s=52, facecolor=t["surface"], edgecolor=col, lw=1.8,
                   zorder=3)
        fig.text(0.10 if off < 0 else 0.36, 0.765, "●  " + label, color=col, fontsize=9.5, va="center")
    k125 = levels.index(1.25)
    v = c[(c.a == "P6_dfl_recalibrated") & (c.b == "P4_saa_milp") & (c.budget_fraction == 1.25)].iloc[0]
    ax.annotate("gate accepted P6 here;\nit cost 27/week more", (k125 - 0.13, v.mean_diff), xytext=(-150, 6),
                textcoords="offset points", fontsize=8.5, color=t["ink"], va="center",
                arrowprops={"arrowstyle": "-", "color": t["ink2"], "lw": 0.8})
    ax.set_xticks(x, [f"{f:.0%}" for f in levels])
    ax.set_xlabel("Budget (% of reference)")
    ax.set_ylabel("Cost vs P4 per week")
    return _save(fig, "fig11_p6_vs_p4", mode)


# --------------------------------------------------------------------------- figure 12

def fig_stores(stores: pd.DataFrame, t: dict, mode: str) -> Path:
    """P4 vs P2 and P4 vs P4s in every store and scenario (from scripts/summarize_stores.py)."""
    d = stores[~stores.run.str.contains("de-censored")]
    order = sorted(d.run.unique(), key=lambda r: (r != "CA_1", r))
    scen = [("base", "Reference budget"), ("constrained", "Budget and storage at 60%"),
            ("disrupted", "Supplier disruptions")]
    pairs = [("P2_base_stock_ss", "vs P2 base stock", t["blue"], 0.17),
             ("P4s_separable_quantile", "vs P4s per-SKU quantile", t["orange"], -0.17)]
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 5.2), sharey=True, sharex=True)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.735, bottom=0.08, wspace=0.08)
    _header(fig, "P4's saving replicates across all ten M5 stores",
            "Mean cost difference of P4 per period, as % of the comparison policy's cost, with 95% block-bootstrap "
            "CI. Left of zero:\nP4 is cheaper. Same item rule (top 200 by volume), configs and 26 held-out weeks "
            "in every store.", t)
    y = np.arange(len(order))[::-1]
    for ax, (key, title) in zip(axes, scen, strict=True):
        ax.axvline(0, color=t["ink2"], lw=1)
        for b, _label, col, off in pairs:
            g = d[(d.scenario == key) & (d.a == "P4_saa_milp") & (d.b == b)].set_index("run").reindex(order)
            ax.hlines(y + off, g.pct_low, g.pct_high, color=col, lw=2)
            ax.scatter(g.pct, y + off, s=26, color=col, edgecolor=t["surface"], lw=1, zorder=3)
        ax.set_title(title, fontsize=10, loc="left", color=t["ink"])
        ax.grid(axis="y", visible=False)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    axes[0].set_yticks(y, order)
    x0 = 0.075
    for _, label, col, _ in pairs:
        fig.text(x0, 0.81, "●  P4 " + label, color=col, fontsize=9.5, va="center")
        x0 += 0.30
    return _save(fig, "fig12_store_replication", mode)


# --------------------------------------------------------------------------- figure 13

def fig_decomposition(bench: pd.DataFrame, t: dict, mode: str) -> Path:
    """Decomposition vs MILP on the same decisions (from scripts/benchmark_lagrangian.py)."""
    d = bench.copy()
    d["group"] = d.n_items.astype(str) + " items"
    groups = [(n, sc) for n in sorted(d.n_items.unique()) for sc in ("base", "constrained", "disrupted")
              if ((d.n_items == n) & (d.scenario == sc)).any()]
    names = {"base": "reference budget", "constrained": "budget + storage 60%", "disrupted": "disruptions"}
    labels = [f"{n} items, {names[sc]}" for n, sc in groups]
    h = max(4.0, 2.2 + 0.45 * len(groups))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(WIDTH, h), sharey=True)
    fig.subplots_adjust(left=0.27, right=0.975, top=1 - 1.2 / h, bottom=0.65 / h, wspace=0.08)
    _header(fig, "Lagrangian decomposition vs the MILP on the same ordering decisions",
            "Each dot is one review decision. Left: expected cost of the decomposition's plan relative to the "
            "MILP's\n(below zero: cheaper). Right: solve time per decision, log scale.", t, fixed=True)
    rng = np.random.default_rng(0)
    y = np.arange(len(groups))[::-1]
    for yi, (n, sc) in zip(y, groups, strict=True):
        g = d[(d.n_items == n) & (d.scenario == sc)]
        jit = rng.uniform(-0.16, 0.16, len(g))
        rel = 100 * (g.lag_cost / g.milp_cost - 1)
        a1.scatter(rel, yi + jit, s=14, color=t["blue"], alpha=0.8, lw=0)
        a2.scatter(g.milp_s, yi + 0.12 + jit / 2, s=14, color=t["gray"], lw=0)
        a2.scatter(g.lag_s, yi - 0.12 + jit / 2, s=14, color=t["blue"], lw=0)
    a1.axvline(0, color=t["ink2"], lw=1)
    a1.set_yticks(y, labels)
    a1.grid(axis="y", visible=False)
    a2.grid(axis="y", visible=False)
    a1.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:+.1f}%" if v else "0"))
    a1.set_xlabel("Cost vs MILP")
    a2.set_xscale("log")
    a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g} s"))
    a2.set_xlabel("Seconds per decision")
    top = y[0] + 0.55
    a2.text(d.milp_s[d.n_items == d.n_items.min()].median(), top, "MILP", color=t["ink2"], fontsize=9,
            ha="center", va="bottom")
    a2.text(d.lag_s[d.n_items == d.n_items.min()].median(), top, "decomposition", color=t["blue"], fontsize=9,
            ha="center", va="bottom")
    a1.set_ylim(-0.6, y[0] + 0.9)
    return _save(fig, "fig13_decomposition_vs_milp", mode)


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
    trace = pd.read_csv(RESULTS / "m5_inventory_trace.csv", parse_dates=["date"])
    classes = pd.read_csv(RESULTS / "m5_demand_classes.csv")
    stores_path = RESULTS / "m5_stores.json"
    stores = pd.DataFrame(json.loads(stores_path.read_text(encoding="utf-8"))) if stores_path.exists() else None
    bench_files = sorted((RESULTS / "lagrangian").glob("decisions_*.csv"))
    bench = pd.concat([pd.read_csv(f) for f in bench_files], ignore_index=True) if bench_files else None
    for mode, t in THEMES.items():
        _style(t)
        print(fig_coupling(sweep, t, mode))
        print(fig_policies(run, t, mode))
        print(fig_accuracy_vs_decisions(run, sweep, t, mode))
        if a.fan:
            print(fig_fan(t, mode))
        print(fig_cost_breakdown(run, t, mode))
        print(fig_inventory_sku(trace, t, mode))
        print(fig_store_trace(trace, t, mode))
        print(fig_fill_vs_cost(sweep, t, mode))
        print(fig_demand_map(classes, t, mode))
        print(fig_error_by_class(run, t, mode))
        print(fig_p6(sweep, t, mode))
        if stores is not None:
            print(fig_stores(stores, t, mode))
        if bench is not None:
            print(fig_decomposition(bench, t, mode))


if __name__ == "__main__":
    main()
