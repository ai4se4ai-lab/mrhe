"""Diagnosis transformation T_D : RuntimeEvidence -> FailureModel (Sec. 7.3), and
aggregation of failure models into *improvement problems* for the creator."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any

from ..metamodels.creator import CreatorHarness
from ..metamodels.executor import ExecutorHarness
from ..metamodels.runtime import ExecutionEvidence, FailureHypothesis, FailureModel
from ..metamodels.transformation import all_hold
from ..transformations.engine import model_context


def is_failure(ev: ExecutionEvidence) -> bool:
    """Ground truth when available; otherwise oracle-free failure indicators."""
    if ev.oracle is not None:
        return ev.oracle.get("score", 0.0) < 1.0
    o = ev.observations
    return bool(o.get("answer_empty") or not o.get("answer_supported") or o.get("insufficient")
                or o.get("forced_termination") or o.get("invalid_harness"))


def diagnose(C: CreatorHarness, E: ExecutorHarness, ev: ExecutionEvidence) -> FailureModel:
    fm = FailureModel(ev.id, ev.features.get("inferred_type", ev.task_type))
    if not is_failure(ev):
        return fm
    ctx = {**ev.context(), **model_context(E)}
    for d in C.diagnostics:
        if d.enabled and all_hold(d.conditions, ctx):
            fm.hypotheses.append(FailureHypothesis(d.failure_type, d.confidence, d.id, list(d.implicated),
                                                   d.description))
    if not fm.hypotheses:
        fm.hypotheses.append(FailureHypothesis("Unexplained", 0.2, "none", [], "No diagnostic matched."))
    return fm


OBS_SHOWN = ("obs.query_count", "obs.search_calls", "obs.docs_retrieved", "obs.answer_items",
             "obs.verification_performed", "obs.duplicate_query_rate",
             # software-repair observations
             "obs.localized_files", "obs.locations", "obs.context_chars", "obs.edits", "obs.edit_failures",
             "obs.patch_empty", "obs.patch_lines", "obs.validation_performed", "obs.patch_valid",
             "obs.generation_rounds", "obs.format_errors")


@dataclass
class Problem:
    """A cluster of failures sharing a failure type: the unit the creator tries to fix."""
    failure_type: str
    count: int
    evidence_ids: list[str]
    implicated: list[str]
    context: dict[str, Any]           # aggregated task features + observations (no oracle)
    examples: list[dict[str, Any]] = field(default_factory=list)
    description: str = ""

    def render(self) -> str:
        feats = {k: v for k, v in self.context.items() if k.startswith("task.") and k != "task.type"}
        lines = [f"Failure type: {self.failure_type} on {self.context.get('task.inferred_type')} tasks "
                 f"({self.count} failing tasks). {self.description}",
                 f"  implicated capabilities: {', '.join(self.implicated) or 'unknown'}",
                 f"  typical task features: {feats}",
                 "  observed behaviour (mean): " + ", ".join(
                     f"{k[4:]}={self.context[k]}" for k in OBS_SHOWN if k in self.context)]
        for ex in self.examples[:2]:
            if ex.get("swe"):
                lines.append(f"  example issue: {str(ex['question'])[:300]!r}")
                lines.append(f"           edited files={ex['queries']} files that needed changes={ex.get('expected')!r}")
                lines.append(f"           patch excerpt={str(ex['answer'])[:400]!r}")
                continue
            lines.append(f"  example: question={ex['question']!r}")
            lines.append(f"           answer={ex['answer']!r} expected={ex.get('expected')!r}")
            lines.append(f"           queries={ex['queries']} evidence_recall={ex.get('evidence_recall')}")
        return "\n".join(lines)


def aggregate_context(evs: list[ExecutionEvidence]) -> dict[str, Any]:
    """Majority vote for booleans, mean for numbers (oracle fields excluded)."""
    vals: dict[str, list] = defaultdict(list)
    for ev in evs:
        for k, v in ev.context().items():
            if k.startswith("oracle."):
                continue
            vals[k].append(v)
    out: dict[str, Any] = {}
    for k, vs in vals.items():
        if all(isinstance(v, bool) for v in vs):
            out[k] = sum(vs) * 2 > len(vs)
        elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vs):
            out[k] = round(sum(vs) / len(vs), 3)
        else:
            out[k] = Counter(map(str, vs)).most_common(1)[0][0]
    return out


def build_problems(C: CreatorHarness, evs: list[ExecutionEvidence], fms: list[FailureModel],
                   questions: dict[str, tuple[str, Any]] | None = None, limit: int = 4) -> list[Problem]:
    by_ev = {e.id: e for e in evs}
    # cluster by (failure type, inferred task semantics) so each problem has a coherent context
    groups: dict[tuple[str, str], list[tuple[ExecutionEvidence, FailureHypothesis]]] = defaultdict(list)
    for fm in fms:
        for h in fm.hypotheses:
            if fm.evidence_id in by_ev:
                groups[(h.failure_type, fm.task_type)].append((by_ev[fm.evidence_id], h))
    problems = []
    diag_desc = {d.failure_type: d.description for d in C.diagnostics}
    for (ft, _ttype), items in groups.items():
        es = [e for e, _ in items]
        impl = Counter(c for _, h in items for c in h.implicated)
        conf = sum(h.confidence for _, h in items) / len(items)
        examples = []
        for e in es[:3]:
            q, exp = (questions or {}).get(e.task_id, ("?", None))
            if "repo" in e.features:
                files = next((t["out"].get("patch_files") for t in reversed(e.trace) if "patch_files" in t["out"]), [])
                examples.append({"swe": True, "question": q, "answer": e.answer, "expected": exp, "queries": files})
                continue
            examples.append({"question": q, "answer": e.answer, "expected": exp,
                             "queries": [t["out"].get("issued") for t in e.trace if t["capability"] == "EvidenceRetrieval"][:3],
                             "evidence_recall": (e.oracle or {}).get("evidence_recall")})
        p = Problem(ft, len(es), [e.id for e in es], [c for c, _ in impl.most_common(3)],
                    aggregate_context(es), examples, diag_desc.get(ft, ""))
        p.context["failure.type"] = ft
        p.context["failure.confidence"] = round(conf, 3)
        problems.append(p)
    # most frequent and most confident first; generic "IncorrectAnswer" last among ties
    problems.sort(key=lambda p: (-p.count * p.context["failure.confidence"], p.failure_type))
    return problems[:limit]
