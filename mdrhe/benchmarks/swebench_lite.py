"""SWE-bench Lite as an MDRHE task domain (software repair).

* Tasks are SWE-bench Lite instances; the task *type* is the repository (e.g. ``django``),
  so a new repository appearing in the stream is a task-distribution change (Sec. 12).
* The executor works on a read-only copy of the repository at the instance's base commit,
  extracted from the instance's evaluation image (``sweb.eval.<arch>.<id>``).
* The oracle is the official SWE-bench harness (Docker): a patch is *resolved* iff all
  FAIL_TO_PASS and PASS_TO_PASS tests pass.  Results are cached by (instance, patch hash),
  so identical patches produced by different harness versions are evaluated once.

Scoring.  ``resolved`` is the headline metric.  Because resolution is rare for small
models, the evolution signal uses a shaped oracle score (documented in the report):

    score = 1                                   if resolved
          = 0.05*[non-empty patch] + 0.25*[patch edits a gold file]
            + 0.5*f2p_frac*(1 if p2p_frac == 1 else 0.5)   otherwise   (max 0.8)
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
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .search import BM25

ROOT = Path(os.environ.get("MDRHE_SWE_CACHE", Path(__file__).resolve().parents[2] / ".cache" / "swe"))
DATASET = "princeton-nlp/SWE-bench_Lite"
ARCH = "arm64" if platform.machine() in ("aarch64", "arm64") else "x86_64"


def image_name(iid: str) -> str:
    return f"sweb.eval.{ARCH}.{iid.lower()}"


def repo_type(repo: str) -> str:
    return repo.split("/")[-1]


def patch_files(patch: str) -> list[str]:
    return sorted(set(re.findall(r"^diff --git a/(\S+) b/", patch or "", re.M)))


@dataclass
class SWETask:
    id: str
    split: str
    type: str                       # repository short name
    question: str                   # issue text (problem statement)
    answer: Any                     # gold files (for display only; scoring uses the harness)
    gold_docs: list[str]            # files edited by the gold patch (localisation oracle)
    repo: str = ""
    base_commit: str = ""
    fail_to_pass: list[str] = field(default_factory=list)
    pass_to_pass: list[str] = field(default_factory=list)
    kind: str = "swe"


def load_instances(ids: list[str] | None = None) -> dict[str, dict]:
    cache = ROOT / "lite.json"
    if cache.exists():
        rows = json.loads(cache.read_text())
    else:
        from datasets import load_dataset
        rows = [dict(r) for r in load_dataset(DATASET, split="test")]
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(rows))
    by = {r["instance_id"]: r for r in rows}
    return {i: by[i] for i in ids} if ids else by


def make_task(row: dict, split: str) -> SWETask:
    f2p = row["FAIL_TO_PASS"]
    p2p = row["PASS_TO_PASS"]
    f2p = json.loads(f2p) if isinstance(f2p, str) else f2p
    p2p = json.loads(p2p) if isinstance(p2p, str) else p2p
    gold = patch_files(row["patch"])
    return SWETask(row["instance_id"], split, repo_type(row["repo"]), row["problem_statement"], gold, gold,
                   row["repo"], row["base_commit"], f2p, p2p)


# ---------------------------------------------------------------------------
# repository access (read-only source at the base commit)
# ---------------------------------------------------------------------------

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


def is_test_path(p: str) -> bool:
    parts = p.split("/")
    return any(x in ("tests", "test", "testing") for x in parts[:-1]) or parts[-1].startswith("test_") \
        or parts[-1] == "conftest.py"


def _code_text(path: str, text: str) -> str:
    """Searchable rendering: path and identifiers weighted up, camelCase split."""
    names = re.findall(r"^\s*(?:class|def)\s+(\w+)", text, re.M)
    head = " ".join([path.replace("/", " ").replace(".py", "")] * 3 + names * 2)
    body = text[:20000]
    camel = re.sub(r"([a-z])([A-Z])", r"\1 \2", head + " " + body)
    return head + " " + camel


class RepoIndex:
    def __init__(self, iid: str):
        self.iid = iid
        self.root = source_dir(iid)
        self.files = sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*.py"))
        self.code_files = [f for f in self.files if not is_test_path(f)]
        self._text: dict[str, str] = {}
        self._bm25: BM25 | None = None

    def read(self, path: str) -> str | None:
        if path not in self._text:
            p = self.root / path
            if not p.is_file():
                return None
            self._text[path] = p.read_text(errors="replace")
        return self._text[path]

    @property
    def bm25(self) -> BM25:
        if self._bm25 is None:
            self._bm25 = BM25({f: _code_text(f, self.read(f) or "") for f in self.code_files})
        return self._bm25

    def search(self, query: str, k: int) -> list[str]:
        q = re.sub(r"([a-z])([A-Z])", r"\1 \2", query[:6000])
        return self.bm25.search(query + " " + q, k)

    def resolve(self, path: str) -> str | None:
        """Map a path mentioned by the LLM or the issue to a repository file."""
        path = path.strip().strip("`'\"").lstrip("./")
        if path in self._set():
            return path
        cands = [f for f in self.files if f.endswith("/" + path) or path.endswith("/" + f) or path.endswith(f)]
        return min(cands, key=len) if cands else None

    def _set(self) -> set[str]:
        if not hasattr(self, "_fs"):
            self._fs = set(self.files)
        return self._fs


_indexes: dict[str, RepoIndex] = {}
_idx_lock = threading.Lock()


def repo_index(iid: str) -> RepoIndex:
    with _idx_lock:
        if iid not in _indexes:
            if len(_indexes) > 24:
                _indexes.pop(next(iter(_indexes)))
            _indexes[iid] = RepoIndex(iid)
        return _indexes[iid]


# ---------------------------------------------------------------------------
# oracle: the SWE-bench harness
# ---------------------------------------------------------------------------

def as_patch(x: Any) -> str:
    """Unrestricted (non-MDE) harnesses may deliver non-text answers: they count as no patch."""
    return x if isinstance(x, str) else ""


def patch_hash(patch: str) -> str:
    return hashlib.sha256((patch or "").encode()).hexdigest()[:16]


class PatchOracle:
    def __init__(self, workers: int = 8, timeout: int = 600, python: str | None = None):
        self.workers = workers
        self.timeout = timeout
        self.python = python or sys.executable
        self.dir = ROOT / "eval"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.calls = 0
        self.seconds = 0.0

    def _path(self, iid: str, patch: str) -> Path:
        return self.dir / iid / f"{patch_hash(patch)}.json"

    def cached(self, iid: str, patch: str) -> dict | None:
        if not (patch or "").strip():
            return {"resolved": False, "applied": False, "f2p_frac": 0.0, "p2p_frac": 0.0, "empty": True}
        p = self._path(iid, patch)
        return json.loads(p.read_text()) if p.exists() else None

    def evaluate(self, pairs: list[tuple[str, str]]) -> dict[tuple[str, str], dict]:
        """Evaluate (instance id, patch) pairs, running the harness for uncached ones."""
        out: dict[tuple[str, str], dict] = {}
        todo: dict[tuple[str, str], None] = {}
        for iid, patch in pairs:
            r = self.cached(iid, patch)
            if r is not None:
                out[(iid, patch_hash(patch))] = r
            else:
                todo[(iid, patch)] = None
        # one harness run can hold one patch per instance: split into rounds
        rounds: list[dict[str, str]] = []
        for iid, patch in todo:
            for rd in rounds:
                if iid not in rd:
                    rd[iid] = patch
                    break
            else:
                rounds.append({iid: patch})
        for rd in rounds:
            self._run(rd)
            for iid, patch in rd.items():
                r = self.cached(iid, patch) or {"resolved": False, "applied": False, "f2p_frac": 0.0,
                                                 "p2p_frac": 0.0, "error": "no report"}
                out[(iid, patch_hash(patch))] = r
        return out

    def _run(self, preds: dict[str, str]) -> None:
        with self.lock:
            self.calls += 1
            t0 = time.time()
            rid = f"mdrhe_{uuid.uuid4().hex[:10]}"
            work = ROOT / "harness"
            work.mkdir(parents=True, exist_ok=True)
            pf = work / f"{rid}.jsonl"
            with pf.open("w") as f:
                for iid, patch in preds.items():
                    f.write(json.dumps({"instance_id": iid, "model_name_or_path": "mdrhe", "model_patch": patch}) + "\n")
            cmd = [self.python, "-m", "swebench.harness.run_evaluation", "--dataset_name", DATASET,
                   "--predictions_path", str(pf), "--instance_ids", *preds, "--namespace", "none",
                   "--cache_level", "instance", "--max_workers", str(min(self.workers, len(preds))),
                   "--timeout", str(self.timeout), "--run_id", rid]
            log = work / f"{rid}.log"
            with log.open("w") as lf:
                subprocess.run(cmd, cwd=work, stdout=lf, stderr=subprocess.STDOUT)
            for iid, patch in preds.items():
                rep = work / "logs" / "run_evaluation" / rid / "mdrhe" / iid / "report.json"
                res: dict[str, Any] = {"resolved": False, "applied": False, "f2p_frac": 0.0, "p2p_frac": 0.0}
                if rep.exists():
                    d = json.loads(rep.read_text())[iid]
                    ts = d.get("tests_status", {})
                    f2p, p2p = ts.get("FAIL_TO_PASS", {}), ts.get("PASS_TO_PASS", {})
                    nf = len(f2p.get("success", [])) + len(f2p.get("failure", []))
                    npp = len(p2p.get("success", [])) + len(p2p.get("failure", []))
                    res = {"resolved": bool(d.get("resolved")), "applied": bool(d.get("patch_successfully_applied")),
                           "f2p_frac": round(len(f2p.get("success", [])) / nf, 4) if nf else 0.0,
                           "p2p_frac": round(len(p2p.get("success", [])) / npp, 4) if npp else 1.0}
                else:
                    il = work / "logs" / "run_evaluation" / rid / "mdrhe" / iid / "run_instance.log"
                    txt = il.read_text(errors="replace") if il.exists() else ""
                    res["error"] = ("patch_apply_failed" if "Patch Apply Failed" in txt or "apply patch" in txt.lower()
                                    else "timeout" if "Timeout" in txt else "harness_error")
                p = self._path(iid, patch)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps(res))
            self.seconds += time.time() - t0


_oracle: PatchOracle | None = None


def oracle() -> PatchOracle:
    global _oracle
    if _oracle is None:
        _oracle = PatchOracle(workers=int(os.environ.get("MDRHE_SWE_WORKERS", "8")),
                              timeout=int(os.environ.get("MDRHE_SWE_TIMEOUT", "600")))
    return _oracle


def score(task: SWETask, patch: str) -> dict[str, Any]:
    patch = as_patch(patch)
    r = oracle().cached(task.id, patch)
    if r is None:
        r = oracle().evaluate([(task.id, patch)])[(task.id, patch_hash(patch))]
    files = patch_files(patch)
    file_hit = bool(set(files) & set(task.gold_docs))
    if r.get("resolved"):
        s = 1.0
    else:
        s = 0.05 * bool(files) + 0.25 * file_hit + 0.5 * r.get("f2p_frac", 0.0) * (
            1.0 if r.get("p2p_frac", 0.0) >= 1.0 else 0.5)
    return {"score": round(s, 4), "resolved": bool(r.get("resolved")), "file_hit": file_hit,
            "applied": bool(r.get("applied")), "f2p_frac": r.get("f2p_frac", 0.0),
            "p2p_frac": r.get("p2p_frac", 0.0), "harness_error": r.get("error")}


def task_features(task: SWETask) -> dict[str, Any]:
    q = task.question
    return {"inferred_type": task.type, "repo": task.type,
            "has_traceback": "Traceback" in q,
            "has_code": "```" in q or bool(re.search(r"^\s{4}\S", q, re.M)),
            "mentions_path": bool(re.search(r"[\w/]+\.py", q)),
            "issue_length": len(q)}


# ---------------------------------------------------------------------------
# worlds (splits)
# ---------------------------------------------------------------------------

@dataclass
class SWEWorld:
    split: str
    tasks: list[SWETask]
    docs: dict[str, str] = field(default_factory=dict)   # unused (interface compatibility)
    kind: str = "swe"

    def prefetch(self, pairs: list[tuple[SWETask, str]]) -> None:
        oracle().evaluate([(t.id, as_patch(p)) for t, p in pairs])


def build_worlds(selection: dict[str, list[str]]) -> dict[str, SWEWorld]:
    rows = load_instances()
    return {split: SWEWorld(split, [make_task(rows[i], split) for i in ids]) for split, ids in selection.items()}


def prepare(ids: list[str], workers: int = 6) -> None:
    """Extract sources and build code indexes ahead of a run."""
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(source_dir, ids))
