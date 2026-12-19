#!/usr/bin/env python3
"""Single versioned export of every number, interval, and figure input used in the EMSE manuscript.

    .venv/bin/python docs/EMSE/analysis/export.py            # writes docs/EMSE/analysis/results.json

It reads the fetched run outputs under hpc/fetched (through hpc/scripts/analyze.load, the same loader as
the other scripts), recomputes the test split of every seed, and reports

  * rates      per model, configuration and seed: test, within-library and held-out rates, tokens, counters
  * contrasts  B9 minus X with the crossed seed x task bootstrap (hpc/scripts/stats.bootstrap_dq), grouped
               into Holm families that are declared below (FAMILIES), adjusted within family and model
  * phi        creator quality of the first and last B9 creators (and others), paired t-intervals, Holm over
               the two models (H3), leave-one-seed-out sensitivity
  * transfer   fresh B9 runs that start from a learned creator, against B9 from the initial creator
  * libraries  per held-out library and leave-one-held-out-library-out estimates of B9 - B0 and B9 - B3
  * long / scaling / probe-correlation / mechanism counters

Everything is deterministic (fixed bootstrap seed 0, 4000 replicates).
"""
from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
import pandas as pd
from scipy import stats as sst

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "hpc" / "scripts"))
sys.path.insert(0, str(ROOT))
from analyze import HELDOUT, load, test_ids  # noqa: E402
from stats import bootstrap_dq  # noqa: E402

OUT = Path(__file__).resolve().parent / "results.json"
MODELS = {"qwen3-coder:30b": "30B", "qwen3.8:27b": "27B", "devstral:24b": "Devstral", "qwen2.5-coder:7b": "7B"}

# Holm families, declared before the adjustment.  Each family is adjusted separately within each model.
FAMILIES = {
    "main": ["B0", "B1", "B2", "B3", "B4", "B6", "B7", "B8", "B10"],     # planned comparisons of the main matrix
    "exploratory": ["B0E", "B9R"],                                      # added after the main results were seen
    "ablation": ["A_no_explore", "A_adaptive", "A_no_feedback", "A_no_phigate", "A_oracle", "A_no_lookahead",
                 "A_no_screening", "A_no_static", "A_learn_only"],
}


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = run
    return out


def frame(rows, llm, cfg, keep=None):
    out = []
    for r in rows:
        if r["llm"] != llm or r["config"] != cfg:
            continue
        res = set(r["s"]["test"]["resolved"])
        for t in test_ids(r["seed"]):
            if keep is None or keep(t):
                out.append({"seed": r["seed"], "task": t, "y": int(t in res)})
    return pd.DataFrame(out)


def contrast(rows_a, rows_b, llm, ca, cb, keep=None):
    a, b = frame(rows_a, llm, ca, keep), frame(rows_b, llm, cb, keep)
    if a.empty or b.empty:
        return None
    common = sorted(set(a.seed) & set(b.seed))
    a, b = a[a.seed.isin(common)], b[b.seed.isin(common)]
    dq, lo, hi, p = bootstrap_dq(a, b)
    m = a.merge(b, on=["seed", "task"], suffixes=("_a", "_b"))
    w = int(((m.y_a == 1) & (m.y_b == 0)).sum())
    l_ = int(((m.y_a == 0) & (m.y_b == 1)).sum())
    return {"seeds": common, "n_pairs": int(len(m)), "dq": dq, "ci": [lo, hi], "p_boot": p, "wins": w, "losses": l_}


def seed_row(r):
    s = r["s"]
    ids = test_ids(r["seed"])
    res = set(s["test"]["resolved"])
    held = [i for i in ids if i.split("-")[0] in HELDOUT]
    within = [i for i in ids if i.split("-")[0] not in HELDOUT]
    ml = [i for i in ids if i.endswith("-ml") or "-ml" in i]
    c = s.get("counters", {})
    return {
        "seed": r["seed"], "status": s.get("status"), "steps_done": s.get("steps_done"),
        "q": s["test"]["q"], "q_initial": s["test"].get("q_initial"),
        "q_heldout": sum(i in res for i in held) / len(held), "q_within": sum(i in res for i in within) / len(within),
        "n_test": len(ids), "n_heldout": len(held), "n_within": len(within),
        "evolution_tokens": s.get("evolution_tokens", 0), "test_tokens_per_task": s["test"].get("mean_tokens"),
        "test_calls_per_task": s["test"].get("mean_calls"),
        "seconds": s.get("seconds"), "task_runs": s.get("task_runs"),
        "counters": c, "actions": s.get("actions", []), "q_dev_trajectory": s.get("q_dev_trajectory", []),
        "phi_trace": [p.get("phi_hat") for p in s.get("phi_trace", [])],
        "executor_states": s.get("executor", {}).get("complexity", {}).get("states"),
        "creator_version": s.get("creator", {}).get("version"),
        "by_purpose": {k: v.get("tokens", v.get("total_tokens")) if isinstance(v, dict) else v
                       for k, v in (s.get("budget", {}).get("by_purpose") or {}).items()},
        "site": r.get("site"),
    }


