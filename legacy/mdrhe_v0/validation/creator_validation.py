"""Creator validation: metamodel conformance + a *creator regression suite* (Sec. 14.3, 17.4).

The regression suite turns every validated executor improvement recorded in K into a
test case: "given this executor and this failure context, the creator can reproduce the
validated improvement with a reusable rule". A candidate creator may not lose cases its
predecessor passed (preservation), except cases whose transformation was later found to
be harmful (rolled back / suspect).
"""
from __future__ import annotations

from dataclasses import dataclass

from ..metamodels.core import content_hash
from ..metamodels.creator import CreatorHarness
from ..metamodels.executor import ExecutorHarness
from ..metamodels.transformation import OPS
from ..transformations.engine import applicable, apply_rule, check_rule


@dataclass
class RegressionCase:
    ta_id: str
    source: ExecutorHarness
    context: dict
    target_hash: str
    motivation: list[str]


def check_creator(C: CreatorHarness) -> list[str]:
    v = []
    keys = [r.key for r in C.rules]
    if len(set(keys)) != len(keys):
        v.append("DuplicateRuleKeys")
    from ..transformations.higher_order import signature
    sigs: dict[str, str] = {}
    for r in C.rules:
        if r.kind == "specific" and r.usable:
            v.extend(f"{r.key}: {x}" for x in check_rule(r))
            s = signature(r, True)
            if s in sigs:
                v.append(f"SemanticallyDuplicateRule: {r.key} == {sigs[s]}")
            sigs[s] = r.key
    for d in C.diagnostics:
        for c in d.conditions:
            if c.op not in OPS:
                v.append(f"{d.id}: bad operator {c.op}")
    if C.selection.strategy not in ("llm", "evidence", "hybrid"):
        v.append("UnknownSelectionStrategy")
    if C.evaluation.min_gain < 0:
        v.append("NegativeMinGain")
    if C.evolution.max_candidates < 1:
        v.append("NoCandidates")
    return v


def _target_hash(E: ExecutorHarness) -> str:
    from ..transformations.engine import structural_hash
    return structural_hash(E)


def build_cases(K) -> list[RegressionCase]:
    cases = []
    for ta in K.tas.values():
        if ta.status != "validated" or ta.source_version not in K.executors or ta.target_version not in K.executors:
            continue
        cases.append(RegressionCase(ta.id, K.executors[ta.source_version], ta.validation.get("context", {}),
                                    _target_hash(K.executors[ta.target_version]), ta.motivation))
    return cases


def passes(C: CreatorHarness, case: RegressionCase) -> bool:
    for r in C.active_rules():
        if r.kind != "specific":
            continue
        for b in applicable(r, case.source, case.context)[:3]:
            res = apply_rule(r, case.source, b, "regression")
            if res.ok and _target_hash(res.model) == case.target_hash:
                return True
    return False


def preservation(C: CreatorHarness, cases: list[RegressionCase]) -> tuple[float, set[str]]:
    if not cases:
        return 1.0, set()
    ok = {c.ta_id for c in cases if passes(C, c)}
    return len(ok) / len(cases), ok


def validate_creator(candidate: CreatorHarness, incumbent: CreatorHarness, cases: list[RegressionCase],
                     incumbent_passed: set[str] | None = None) -> tuple[bool, list[str], set[str]]:
    reasons = check_creator(candidate)
    if reasons:
        return False, reasons, set()
    if incumbent_passed is None:
        _, incumbent_passed = preservation(incumbent, cases)
    _, cand_passed = preservation(candidate, cases)
    lost = incumbent_passed - cand_passed
    if lost:
        return False, [f"regression: no longer reproduces {sorted(lost)}"], cand_passed
    return True, [f"preserves {len(cand_passed)}/{len(cases)} validated improvements"], cand_passed
