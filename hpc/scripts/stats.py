#!/usr/bin/env python3
"""Effect sizes with confidence intervals for paired configuration comparisons (Phase C4).

For a reference configuration (default B9) and every other configuration X of the same base model:
  * dq       difference of test resolution rates, mean over seeds, with a 95% two-level cluster bootstrap CI
             (resample seeds, then test tasks within each seed; 4000 replicates)
  * W/L, p   paired wins and losses over all test tasks and seeds, exact two-sided sign test
  * OR       odds ratio of resolving a task under the reference, from a mixed-effects logistic regression
             resolved ~ config + (1 | task) + (1 | seed)   (statsmodels BinomialBayesMixedGLM, variational Bayes),
             with a 95% credible interval

    python hpc/scripts/stats.py --runs mainv3 [--ref B9] [--json runs/stats_v3.json]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import load, sign_test, test_ids  # noqa: E402


def table(rows, llm, cfg):
    out = []
    for r in rows:
        if r["llm"] != llm or r["config"] != cfg:
            continue
        res = set(r["s"]["test"]["resolved"])
        for t in test_ids(r["seed"]):
            out.append({"seed": r["seed"], "task": t, "y": int(t in res)})
    return pd.DataFrame(out)


def bootstrap_dq(a: pd.DataFrame, b: pd.DataFrame, n: int = 4000, rng=None) -> tuple[float, float, float, float]:
    """Crossed (seed x task) bootstrap of the difference of mean test rates.

    Tasks are crossed with seeds (held-out tasks occur in every seed, evolution-library tasks in some),
    so seeds and task identities are resampled independently: a resampled task contributes to every
    resampled seed whose test set contains it, with weight equal to its multiplicity.
    Returns the point estimate, the 95% percentile interval, and a two-sided bootstrap p-value."""
    rng = rng or np.random.default_rng(0)
    m = a.merge(b, on=["seed", "task"], suffixes=("_a", "_b"))
    seeds = sorted(m.seed.unique())
    tasks = sorted(m.task.unique())
    si = {x: i for i, x in enumerate(seeds)}
    ti = {x: i for i, x in enumerate(tasks)}
    D = np.zeros((len(seeds), len(tasks)))
    M = np.zeros((len(seeds), len(tasks)))
    for r in m.itertuples():
        D[si[r.seed], ti[r.task]] = r.y_a - r.y_b
        M[si[r.seed], ti[r.task]] = 1.0
    point = float(np.mean((D * M).sum(1) / M.sum(1)))
    reps = []
    for _ in range(n):
        sw = np.bincount(rng.integers(0, len(seeds), len(seeds)), minlength=len(seeds)).astype(float)
        tw = np.bincount(rng.integers(0, len(tasks), len(tasks)), minlength=len(tasks)).astype(float)
        W = M * tw[None, :]
        den = W.sum(1)
        ok = (sw > 0) & (den > 0)
        per = (D * W).sum(1)[ok] / den[ok]
        reps.append(float(np.average(per, weights=sw[ok])))
    reps = np.asarray(reps)
    lo, hi = np.percentile(reps, [2.5, 97.5])
    pb = float(min(1.0, 2 * min((reps <= 0).mean(), (reps >= 0).mean())))
    return point, float(lo), float(hi), pb


def mixed_or(a: pd.DataFrame, b: pd.DataFrame) -> tuple[float, float, float] | None:
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
    d = pd.concat([a.assign(ref=1), b.assign(ref=0)], ignore_index=True)
    d["seed"] = d.seed.astype(str)
    if d.y.nunique() < 2:
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            md = BinomialBayesMixedGLM.from_formula("y ~ ref", {"task": "0 + C(task)", "seed": "0 + C(seed)"}, d)
            fit = md.fit_vb()
        i = list(md.exog_names).index("ref")
        mu, sd = float(fit.fe_mean[i]), float(fit.fe_sd[i])
        return math.exp(mu), math.exp(mu - 1.96 * sd), math.exp(mu + 1.96 * sd)
    except Exception as ex:  # pragma: no cover - reported, not fatal
        print("  mixed model failed:", ex)
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--ref", default="B9")
    ap.add_argument("--json")
    a = ap.parse_args()
    rows = load(a.runs.split(","))
    out = []
    for llm in sorted({r["llm"] for r in rows}):
        cfgs = sorted({r["config"] for r in rows if r["llm"] == llm})
        if a.ref not in cfgs:
            continue
        ref = table(rows, llm, a.ref)
        print(f"\n=== {llm}: {a.ref} vs X   (dq = q({a.ref}) - q(X), 95% CI;  OR from mixed logistic model)")
        res = []
        for c in cfgs:
            if c == a.ref:
                continue
            x = table(rows, llm, c)
            common = sorted(set(ref.seed) & set(x.seed))
            ra, xb = ref[ref.seed.isin(common)], x[x.seed.isin(common)]
            if ra.empty:
                continue
            dq, lo, hi, pb = bootstrap_dq(ra, xb)
            m = ra.merge(xb, on=["seed", "task"], suffixes=("_a", "_b"))
            w, l_ = int(((m.y_a == 1) & (m.y_b == 0)).sum()), int(((m.y_a == 0) & (m.y_b == 1)).sum())
            res.append(dict(llm=llm, ref=a.ref, other=c, seeds=common, dq=dq, ci=[lo, hi], p_boot=pb,
                            wins=w, losses=l_, p=sign_test(w, l_), **{"or": mixed_or(ra, xb)}))
        # Holm correction of the bootstrap p-values within each model
        order = sorted(range(len(res)), key=lambda i: res[i]["p_boot"])
        run_max = 0.0
        for rank, i in enumerate(order):
            run_max = max(run_max, min(1.0, (len(res) - rank) * res[i]["p_boot"]))
            res[i]["p_holm"] = run_max
        for r in res:
            orr = r["or"]
            ors = f"OR {orr[0]:.2f} [{orr[1]:.2f}, {orr[2]:.2f}]" if orr else "OR -"
            print(f"  vs {r['other']:14s} n_seeds={len(r['seeds']):2d}  dq={r['dq']:+.3f} [{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}]"
                  f"  p_boot={r['p_boot']:.3f} holm={r['p_holm']:.3f}{' *' if r['p_holm'] < 0.05 else ''}"
                  f"  W/L {r['wins']}/{r['losses']} p_sign={r['p']:.4f}  {ors}")
        out.extend(res)
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