def rates(rows):
    out = defaultdict(dict)
    for r in rows:
        out[MODELS.get(r["llm"], r["llm"])].setdefault(r["config"], []).append(seed_row(r))
    for m in out.values():
        for c in m:
            m[c].sort(key=lambda x: x["seed"])
    return out


def tci(d):
    n = len(d)
    m = mean(d)
    if n < 2:
        return m, m, m, float("nan")
    se = sst.sem(d)
    h = se * sst.t.ppf(0.975, n - 1)
    p = float(sst.ttest_1samp(d, 0.0).pvalue) if se > 0 else 0.0
    return m, m - h, m + h, p


def task_vars(path: Path):
    run_dir = next(p for p in path.parents if p.parent.name == "runs")
    tid = int(path.relative_to(run_dir).parts[1])
    run = json.loads((run_dir / "run.json").read_text())
    return next(t["vars"] for t in run["tasks"] if t["id"] == tid)


def phi_rows(tag):
    out = {}
    for f in sorted(ROOT.glob(f"hpc/fetched/*/runs/{tag}__*/tasks/*/out/phi_*.json")):
        v = task_vars(f)
        (ver, rec), = json.loads(f.read_text()).items()
        out[(v.get("src", "B10"), v["version"], v["llm"], int(v["seed"]))] = rec
    return out


