"""Execution evidence and failure diagnosis (Step 7).

Evidence model.  For every failed run the trusted extractor computes a flat feature vector.
Features are either *observable* (derivable from the issue, the repository, the trace and the
test verdict) or *oracle* (they use the reference patch).  Oracle features are available only
in benchmark mode (``with_oracle=True``) and never reach executor prompts (Step 7.16).

Diagnostic rule D = <P_D, f_D, c_D>: a predicate over evidence features, a failure type from
a controlled vocabulary and the suspected capability.  Hypotheses of failed runs are grouped
into failure groups G_f and prioritised by  Priority(f) = n_f * p_f / c_f  (Step 7.19).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..domains.base import Task
from .evaluation import TaskRecord

ORACLE_FEATURES = {"ref_in_search", "ref_in_selected", "ref_all_selected", "ref_any_edited", "ref_all_edited",
                   "multi_ref"}
OBSERVABLE_FEATURES = {"resolved", "harness_error", "patch_empty", "patch_apply_error", "syntax_error",
                       "n_patch_files", "attempts", "validated", "validation_failed", "has_analysis",
                       "call_limit_hit", "context_truncated", "parse_errors", "f2p_frac", "p2p_broken",
                       "edited_mentioned_only", "selected_mentioned_only", "n_selected", "has_reproduction"}
FEATURES = ORACLE_FEATURES | OBSERVABLE_FEATURES
OPS = {"==", "!=", ">=", "<=", ">", "<"}

FAILURE_TYPES = ["HarnessError", "EmptyPatch", "MalformedPatch", "SearchMiss", "WrongFileLocalization",
                 "SymptomPatch", "IncompleteMultiLocation", "IncorrectFix", "RegressionIntroduced",
                 "ContextTruncated", "Unclassified"]


def features(rec: TaskRecord, task: Task, with_oracle: bool = True) -> dict[str, Any]:
    s = rec.summary
    mentioned = set(task.oracle.get("mentioned_files", []))
    edited = set(rec.edited_files) or set(s.get("patch_files", []))
    selected = set(s.get("selected_files", []))
    err = rec.outcome_error or ""
    f: dict[str, Any] = {
        "resolved": rec.resolved,
        "harness_error": bool(rec.harness_error),
        "patch_empty": not s.get("patch_files"),
        "patch_apply_error": "not found" in err or "no such file" in err,
        "syntax_error": "SyntaxError" in err,
        "n_patch_files": len(s.get("patch_files", [])),
        "attempts": s.get("attempts", 0),
        "validated": s.get("validation") == "PASS",
        "validation_failed": s.get("validation") == "FAIL",
        "has_analysis": bool(s.get("has_analysis")),
        "has_reproduction": bool(s.get("has_reproduction")),
        "call_limit_hit": bool(s.get("call_limit_hit")),
        "context_truncated": bool(s.get("context_truncated")),
        "parse_errors": s.get("parse_errors", 0),
        "f2p_frac": rec.f2p_frac,
        "p2p_broken": not rec.p2p_ok,
        "edited_mentioned_only": bool(edited) and edited <= mentioned,
        "selected_mentioned_only": bool(selected) and selected <= mentioned,
        "n_selected": len(selected),
    }
    if with_oracle:
        ref = set(task.ref_files)
        f.update({
            "ref_in_search": bool(ref & set(s.get("search_results", []))),
            "ref_in_selected": bool(ref & selected),
            "ref_all_selected": ref <= selected,
            "ref_any_edited": bool(ref & edited),
            "ref_all_edited": ref <= edited,
            "multi_ref": len(ref) > 1,
        })
    return f


@dataclass
class DiagnosticRule:
    id: str
    failure_type: str
    capability: str | None
    predicate: list[list]                 # [[feature, op, value], ...] conjunction
    origin: str = "seed"
    status: str = "validated"

    def holds(self, f: dict) -> bool:
        for feat, op, val in self.predicate:
            if feat not in f:
                return False              # oracle feature unavailable -> predicate cannot fire
            x = f[feat]
            if op == "==" and not x == val:
                return False
            if op == "!=" and not x != val:
                return False
            if op == ">=" and not x >= val:
                return False
            if op == "<=" and not x <= val:
                return False
            if op == ">" and not x > val:
                return False
            if op == "<" and not x < val:
                return False
        return True


def seed_diagnostics() -> list[DiagnosticRule]:
    T, F = True, False
    return [
        DiagnosticRule("D_harness", "HarnessError", None, [["harness_error", "==", T]]),
        DiagnosticRule("D_empty", "EmptyPatch", "PatchGeneration",
                       [["patch_empty", "==", T], ["harness_error", "==", F]]),
        DiagnosticRule("D_malformed", "MalformedPatch", "PatchGeneration",
                       [["patch_apply_error", "==", T]]),
        DiagnosticRule("D_syntax", "MalformedPatch", "PatchGeneration", [["syntax_error", "==", T]]),
        DiagnosticRule("D_searchmiss", "SearchMiss", "CodeSearch", [["ref_in_search", "==", F]]),
        DiagnosticRule("D_wrongfile", "WrongFileLocalization", "FileLocalization",
                       [["ref_in_search", "==", T], ["ref_in_selected", "==", F]]),
        DiagnosticRule("D_symptom", "SymptomPatch", "FileLocalization",
                       [["patch_empty", "==", F], ["edited_mentioned_only", "==", T], ["ref_any_edited", "==", F]]),
        DiagnosticRule("D_incomplete", "IncompleteMultiLocation", "FileLocalization",
                       [["ref_any_edited", "==", T], ["ref_all_edited", "==", F]]),
        DiagnosticRule("D_incorrect", "IncorrectFix", "PatchGeneration",
                       [["ref_all_edited", "==", T], ["resolved", "==", F], ["p2p_broken", "==", F]]),
        DiagnosticRule("D_regression", "RegressionIntroduced", "PatchValidation", [["p2p_broken", "==", T]]),
        DiagnosticRule("D_truncated", "ContextTruncated", "ContextRetrieval",
                       [["context_truncated", "==", T], ["resolved", "==", F]]),
    ]


def oracle_free_diagnostics() -> list[DiagnosticRule]:
    """Ablation: the same vocabulary using observable features only."""
    T, F = True, False
    return [
        DiagnosticRule("D_harness", "HarnessError", None, [["harness_error", "==", T]]),
        DiagnosticRule("D_empty", "EmptyPatch", "PatchGeneration", [["patch_empty", "==", T], ["harness_error", "==", F]]),
        DiagnosticRule("D_malformed", "MalformedPatch", "PatchGeneration", [["patch_apply_error", "==", T]]),
        DiagnosticRule("D_syntax", "MalformedPatch", "PatchGeneration", [["syntax_error", "==", T]]),
        DiagnosticRule("D_symptom", "SymptomPatch", "FileLocalization",
                       [["patch_empty", "==", F], ["edited_mentioned_only", "==", T], ["f2p_frac", "<", 1.0]]),
        DiagnosticRule("D_partial", "IncompleteMultiLocation", "FileLocalization",
                       [["f2p_frac", ">", 0.0], ["f2p_frac", "<", 1.0], ["edited_mentioned_only", "==", F]]),
        DiagnosticRule("D_incorrect", "IncorrectFix", "PatchGeneration",
                       [["patch_empty", "==", F], ["edited_mentioned_only", "==", F], ["f2p_frac", "==", 0.0],
                        ["p2p_broken", "==", F]]),
        DiagnosticRule("D_regression", "RegressionIntroduced", "PatchValidation", [["p2p_broken", "==", T]]),
        DiagnosticRule("D_truncated", "ContextTruncated", "ContextRetrieval",
                       [["context_truncated", "==", T], ["resolved", "==", F]]),
    ]


@dataclass
class Hypothesis:
    task_id: str
    repo: str
    failure_type: str
    capability: str | None
    rule_id: str


@dataclass
class FailureGroup:
    failure_type: str
    capability: str | None
    task_ids: list[str] = field(default_factory=list)
    repos: dict[str, int] = field(default_factory=dict)
    priority: float = 0.0

    @property
    def n(self) -> int:
        return len(self.task_ids)

    @property
    def main_repo(self) -> str | None:
        return max(self.repos, key=self.repos.get) if self.repos else None


@dataclass
class Diagnosis:
    hypotheses: list[Hypothesis]
    groups: list[FailureGroup]
    feature_rows: dict[str, dict]
    unexplained: list[str]

    def failure_types(self) -> set[str]:
        return {g.failure_type for g in self.groups if g.failure_type != "Unclassified"}


def diagnose(records: list[TaskRecord], tasks: dict[str, Task], rules: list[DiagnosticRule],
             with_oracle: bool = True, success_rate=None, cost=None) -> Diagnosis:
    """Apply diagnostic rules to failed runs, group hypotheses and prioritise the groups."""
    hyps, rows, unexplained = [], {}, []
    for rec in records:
        if rec.resolved:
            continue
        f = features(rec, tasks[rec.task_id], with_oracle)
        rows[rec.task_id] = f
        hs = [Hypothesis(rec.task_id, rec.repo, r.failure_type, r.capability, r.id)
              for r in rules if r.status != "deprecated" and r.holds(f)]
        if not hs:
            hs = [Hypothesis(rec.task_id, rec.repo, "Unclassified", None, "-")]
            unexplained.append(rec.task_id)
        seen = set()
        for h in hs:
            if h.failure_type not in seen:
                hyps.append(h)
                seen.add(h.failure_type)
    groups: dict[str, FailureGroup] = {}
    for h in hyps:
        g = groups.setdefault(h.failure_type, FailureGroup(h.failure_type, h.capability))
        g.task_ids.append(h.task_id)
        g.repos[h.repo] = g.repos.get(h.repo, 0) + 1
    for g in groups.values():
        p = success_rate(g.failure_type) if success_rate else 0.5
        c = cost(g.failure_type) if cost else 1.0
        g.priority = g.n * p / max(c, 1e-6)
    ordered = sorted(groups.values(), key=lambda g: (-g.priority, -g.n, g.failure_type))
    return Diagnosis(hyps, ordered, rows, unexplained)
