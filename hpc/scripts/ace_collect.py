#!/usr/bin/env python3
"""Build the job specs of the lifelong study (ACE) and stage creator snapshots for Phi jobs.

  python hpc/scripts/ace_collect.py signal                       # X0a: Phi-dec of the 70 measured creators
  python hpc/scripts/ace_collect.py lifelong --name ace_x0_pilot --policies P1,P2,P5 --seeds 0-2
  python hpc/scripts/ace_collect.py lifelong --name ace_x1_main --policies P0,P1,P2,P3,P4,P5 --seeds 0-11
  python hpc/scripts/ace_collect.py phi --runs 'hpc/fetched/*/runs/acex1__*' --name ace_phi_x1
  python hpc/scripts/ace_collect.py phi --runs ... --select final --policies P1,P5 --portfolio original --name ace_x5_orig
  python hpc/scripts/ace_collect.py phi --runs ... --select final --extended --families gradebook,shipcalc,exprcalc ...
  python hpc/scripts/ace_collect.py phi --runs ... --select final --cross-model --name ace_x5_xmodel
  python hpc/scripts/ace_collect.py branch --runs ... --rounds-per-run 2 --seeds 0-4 --name ace_x4_branch

Cross-cluster decoding differs (Ollama batching), so all jobs of one (model, seed), lifelong runs and
their Phi jobs alike, are submitted to the same cluster; use --seeds and one spec per cluster.

Snapshots are copied to hpc/ace_snapshots/<model>/s<seed>/<key>.json, which `fleet.py deploy` ships to
the clusters, so a Phi job reads a small file from the code snapshot.  Phi results of identical creators
(same content key, seed, model, portfolio, libraries and fold) are measured once.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAP = ROOT / "hpc" / "ace_snapshots"
EXP = ROOT / "hpc" / "experiments"
MODELS = ["qwen3-coder:30b", "qwen3.8:27b"]
OTHER = {"qwen3-coder:30b": "qwen3.8:27b", "qwen3.8:27b": "qwen3-coder:30b"}
HELDOUT = "intervals,graphkit,matrixlite"

GRES = {"fir": "gpu:nvidia_h100_80gb_hbm3_3g.40gb:1", "rorqual": "gpu:nvidia_h100_80gb_hbm3_3g.40gb:1",
        "nibi": "gpu:nvidia_h100_80gb_hbm3_3g.40gb:1", "narval": "gpu:a100:1"}
PRE = "export MDRHE_CACHE=$PO_TMP/repairbench; "
CACHE = "--cache $PO_WORK/cache/llm_ace/{{llm}}"


def _resources(time: str, parallel: int = 40) -> dict:
    return {"cpus": 8, "mem": "48G", "gpus": 1, "gres": GRES, "time": time, "array_parallel": parallel}


def _seeds(s: str) -> list[int]:
    if "-" in s:
        a, b = s.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(x) for x in s.split(",")]


def _write(name: str, spec: dict) -> Path:
    path = EXP / f"{name}.json"
    path.write_text(json.dumps(spec, indent=1) + "\n")
    n = len(spec.get("include") or [])
    if spec.get("matrix"):
        n = 1
        for v in spec["matrix"].values():
            n *= len(v)
    print(f"wrote {path.relative_to(ROOT)} ({n} tasks)")
    return path


# ---------------------------------------------------------------- X0a
def cmd_signal(a) -> None:
    inc = []
    for src, versions, seeds in (("B9", ("first", "last"), range(10)), ("B10", ("last",), range(10)),
                                 ("A_no_phigate", ("last",), range(5))):
        for llm in MODELS:
            for seed in seeds:
                for v in versions:
                    d = ROOT / "hpc" / "phi_inputs_v3" / src / llm.replace(":", "_") / f"seed{seed}" / "creators"
                    if not d.exists():
                        continue
                    inc.append({"src": src, "version": v, "llm": llm, "seed": seed,
                                "pick": "head" if v == "first" else "tail"})
    cmd = (PRE + "D=hpc/phi_inputs_v3/{{src}}/$(echo {{llm}} | tr : _)/seed{{seed}}/creators; "
           "V=$(ls $D | sort -V | {{pick}} -n 1); "
           "bash hpc/bin/with_ollama.sh python -m mdrhe phi-snap --snapshot $D/$V --split dec --portfolio dec "
           "--steps 3 --budgets 3 --legacy-diagnostics --llm {{llm}} --seed {{seed}} --workers 8 " + CACHE +
           " --out $PO_OUT/dec_{{src}}_{{version}}.json")
    spec = {"_doc": "ACE X0a: Phi-dec of every creator whose Phi was measured in the original study "
                    "(validates the decision signal before it is used).",
            "name": "ace_x0_signal", "command": cmd, "matrix": {}, "include": inc,
            "env": {"PYTHONHASHSEED": "0"}, "resources": _resources("03:00:00"),
            "smoke": {"include": inc[:1], "command": cmd.replace("--steps 3 --budgets 3", "--steps 1 --budgets 1")
                      .replace("--portfolio dec", "--portfolio A5"), "resources": {"time": "00:45:00"}}}
    _write(a.name or "ace_x0_signal", spec)


# ---------------------------------------------------------------- X0 pilot, X1, X3
def cmd_lifelong(a) -> None:
    cmd = (PRE + "bash hpc/bin/with_ollama.sh python -m mdrhe lifelong --policy {{policy}} --stream {{stream}} "
           f"--rounds {a.rounds} --checkpoints {a.checkpoints} --llm {{{{llm}}}} --seed {{{{seed}}}} --workers 8 "
           "--out $PO_OUT --dec-cache $PO_WORK/ace/dec " + CACHE)
    spec = {"_doc": f"ACE lifelong creator evolution: {a.name}.", "name": a.name, "command": cmd,
            "matrix": {"policy": a.policies.split(","), "stream": a.streams.split(","),
                       "llm": a.models.split(","), "seed": _seeds(a.seeds)},
            "env": {"PYTHONHASHSEED": "0"}, "resources": _resources(a.time),
            "smoke": {"matrix": {"policy": ["P5"], "stream": [a.streams.split(",")[0]], "llm": [a.models.split(",")[0]],
                                 "seed": [0]},
                      "command": cmd.replace(f"--rounds {a.rounds} --checkpoints {a.checkpoints}",
                                             "--rounds 2 --checkpoints 0,2 --round-steps 2 --dec-steps 1"),
                      "resources": {"time": "02:00:00"}}}
    _write(a.name, spec)


# ---------------------------------------------------------------- Phi jobs from fetched runs
def _run_dirs(pattern: str) -> list[Path]:
    out = []
    for d in glob.glob(str(ROOT / pattern) if not pattern.startswith("/") else pattern):
        out += [p.parent for p in Path(d).rglob("archive.json")]
    return sorted(set(out))


def _archive(d: Path) -> dict:
    return json.loads((d / "archive.json").read_text())


def _stage(d: Path, vid: str, model: str, seed: int, key: str) -> str:
    dst = SNAP / model.replace(":", "_") / f"s{seed}" / f"{key}.json"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(d / "versions" / f"{vid}.json", dst)
    return str(dst.relative_to(ROOT))


def _measured(results_glob: str | None) -> set[str]:
    done = set()
    for f in glob.glob(str(ROOT / results_glob)) if results_glob else []:
        try:
            done |= set(json.loads(Path(f).read_text()))
        except (json.JSONDecodeError, OSError):
            pass
    return done


def _phi_spec(name: str, items: list[dict], a) -> None:
    fams = a.families
    flags = f"--portfolio {a.portfolio} --families {fams} --folds {a.folds} --steps {a.steps} --budgets {a.budgets}"
    if a.extended:
        flags += " --extended"
    cmd = (PRE + "bash hpc/bin/with_ollama.sh python -m mdrhe phi-snap --snapshot {{path}} " + flags +
           " --fold {{fold}} --llm {{llm}} --seed {{seed}} --workers 8 " + CACHE + " --out $PO_OUT/phi.json")
    spec = {"_doc": f"ACE Phi-eval of creator snapshots: {name}.", "name": name, "command": cmd, "matrix": {},
            "include": items, "env": {"PYTHONHASHSEED": "0"}, "resources": _resources(a.time),
            "smoke": {"include": items[:1], "command": cmd.replace(f"--steps {a.steps} --budgets {a.budgets}",
                                                                    "--steps 1 --budgets 1").replace(
                f"--portfolio {a.portfolio}", "--portfolio A6"), "resources": {"time": "00:45:00"}}}
    _write(name, spec)


def _items(sel: list[tuple], a) -> list[dict]:
    """sel: (run dir, version id, model, seed, key, meta); one job per (creator, measuring model, fold)."""
    done = _measured(a.skip_results)
    seen, items = set(), []
    fams = a.families
    for d, vid, model, seed, key, meta in sel:
        llm = OTHER[model] if a.cross_model else model
        path = _stage(d, vid, model, seed, key)
        for fold in range(a.folds):
            ident = (key, seed, llm, fold)
            rkey = f"{key}|crossfit|{a.portfolio}|{fams}|{a.folds}|[{fold}]|{llm}"
            if ident in seen or rkey in done:
                continue
            seen.add(ident)
            items.append({"path": path, "llm": llm, "seed": seed, "fold": fold, "key": key, **meta})
    return items


def cmd_phi(a) -> None:
    sel = []
    pols = set(a.policies.split(",")) if a.policies else None
    for d in _run_dirs(a.runs):
        ar = _archive(d)
        if pols and ar["policy"] not in pols:
            continue
        if a.seeds and ar["seed"] not in set(_seeds(a.seeds)):
            continue
        model, seed = ar["model"], ar["seed"]
        snaps = [json.loads(x) for x in (d / "snapshots.jsonl").read_text().splitlines() if x.strip()]
        if a.select == "final":
            snaps = snaps[-1:]
        elif a.select == "initial":
            snaps = snaps[:1]
        for s in snaps:
            sel.append((d, s["version"], model, seed, s["key"], {}))
    items = _items(sel, a)
    _phi_spec(a.name, items, a)


def cmd_branch(a) -> None:
    """X4: for sampled rounds of the selective policies, measure every option the controller had: the
    active version (retain), the child (forward) and, where one was challenged, the alternative (rollback)."""
    sel = []
    seeds = set(_seeds(a.seeds))
    for d in _run_dirs(a.runs):
        ar = _archive(d)
        if ar["seed"] not in seeds or ar["policy"] not in a.policies.split(","):
            continue
        cand = [r for r in ar["decisions"] if r.get("child")]
        h = lambda r: hashlib.sha256(f"{ar['policy']}:{ar['seed']}:{r['round']}".encode()).hexdigest()
        for r in sorted(cand, key=h)[: a.rounds_per_run]:
            opts = {"retain": r["active_before"], "forward": r["child"]}
            ch = (r.get("evidence") or {}).get("challenge")
            if ch:
                opts["rollback"] = ch["alternative"]
            for op, vid in opts.items():
                v = ar["versions"][vid]
                sel.append((d, vid, ar["model"], ar["seed"], v["key"], {}))
    _phi_spec(a.name, _items(sel, a), a)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("signal")
    s.add_argument("--name", default=None)
    s = sub.add_parser("lifelong")
    s.add_argument("--name", required=True)
    s.add_argument("--policies", default="P0,P1,P2,P3,P4,P5")
    s.add_argument("--streams", default="mixed")
    s.add_argument("--models", default=",".join(MODELS))
    s.add_argument("--seeds", default="0-11")
    s.add_argument("--rounds", type=int, default=15)
    s.add_argument("--checkpoints", default="0,5,10,15")
    s.add_argument("--time", default="24:00:00")
    for n in ("phi", "branch"):
        s = sub.add_parser(n)
        s.add_argument("--runs", required=True, help="glob of fetched run directories (relative to the repo)")
        s.add_argument("--name", required=True)
        s.add_argument("--policies", default=None if n == "phi" else "P2,P3,P4,P5")
        s.add_argument("--portfolio", default="eval")
        s.add_argument("--families", default=HELDOUT)
        s.add_argument("--extended", action="store_true")
        s.add_argument("--cross-model", action="store_true")
        s.add_argument("--folds", type=int, default=2)
        s.add_argument("--steps", type=int, default=4)
        s.add_argument("--budgets", default="2,4")
        s.add_argument("--skip-results", default=None, help="glob of phi.json files already measured")
        s.add_argument("--time", default="06:00:00")
        if n == "phi":
            s.add_argument("--select", default="checkpoints", choices=["checkpoints", "final", "initial"])
            s.add_argument("--seeds", default=None, help="only these seeds (pin a seed's jobs to one cluster)")
        else:
            s.add_argument("--seeds", default="0-4")
            s.add_argument("--rounds-per-run", type=int, default=2)
    a = ap.parse_args()
    {"signal": cmd_signal, "lifelong": cmd_lifelong, "phi": cmd_phi, "branch": cmd_branch}[a.cmd](a)


if __name__ == "__main__":
    main()