def main() -> int:
    res: dict = {"families": FAMILIES}
    main_rows = load(["mainv3", "devstral"])
    abl_rows = load(["ablv3"])
    b0e_rows = [r for r in load(["engineered"])]
    b9r_rows = load(["b9r"])
    long_rows = load(["long"])
    scale_rows = load(["scalev3"])

    R = rates(main_rows)
    for name, rws in (("ablation", abl_rows), ("exploratory", b0e_rows + b9r_rows)):
        for m, cfgs in rates(rws).items():
            R[m].update(cfgs)
    res["rates"] = R

    # ---- contrasts by family
    con = []
    for llm, mname in MODELS.items():
        for fam, cfgs in FAMILIES.items():
            pool = {"main": main_rows, "exploratory": b0e_rows + b9r_rows, "ablation": abl_rows}[fam]
            fam_res = []
            for c in cfgs:
                r = contrast(main_rows, pool, llm, "B9", c)
                if r:
                    fam_res.append({"model": mname, "family": fam, "other": c, **r})
            for x, ph in zip(fam_res, holm([x["p_boot"] for x in fam_res])):
                x["p_holm"] = ph
            con.extend(fam_res)
        # additional exploratory contrast B6 - B3 (same fixed step horizon), not part of any planned family
        r = contrast(main_rows, main_rows, llm, "B6", "B3")
        if r:
            con.append({"model": mname, "family": "additional", "ref": "B6", "other": "B3", **r, "p_holm": None})
    res["contrasts"] = con

    # ---- held-out library analysis (B9 - B0 and B9 - B3)
    libs = {}
    for llm, mname in MODELS.items():
        for other in ("B0", "B3"):
            for lib in sorted(HELDOUT):
                only = contrast(main_rows, main_rows, llm, "B9", other, keep=lambda t, L=lib: t.split("-")[0] == L)
                drop = contrast(main_rows, main_rows, llm, "B9", other, keep=lambda t, L=lib: t.split("-")[0] != L)
                if only:
                    libs.setdefault(mname, []).append({"other": other, "library": lib, "only": only, "without": drop})
            w = contrast(main_rows, main_rows, llm, "B9", other, keep=lambda t: t.split("-")[0] not in HELDOUT)
            h = contrast(main_rows, main_rows, llm, "B9", other, keep=lambda t: t.split("-")[0] in HELDOUT)
            if w:
                libs.setdefault(mname, []).append({"other": other, "library": "within(27)", "only": w})
                libs.setdefault(mname, []).append({"other": other, "library": "heldout(59)", "only": h})
    res["libraries"] = libs

    # ---- creator quality
    P = phi_rows("phiv3")
    P.update(phi_rows("phib10"))
    phi = {"rows": [{"src": k[0], "version": k[1], "model": MODELS[k[2]], "seed": k[3], "phi": v["phi"],
                     "per_executor": {e: x["gain"] for e, x in v["per_executor"].items()},
                     "q0": {e: x["q0"] for e, x in v["per_executor"].items()},
                     "accepted": {e: x["accepted"] for e, x in v["per_executor"].items()}} for k, v in P.items()]}
    tests = []
    for llm, mname in list(MODELS.items())[:2]:
        for a, b, label in ((("B9", "last"), ("B9", "first"), "B9 last - first"),
                            (("B9", "last"), ("A_no_phigate", "last"), "B9 last - no-gate last"),
                            (("B10", "last"), ("B9", "first"), "B10 last - first"),
                            (("B10", "last"), ("B9", "last"), "B10 last - B9 last")):
            seeds = sorted(s for (src, ver, l, s) in P if (src, ver) == a and l == llm and (b[0], b[1], llm, s) in P)
            if not seeds:
                continue
            d = [P[(*a, llm, s)]["phi"] - P[(*b, llm, s)]["phi"] for s in seeds]
            m, lo, hi, p = tci(d)
            loo = [mean(d[:i] + d[i + 1:]) for i in range(len(d))] if len(d) > 2 else []
            tests.append({"model": mname, "label": label, "seeds": seeds, "diffs": d, "mean": m, "ci": [lo, hi],
                          "p_t": p, "positive": sum(x > 1e-9 for x in d), "loo_min": min(loo) if loo else None,
                          "loo_max": max(loo) if loo else None,
                          "a_mean": mean(P[(*a, llm, s)]["phi"] for s in seeds),
                          "b_mean": mean(P[(*b, llm, s)]["phi"] for s in seeds)})
    h3 = [t for t in tests if t["label"] == "B9 last - first"]
    for t, ph in zip(h3, holm([t["p_t"] for t in h3])):
        t["p_holm_H3"] = ph
    phi["tests"] = tests
    # executor-level paired counts for H3
    for llm, mname in list(MODELS.items())[:2]:
        w = l_ = 0
        per = defaultdict(lambda: [[], [], []])
        for (src, ver, l, s), v in P.items():
            if (src, ver, l) == ("B9", "last", llm) and ("B9", "first", llm, s) in P:
                f = P[("B9", "first", llm, s)]
                for e in v["per_executor"]:
                    gl, gf = v["per_executor"][e]["gain"], f["per_executor"][e]["gain"]
                    w += gl > gf + 1e-9
                    l_ += gf > gl + 1e-9
                    per[e][0].append(gf)
                    per[e][1].append(gl)
                    per[e][2].append(f["per_executor"][e]["q0"])
        phi.setdefault("executor_pairs", {})[mname] = {"wins": w, "losses": l_}
        phi.setdefault("per_executor", {})[mname] = {e: {"first": mean(x[0]), "last": mean(x[1]), "q0": mean(x[2])}
                                                     for e, x in per.items()}
    # probe (Phi-hat of the last creator) against offline Phi of the last creator
    pairs = []
    for llm, mname in list(MODELS.items())[:2]:
        for r in R[mname].get("B9", []):
            k = ("B9", "last", llm, r["seed"])
            if k in P and r["phi_trace"]:
                pairs.append({"model": mname, "seed": r["seed"], "phi_hat": r["phi_trace"][-1], "phi": P[k]["phi"]})
    if len(pairs) > 2:
        x, y = [p["phi_hat"] for p in pairs], [p["phi"] for p in pairs]
        phi["probe_pairs"] = pairs
        phi["probe_r_pooled"] = float(np.corrcoef(x, y)[0, 1])
        for mname in ("30B", "27B"):
            xs = [p for p in pairs if p["model"] == mname]
            if len(xs) > 2 and np.std([p["phi_hat"] for p in xs]) > 0:
                phi[f"probe_r_{mname}"] = float(np.corrcoef([p["phi_hat"] for p in xs], [p["phi"] for p in xs])[0, 1])
    res["phi"] = phi

    # ---- transfer
    tr = defaultdict(list)
    base = {(r["llm"], r["seed"]): r["s"] for r in main_rows if r["config"] == "B9"}
    for f in ROOT.glob("hpc/fetched/*/runs/transferv3__*/tasks/*/out/B9X/seed*/summary.json"):
        s = json.loads(f.read_text())
        if s.get("status") not in ("completed", "suspended"):
            continue
        v = task_vars(f)
        b = base.get((v["llm"], int(v["seed"])))
        if b:
            tr[(v["kind"], MODELS[v["llm"]])].append((s, b))
    tlist = []
    for (kind, mname), ps in sorted(tr.items()):
        d = [s["test"]["q"] - b["test"]["q"] for s, b in ps]
        m, lo, hi, p = tci(d)
        tlist.append({"kind": kind, "model": mname, "n": len(ps), "dq": m, "ci": [lo, hi], "p_t": p,
                      "q_x": mean(s["test"]["q"] for s, _ in ps), "q_b": mean(b["test"]["q"] for _, b in ps),
                      "token_ratio": mean(s["evolution_tokens"] for s, _ in ps) / mean(b["evolution_tokens"] for _, b in ps)})
    res["transfer"] = tlist

    # ---- long horizon and scaling
    res["long"] = {c: v for c, v in rates(long_rows).get("30B", {}).items()}
    sc = []
    for f in ROOT.glob("hpc/fetched/*/runs/scalev3__*/tasks/*/out/*/seed*/summary.json"):
        s = json.loads(f.read_text())
        v = task_vars(f)
        sc.append({"families": v.get("families", v.get("n_families")), "seed": int(v["seed"]),
                   "evolution_tokens": s.get("evolution_tokens"), "task_runs": s.get("task_runs"),
                   "accepted": s["counters"]["accepted"], "q": s["test"]["q"], "vars": v})
    res["scaling"] = sc

    OUT.write_text(json.dumps(res, indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else str(o)))
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
