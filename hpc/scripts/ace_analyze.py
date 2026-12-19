#!/usr/bin/env python3
"""Analysis of the lifelong study (ACE).  Reads fetched job outputs and writes tables and figures.

  python hpc/scripts/ace_analyze.py signal          # X0a: does Phi-dec track Phi? (gate for X1)
  python hpc/scripts/ace_analyze.py pilot           # X0 pilot: decisions, costs, Phi by round, power
  python hpc/scripts/ace_analyze.py main            # X1: RQ2 slope, RQ3 policy contrasts, costs

Primary analyses (to be preregistered):
  H4 (RQ2)  slope of Phi-eval(k=4) over checkpoint rounds > 0 for P1 and P5: linear mixed model with a
            random intercept per seed, per model; also last-minus-first per seed with a t-interval.
  H5 (RQ3)  mean Phi-eval over checkpoints (area under the creator-quality curve) of P5 exceeds P1 and P0:
            paired over seeds, t-interval and seed bootstrap; Holm over the 4 tests (2 contrasts x 2 models).
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hpc" / "results" / "ace"
FETCHED = ROOT / "hpc" / "fetched"


def _index() -> list[dict]:
    rows = list(csv.DictReader(open(ROOT / "hpc" / "results" / "index.csv")))
    for r in rows:
        r["vars"] = json.loads(r["vars"] or "{}")
    return rows


def _t_ci(x: list[float], level: float = 0.95) -> tuple[float, float, float, float]:
    from scipy import stats
    x = np.asarray(x, float)
    n = len(x)
    m = float(x.mean()) if n else float("nan")
    if n < 2:
        return m, float("nan"), float("nan"), float("nan")
    se = x.std(ddof=1) / math.sqrt(n)
    h = stats.t.ppf(0.5 + level / 2, n - 1) * se
    p = 2 * stats.t.sf(abs(m / se), n - 1) if se > 0 else (0.0 if m != 0 else 1.0)
    return m, m - h, m + h, float(p)


def _holm(ps: dict) -> dict:
    items = sorted(ps.items(), key=lambda kv: kv[1])
    out, run = {}, 0.0
    m = len(items)
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


# ---------------------------------------------------------------- X0a: signal validation
def cmd_signal(a) -> None:
    from scipy import stats
    idx = _index()
    phi, dec = {}, {}
    for r in idx:
        if r["smoke"] == "1" or r["state"] != "done":
            continue
        v = r["vars"]
        d = ROOT / r["out_dir"]
        if r["name"] in ("phi_v3", "phi_b10"):
            for f in d.glob("phi_*.json"):
                res = json.loads(f.read_text())
                phi[(v["src"], v["version"], v["llm"], int(v["seed"]))] = list(res.values())[0]["phi"]
        elif r["name"].startswith(a.runs + "_") or r["name"] == a.runs:
            for f in d.glob("dec_*.json"):
                res = list(json.loads(f.read_text()).values())[0]
                dec[(v["src"], v["version"], v["llm"], int(v["seed"]))] = res["phi"].get("3", res["phi"].get(3))
    keys = sorted(set(phi) & set(dec))
    if not keys:
        print("no paired creators yet")
        return
    x = np.array([dec[k] for k in keys])
    y = np.array([phi[k] for k in keys])
    rng = np.random.default_rng(0)
    boot = []
    for _ in range(4000):
        i = rng.integers(0, len(keys), len(keys))
        if np.std(x[i]) > 0 and np.std(y[i]) > 0:
            boot.append(np.corrcoef(x[i], y[i])[0, 1])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    r = np.corrcoef(x, y)[0, 1]
    rho = stats.spearmanr(x, y).statistic
    print(f"X0a: {len(keys)} creators  Pearson r={r:.2f} [{lo:.2f}, {hi:.2f}]  Spearman rho={rho:.2f}")
    for llm in sorted({k[2] for k in keys}):
        ks = [k for k in keys if k[2] == llm]
        print(f"  {llm}: n={len(ks)} r={np.corrcoef([dec[k] for k in ks], [phi[k] for k in ks])[0, 1]:.2f}")
    # within-seed discrimination: does Phi-dec order the first and last creator of a B9 run like Phi?
    agree = tot = 0
    for llm in {k[2] for k in keys}:
        for s in range(10):
            f, l = ("B9", "first", llm, s), ("B9", "last", llm, s)
            if f in dec and l in dec and phi[f] != phi[l]:
                tot += 1
                agree += (dec[l] - dec[f]) * (phi[l] - phi[f]) > 0
    print(f"  first-vs-last order agreement: {agree}/{tot}")
    print("  gate: proceed to X1 if the lower CI bound of r is above 0.3 (target r >= .5)")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{a.runs}.json").write_text(json.dumps({"n": len(keys), "r": r, "ci": [lo, hi], "rho": rho,
                                                    "pairs": [[*k, dec[k], phi[k]] for k in keys]}, indent=1))


# ---------------------------------------------------------------- lifelong runs and Phi results
def load_runs(name_prefix: str) -> list[dict]:
    runs = []
    for r in _index():
        if r["smoke"] == "1" or not r["out_dir"] or not r["name"].startswith(name_prefix):
            continue
        for arch in (ROOT / r["out_dir"]).rglob("archive.json"):
            a = json.loads(arch.read_text())
            a["_dir"] = str(arch.parent)
            a["_elapsed_s"] = float(r["elapsed_s"] or 0)
            a["_state"] = r["state"]
            snaps = arch.parent / "snapshots.jsonl"
            a["_snapshots"] = [json.loads(x) for x in snaps.read_text().splitlines() if x.strip()] if snaps.exists() else []
            runs.append(a)
    return runs


def load_phi(name_prefix: str = "ace_phi", portfolio: str = "eval", families: str = "intervals,graphkit,matrixlite",
             budget: str = "4") -> dict:
    """(key, seed, model) -> Phi pooled over the measured folds, plus per-task outcomes per executor."""
    folds: dict[tuple, dict] = defaultdict(dict)
    for r in _index():
        if r["smoke"] == "1" or not r["out_dir"] or not r["name"].startswith(name_prefix):
            continue
        f = ROOT / r["out_dir"] / "phi.json"
        if not f.exists():
            continue
        for k, res in json.loads(f.read_text()).items():
            if res["portfolio"] != portfolio or ",".join(res["families"]) != families:
                continue
            for fold in res["folds"]:
                folds[(res["key"], res["seed"], res["model"])][fold] = res
    out = {}
    for ident, fs in folds.items():
        per = defaultdict(lambda: {"r0": set(), "rk": set(), "n": 0})
        for res in fs.values():
            for e, v in res["per_executor"].items():
                per[e]["r0"] |= set(v["resolved0"])
                per[e]["rk"] |= set(v["resolved"][budget])
                per[e]["n"] += v["n"]
        gains = {e: (len(v["rk"]) - len(v["r0"])) / max(1, v["n"]) for e, v in per.items()}
        out[ident] = {"phi": float(np.mean(list(gains.values()))) if gains else float("nan"), "gains": gains,
                      "folds": sorted(fs)}
    return out


def phi_table(runs: list[dict], phi: dict) -> list[dict]:
    rows = []
    for a in runs:
        for s in a["_snapshots"]:
            p = phi.get((s["key"], a["seed"], a["model"]))
            rows.append({"policy": a["policy"], "model": a["model"], "seed": a["seed"], "stream": a["stream_kind"],
                         "round": s["round"], "version": s["version"], "key": s["key"],
                         "phi": p["phi"] if p else None, "folds": p["folds"] if p else []})
    return rows


def decision_table(runs: list[dict]) -> list[dict]:
    rows = []
    for a in runs:
        ops = [d["op"] for d in a["decisions"]]
        ch = [d["evidence"].get("challenge") for d in a["decisions"] if d["evidence"].get("challenge")]
        scr = [d["evidence"].get("contract", {}).get("screened_out") for d in a["decisions"] if d.get("child")]
        rows.append({"policy": a["policy"], "model": a["model"], "seed": a["seed"], "stream": a["stream_kind"],
                     "rounds": len(ops), "forward": ops.count("forward"), "retain": ops.count("retain"),
                     "rollback": ops.count("rollback") + ops.count("reactivate"),
                     "children": sum(1 for d in a["decisions"] if d.get("child")),
                     "screened_out": sum(bool(x) for x in scr), "challenges": len(ch),
                     "mean_online_gain": float(np.mean([d["gain"] for d in a["decisions"]])) if ops else None,
                     "tokens": sum(d["tokens"] for d in a["decisions"]),
                     "retention": a["decisions"][-1].get("retention") if ops else None,
                     "elapsed_h": a["_elapsed_s"] / 3600, "versions": len(a["versions"]), "state": a["_state"]})
    return rows


def _print(rows: list[dict], keys: list[str]) -> None:
    print("  ".join(f"{k:>10s}" for k in keys))
    for r in rows:
        print("  ".join(f"{r[k]:>10.3f}" if isinstance(r[k], float) else f"{str(r[k]):>10s}" for k in keys))


def _summaries(dec: list[dict]) -> None:
    by = defaultdict(list)
    for r in dec:
        by[(r["model"], r["policy"])].append(r)
    keys = ["model", "policy", "n", "forward", "retain", "rollback", "screened", "challenges", "online", "Mtok", "h"]
    out = []
    for (m, p), rs in sorted(by.items()):
        out.append({"model": m.split(":")[0][-8:], "policy": p, "n": str(len(rs)),
                    "forward": float(np.mean([r["forward"] for r in rs])),
                    "retain": float(np.mean([r["retain"] for r in rs])),
                    "rollback": float(np.mean([r["rollback"] for r in rs])),
                    "screened": float(np.mean([r["screened_out"] for r in rs])),
                    "challenges": float(np.mean([r["challenges"] for r in rs])),
                    "online": float(np.mean([r["mean_online_gain"] or 0 for r in rs])),
                    "Mtok": float(np.mean([r["tokens"] for r in rs])) / 1e6,
                    "h": float(np.mean([r["elapsed_h"] for r in rs]))})
    _print(out, keys)


def _policy_contrasts(table: list[dict]) -> None:
    import statsmodels.formula.api as smf
    import pandas as pd
    df = pd.DataFrame([r for r in table if r["phi"] is not None])
    if df.empty:
        print("no Phi results yet")
        return
    print("\nPhi-eval (k=4) by round, mean over seeds")
    print(df.pivot_table(index=["model", "policy"], columns="round", values="phi", aggfunc="mean").round(3))
    print("\nH4: slope of Phi per 5 rounds (mixed model, random intercept per seed)")
    for (m, p), g in df.groupby(["model", "policy"]):
        if g["round"].nunique() < 2 or g["seed"].nunique() < 2:
            continue
        try:
            fit = smf.mixedlm("phi ~ round", g, groups=g["seed"]).fit(reml=True)
            b, se = fit.params["round"] * 5, fit.bse["round"] * 5
            print(f"  {m:18s} {p}: {b:+.3f} per 5 rounds (SE {se:.3f}, p={fit.pvalues['round']:.3f})")
        except Exception as e:                                   # singular fits on tiny pilots
            print(f"  {m:18s} {p}: fit failed ({type(e).__name__})")
    print("\nH5: mean Phi over checkpoints, paired by seed")
    auc = df.groupby(["model", "policy", "seed"])["phi"].mean().unstack("policy")
    ps = {}
    for m, g in auc.groupby(level="model"):
        for a_, b_ in (("P5", "P1"), ("P5", "P0")):
            if a_ in g and b_ in g:
                d = (g[a_] - g[b_]).dropna().tolist()
                if len(d) >= 2:
                    mean, lo, hi, p = _t_ci(d)
                    ps[(m, f"{a_}-{b_}")] = p
                    print(f"  {m:18s} {a_}-{b_}: {mean * 100:+.1f} pp [{lo * 100:+.1f}, {hi * 100:+.1f}] n={len(d)} p={p:.3f}")
    for k, p in _holm(ps).items():
        print(f"  Holm {k}: {p:.3f}")


def cmd_pilot(a) -> None:
    runs = load_runs(a.runs)
    dec = decision_table(runs)
    print(f"{len(runs)} lifelong runs")
    _summaries(dec)
    table = phi_table(runs, load_phi(a.phi))
    _policy_contrasts(table)
    # power: SD of paired seed differences in mean Phi (P5-P1) -> seeds for 80% power at 5 pp
    import pandas as pd
    df = pd.DataFrame([r for r in table if r["phi"] is not None])
    if not df.empty and {"P5", "P1"} <= set(df["policy"]):
        auc = df.groupby(["model", "policy", "seed"])["phi"].mean().unstack("policy")
        d = (auc["P5"] - auc["P1"]).dropna()
        if len(d) >= 2:
            sd = float(d.std(ddof=1))
            n = math.ceil(((1.96 + 0.84) * sd / 0.05) ** 2)
            print(f"\npower: SD of paired differences {sd * 100:.1f} pp -> {n} seeds for 80% power at 5 pp")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{a.runs}_decisions.json").write_text(json.dumps(dec, indent=1))
    (OUT / f"{a.runs}_phi.json").write_text(json.dumps(table, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("signal").add_argument("--runs", default="ace_x0b_signal",
                                          help="run name or prefix of per-cluster runs (ace_x0_signal: first portfolio)")
    for n, runs, phi in (("pilot", "ace_x0b_pilot", "ace_phi_x0"), ("main", "ace_x1_main", "ace_phi_x1")):
        s = sub.add_parser(n)
        s.add_argument("--runs", default=runs)
        s.add_argument("--phi", default=phi)
    a = ap.parse_args()
    {"signal": cmd_signal, "pilot": cmd_pilot, "main": cmd_pilot}[a.cmd](a)


if __name__ == "__main__":
    main()
