"""Command-line interface: ``python -m mdrhe <command>``."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .llm import Budget, make_llm


def _llm(args, budget: float = float("inf")):
    llm = make_llm(args.model, budget=Budget(budget), cache_dir=None if args.no_cache else args.cache,
                   temperature=args.temperature, seed=args.seed)
    if getattr(args, "num_ctx", None) and hasattr(llm, "num_ctx"):
        llm.num_ctx = args.num_ctx
    return llm


def cmd_run(args):
    from .experiments.runner import Runner, make_config
    overrides = {k: v for k, v in {"steps": args.steps, "batch_size": args.batch, "task_change_step": args.change,
                                   "dev_per_type": args.dev, "max_candidates": args.candidates,
                                   "seed": args.seed, "executor": args.executor,
                                   "domain": args.domain, "swe_selection": args.swe_selection}.items() if v is not None}
    for b in args.baseline.split(","):
        cfg = make_config(b, **overrides)
        llm = _llm(args, args.budget)
        cllm = None
        tag = args.model.replace(':', '_')
        if args.creator_model:
            cllm = make_llm(args.creator_model, budget=llm.budget, cache_dir=None if args.no_cache else args.cache,
                            temperature=args.temperature, seed=args.seed)
            if args.num_ctx and hasattr(cllm, "num_ctx"):
                cllm.num_ctx = args.num_ctx
            tag += "+C_" + args.creator_model.replace(':', '_')
        out = Path(args.out) / f"{cfg.name}-{tag}-s{args.seed}"
        res = Runner(cfg, llm, out, creator_llm=cllm).run()
        print(json.dumps({k: res[k] for k in ("test", "actions", "counters", "committed_executor_transformations",
                                               "executor_candidates", "hot_applications", "final_creator",
                                               "final_executor", "seconds") if k in res}, indent=1))
        print(f"run directory: {out}")


def cmd_phi(args):
    from .evaluation.creator_eval import creator_capability, load_creators
    creators = load_creators(args.run)
    if args.versions:
        keep = {int(v) for v in args.versions.split(",")}
        creators = {k: v for k, v in creators.items() if k in keep}
    res = creator_capability(creators, _llm(args), seed=args.seed, rounds=args.rounds, per_type=args.per_type,
                             portfolio=args.portfolio.split(",") if args.portfolio else None)
    Path(args.run, "creator_capability.json").write_text(json.dumps(res, indent=1, default=str))
    for r in res["rows"]:
        print(f"C{r['creator']}: Phi={r['phi']:+.3f} delta={r['delta']} cumulative={r['cumulative']} {r['per_executor']}")
    print(f"negative transitions: {res['negative_transitions']}  monotonic: {res['monotonic']}")


def cmd_codegen(args):
    from .metamodels.executor import PORTFOLIO
    from .provenance.store import load_executor
    from .runtime.codegen import generate_langgraph
    E = load_executor(args.executor) if args.executor.endswith(".json") else PORTFOLIO[args.executor]()
    code = generate_langgraph(E)
    if args.out:
        Path(args.out).write_text(code)
        print(f"wrote {args.out}")
    else:
        print(code)


def cmd_ecore(args):
    from .metamodels.ecore_export import export_all
    for p in export_all(args.out):
        print(f"wrote {p}")


def cmd_report(args):
    from .evaluation.report import render
    print(render(args.run))


def cmd_compare(args):
    from .evaluation.report import compare
    print(compare(args.runs))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="mdrhe", description="Model-Driven Recursive Harness Engineering")
    ap.add_argument("--model", default="qwen2.5:7b", help="Ollama model name or 'mock'")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--cache", default=".cache/llm")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--num-ctx", type=int, help="model context window (Ollama num_ctx)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run evolution with a configuration (B0..B9, comma-separated)")
    r.add_argument("--baseline", default="B9")
    r.add_argument("--steps", type=int)
    r.add_argument("--batch", type=int)
    r.add_argument("--change", type=int, help="step at which enumeration tasks appear")
    r.add_argument("--dev", type=int, help="dev tasks per type for contract validation")
    r.add_argument("--candidates", type=int)
    r.add_argument("--executor", help="initial executor architecture")
    r.add_argument("--budget", type=float, default=float("inf"), help="cost units (1 = 1k tokens)")
    r.add_argument("--out", default="runs")
    r.add_argument("--domain", choices=["qa", "swe"], help="qa: synthetic benchmark; swe: SWE-bench Lite")
    r.add_argument("--swe-selection", help="JSON file with evo/dev/test instance ids (domain swe)")
    r.add_argument("--creator-model", help="optional separate model for the creator (variant; default: same as --model)")
    r.set_defaults(fn=cmd_run)
    p = sub.add_parser("phi", help="creator capability Phi(C_i) on held-out executors")
    p.add_argument("run")
    p.add_argument("--versions")
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--per-type", type=int, default=3)
    p.add_argument("--portfolio")
    p.set_defaults(fn=cmd_phi)
    g = sub.add_parser("codegen", help="generate a LangGraph program from an executor model")
    g.add_argument("executor", help="architecture name or path to an executor JSON model")
    g.add_argument("--out")
    g.set_defaults(fn=cmd_codegen)
    e = sub.add_parser("ecore", help="export metamodels as .ecore")
    e.add_argument("--out", default="metamodels")
    e.set_defaults(fn=cmd_ecore)
    cp = sub.add_parser("compare", help="compare run directories (held-out test results)")
    cp.add_argument("runs", nargs="+")
    cp.set_defaults(fn=cmd_compare)
    rp = sub.add_parser("report", help="summarise a run directory")
    rp.add_argument("run")
    rp.set_defaults(fn=cmd_report)
    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main(sys.argv[1:])
