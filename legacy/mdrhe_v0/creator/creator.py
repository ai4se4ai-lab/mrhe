"""Creator engine: interprets a creator *model* to propose executor transformations.

The creator model decides *what* to try (diagnostics, rule library, selection policy);
this engine only executes those decisions. Candidate transformations are pre-screened
structurally by the independent transformation engine before any behavioural testing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..llm import LLM
from ..metamodels.creator import CreatorHarness
from ..metamodels.executor import ExecutorHarness
from ..metamodels.transformation import TransformationRule
from ..transformations.engine import (TransformationError, apply_rule, applicable, instantiate, match,
                                      structural_hash)
from .catalog import catalog_text
from .diagnosis import Problem


@dataclass
class Proposal:
    rule: TransformationRule          # ground rule to apply
    binding: dict[str, str]
    source: str                       # library | llm
    library_key: str                  # rule in the creator library credited with the outcome
    problem: Problem
    rationale: str = ""
    preview_hash: str = ""


@dataclass
class ProposalStats:
    llm_proposals: int = 0
    llm_calls: int = 0
    ill_formed: int = 0
    not_applicable: int = 0
    structurally_invalid: int = 0
    duplicates: int = 0
    tabu: int = 0
    invalid_reasons: list[str] = field(default_factory=list)


SELECT_ROLE = "ROLE: CreatorSelect"


def _rule_menu(C: CreatorHarness, E: ExecutorHarness, problems: list[Problem]) -> tuple[str, list[TransformationRule]]:
    shown: list[TransformationRule] = []
    for r in C.active_rules():
        if r.kind == "generic":
            shown.append(r)
        elif any(applicable(r, E, p.context) for p in problems):
            shown.append(r)
    shown = shown[:C.selection.max_rules_shown]
    return "\n".join(r.render() for r in shown), shown


SWE_EXAMPLES = ('Example proposals: {"rule": "InsertWorkflowStep", "slots": {"capability": "ElementLocalization", '
                '"anchor": "FileLocalization", "position": "after"}} ; {"rule": "TuneParameter", "slots": '
                '{"capability": "CodeSearch", "key": "use_issue_paths", "value": "yes"}} ; {"rule": '
                '"AddConditionalTransition", "slots": {"from_capability": "PatchValidation", '
                '"to_capability": "PatchGeneration", "guard": "patch_invalid and budget_available"}}')


def _llm_proposals(C: CreatorHarness, E: ExecutorHarness, problems: list[Problem], llm: LLM, k: int,
                   avoid: list[str]) -> list[dict[str, Any]]:
    menu, _ = _rule_menu(C, E, problems)
    system = (f"{SELECT_ROLE}\n{C.system_prompt}\n{C.selection.instruction}\n"
              + ("Lessons:\n" + "\n".join(f"- {n}" for n in C.notes) + "\n" if C.notes else "")
              + "You must choose transformation rules from the library and fill their parameters. "
                "Specific rules need no parameters.\n"
                'Reply with JSON: {"proposals": [{"rule": "<rule name>", "slots": {"<param>": <value>}, '
                '"rationale": "..."}]}')
    examples = SWE_EXAMPLES if E.domain == "swe" else ('Example proposals: {"rule": "InsertWorkflowStep", "slots": {"capability": "Decompose", '
                '"anchor": "QueryGeneration", "position": "before"}} ; {"rule": "TuneParameter", "slots": '
                '{"capability": "EvidenceRetrieval", "key": "top_k", "value": 6}} ; {"rule": '
                '"AddConditionalTransition", "slots": {"from_capability": "EvidenceVerification", '
                '"to_capability": "QueryGeneration", "guard": "evidence_incomplete and budget_available"}}')
    user = "\n\n".join(x for x in [
        "Current executor model:\n" + E.summary(),
        catalog_text(E.domain),
        "Observed problems (most important first):\n" + "\n".join(p.render() for p in problems),
        "Transformation rule library:\n" + menu,
        examples,
        ("Already tried or already present - do NOT propose these again: " + "; ".join(avoid[-10:])) if avoid else "",
        f"Propose up to {k} different transformations, most promising first.",
    ] if x)
    out = llm.json(system, user, max_tokens=700)
    props = out.get("proposals", []) if isinstance(out, dict) else []
    return [p for p in props if isinstance(p, dict)][:k + 1]


def describe(rule: TransformationRule) -> str:
    return f"{rule.name}: " + "; ".join(a.render() for a in rule.actions)


def propose(C: CreatorHarness, E: ExecutorHarness, problems: list[Problem], llm: LLM | None, k: int,
            tabu: set[str] | None = None, avoid: list[str] | None = None,
            limits: dict | None = None) -> tuple[list[Proposal], ProposalStats]:
    """Return up to ``k`` structurally valid, non-duplicate proposals."""
    tabu = tabu or set()
    stats = ProposalStats()
    out: list[Proposal] = []
    seen: set[str] = set()
    current = structural_hash(E)

    def consider(rule: TransformationRule, binding: dict, source: str, lib_key: str, prob: Problem, why: str) -> bool:
        res = apply_rule(rule, E, binding, "preview", limits)
        if not res.ok:
            stats.structurally_invalid += 1
            stats.invalid_reasons.append(f"{rule.name}: {res.violations[:2]}")
            return False
        h = structural_hash(res.model)
        if h == current or h in seen:
            stats.duplicates += 1
            return False
        if h in tabu:
            stats.tabu += 1
            return False
        seen.add(h)
        out.append(Proposal(rule, binding, source, lib_key, prob, why, h))
        return True

    # 1) evidence-based selection from validated specific rules
    if C.selection.strategy in ("evidence", "hybrid"):
        ranked = []
        for p in problems:
            for r in C.active_rules():
                if r.kind != "specific":
                    continue
                if r.addresses and p.failure_type not in r.addresses:
                    continue
                bs = applicable(r, E, p.context)
                if bs:
                    ranked.append((r.stats.success_rate * (1 + max(0.0, r.stats.mean_gain)), r, bs[0], p))
        ranked.sort(key=lambda x: -x[0])
        for _, r, b, p in ranked:
            if len(out) >= k:
                break
            consider(r, b, "library", r.key, p, f"validated rule (success {r.stats.success_rate:.2f})")

    # 2) LLM-based selection and instantiation of library rules
    def consume(raw: list[dict[str, Any]]) -> list[str]:
        rejected = []
        for item in raw:
            if len(out) >= k:
                break
            stats.llm_proposals += 1
            name = str(item.get("rule", "")).strip()
            label = f"{name} {item.get('slots') or ''}"[:120]
            lib = next((r for r in C.active_rules() if name in (r.name, r.id, r.key)), None)
            if lib is None:
                stats.ill_formed += 1
                stats.invalid_reasons.append(f"unknown rule {name!r}")
                rejected.append(label)
                continue
            prob = problems[0]
            try:
                ground = instantiate(lib, item.get("slots") or {}, E=E) if lib.kind == "generic" else lib
            except TransformationError as e:
                stats.ill_formed += 1
                stats.invalid_reasons.append(f"{name}: {e}")
                rejected.append(label)
                continue
            if lib.kind == "specific":
                bs = []
                for p in problems:
                    bs = applicable(lib, E, p.context)
                    if bs:
                        prob = p
                        break
            else:
                bs = match(ground, E)
            if not bs:
                stats.not_applicable += 1
                stats.invalid_reasons.append(f"{name}: pattern does not match executor")
                rejected.append(label)
                continue
            if not consider(ground, bs[0], "llm", lib.key, prob, str(item.get("rationale", ""))[:300]):
                rejected.append(label)
        return rejected

    if llm is not None and len(out) < k and problems:
        avoid = list(avoid or [])
        for _attempt in range(2):
            before = len(out)
            stats.llm_calls += 1
            try:
                raw = _llm_proposals(C, E, problems, llm, k - len(out), avoid)
            except ValueError:
                raw = []
            rejected = consume(raw)
            if len(out) > before or len(out) >= k or not rejected:
                break
            # every proposal was duplicate / tabu / invalid: retry once, naming the exhausted options
            avoid = avoid + rejected
    return out, stats
