"""Extraction transformation: execution trace -> runtime evidence model (Sec. 7.2)."""
from __future__ import annotations

import itertools
import re

from ..benchmarks.synthetic import Task, score, split_items, task_features
from ..metamodels.core import content_hash
from ..metamodels.executor import ExecutorHarness
from ..metamodels.runtime import ExecutionEvidence
from .interpreter import RunResult

_ids = itertools.count(1)


def _norm(s: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", re.sub(r"\bdr\.?\s+", "", str(s).lower())))


def extract_swe_evidence(task, result: RunResult, E: ExecutorHarness, creator_version: int,
                         with_oracle: bool = True) -> ExecutionEvidence:
    from ..benchmarks import swebench_lite as swe
    ctx = result.ctx
    patch = swe.as_patch(result.answer)
    pfiles = swe.patch_files(patch)
    caps = [t["capability"] for t in ctx.trace]
    val = getattr(ctx, "validation", None)
    obs = {
        "search_calls": ctx.search_calls,
        "search_budget_used": round(ctx.search_calls / max(1, E.policy.max_search_calls), 3),
        "steps": ctx.steps,
        "llm_calls": ctx.llm_calls,
        "candidate_files": len(getattr(ctx, "candidate_files", [])),
        "localized_files": len(getattr(ctx, "files", [])),
        "locations": len(getattr(ctx, "locations", [])),
        "context_chars": len(getattr(ctx, "code_context", "")),
        "analysis_performed": "IssueAnalysis" in caps,
        "validation_performed": "PatchValidation" in caps,
        "validation_rounds": getattr(ctx, "validation_rounds", 0),
        "generation_rounds": getattr(ctx, "generation_rounds", 0),
        "patch_valid": bool(val and val.get("valid")),
        "edits": len(getattr(ctx, "edits", [])),
        "edit_failures": getattr(ctx, "edit_failures", 0),
        "patch_empty": not patch.strip(),
        "patch_files": len(pfiles),
        "patch_lines": sum(1 for l in patch.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))),
        "format_errors": ctx.format_errors,
        "forced_termination": result.status == "forced_termination",
        "insufficient": result.status == "insufficient",
        "budget_exhausted": ctx.search_calls >= E.policy.max_search_calls,
        "invalid_harness": result.status == "invalid_harness",
        # QA-compatible keys used by generic controller/diagnosis code
        "answer_empty": not patch.strip(),
        "answer_supported": bool(val and val.get("valid")) if val is not None else bool(patch.strip()),
    }
    oracle = None
    if with_oracle:
        s = swe.score(task, patch)
        gold = set(task.gold_docs)
        seen = set(getattr(ctx, "candidate_files", [])) | set(getattr(ctx, "files", []))
        loc = set(getattr(ctx, "files", [])) or set(getattr(ctx, "candidate_files", [])[:1])
        oracle = {**s, "evidence_recall": round(len(gold & seen) / len(gold), 3) if gold else 1.0,
                  "localization_hit": bool(gold & loc),
                  "synthesis_error": bool(gold & loc) and not s["resolved"]}
    return ExecutionEvidence(
        id=f"EV-{next(_ids):05d}", task_id=task.id, task_type=task.type, executor_id=E.id,
        executor_version=E.version, executor_hash=content_hash(E), creator_version=creator_version,
        features=swe.task_features(task), observations=obs, oracle=oracle, answer=patch,
        status=result.status, trace=ctx.trace)


def extract_evidence(task: Task, result: RunResult, E: ExecutorHarness, creator_version: int,
                     with_oracle: bool = True) -> ExecutionEvidence:
    if getattr(task, "kind", "qa") == "swe":
        return extract_swe_evidence(task, result, E, creator_version, with_oracle)
    ctx = result.ctx
    hist = [_norm(q) for q in ctx.query_history]
    dup = len(hist) - len(set(hist))
    items = split_items(result.answer)
    doc_text = " ".join(_norm(t) for t in ctx.documents.values())
    supported = bool(items) and all(f" {_norm(i)} " in f" {doc_text} " for i in items if _norm(i))
    caps = [t["capability"] for t in ctx.trace]
    obs = {
        "query_count": len(ctx.query_history),
        "duplicate_queries": dup,
        "duplicate_query_rate": round(dup / len(hist), 3) if hist else 0.0,
        "search_calls": ctx.search_calls,
        "search_budget_used": round(ctx.search_calls / max(1, E.policy.max_search_calls), 3),
        "steps": ctx.steps,
        "llm_calls": ctx.llm_calls,
        "docs_retrieved": len(ctx.documents),
        "verification_performed": "EvidenceVerification" in caps,
        "verification_rounds": ctx.verification_rounds,
        "verifier_complete": bool(ctx.verdict and ctx.verdict.get("complete")),
        "coverage_rounds": ctx.coverage_rounds,
        "answer_items": len(items),
        "answer_supported": supported,
        "answer_empty": not items,
        "insufficient": result.status == "insufficient",
        "forced_termination": result.status == "forced_termination",
        "format_errors": ctx.format_errors,
        "budget_exhausted": ctx.search_calls >= E.policy.max_search_calls,
        "invalid_harness": result.status == "invalid_harness",
    }
    oracle = None
    if with_oracle:
        s = score(task, result.answer)
        gold = set(task.gold_docs)
        rec = len(gold & set(ctx.documents)) / len(gold) if gold else 1.0
        oracle = {**s, "evidence_recall": round(rec, 3),
                  "synthesis_error": rec == 1.0 and s["score"] < 1.0}
    return ExecutionEvidence(
        id=f"EV-{next(_ids):05d}", task_id=task.id, task_type=task.type, executor_id=E.id,
        executor_version=E.version, executor_hash=content_hash(E), creator_version=creator_version,
        features=task_features(task.question), observations=obs, oracle=oracle, answer=result.answer,
        status=result.status, trace=ctx.trace)
