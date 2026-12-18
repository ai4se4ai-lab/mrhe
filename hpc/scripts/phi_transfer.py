"""RQ2 analysis: creator quality Phi (phi_v3) and cross-run creator transfer (transfer spec).

    python hpc/scripts/phi_transfer.py [--phi-tag phiv3] [--transfer-tag transferv3] [--main-tag mainv3]
"""
import argparse
import json
import random
from collections import defaultdict
from math import comb
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def task_vars(path: Path):
    run_dir = next(p for p in path.parents if p.parent.name == "runs")
    tid = int(path.relative_to(run_dir).parts[1])
    run = json.loads((run_dir / "run.json").read_text())
    return next(t["vars"] for t in run["tasks"] if t["id"] == tid)


def sign_p(w, l):
    n = w + l
    if n == 0:
        return 1.0
    k = min(w, l)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def boot_ci(diffs, reps=None, seed=None):
    """95% t-interval of the mean paired difference over seeds (small n: 5 or 10 seeds)."""
    from scipy import stats
    n = len(diffs)
    if n < 2:
        return diffs[0], diffs[0]
    m, se = mean(diffs), stats.sem(diffs)
    h = se * stats.t.ppf(0.975, n - 1)
    return m - h, m + h


def phi_rows(tag):
    out = {}
    for f in sorted(ROOT.glob(f"hpc/fetched/*/runs/{tag}__*/tasks/*/out/phi_*.json")):
        v = task_vars(f)
        d = json.loads(f.read_text())
        (ver, rec), = d.items()  # one creator version per file
        out[(v["src"], v["version"], v["llm"], v["seed"])] = rec
    return out


def report_phi(tag):
    rows = phi_rows(tag)
    if not rows:
        print("no phi results")
        return
    print("== Phi by source / version / model (mean over seeds)")
    groups = defaultdict(list)
    for (src, ver, llm, seed), r in rows.items():
        groups[(src, ver, llm)].append(r["phi"])
    for k in sorted(groups):
        print(f"  {k[0]:14s} {k[1]:6s} {k[2]:18s} n={len(groups[k]):2d}  Phi={mean(groups[k]):+.3f}")
    execs = sorted({e for r in rows.values() for e in r["per_executor"]})
    for llm in sorted({k[2] for k in rows}):
        for a, b, label in ((("B9", "last"), ("B9", "first"), "B9 last - first"),
                            (("B9", "last"), ("A_no_phigate", "last"), "B9 last - no-gate last")):
            seeds = sorted(s for (src, ver, l, s) in rows if (src, ver) == a and l == llm
                           and (b[0], b[1], llm, s) in rows)
            if not seeds:
                continue
            d = [rows[(*a, llm, s)]["phi"] - rows[(*b, llm, s)]["phi"] for s in seeds]
            w = l_ = 0
            for s in seeds:
                for e in execs:
                    ga = rows[(*a, llm, s)]["per_executor"][e]["gain"]
                    gb = rows[(*b, llm, s)]["per_executor"][e]["gain"]
                    w += ga > gb + 1e-9
                    l_ += gb > ga + 1e-9
            lo, hi = boot_ci(d)
            print(f"  {llm:18s} {label:24s} n={len(seeds):2d}  dPhi={mean(d):+.3f} [{lo:+.3f}, {hi:+.3f}]  "
                  f"executor-seed W/L {w}/{l_} p={sign_p(w, l_):.3f}")
        print(f"  {llm} per-executor mean gain (B9 first -> last):")
        for e in execs:
            f_ = [r["per_executor"][e]["gain"] for (src, ver, l, s), r in rows.items() if (src, ver, l) == ("B9", "first", llm)]
            l2 = [r["per_executor"][e]["gain"] for (src, ver, l, s), r in rows.items() if (src, ver, l) == ("B9", "last", llm)]
            q0 = [r["per_executor"][e]["q0"] for (src, ver, l, s), r in rows.items() if (src, ver, l) == ("B9", "first", llm)]
            if f_ and l2:
                print(f"    {e:9s} q0={mean(q0):.3f}  first={mean(f_):+.3f}  last={mean(l2):+.3f}")


def summaries(tag, cfg):
    out = {}
    for f in ROOT.glob(f"hpc/fetched/*/runs/{tag}__*/tasks/*/out/{cfg}/seed*/summary.json"):
        s = json.loads(f.read_text())
        if s.get("status") in ("completed", "suspended"):
            out[f] = (task_vars(f), s)
    return out.values()


def report_transfer(ttag, mtag):
    base = {(v["llm"], v["seed"]): s for v, s in summaries(mtag, "B9")}
    xs = list(summaries(ttag, "B9X"))
    if not xs:
        print("no transfer results")
        return
    print("== Transfer: B9X (started from a learned creator) vs B9 (started from C0), same model and seed")
    groups = defaultdict(list)
    for v, s in xs:
        b = base.get((v["llm"], v["seed"]))
        if b:
            groups[(v["kind"], v["llm"])].append((s, b))
    for (kind, llm), ps in sorted(groups.items()):
        d = [s["test"]["q"] - b["test"]["q"] for s, b in ps]
        lo, hi = boot_ci(d)
        tok = mean(s["evolution_tokens"] for s, _ in ps) / mean(b["evolution_tokens"] for _, b in ps)
        acc = mean(s["counters"]["accepted"] for s, _ in ps), mean(b["counters"]["accepted"] for _, b in ps)
        q0 = mean(s["test"]["q"] for s, _ in ps), mean(b["test"]["q"] for _, b in ps)
        print(f"  {kind:6s} {llm:18s} n={len(ps)}  q B9X={q0[0]:.3f} B9={q0[1]:.3f}  dq={mean(d):+.3f} [{lo:+.3f}, {hi:+.3f}]"
              f"  tokens x{tok:.2f}  accepted {acc[0]:.1f} vs {acc[1]:.1f}  steps {mean(s['steps_done'] for s,_ in ps):.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phi-tag", default="phiv3")
    ap.add_argument("--transfer-tag", default="transferv3")
    ap.add_argument("--main-tag", default="mainv3")
    a = ap.parse_args()
    report_phi(a.phi_tag)
    report_transfer(a.transfer_tag, a.main_tag)


if __name__ == "__main__":
    main()
