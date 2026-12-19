"""RepairBench-Py: a Docker-free, controlled repository-repair benchmark.

Each *family* is a small multi-module Python library with a hidden test suite.  Each *fault*
re-introduces a realistic defect (off-by-one, missing validation, copy-paste divergence, ...)
into one file (SL, single-location) or several files (ML, multi-location).  The issue text is
written from the reporter's perspective and names only the public entry point, so for
"distant" faults the reported symptom and the defect live in different files, as in the study
guide's running example (parse_date -> core/calendar.py).

Hidden tests decide resolution: a patch resolves a task iff every FAIL_TO_PASS and every
PASS_TO_PASS test passes.  F2P/P2P sets are computed automatically at build time by running
the hidden suite on the original and on the faulty library.  Tests run in a fresh interpreter
(``python -I``) with a per-test timeout, so evaluation needs no container and takes ~0.1 s.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import pkgutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from ..base import Domain, Edit, Outcome, Task, Workspace, apply_edits, patch_hash

CACHE = Path(os.environ.get("MDRHE_CACHE", Path(__file__).resolve().parents[3] / ".cache")) / "repairbench"

RUNNER = r'''
import json, signal, sys, traceback, importlib
sys.path.insert(0, sys.argv[1])
tests = json.load(open(sys.argv[2]))
def _alarm(*a):
    raise TimeoutError("test timed out")
signal.signal(signal.SIGALRM, _alarm)
res = {}
for name, code in tests:
    for m in [k for k in list(sys.modules) if k.split(".")[0] in TOP]:
        del sys.modules[m]
    signal.alarm(3)
    try:
        exec(compile(code, name, "exec"), {"__name__": "__test__"})
        res[name] = "pass"
    except AssertionError as e:
        res[name] = "fail: " + (str(e) or "assertion failed")[:300]
    except BaseException as e:
        res[name] = "error: " + type(e).__name__ + ": " + str(e)[:300]
    finally:
        signal.alarm(0)
print("@@RESULT@@" + json.dumps(res))
'''


def run_tests(files: dict[str, str], tests: list[tuple[str, str]], timeout: float = 60.0) -> dict[str, str]:
    """Materialise ``files`` in a temp dir and run ``tests`` [(name, code)] in a fresh interpreter."""
    top = sorted({f.split("/")[0] for f in files if f.endswith(".py") and "/" in f})
    with tempfile.TemporaryDirectory(prefix="rb_") as d:
        # A malformed patch can name a path that escapes the sandbox, collides with a
        # package directory or is otherwise unwritable: score it as failing, never crash.
        try:
            for f, src in files.items():
                p = Path(d, f).resolve()
                if Path(d).resolve() not in p.parents:
                    raise OSError(f"path outside sandbox: {f!r}")
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(src)
        except OSError as e:
            return {n: f"error: invalid patch layout: {str(e)[:200]}" for n, _ in tests}
        Path(d, "_tests.json").write_text(json.dumps(tests))
        Path(d, "_runner.py").write_text(f"TOP = {top!r}\n" + RUNNER)
        try:
            r = subprocess.run([sys.executable, "-I", str(Path(d, "_runner.py")), d, str(Path(d, "_tests.json"))],
                               capture_output=True, text=True, timeout=timeout, cwd=d)
        except subprocess.TimeoutExpired:
            return {n: "error: suite timeout" for n, _ in tests}
        out = r.stdout.split("@@RESULT@@")
        if len(out) < 2:
            err = (r.stderr or "no output")[-300:]
            return {n: f"error: {err}" for n, _ in tests}
        return json.loads(out[-1])


def _compile_errors(files: dict[str, str], changed: list[str]) -> list[str]:
    errs = []
    for f in changed:
        if f.endswith(".py"):
            try:
                compile(files[f], f, "exec")
            except SyntaxError as e:
                errs.append(f"{f}:{e.lineno}: SyntaxError: {e.msg}")
    return errs


def load_families(extended: bool = False) -> dict[str, object]:
    from . import families, families_x
    out = {}
    for pkg in (families, families_x) if extended else (families,):
        for m in pkgutil.iter_modules(pkg.__path__):
            mod = importlib.import_module(f"{pkg.__name__}.{m.name}")
            if hasattr(mod, "FILES"):
                out[mod.NAME] = mod
    return dict(sorted(out.items()))


def _public_file(tests: list[tuple[str, str]]) -> str:
    lines = ['"""Visible regression tests shipped with the repository."""', ""]
    for name, code in tests:
        lines.append(f"def {name}():")
        lines.extend("    " + l for l in code.strip().splitlines())
        lines.append("")
    return "\n".join(lines)


def _mutate(files: dict[str, str], edits: list[tuple[str, str, str]]) -> dict[str, str]:
    out = dict(files)
    for f, old, new in edits:
        if out[f].count(old) != 1:
            raise ValueError(f"fault anchor must occur exactly once in {f}: {old!r}")
        out[f] = out[f].replace(old, new)
    return out


def build_tasks(verbose: bool = False, extended: bool = False) -> list[Task]:
    fams = load_families(extended)
    sig = hashlib.sha256()
    for name, mod in fams.items():
        sig.update(Path(mod.__file__).read_bytes())
    sig.update(RUNNER.encode())
    key = sig.hexdigest()[:16]
    cache = CACHE / f"tasks-{key}.json"
    if cache.exists():
        return [Task(**d) for d in json.loads(cache.read_text())]
    tasks: list[Task] = []
    for name, mod in fams.items():
        tests = list(mod.TESTS)
        base = run_tests(mod.FILES, tests)
        bad = {k: v for k, v in base.items() if v != "pass"}
        if bad:
            raise ValueError(f"family {name}: tests fail on the original library: {bad}")
        for fault in mod.FAULTS:
            buggy = _mutate(mod.FILES, fault["edits"])
            res = run_tests(buggy, tests)
            f2p = sorted(k for k, v in res.items() if v != "pass")
            p2p = sorted(k for k, v in res.items() if v == "pass")
            if not f2p:
                raise ValueError(f"{name}/{fault['id']}: fault not detected by the hidden tests")
            public = [(n, c) for n, c in tests if n in getattr(mod, "PUBLIC", []) and n in p2p]
            repo = dict(buggy)
            repo["tests/test_public.py"] = _public_file(public)
            ref_files = sorted({f for f, _, _ in fault["edits"]})
            ws = Workspace(repo)
            mentioned = ws.mentioned_files(fault["issue"])
            distance = "local" if set(ref_files) & set(mentioned) else "distant"
            cat = "ML" if len(ref_files) > 1 else "SL"
            tid = f"{name}-{fault['id']}"
            tasks.append(Task(id=tid, repo=name, issue=fault["issue"].strip(), category=cat, oracle={
                "files": repo, "tests": tests, "f2p": f2p, "p2p": p2p, "public": [n for n, _ in public],
                "ref_files": ref_files, "mentioned_files": mentioned, "distance": distance,
                "reference_edits": [[f, new, old] for f, old, new in fault["edits"]],
                "kind": fault.get("kind", ""),
            }))
            if verbose:
                print(f"{tid:28s} {cat} {distance:8s} f2p={len(f2p)} p2p={len(p2p)} refs={ref_files} mentioned={mentioned}")
    CACHE.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps([t.__dict__ for t in tasks]))
    return tasks


class RepairBench(Domain):
    name = "repairbench"

    def __init__(self, extended: bool = False):
        self._tasks = build_tasks(extended=extended)
        self._ws: dict[str, Workspace] = {}
        self._cache: dict[tuple[str, str], Outcome] = {}
        self._lock = threading.Lock()

    def tasks(self) -> list[Task]:
        return list(self._tasks)

    def workspace(self, task: Task) -> Workspace:
        ws = self._ws.get(task.id)
        if ws is None:
            ws = self._ws[task.id] = Workspace(task.oracle["files"])
        return ws

    def evaluate(self, task: Task, edits: list[Edit]) -> Outcome:
        key = (task.id, patch_hash(edits))
        with self._lock:
            if key in self._cache:
                return self._cache[key]
        files = task.oracle["files"]
        edited = sorted({e.file for e in edits})
        ws = self.workspace(task)
        admissible = not any(ws.is_test(f) for f in edited)
        if not edits:
            out = Outcome(False, 0.0, True, [], admissible, "empty patch")
        else:
            patched, errors = apply_edits(files, edits)
            changed = [f for f in patched if patched[f] != files.get(f)]
            errs = errors + _compile_errors(patched, changed)
            if errors and not changed:
                out = Outcome(False, 0.0, True, edited, admissible, "; ".join(errors)[:300])
            else:
                res = run_tests(patched, task.oracle["tests"])
                f2p, p2p = task.oracle["f2p"], task.oracle["p2p"]
                f2p_frac = sum(res.get(n) == "pass" for n in f2p) / len(f2p)
                p2p_ok = all(res.get(n) == "pass" for n in p2p)
                resolved = f2p_frac == 1.0 and p2p_ok and admissible
                out = Outcome(resolved, f2p_frac, p2p_ok, sorted(set(changed)), admissible,
                              "; ".join(errs)[:300])
        with self._lock:
            self._cache[key] = out
        return out

    def visible_check(self, task: Task, edits: list[Edit], level: str, reproduction: str | None) -> dict:
        files = task.oracle["files"]
        h = patch_hash(edits)
        if not edits:
            return {"status": "FAIL", "patch_hash": h, "level": level, "messages": ["empty patch"]}
        patched, errors = apply_edits(files, edits)
        if errors:
            return {"status": "FAIL", "patch_hash": h, "level": level, "messages": errors[:3]}
        changed = [f for f in patched if patched[f] != files.get(f)]
        errs = _compile_errors(patched, changed)
        if errs or level == "apply" or level == "compile":
            return {"status": "FAIL" if errs else "PASS", "patch_hash": h, "level": level, "messages": errs[:3]}
        tests = [(n, c) for n, c in task.oracle["tests"] if n in task.oracle["public"]]
        if reproduction:
            tests.append(("reproduction", reproduction))
        res = run_tests(patched, tests) if tests else {}
        failed = [f"{k}: {v}" for k, v in res.items() if v != "pass"]
        return {"status": "FAIL" if failed else "PASS", "patch_hash": h, "level": level,
                "messages": failed[:4], "ran": len(res)}
