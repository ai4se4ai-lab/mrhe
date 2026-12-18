"""Command line interface.

  python -m mdrhe tasks                                  # build and list RepairBench-Py tasks
  python -m mdrhe run --config B9 --llm sim --steps 6    # one evolution run
  python -m mdrhe compare --configs B0,B3,B9 --llm sim   # several configurations, same splits
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from .baselines import DESCRIPTIONS, make_config
from .domains.repairbench import RepairBench
from .evolution.engine import Engine
from .executor.metamodel import PHI_EXECUTORS, PORTFOLIO
from .llm import Budget, make_llm
from .splits import make_splits

DEFAULT_FAMILIES = "datelib,ledger,inventory,textkit,geometry,units,confkit,jobqueue,csvtools"
HELDOUT = "intervals,graphkit,matrixlite"


def _domain(args):
    if getattr(args, "domain", "repairbench") == "swebench":
        from .domains.swebench import SWEBenchLite
        if args.families == DEFAULT_FAMILIES:
            args.families = "django,sympy"
        if args.heldout == HELDOUT:
            args.heldout = "pytest"
        return SWEBenchLite()
    return RepairBench()


def _llm(args, budget):
    cache = args.cache or os.environ.get("MDRHE_LLM_CACHE") or str(Path(".cache") / "llm" / args.llm.replace("/", "_").replace(":", "_"))
    llm = make_llm(args.llm, budget, cache_dir=cache, seed=args.seed, num_ctx=args.num_ctx)
    if args.llm == "sim":
        llm.skill = args.sim_skill
    return llm


def _log(*a):
    print(*a, flush=True)


def run_one(args, name: str, out_root: Path, log=_log) -> dict:
    dom = _domain(args)
    fams = args.families.split(",")
    held = [f for f in args.heldout.split(",") if f] if args.heldout else []
    splits = make_splits(dom.tasks(), fams, args.seed, heldout_families=held)
    budget = Budget(total=args.budget)
    llm = _llm(args, budget)
    cfg = make_config(name, steps=args.steps, batch=args.batch, workers=args.workers, candidates=args.candidates,
                      plateau_k=getattr(args, "plateau_k", None))
    out = out_root / name / f"seed{args.seed}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "timeline.jsonl").write_text("")
    creator = knowledge = None
    if getattr(args, "init_creator", None):
        # cross-run transfer (Phase B3): start from the last creator of another run, with its rule statistics
        from .evolution.phi import creator_versions, load_creator
        creator, knowledge = load_creator(args.init_creator, creator_versions(args.init_creator)[-1])
        creator.frozen, creator.version = False, 0
        knowledge.seen_task_types, knowledge.seen_failure_types = set(), set()
        knowledge.pending, knowledge.unresolved, knowledge.experiences = [], {}, []
    eng = Engine(cfg, dom, llm, PORTFOLIO[args.executor](), splits, out, creator=creator, knowledge=knowledge, log=log)
    s = eng.run()
    log(f"[{name}] test q={s['test']['q']:.3f} (initial {s['test']['q_initial']:.3f})  dev q={s['dev']['q']:.3f}  "
        f"E{s['executor']['version']} C{s['creator']['version']}  accepted={s['counters']['accepted']} "
        f"evol_tokens={s['evolution_tokens']}  runs={s['task_runs']}  {s['seconds']}s")
    return s


def run_phi(args) -> int:
    from .evolution.phi import creator_versions, load_creator, phi
    dom = RepairBench()
    vs = creator_versions(args.run_dir)
    if args.versions == "first,last":
        vs = sorted({vs[0], vs[-1]})
    elif args.versions in ("first", "last"):
        vs = [vs[0] if args.versions == "first" else vs[-1]]
    elif args.versions != "all":
        vs = [int(x) for x in args.versions.split(",")]
    splits = make_splits(dom.tasks(), args.families.split(","), args.seed)
    llm = _llm(args, Budget(total=args.budget))
    res = {}
    for v in vs:
        c, kn = load_creator(args.run_dir, v)
        r = phi(c, kn, dom, llm, splits, args.executors.split(","), args.steps, args.batch, args.workers)
        res[v] = r
        _log(f"C{v}: phi={r['phi']:+.3f}  " + "  ".join(f"{k}:{x['q0']:.2f}->{x['q']:.2f}" for k, x in r["per_executor"].items()))
    Path(args.out or Path(args.run_dir, "phi.json")).write_text(json.dumps(res, indent=1))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="mdrhe")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("run", "compare"):
        p = sub.add_parser(name)
        p.add_argument("--config", default="B9")
        p.add_argument("--configs", default="B0,B3,B9")
        p.add_argument("--llm", default="sim")
        p.add_argument("--sim-skill", type=float, default=0.0)
        p.add_argument("--executor", default="pipeline", choices=sorted(PORTFOLIO))
        p.add_argument("--families", default=DEFAULT_FAMILIES)
        p.add_argument("--heldout", default=HELDOUT)
        p.add_argument("--steps", type=int, default=8)
        p.add_argument("--batch", type=int, default=6)
        p.add_argument("--candidates", type=int, default=3)
        p.add_argument("--workers", type=int, default=8)
        p.add_argument("--seed", type=int, default=0)
        p.add_argument("--budget", type=float, default=float("inf"))
        p.add_argument("--num-ctx", type=int, default=16384)
        p.add_argument("--cache", default=None)
        p.add_argument("--out", default="runs/dev")
        p.add_argument("--domain", default="repairbench", choices=["repairbench", "swebench"])
        p.add_argument("--init-creator", default=None, help="run directory whose last creator starts this run")
        p.add_argument("--plateau-k", type=int, default=None)
    ph = sub.add_parser("phi", help="creator quality Phi per creator version of a run (RQ2)")
    ph.add_argument("--run-dir", required=True)
    ph.add_argument("--versions", default="all", help="'all', 'first,last' or comma-separated numbers")
    ph.add_argument("--executors", default=",".join(PHI_EXECUTORS))
    ph.add_argument("--families", default=HELDOUT)
    ph.add_argument("--steps", type=int, default=6)
    ph.add_argument("--out", default=None, help="file for the results (default: <run-dir>/phi.json)")
    ph.add_argument("--batch", type=int, default=6)
    ph.add_argument("--workers", type=int, default=8)
    ph.add_argument("--seed", type=int, default=0)
    ph.add_argument("--llm", default="sim")
    ph.add_argument("--sim-skill", type=float, default=0.0)
    ph.add_argument("--num-ctx", type=int, default=16384)
    ph.add_argument("--cache", default=None)
    ph.add_argument("--budget", type=float, default=float("inf"))
    t = sub.add_parser("tasks")
    t.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd == "tasks":
        from collections import Counter
        ts = RepairBench().tasks()
        print(len(ts), Counter((x.category, x.oracle["distance"]) for x in ts))
        return 0
    if args.cmd == "phi":
        return run_phi(args)
    out = Path(args.out)
    names = [args.config] if args.cmd == "run" else args.configs.split(",")
    res = {}
    for n in names:
        print(f"== {n}: {DESCRIPTIONS.get(n, '')}", flush=True)
        res[n] = run_one(args, n, out)
    if len(res) > 1:
        print("\nconfig  test_q  initial  dev_q  accepted  evol_tokens  runs")
        for n, s in res.items():
            print(f"{n:7s} {s['test']['q']:.3f}   {s['test']['q_initial']:.3f}    {s['dev']['q']:.3f}  "
                  f"{s['counters']['accepted']:8d}  {s['evolution_tokens']:11d}  {s['task_runs']}")
    return 0
