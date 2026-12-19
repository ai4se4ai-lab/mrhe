"""Command line interface.

  python -m mdrhe tasks                                  # build and list RepairBench-Py tasks
  python -m mdrhe run --config B9 --llm sim --steps 6    # one evolution run
  python -m mdrhe compare --configs B0,B3,B9 --llm sim   # several configurations, same splits
  python -m mdrhe lifelong --policy P5 --rounds 15       # lifelong creator evolution (ACE)
  python -m mdrhe phi-snap --snapshot V3.json            # Phi of creator snapshots on a portfolio
  python -m mdrhe portfolio                              # list the generated executor portfolio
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


def run_lifelong(args) -> int:
    from .evolution.creator_controller import ControllerParams
    from .evolution.lifelong import LifelongRun
    dom = RepairBench()
    llm = _llm(args, Budget(total=args.budget))
    out = Path(args.out) / args.stream / args.policy / f"seed{args.seed}"
    params = ControllerParams(delta_c=args.delta_c)
    run = LifelongRun(args.policy, dom, llm, args.seed, out, args.stream, args.rounds, args.round_steps,
                      args.dec_steps, args.batch, args.workers,
                      tuple(int(x) for x in args.checkpoints.split(",") if x), args.dec_cache, params, log=_log)
    t0 = time.time()
    a = run.run()
    ops = [d["op"] for d in a.decisions]
    summary = {"policy": args.policy, "seed": args.seed, "model": args.llm, "stream": args.stream,
               "rounds": len(a.decisions), "active": a.active, "versions": len(a.versions),
               "ops": {o: ops.count(o) for o in sorted(set(ops))},
               "mean_gain": sum(d["gain"] for d in a.decisions) / max(1, len(a.decisions)),
               "tokens": sum(d["tokens"] for d in a.decisions), "seconds": round(time.time() - t0, 1),
               "budget": llm.budget.report()}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    _log(json.dumps({k: v for k, v in summary.items() if k != "budget"}))
    return 0


def _portfolio_names(spec: str) -> list[str]:
    from .executor.generator import portfolio
    if spec in ("eval", "dec", "evo"):
        return portfolio(spec)
    if spec == "original":
        return list(PHI_EXECUTORS)
    return spec.split(",")


def run_phi_snap(args) -> int:
    """Phi of one or more creator snapshots; results are keyed by the creator's content key."""
    from .evolution.phi import load_snapshot, measure
    from .splits import make_crossfit_splits
    dom = RepairBench(extended=args.extended)
    llm = _llm(args, Budget(total=args.budget))
    fams = args.families.split(",")
    folds = list(range(args.folds)) if args.fold is None else [args.fold]
    if args.split == "dec":
        # the decision measure Phi-dec: evolution libraries, adapt on evo/dev, score on within-library test
        from .evolution.lifelong import EVO_LIBRARIES
        from .splits import make_round_splits
        fams, folds = EVO_LIBRARIES, [0]
        split_list = [make_round_splits(dom.tasks(), fams, args.seed, 0, with_test=True)]
    else:
        split_list = [make_crossfit_splits(dom.tasks(), fams, args.seed, f, args.folds) for f in folds]
    budgets = tuple(int(x) for x in args.budgets.split(",")) if args.budgets else (args.steps,)
    out = Path(args.out)
    res = json.loads(out.read_text()) if out.exists() else {}
    for snap in args.snapshot:
        c, kn = load_snapshot(snap)
        t0 = time.time()
        r = measure(c, kn, dom, llm, split_list, _portfolio_names(args.portfolio), args.steps, budgets,
                    args.batch, args.workers, keep_diagnostics=not args.legacy_diagnostics, log=_log)
        r.update({"snapshot": str(snap), "portfolio": args.portfolio, "families": fams, "folds": folds,
                  "split": args.split, "legacy_diagnostics": args.legacy_diagnostics,
                  "n_folds": args.folds, "seed": args.seed, "model": args.llm, "seconds": round(time.time() - t0, 1)})
        res[f"{r['key']}|{args.split}|{args.portfolio}|{','.join(fams)}|{args.folds}|{folds}|{args.llm}"] = r
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, indent=1))
        _log(f"{snap}: phi=" + " ".join(f"k{k}={v:+.3f}" for k, v in r["phi"].items()))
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
    ll = sub.add_parser("lifelong", help="lifelong creator evolution over a stream of executors (ACE)")
    ll.add_argument("--policy", default="P5", choices=["P0", "P1", "P2", "P3", "P4", "P5"])
    ll.add_argument("--stream", default="mixed", choices=["mixed", "shift", "recurring"])
    ll.add_argument("--rounds", type=int, default=15)
    ll.add_argument("--round-steps", type=int, default=4)
    ll.add_argument("--dec-steps", type=int, default=3)
    ll.add_argument("--checkpoints", default="0,5,10,15")
    ll.add_argument("--delta-c", type=float, default=0.03)
    ll.add_argument("--dec-cache", default=None, help="directory of Phi-dec results shared by the policies")
    ps = sub.add_parser("phi-snap", help="Phi of creator snapshots (version JSON files) on a portfolio")
    ps.add_argument("--snapshot", nargs="+", required=True)
    ps.add_argument("--portfolio", default="eval", help="eval | dec | evo | original | comma-separated names")
    ps.add_argument("--families", default=HELDOUT)
    ps.add_argument("--split", default="crossfit", choices=["crossfit", "dec"],
                    help="crossfit: Phi-eval on --families; dec: Phi-dec on the evolution libraries")
    ps.add_argument("--folds", type=int, default=2)
    ps.add_argument("--fold", type=int, default=None, help="evaluate a single fold (for parallel jobs)")
    ps.add_argument("--steps", type=int, default=4)
    ps.add_argument("--budgets", default="2,4")
    ps.add_argument("--extended", action="store_true", help="include the RepairBench-Py extension libraries")
    ps.add_argument("--legacy-diagnostics", action="store_true",
                    help="replace the creator's diagnostics as the original Phi measurement did")
    ps.add_argument("--out", required=True)
    for p in (ll, ps):
        p.add_argument("--llm", default="sim")
        p.add_argument("--sim-skill", type=float, default=0.0)
        p.add_argument("--seed", type=int, default=0)
        p.add_argument("--batch", type=int, default=6)
        p.add_argument("--workers", type=int, default=8)
        p.add_argument("--num-ctx", type=int, default=16384)
        p.add_argument("--cache", default=None)
        p.add_argument("--budget", type=float, default=float("inf"))
    ll.add_argument("--out", default="runs/ace")
    pf = sub.add_parser("portfolio", help="list the generated executor portfolio")
    pf.add_argument("--render", action="store_true")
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
    if args.cmd == "lifelong":
        return run_lifelong(args)
    if args.cmd == "phi-snap":
        return run_phi_snap(args)
    if args.cmd == "portfolio":
        from .executor.generator import SPECS, generated
        for n, sp in SPECS.items():
            print(f"{n:4s} {sp.role:5s} {'+'.join(sp.weaknesses):6s} top_k={sp.top_k} n_files={sp.n_files} "
                  f"analysis={sp.analysis} repro={sp.repro} validation={sp.validation} retries={sp.retries} "
                  f"max_chars={sp.max_chars}")
            if args.render:
                print(generated(n).render())
        return 0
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
