"""Behavioural validation through contracts K_E = <O, P, B, eps> (Sec. 9.1).

The contract is owned by the stable infrastructure. A creator's EvaluationStrategy may
only make acceptance *stricter* (e.g. a larger minimum gain), never weaker.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from ..benchmarks.synthetic import Task, World
from ..llm import LLM, BudgetExhausted
from ..metamodels.core import content_hash
from ..metamodels.executor import ExecutorHarness
from ..metamodels.runtime import ExecutionEvidence
from ..metamodels.transformation import ValidationSpec
from ..runtime.interpreter import run_executor
from ..runtime.monitor import extract_evidence


@dataclass
class BehavioralContract:
    objectives: list[str] = field(default_factory=lambda: ["score"])
    preservation_tolerance: float = 0.10   # eps per previously supported task type
    min_gain: float = 0.02                 # noise floor for accepting an improvement
    max_mean_search_calls: float = 20.0    # B
    max_mean_llm_calls: float = 30.0
    max_cost_increase: float = 2.5         # relative increase in mean tokens/task allowed

    def limits(self) -> dict[str, int]:
        return {"max_search_calls": int(self.max_mean_search_calls), "max_llm_calls": int(self.max_mean_llm_calls),
                "max_steps": 40}


@dataclass
class EvalReport:
    executor_hash: str
    executor_version: int
    n: int
    score: float
    by_type: dict[str, float]
    evidence_recall: float
    search_calls: float
    llm_calls: float
    tokens: float
    invalid: int
    evidences: list[ExecutionEvidence] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    def summary(self) -> dict[str, Any]:
        return {**self.extra, "version": self.executor_version, "n": self.n, "score": round(self.score, 4),
                "by_type": {k: round(v, 4) for k, v in self.by_type.items()},
                "evidence_recall": round(self.evidence_recall, 4), "search_calls": round(self.search_calls, 2),
                "llm_calls": round(self.llm_calls, 2), "tokens": round(self.tokens, 1), "invalid": self.invalid}


def run_tasks(E: ExecutorHarness, tasks: list, world, llm: LLM, check: bool = True) -> list[tuple[Any, Any, float]]:
    """Run E on tasks -> [(task, RunResult, tokens)]. SWE tasks run concurrently (I/O bound
    on the model server and Docker); the harness oracle is then evaluated in one batch."""
    import os
    from concurrent.futures import ThreadPoolExecutor

    def one(t):
        try:
            return run_executor(E, t, world, llm, check=check)
        except BudgetExhausted:
            raise
        except Exception as e:  # unrestricted (non-MDE) harnesses may crash the runtime
            from ..runtime.nodes import RunContext
            from ..runtime.interpreter import RunResult
            return RunResult(t.id, "", "invalid_harness", RunContext(t.question, 0, 0, 0), 0.0, repr(e)[:200])

    swe = bool(tasks) and getattr(tasks[0], "kind", "qa") == "swe"
    par = int(os.environ.get("MDRHE_PARALLEL", "4")) if swe else 1
    before = llm.usage.tokens
    if par > 1 and len(tasks) > 1:
        with ThreadPoolExecutor(par) as ex:
            results = list(ex.map(one, tasks))
        tk = (llm.usage.tokens - before) / len(tasks)
        out = [(t, r, tk) for t, r in zip(tasks, results)]
    else:
        out = []
        for t in tasks:
            b = llm.usage.tokens
            r = one(t)
            out.append((t, r, llm.usage.tokens - b))
    if swe and hasattr(world, "prefetch"):
        world.prefetch([(t, r.answer or "") for t, r, _ in out])
    return out


def evaluate_executor(E: ExecutorHarness, tasks: list[Task], world: World, llm: LLM, creator_version: int = -1,
                      check: bool = True, cache: dict | None = None) -> EvalReport:
    """Run E on tasks and aggregate. ``cache`` memoises (executor hash, task) results."""
    h = content_hash(E)
    done: dict[str, tuple] = {}
    todo = []
    for t in tasks:
        key = (h, t.id)
        if cache is not None and key in cache:
            ev, tk = cache[key]
            # charge as if re-executed (cost accounting must not depend on caching)
            llm.budget.charge_llm(int(tk), 0)
            done[t.id] = (ev, tk)
        else:
            todo.append(t)
    for t, r, tk in run_tasks(E, todo, world, llm, check):
        ev = extract_evidence(t, r, E, creator_version)
        if cache is not None:
            cache[(h, t.id)] = (ev, tk)
        done[t.id] = (ev, tk)
    evs = [done[t.id][0] for t in tasks]
    tok = [done[t.id][1] for t in tasks]
    by = defaultdict(list)
    for ev in evs:
        by[ev.task_type].append(ev.oracle["score"])
    n = max(1, len(evs))
    extra: dict[str, Any] = {}
    if evs and "resolved" in (evs[0].oracle or {}):
        rb = defaultdict(list)
        for e in evs:
            rb[e.task_type].append(float(e.oracle["resolved"]))
        extra = {"resolved": round(sum(e.oracle["resolved"] for e in evs) / n, 4),
                 "resolved_n": sum(1 for e in evs if e.oracle["resolved"]),
                 "resolved_by_type": {k: round(sum(v) / len(v), 4) for k, v in rb.items()},
                 "localization_hit": round(sum(e.oracle["localization_hit"] for e in evs) / n, 4),
                 "file_hit": round(sum(e.oracle["file_hit"] for e in evs) / n, 4),
                 "f2p_frac": round(sum(e.oracle["f2p_frac"] for e in evs) / n, 4),
                 "empty_patch": round(sum(e.observations["patch_empty"] for e in evs) / n, 4),
                 "resolved_ids": sorted(e.task_id for e in evs if e.oracle["resolved"])}
    return EvalReport(h, E.version, len(evs), sum(e.oracle["score"] for e in evs) / n,
                      {k: sum(v) / len(v) for k, v in by.items()},
                      sum(e.oracle["evidence_recall"] for e in evs) / n,
                      sum(e.observations["search_calls"] for e in evs) / n,
                      sum(e.observations["llm_calls"] for e in evs) / n, sum(tok) / n,
                      sum(1 for e in evs if e.observations["invalid_harness"]), evs, extra)


@dataclass
class ContractDecision:
    accepted: bool
    gain: float
    reasons: list[str]
    deltas: dict[str, float]


def check_contract(cand: EvalReport, inc: EvalReport, contract: BehavioralContract,
                   creator_min_gain: float = 0.0, specs: list[ValidationSpec] | None = None,
                   focus_types: list[str] | None = None) -> ContractDecision:
    reasons = []
    deltas = {t: cand.by_type.get(t, 0.0) - inc.by_type.get(t, 0.0) for t in inc.by_type}
    gain = cand.score - inc.score
    if focus_types:
        ft = [t for t in focus_types if t in deltas]
        focus_gain = sum(deltas[t] for t in ft) / len(ft) if ft else gain
    else:
        focus_gain = gain
    min_gain = max(contract.min_gain, creator_min_gain)   # creators can only be stricter
    ok = True
    if cand.invalid:
        ok = False
        reasons.append(f"{cand.invalid} executions with invalid harness")
    if gain < min_gain and focus_gain < min_gain:
        ok = False
        reasons.append(f"objective gain {gain:+.3f} (focus {focus_gain:+.3f}) below {min_gain:.3f}")
    if gain < -1e-9:
        ok = False
        reasons.append(f"overall score decreased {gain:+.3f}")
    for t, d in deltas.items():
        if d < -contract.preservation_tolerance:
            ok = False
            reasons.append(f"preservation obligation violated on {t}: {d:+.3f}")
    if cand.search_calls > contract.max_mean_search_calls:
        ok = False
        reasons.append(f"mean search calls {cand.search_calls:.1f} exceed budget")
    if cand.llm_calls > contract.max_mean_llm_calls:
        ok = False
        reasons.append(f"mean llm calls {cand.llm_calls:.1f} exceed budget")
    if inc.tokens > 0 and cand.tokens > inc.tokens * (1 + contract.max_cost_increase):
        ok = False
        reasons.append(f"token cost grew {cand.tokens / inc.tokens:.2f}x")
    for s in specs or []:
        cur = {"score": cand.score, "evidence_recall": cand.evidence_recall, "cost": cand.tokens,
               "search_calls": cand.search_calls}.get(s.metric)
        old = {"score": inc.score, "evidence_recall": inc.evidence_recall, "cost": inc.tokens,
               "search_calls": inc.search_calls}.get(s.metric)
        if cur is None:
            continue
        if s.direction == "decrease" and not cur < old + s.tolerance:
            reasons.append(f"validation spec {s.metric} decrease not met (advisory)")
        if s.direction == "no_decrease" and cur < old - s.tolerance:
            ok = False
            reasons.append(f"validation spec {s.metric} decreased")
        if s.direction == "max_increase" and cur > old + s.tolerance:
            ok = False
            reasons.append(f"validation spec {s.metric} increased by more than {s.tolerance}")
    if ok:
        reasons.append(f"accepted: gain {gain:+.3f}, focus gain {focus_gain:+.3f}")
    return ContractDecision(ok, gain, reasons, deltas)
