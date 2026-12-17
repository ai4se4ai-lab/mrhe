"""SWE-bench Lite as an MD-RHE domain (RQ5).

* A task is a SWE-bench Lite instance whose evaluation image is available locally; its task type is the
  repository (django, sympy, pytest, ...), so a new repository in the stream changes the task distribution.
* The workspace is a read-only copy of the repository's Python files at the base commit, extracted once
  from the instance image into ``$MDRHE_SWE_CACHE/src/<id>`` and read lazily.
* The hidden oracle is the official SWE-bench harness (Docker).  Results are cached per (instance, patch).
* Visible checks available to the executor: ``apply`` and ``compile`` run locally on the edited files;
  ``tests`` additionally runs the agent's own reproduction snippet in the instance container (SWE-bench
  provides no separate public tests).
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Mapping
from pathlib import Path

from .base import Domain, Edit, Outcome, Task, Workspace, apply_edits, patch_hash, unified_diff

ROOT = Path(os.environ.get("MDRHE_SWE_CACHE", Path(__file__).resolve().parents[2] / ".cache" / "swe"))
DATASET = "princeton-nlp/SWE-bench_Lite"
ARCH = "arm64" if platform.machine() in ("aarch64", "arm64") else "x86_64"


def image_name(iid: str) -> str:
    return f"sweb.eval.{ARCH}.{iid.lower()}"


def gold_files(patch: str) -> list[str]:
    return sorted(set(re.findall(r"^diff --git a/(\S+) b/", patch or "", re.M)))


def is_test_path(p: str) -> bool:
    parts = p.split("/")
    return any(x in ("tests", "test", "testing") for x in parts[:-1]) or parts[-1].startswith("test_") \
        or parts[-1] == "conftest.py"


_src_lock = threading.Lock()


def source_dir(iid: str) -> Path:
    d = ROOT / "src" / iid
    if (d / ".complete").exists():
        return d
    with _src_lock:
        if (d / ".complete").exists():
            return d
        d.mkdir(parents=True, exist_ok=True)
        cmd = ["docker", "run", "--rm", "--network", "none", "-v", f"{d.resolve()}:/out", image_name(iid),
               "bash", "-c", "cd /testbed && git ls-files '*.py' | tar cf - -T - | tar xf - -C /out "
                             f"&& chown -R {os.getuid()}:{os.getgid()} /out"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"cannot extract source for {iid}: {r.stderr[-400:]}")
        (d / ".complete").write_text("ok")
    return d


class LazyFiles(Mapping):
    """Read-only mapping path -> text over an extracted source tree."""

    def __init__(self, root: Path):
        self.root = root
        self._keys = sorted(str(p.relative_to(root)) for p in root.rglob("*.py"))
        self._set = set(self._keys)
        self._cache: dict[str, str] = {}

    def __getitem__(self, k: str) -> str:
        if k not in self._set:
            raise KeyError(k)
        v = self._cache.get(k)
        if v is None:
            v = self._cache[k] = (self.root / k).read_text(errors="replace")
        return v

    def __iter__(self):
        return iter(self._keys)

    def __len__(self) -> int:
        return len(self._keys)

    def __contains__(self, k) -> bool:
        return k in self._set


class SWEWorkspace(Workspace):
    def is_test(self, path: str) -> bool:
        return is_test_path(path)

    def mentioned_files(self, text: str) -> list[str]:
        """Large repositories: explicit paths/modules, plus definitions of code-like identifiers only
        (snake_case, CamelCase, dotted or called names), at most ten files."""
        out: list[str] = []
        words = set(re.findall(r"`([A-Za-z_][\w.]*)`|([A-Za-z_]\w*)\(", text))
        names = {a or b for a, b in words}
        names |= set(re.findall(r"\b([a-z]+_[a-z_0-9]+|[A-Z][a-z0-9]+[A-Z]\w+)\b", text))
        names = {n.split(".")[-1] for n in names if len(n) > 3}
        for f in self.source_files():
            mod = f[:-3].replace("/", ".")
            if f in text or mod in text:
                out.append(f)
        if names:
            for f in self.source_files():
                if len(out) >= 10:
                    break
                if f in out:
                    continue
                if any(re.search(rf"^\s*(def|class)\s+{re.escape(n)}\b", self.files[f], re.M) for n in names
                       if n in self.files[f]):
                    out.append(f)
        return out[:10]


def _compile_errors(files: dict[str, str]) -> list[str]:
    errs = []
    for f, text in files.items():
        try:
            compile(text, f, "exec")
        except SyntaxError as e:
            errs.append(f"{f}:{e.lineno}: SyntaxError: {e.msg}")
    return errs


class SWEBenchLite(Domain):
    name = "swebench_lite"

    def __init__(self, ids: list[str] | None = None, max_repos: int | None = None):
        rows = json.loads((ROOT / "lite.json").read_text())
        avail = self._available_images()
        rows = [r for r in rows if (ids is None or r["instance_id"] in ids) and r["instance_id"].lower() in avail]
        self._tasks = []
        for r in rows:
            f2p = json.loads(r["FAIL_TO_PASS"]) if isinstance(r["FAIL_TO_PASS"], str) else r["FAIL_TO_PASS"]
            p2p = json.loads(r["PASS_TO_PASS"]) if isinstance(r["PASS_TO_PASS"], str) else r["PASS_TO_PASS"]
            gold = gold_files(r["patch"])
            self._tasks.append(Task(r["instance_id"], r["repo"].split("/")[-1], r["problem_statement"],
                                    "ML" if len(gold) > 1 else "SL", oracle={
                                        "ref_files": gold, "f2p": f2p, "p2p": p2p, "repo": r["repo"],
                                        "mentioned_files": [], "distance": "unknown"}))
        self._ws: dict[str, SWEWorkspace] = {}
        self._ws_order: list[str] = []
        self._lock = threading.Lock()
        self._eval_lock = threading.Lock()
        self.eval_dir = ROOT / "eval"

    @staticmethod
    def _available_images() -> set[str]:
        try:
            out = subprocess.run(["docker", "images", "--format", "{{.Repository}}"], capture_output=True,
                                 text=True, timeout=60).stdout
        except (OSError, subprocess.TimeoutExpired):
            return set()
        pre = f"sweb.eval.{ARCH}."
        return {x[len(pre):] for x in out.split() if x.startswith(pre)}

    def tasks(self) -> list[Task]:
        return list(self._tasks)

    def workspace(self, task: Task) -> Workspace:
        with self._lock:
            ws = self._ws.get(task.id)
            if ws is None:
                ws = self._ws[task.id] = SWEWorkspace(LazyFiles(source_dir(task.id)))
                self._ws_order.append(task.id)
                if len(self._ws_order) > 16:                      # bound memory: keep recent workspaces
                    self._ws.pop(self._ws_order.pop(0), None)
                if not task.oracle["mentioned_files"]:
                    task.oracle["mentioned_files"] = ws.mentioned_files(task.issue)
                    task.oracle["distance"] = "local" if set(task.oracle["ref_files"]) & \
                        set(task.oracle["mentioned_files"]) else "distant"
            return ws

    # ------------------------------------------------------------------ patches
    def _patched(self, task: Task, edits: list[Edit]) -> tuple[dict[str, str], dict[str, str], list[str]]:
        files = self.workspace(task).files
        before = {e.file: files[e.file] for e in edits if e.file in files}
        after, errors = apply_edits(before, edits)
        return before, after, errors

    def _diff(self, task: Task, edits: list[Edit]) -> str:
        before, after, _ = self._patched(task, edits)
        return unified_diff(before, after)

    # ------------------------------------------------------------------ oracle
    def evaluate(self, task: Task, edits: list[Edit]) -> Outcome:
        edited = sorted({e.file for e in edits})
        admissible = not any(is_test_path(f) for f in edited)
        if not edits:
            return Outcome(False, 0.0, True, [], admissible, "empty patch")
        before, after, errors = self._patched(task, edits)
        changed = sorted(f for f in after if after[f] != before.get(f))
        if not changed:
            return Outcome(False, 0.0, True, edited, admissible, "; ".join(errors)[:300] or "no change")
        diff = unified_diff(before, after)
        r = self._harness(task.id, diff)
        resolved = bool(r.get("resolved")) and admissible
        return Outcome(resolved, r.get("f2p_frac", 0.0), r.get("p2p_frac", 0.0) >= 1.0, changed, admissible,
                       ("; ".join(errors) + " " + r.get("error", "")).strip()[:300])

    def _harness(self, iid: str, diff: str) -> dict:
        h = hashlib.sha256(diff.encode()).hexdigest()[:16]
        p = self.eval_dir / iid / f"{h}.json"
        if p.exists():
            return json.loads(p.read_text())
        with self._eval_lock:            # the official harness is run one patch at a time per process
            if p.exists():
                return json.loads(p.read_text())
            rid = f"mdrhe_{uuid.uuid4().hex[:10]}"
            work = ROOT / "harness"
            work.mkdir(parents=True, exist_ok=True)
            pf = work / f"{rid}.jsonl"
            pf.write_text(json.dumps({"instance_id": iid, "model_name_or_path": "mdrhe", "model_patch": diff}) + "\n")
            cmd = [sys.executable, "-m", "swebench.harness.run_evaluation", "--dataset_name", DATASET,
                   "--predictions_path", str(pf), "--instance_ids", iid, "--namespace", "none",
                   "--cache_level", "instance", "--max_workers", "1", "--timeout",
                   os.environ.get("MDRHE_SWE_TIMEOUT", "900"), "--run_id", rid]
            with (work / f"{rid}.log").open("w") as lf:
                subprocess.run(cmd, cwd=work, stdout=lf, stderr=subprocess.STDOUT)
            rep = work / "logs" / "run_evaluation" / rid / "mdrhe" / iid / "report.json"
            res = {"resolved": False, "f2p_frac": 0.0, "p2p_frac": 0.0}
            if rep.exists():
                d = json.loads(rep.read_text())[iid]
                ts = d.get("tests_status", {})
                f2p, p2p = ts.get("FAIL_TO_PASS", {}), ts.get("PASS_TO_PASS", {})
                nf = len(f2p.get("success", [])) + len(f2p.get("failure", []))
                npp = len(p2p.get("success", [])) + len(p2p.get("failure", []))
                res = {"resolved": bool(d.get("resolved")),
                       "f2p_frac": round(len(f2p.get("success", [])) / nf, 4) if nf else 0.0,
                       "p2p_frac": round(len(p2p.get("success", [])) / npp, 4) if npp else 1.0}
            else:
                res["error"] = "harness: no report"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(res))
            return res

    # ------------------------------------------------------------------ visible checks
    def visible_check(self, task: Task, edits: list[Edit], level: str, reproduction: str | None) -> dict:
        h = patch_hash(edits)
        if not edits:
            return {"status": "FAIL", "patch_hash": h, "level": level, "messages": ["empty patch"]}
        before, after, errors = self._patched(task, edits)
        if errors:
            return {"status": "FAIL", "patch_hash": h, "level": level, "messages": errors[:3]}
        changed = {f: t for f, t in after.items() if t != before.get(f)}
        errs = _compile_errors(changed)
        if errs or level in ("apply", "compile") or not reproduction:
            return {"status": "FAIL" if errs else "PASS", "patch_hash": h, "level": level, "messages": errs[:3]}
        ok, msg = self._run_reproduction(task.id, unified_diff(before, after), reproduction)
        return {"status": "PASS" if ok else "FAIL", "patch_hash": h, "level": level,
                "messages": [] if ok else [f"reproduction: {msg}"], "ran": 1}

    def _run_reproduction(self, iid: str, diff: str, code: str) -> tuple[bool, str]:
        script = ("source /opt/miniconda3/bin/activate testbed >/dev/null 2>&1; cd /testbed && "
                  "git apply -v /tmp/p.diff >/dev/null 2>&1 || exit 97; timeout 120 python /tmp/r.py")
        tmp = ROOT / "repro" / uuid.uuid4().hex[:12]
        tmp.mkdir(parents=True, exist_ok=True)
        (tmp / "p.diff").write_text(diff)
        (tmp / "r.py").write_text(code)
        try:
            r = subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", f"{tmp.resolve()}:/tmp/in:ro",
                                image_name(iid), "bash", "-c", "cp /tmp/in/* /tmp/ && " + script],
                               capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            return False, "timeout"
        finally:
            for f in tmp.iterdir():
                f.unlink()
            tmp.rmdir()
        if r.returncode == 97:
            return False, "patch does not apply"
        return r.returncode == 0, (r.stderr or r.stdout)[-300:]
