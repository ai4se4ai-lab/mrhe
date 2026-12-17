"""Behavioural evaluation of executor models on task sets (Step 8.5).

Q(E, D) = mean_t r(E, t) with r = 1 iff the hidden tests resolve the task.  Evaluations are
memoised per (structural model hash, task id): with deterministic decoding and the LLM
cache, re-evaluating an unchanged executor (or the unchanged prefix of a candidate) costs
no new LLM tokens, which is what makes paired candidate-vs-incumbent comparisons cheap.
"""
from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from ..domains.base import Domain, Task
from ..executor.metamodel import Executor
from ..executor.runtime import run
from ..llm import LLM, BudgetExhausted
from ..transform.rules import model_hash


@dataclass
class TaskRecord:
    task_id: str
    repo: str
    category: str
    resolved: bool
    f2p_frac: float
    p2p_ok: bool
    admissible: bool
    harness_error: str
    llm_calls: int
    tokens: int
    steps: int
    summary: dict
    edited_files: list[str]
    outcome_error: str = ""
    trace: list[dict] = field(default_factory=list)

    @property
    def r(self) -> float:
        return 1.0 if self.resolved else 0.0


@dataclass
class Evaluation:
    model: str
    records: dict[str, TaskRecord]

    def subset(self, ids) -> "Evaluation":
        return Evaluation(self.model, {i: self.records[i] for i in ids if i in self.records})

    @property
    def n(self) -> int:
        return len(self.records)

    def q(self) -> float:
        return sum(r.r for r in self.records.values()) / max(1, self.n)

    def q_by(self, attr: str = "repo") -> dict[str, float]:
        groups: dict[str, list[float]] = {}
        for r in self.records.values():
            groups.setdefault(getattr(r, attr), []).append(r.r)
        return {k: sum(v) / len(v) for k, v in groups.items()}

    def partial(self) -> float:
        return sum(r.f2p_frac * (1.0 if r.p2p_ok else 0.5) for r in self.records.values()) / max(1, self.n)

    def harness_errors(self) -> int:
        return sum(1 for r in self.records.values() if r.harness_error)

    def mean_tokens(self) -> float:
        return sum(r.tokens for r in self.records.values()) / max(1, self.n)

    def mean_calls(self) -> float:
        return sum(r.llm_calls for r in self.records.values()) / max(1, self.n)

    def inadmissible(self) -> int:
        return sum(1 for r in self.records.values() if not r.admissible)

    def failed(self) -> list[TaskRecord]:
        return [r for r in self.records.values() if not r.resolved]

    def resolved_ids(self) -> set[str]:
        return {i for i, r in self.records.items() if r.resolved}


class Evaluator:
    """Runs executors on tasks in parallel and memoises per-task records."""

    def __init__(self, domain: Domain, llm: LLM, workers: int = 4, keep_traces: bool = True):
        self.domain, self.llm, self.workers = domain, llm, workers
        self.keep_traces = keep_traces
        self.memo: dict[tuple[str, str], TaskRecord] = {}
        self.lock = threading.Lock()
        self.task_runs = 0          # episodes actually executed (memo misses)

    def _one(self, e: Executor, task: Task, purpose: str) -> TaskRecord:
        with self.llm.budget.purpose(purpose):
            res = run(e, task, self.domain, self.llm)
        out = self.domain.evaluate(task, res.edits)
        return TaskRecord(task.id, task.repo, task.category, out.resolved and not res.harness_error,
                          out.f2p_frac, out.p2p_ok, out.admissible, res.harness_error, res.llm_calls,
                          res.tokens, res.steps, res.store_summary, out.edited_files, out.error,
                          res.trace if self.keep_traces else [])

    def evaluate(self, e: Executor, tasks: list[Task], purpose: str = "executor") -> Evaluation:
        h = model_hash(e)
        todo = [t for t in tasks if (h, t.id) not in self.memo]
        if todo:
            with ThreadPoolExecutor(max_workers=max(1, self.workers)) as pool:
                futs = {t.id: pool.submit(self._one, e, t, purpose) for t in todo}
                for tid, f in futs.items():
                    rec = f.result()
                    with self.lock:
                        self.memo[(h, tid)] = rec
                        self.task_runs += 1
        return Evaluation(h, {t.id: self.memo[(h, t.id)] for t in tasks})
