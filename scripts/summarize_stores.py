"""Collect the per-store M5 runs into one replication table.

    python scripts/summarize_stores.py

Reads docs/results/m5_run.json (CA_1), docs/results/stores/m5_store_*.json (other
stores, from `rdo-stores`) and, if present, docs/results/m5_run_decensored.json. Writes
docs/results/m5_stores.{md,json}.

Each paired comparison is reported as a percentage of policy b's mean cost per period.
The confidence interval is the block-bootstrap interval of the mean difference scaled
the same way.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "results"
PAIRS = [("P4_saa_milp", "P2_base_stock_ss"), ("P4_saa_milp", "P4s_separable_quantile"),
         ("P3_point_newsvendor", "P2_base_stock_ss")]


def _rows(run: dict, label: str) -> list[dict]:
    dec = pd.DataFrame(run["decisions"])
    out = []
    for c in run["comparisons"]:
        if (c["a"], c["b"]) not in PAIRS:
            continue
        d = dec[dec.scenario == c["scenario"]].set_index("policy")
        per_period_b = d.loc[c["b"], "total_cost"] / run["meta"]["test_periods"]
        out.append({"run": label, "scenario": c["scenario"], "a": c["a"], "b": c["b"],
                    "pct": 100 * c["mean_diff"] / per_period_b,
                    "pct_low": 100 * c["ci_low"] / per_period_b, "pct_high": 100 * c["ci_high"] / per_period_b,
                    "a_fill": d.loc[c["a"], "fill_rate"], "b_fill": d.loc[c["b"], "fill_rate"],
                    "conservation_ok": bool(d["conservation_ok"].all()),
                    "violations": int(d[["viol_budget", "viol_capacity"]].to_numpy().sum())})
    return out


def main() -> None:
    runs = {"CA_1": RESULTS / "m5_run.json"}
    runs |= {p.stem.removeprefix("m5_store_"): p for p in sorted((RESULTS / "stores").glob("m5_store_*.json"))}
    rows = []
    for label, path in runs.items():
        rows += _rows(json.loads(path.read_text(encoding="utf-8")), label)
    dec_path = RESULTS / "m5_run_decensored.json"
    if dec_path.exists():
        rows += _rows(json.loads(dec_path.read_text(encoding="utf-8")), "CA_1 de-censored")
    df = pd.DataFrame(rows)
    stores = df[~df.run.str.contains("de-censored")]

    lines = ["# M5 replication across stores", "",
             "Same item rule (top 200 by volume per store), same configs, same 26 held-out weeks.",
             "Cell: mean cost difference a - b per period as % of b's cost, with the 95% block-bootstrap CI.",
             "Negative means a is cheaper.", ""]
    for a, b in PAIRS:
        sub = df[(df.a == a) & (df.b == b)].copy()
        sub["cell"] = sub.apply(lambda r: f"{r.pct:+.0f}% [{r.pct_low:+.0f}, {r.pct_high:+.0f}]", axis=1)
        piv = sub.pivot(index="run", columns="scenario", values="cell")
        piv = piv[[s for s in ("base", "constrained", "disrupted") if s in piv.columns]]
        s2 = stores[(stores.a == a) & (stores.b == b)]
        lines += [f"## {a} vs {b}", "", piv.to_markdown(), "",
                  f"- a cheaper with CI excluding zero: {int((s2.pct_high < 0).sum())} of {len(s2)} store-scenarios",
                  f"- b cheaper with CI excluding zero: {int((s2.pct_low > 0).sum())} of {len(s2)}",
                  f"- median across store-scenarios: {s2.pct.median():+.1f}%", ""]
    lines += ["## Integrity", "",
              f"- conservation holds in every run: {bool(df.conservation_ok.all())}",
              f"- budget or capacity violations: {int(df.drop_duplicates(['run', 'scenario']).violations.sum())}", ""]
    (RESULTS / "m5_stores.md").write_text("\n".join(lines), encoding="utf-8")
    (RESULTS / "m5_stores.json").write_text(json.dumps(df.to_dict("records"), indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
