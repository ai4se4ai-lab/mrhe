#!/usr/bin/env python3
"""Aggregate fetched cluster results: one row per (base model, configuration), statistics over seeds,
and paired comparisons of a reference configuration against every other on identical test tasks.

    python hpc/scripts/analyze.py --runs main,abl,main27 [--ref B9] [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import math
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
HPC = ROOT / "hpc"

HELDOUT = {"intervals", "graphkit", "matrixlite"}


def load(tags: list[str]) -> list[dict]:
    rows = {}
    runs = [json.loads(rj.read_text()) for rj in (HPC / "runs").glob("*/run.json")]
    for run in sorted(runs, key=lambda r: r.get("created_utc", "")):      # later runs supersede earlier ones
        if run["tag"] not in tags or run.get("smoke"):
            continue
        for t in run["tasks"]:
            for s in (HPC / "fetched").glob(f"*/runs/{run['run_id']}/tasks/{t['id']}/out/*/seed*/summary.json"):
                d = json.loads(s.read_text())
                if d.get("status") not in ("completed", "suspended"):
                    continue
                v = t["vars"]
                key = (v["llm"], v.get("config", "B0E"), int(v["seed"]))
                meta = s.parents[3] / "meta.json"
                rows[key] = {"llm": v["llm"], "config": v.get("config", "B0E"), "seed": int(v["seed"]), "s": d,
                             "site": s.parts[s.parts.index("fetched") + 1],
                             "meta": json.loads(meta.read_text()) if meta.exists() else {}}
    return list(rows.values())


def test_ids(seed: int) -> list[str]:
    """Recompute the test split of a seed (same code path as the CLI)."""
    from mdrhe.cli import DEFAULT_FAMILIES, HELDOUT as H
    from mdrhe.domains.repairbench import RepairBench
    from mdrhe.splits import make_splits
    if seed not in _SPLITS:
        dom = RepairBench()
        sp = make_splits(dom.tasks(), DEFAULT_FAMILIES.split(","), seed, heldout_families=H.split(","))
        _SPLITS[seed] = [t.id if hasattr(t, "id") else t for t in sp.test]
    return _SPLITS[seed]


_SPLITS: dict[int, list[str]] = {}


def sign_test(wins: int, losses: int) -> float:
    """Exact two-sided sign test (ties dropped)."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def ms(xs: list[float], nd: int = 3) -> str:
    if not xs:
        return "-"
    m = st.mean(xs)
    return f"{m:.{nd}f}" + (f"±{st.stdev(xs):.{nd}f}" if len(xs) > 1 else "")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="main,abl,main27")
    ap.add_argument("--ref", default="B9")
    ap.add_argument("--json")
    a = ap.parse_args()
    rows = load(a.runs.split(","))
    if not rows:
        print("no results")
        return 1
    out = {"rows": [], "paired": []}
    by = {}
    for r in rows:
        by.setdefault((r["llm"], r["config"]), []).append(r)
    llms = sorted({r["llm"] for r in rows})
    order = lambda c: (c[0] != "B", int(c[1:]) if c[1:].isdigit() else 0, c)
    for llm in llms:
        print(f"\n=== {llm}")
        print(f"{'config':18s} {'n':>2s} {'test q':>13s} {'held-out':>13s} {'ML':>13s} {'dev q':>13s} "
              f"{'acc':>5s} {'HOT':>4s} {'evo tok(k)':>10s} {'tok/task':>8s} {'min':>6s}")
        for cfg in sorted({c for (l, c) in by if l == llm}, key=order):
            rs = sorted(by[(llm, cfg)], key=lambda r: r["seed"])
            q = [r["s"]["test"]["q"] for r in rs]
            ho, ml = [], []
            for r in rs:
                ids = test_ids(r["seed"])
                res = set(r["s"]["test"]["resolved"])
                h = [i for i in ids if i.split("-")[0] in HELDOUT]
                ho.append(sum(i in res for i in h) / len(h) if h else 0.0)
                ml.append(r["s"]["test"]["by_category"].get("ML", 0.0))
            dev = [r["s"]["dev"]["q"] for r in rs]
            acc = [r["s"]["counters"]["accepted"] for r in rs]
            hot = [r["s"]["counters"]["hot_accepted"] for r in rs]
            tok = [r["s"]["evolution_tokens"] / 1000 for r in rs]
            tpt = [r["s"]["test"]["mean_tokens"] for r in rs]
            mins = [r["s"]["seconds"] / 60 for r in rs]
            print(f"{cfg:18s} {len(rs):2d} {ms(q):>13s} {ms(ho):>13s} {ms(ml):>13s} {ms(dev):>13s} "
                  f"{st.mean(acc):5.1f} {st.mean(hot):4.1f} {st.mean(tok):10.0f} {st.mean(tpt):8.0f} {st.mean(mins):6.1f}")
            out["rows"].append({"llm": llm, "config": cfg, "n": len(rs), "q": q, "heldout": ho, "ml": ml,
                                "dev": dev, "accepted": acc, "hot": hot, "evo_ktok": tok, "test_tok": tpt,
                                "minutes": mins, "q_initial": [r["s"]["test"]["q_initial"] for r in rs]})
        # paired: ref vs every other config, pooled over seeds present in both
        if (llm, a.ref) not in by:
            continue
        ref = {r["seed"]: set(r["s"]["test"]["resolved"]) for r in by[(llm, a.ref)]}
        print(f"  paired {a.ref} vs X (test tasks, pooled over seeds): wins/losses, exact sign test p")
        for cfg in sorted({c for (l, c) in by if l == llm and c != a.ref}, key=order):
            w = l_ = 0
            for r in by[(llm, cfg)]:
                if r["seed"] not in ref:
                    continue
                ids = test_ids(r["seed"])
                other = set(r["s"]["test"]["resolved"])
                w += sum(i in ref[r["seed"]] and i not in other for i in ids)
                l_ += sum(i in other and i not in ref[r["seed"]] for i in ids)
            p = sign_test(w, l_)
            print(f"    vs {cfg:16s} +{w:3d} -{l_:3d}  p={p:.4f}{' *' if p < 0.05 else ''}")
            out["paired"].append({"llm": llm, "ref": a.ref, "other": cfg, "wins": w, "losses": l_, "p": p})
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
