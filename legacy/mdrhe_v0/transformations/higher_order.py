"""Higher-order transformations: transformations whose inputs and outputs are
transformation rules, diagnostic strategies or selection policies (Sec. 10).

R_{i+1} = HOT(R_i, K_t);  C_{i+1} = (D_{i+1}, R_{i+1}, S_{i+1}).

Deterministic HOTs (Reify, GeneralizePattern, RefineGuard, ComposeRules,
IntroduceValidation, ResolveConflict, DeprecateRule, TuneSelectionPolicy) mine the
evidence in K. LLM-assisted HOTs (MineDiagnostic naming, SynthesizeRule,
SpecializeForTaskSemantics) only *propose* typed model elements; the stable engine
checks their well-formedness and the creator regression suite guards preservation.
"""
from __future__ import annotations

import itertools
import json
from dataclasses import dataclass, field
from typing import Any, Callable

from ..llm import LLM, BudgetExhausted
from ..metamodels.core import canonical_json, clone, from_dict, to_dict
from ..metamodels.creator import CreatorHarness, DiagnosticRule
from ..metamodels.executor import Capability, ExecutorHarness
from ..metamodels.provenance import HOTApplication
from ..metamodels.transformation import (Action, Condition, PatternElement, RuleStats, RuleStatus,
                                         TransformationRule, ValidationSpec, all_hold)
from ..creator.catalog import DOMAIN_TEXT, catalog_text
from ..creator.diagnosis import Problem
from .conflicts import detect_conflicts
from .engine import apply_rule, applicable, check_rule, match, model_context, resolve_capability as _resolve_capability


@dataclass
class HOTCandidate:
    hot: str
    creator: CreatorHarness
    inputs: list[str]
    outputs: list[str]
    rationale: str


@dataclass
class HOTContext:
    K: Any                      # KnowledgeRepository
    E: ExecutorHarness
    llm: LLM | None
    problems: list[Problem]
    step: int
    use_oracle: bool = True
    log: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def signature(r: TransformationRule, with_guards: bool = False) -> str:
    """Semantic identity of a rule: what it matches and what it does (names/ids excluded)."""
    acts = []
    for a in r.actions:
        d = to_dict(a)
        d["args"] = {k: v for k, v in d["args"].items() if k not in ("name",)}
        acts.append(d)
    pats = sorted(canonical_json({"c": p.capability, "s": p.state_name, "n": p.negative}) for p in r.pattern)
    body = {"p": pats, "a": acts}
    if with_guards:
        body["g"] = sorted(canonical_json(g) for g in r.guards)
    return canonical_json(body)


def _known(C: CreatorHarness, r: TransformationRule) -> bool:
    sig = signature(r, True)
    return any(signature(x, True) == sig for x in C.rules if x.status != RuleStatus.WITHDRAWN)


def _next_rule_id(C: CreatorHarness) -> str:
    n = 1 + sum(1 for r in {x.id for x in C.rules} if r.startswith("R") and r[1:].isdigit())
    while any(r.id == f"R{n}" for r in C.rules):
        n += 1
    return f"R{n}"


def _camel(s: str) -> str:
    return "".join(w[:1].upper() + w[1:] for w in str(s).replace("_", " ").split())


def derive_name(r: TransformationRule) -> str:
    pos = {p.var: (p.capability or p.state_name or p.var) for p in r.pattern if not p.negative}
    parts = []
    for a in r.actions:
        tgt = pos.get(a.target or "", a.target or "")
        if a.op in ("insert_before", "insert_after"):
            parts.append(f"Introduce{a.args.get('capability')}{'Before' if a.op == 'insert_before' else 'After'}{tgt}")
        elif a.op == "add_transition":
            g = str(a.args.get("guard", ""))
            kind = "Coverage" if "coverage" in g else ("Retry" if "incomplete" in g else "Conditional")
            parts.append(f"Add{kind}Loop{tgt}To{pos.get(a.args.get('to'), a.args.get('to'))}")
        elif a.op == "set_param":
            parts.append(f"Set{_camel(a.args.get('key'))}{a.args.get('value')}On{tgt}")
        elif a.op in ("append_instruction", "set_instruction"):
            parts.append(f"Refine{tgt}Instruction")
        elif a.op == "remove_state":
            parts.append(f"Remove{tgt}")
        else:
            parts.append(_camel(a.op))
    return "And".join(dict.fromkeys(parts))[:80] or "Rule"


TASK_FEATURES = ("task.enumeration", "task.multi_constraint")


def semantic_conditions(ctx: dict[str, Any]) -> list[Condition]:
    """Task-semantics conditions describing a problem context (used to specialise rules)."""
    if "task.repo" in ctx:
        return [Condition("task.repo", "==", ctx["task.repo"])] if isinstance(ctx["task.repo"], str) else []
    return [Condition(f, "==", True) for f in TASK_FEATURES if ctx.get(f) is True]


def derive_guards(ctx: dict[str, Any]) -> list[Condition]:
    """Guard a learned rule by the task semantics of the contexts it was validated on.
    (Software-repair rules start repository-independent; RefineGuard may later restrict them.)"""
    t = ctx.get("task.inferred_type")
    if t == "enumeration":
        return [Condition("task.enumeration", "==", True)]
    if t == "multi_constraint":
        return [Condition("task.multi_constraint", "==", True)]
    return []


def _new_version(C: CreatorHarness, r: TransformationRule, origin: str) -> TransformationRule:
    nr = clone(r)
    nr.version = max(x.version for x in C.rules if x.id == r.id) + 1
    nr.parent = r.key
    nr.origin = origin
    return nr


def _replace_rule(C: CreatorHarness, old: TransformationRule, new: TransformationRule) -> None:
    for x in C.rules:
        if x.key == old.key:
            x.status = RuleStatus.DEPRECATED
    C.rules.append(new)


# ---------------------------------------------------------------------------
# deterministic HOTs
# ---------------------------------------------------------------------------

def hot_reify(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    """C_1 = T_C(C_0, K_0): validated concrete improvements -> reusable guarded rules (Sec. 10.1)."""
    existing = {signature(r) for r in C.rules if r.kind == "specific" and r.status != RuleStatus.WITHDRAWN}
    out = []
    for ta in hc.K.tas.values():
        if ta.status != "validated":
            continue
        snap = from_dict(TransformationRule, ta.rule_snapshot)
        if not (snap.origin.startswith("instance-of") or snap.origin.startswith("composite")):
            continue
        sig = signature(snap)
        if sig in existing:
            continue
        existing.add(sig)
        Cn = clone(C)
        r = clone(snap)
        r.id = _next_rule_id(Cn)
        r.version = 1
        r.name = derive_name(snap)
        r.kind = "specific"
        r.origin = f"hot:ReifyValidatedApplication<-{ta.id}"
        r.parent = ta.rule_key
        r.status = RuleStatus.VALIDATED
        r.addresses = sorted(set(ta.motivation))
        r.guards = derive_guards(ta.validation.get("context", {}))
        r.description = f"Learned from {ta.id}: {ta.validation.get('summary', '')}"[:200]
        r.stats = RuleStats(applications=1, accepted=1, total_gain=float(ta.validation.get("gain", 0.0)),
                            helped=[ta.validation.get("context", {})])
        Cn.rules.append(r)
        out.append(HOTCandidate("ReifyValidatedApplication", Cn, [ta.id, ta.rule_key], [r.key],
                                f"reify {ta.rule_key} applied in {ta.id} as reusable rule {r.name}"))
    return out


def hot_generalize(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    out = []
    for r in C.active_rules():
        if r.kind != "specific" or not any(p.state_name for p in r.pattern):
            continue
        Cn = clone(C)
        nr = _new_version(Cn, r, "hot:GeneralizePattern")
        changed = False
        for p in nr.pattern:
            if p.state_name and p.capability is None:
                st = hc.E.state(p.state_name) or next((E.state(p.state_name) for E in hc.K.executors.values()
                                                        if E.state(p.state_name)), None)
                if st is not None:
                    p.capability, p.state_name = st.capability.value, None
                    changed = True
        if changed:
            _replace_rule(Cn, r, nr)
            out.append(HOTCandidate("GeneralizePattern", Cn, [r.key], [nr.key],
                                    f"replaced state names by capabilities in {r.name}"))
    return out


def _feature_values(ctxs: list[dict]) -> dict[str, set]:
    vals: dict[str, set] = {}
    for c in ctxs:
        for k, v in c.items():
            if (k.startswith("task.") or k.startswith("obs.")) and isinstance(v, (bool, str)):
                vals.setdefault(k, set()).add(v)
    return vals


def hot_refine_guard(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    """Refine applicability of rules useful in some contexts and useless in others (Sec. 10.3)."""
    out = []
    for r in C.active_rules():
        st = r.stats
        if r.kind != "specific" or not st.helped or not st.no_gain:
            continue
        helped_vals = _feature_values(st.helped)
        best = None
        for f, vs in helped_vals.items():
            if len(vs) != 1 or f in {g.feature for g in r.guards}:
                continue
            v = next(iter(vs))
            excluded = sum(1 for c in st.no_gain if c.get(f) != v)
            if excluded and (best is None or excluded > best[2]):
                best = (f, v, excluded)
        if best is None or best[2] * 2 < len(st.no_gain):
            continue
        Cn = clone(C)
        nr = _new_version(Cn, r, "hot:RefineGuard")
        nr.guards.append(Condition(best[0], "==", best[1]))
        nr.stats = RuleStats(applications=st.accepted, accepted=st.accepted, total_gain=st.total_gain,
                             helped=list(st.helped))
        _replace_rule(Cn, r, nr)
        out.append(HOTCandidate("RefineGuard", Cn, [r.key], [nr.key],
                                f"{r.name}: add guard {best[0]} == {best[1]!r} (excludes {best[2]}/{len(st.no_gain)} "
                                f"no-gain contexts, keeps {len(st.helped)} helped)"))
    return out


def _rename(r: TransformationRule, prefix: str, fixed: dict[str, str]) -> TransformationRule:
    r = clone(r)
    m = {p.var: fixed.get(p.var, prefix + p.var) for p in r.pattern}
    for a in r.actions:
        if a.op in ("insert_before", "insert_after"):
            m.setdefault(a.args.get("bind", "$new"), fixed.get(a.args.get("bind", "$new"), f"${prefix}new"))
    for p in r.pattern:
        p.var = m[p.var]
    for a in r.actions:
        if a.target in m:
            a.target = m[a.target]
        if "to" in a.args and a.args["to"] in m:
            a.args["to"] = m[a.args["to"]]
        if a.op in ("insert_before", "insert_after"):
            a.args["bind"] = m[a.args.get("bind", "$new")]
    return r


def compose(a: TransformationRule, b: TransformationRule) -> TransformationRule | None:
    """Inline composition b∘a: b's pattern elements matching a's created state bind to it."""
    ra = _rename(a, "a_", {})
    created = {x.args["bind"]: x.args.get("capability") for x in ra.actions if x.op in ("insert_before", "insert_after")}
    fixed = {}
    for p in b.pattern:
        if not p.negative:
            for var, cap in created.items():
                if p.capability == cap and var not in fixed.values():
                    fixed[p.var] = var
    rb = _rename(b, "b_", fixed)
    pattern = list(ra.pattern) + [p for p in rb.pattern if p.var not in created.keys()
                                  and not (p.negative and p.capability in created.values())]
    comp = TransformationRule(
        id=f"{a.id}+{b.id}", name=f"{a.name}Then{b.name}"[:90], kind="specific",
        description=f"Composite of {a.key} and {b.key}", addresses=sorted(set(a.addresses) | set(b.addresses)),
        pattern=pattern, guards=list({canonical_json(g): g for g in a.guards + b.guards}.values()),
        actions=list(ra.actions) + list(rb.actions), postconditions=list(dict.fromkeys(a.postconditions + b.postconditions)),
        invariants=list(dict.fromkeys(a.invariants + b.invariants)), validation=a.validation + b.validation,
        origin="composite", status=RuleStatus.VALIDATED)
    return None if check_rule(comp) else comp


def hot_compose(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    sigs = {signature(r): r for r in C.active_rules() if r.kind == "specific"}
    existing_comp = {r.id for r in C.rules}
    out = []
    lineage = hc.K.lineage()
    for x, y in zip(lineage, lineage[1:]):
        tx, ty = hc.K.tas[x], hc.K.tas[y]
        if x not in ty.dependencies:
            continue
        ra = sigs.get(signature(from_dict(TransformationRule, tx.rule_snapshot)))
        rb = sigs.get(signature(from_dict(TransformationRule, ty.rule_snapshot)))
        if not ra or not rb or f"{ra.id}+{rb.id}" in existing_comp:
            continue
        comp = compose(ra, rb)
        if comp is None:
            continue
        src = hc.K.executors.get(tx.source_version)
        tgt = hc.K.executors.get(ty.target_version)
        bs = match(comp, src) if src else []
        if not bs:
            continue
        res = apply_rule(comp, src, bs[0], "compose-check")
        from ..validation.creator_validation import _target_hash
        if not res.ok or _target_hash(res.model) != _target_hash(tgt):
            continue
        Cn = clone(C)
        comp.stats = RuleStats(applications=1, accepted=1, total_gain=float(tx.validation.get("gain", 0)) +
                               float(ty.validation.get("gain", 0)), helped=[tx.validation.get("context", {})])
        Cn.rules.append(comp)
        out.append(HOTCandidate("ComposeRules", Cn, [ra.key, rb.key], [comp.key],
                                f"{ra.name} and {rb.name} were accepted consecutively ({x}->{y})"))
    return out


def hot_introduce_validation(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    out = []
    for r in C.active_rules():
        if r.kind != "specific" or any(v.metric == "search_calls" for v in r.validation):
            continue
        tas = [t for t in hc.K.tas.values() if t.status == "validated" and r.parent and
               (t.rule_key == r.parent or t.id in r.origin)]
        incs = [t.validation.get("search_calls_delta", 0.0) for t in tas]
        if not incs or max(incs) < 1.0:
            continue
        Cn = clone(C)
        nr = _new_version(Cn, r, "hot:IntroduceValidation")
        nr.validation.append(ValidationSpec("search_calls", "max_increase", round(max(incs) * 1.5 + 1, 2)))
        _replace_rule(Cn, r, nr)
        out.append(HOTCandidate("IntroduceValidation", Cn, [r.key], [nr.key],
                                f"{r.name} increased search calls by {max(incs):.1f}; bound future increases"))
    return out


def hot_resolve_conflict(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    out = []
    for cf in detect_conflicts(C.rules):
        if cf.kind != "delete-use":
            continue
        a, b = C.rule(cf.a), C.rule(cf.b)
        created = [x.args.get("capability") for x in b.actions if x.op in ("insert_before", "insert_after")]
        if not created:
            continue
        Cn = clone(C)
        na = _new_version(Cn, a, "hot:ResolveConflict")
        for cap in created:
            if not any(p.negative and p.capability == cap for p in na.pattern):
                na.pattern.append(PatternElement(f"nac_{cap}", capability=cap, negative=True))
        _replace_rule(Cn, a, na)
        out.append(HOTCandidate("ResolveConflict", Cn, [a.key, b.key], [na.key], cf.detail))
    return out


def hot_deprecate(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    out = []
    for r in C.rules:
        if r.kind != "specific" or r.status in (RuleStatus.DEPRECATED, RuleStatus.WITHDRAWN):
            continue
        n = r.stats.accepted + r.stats.rejected
        harmful = r.status == RuleStatus.SUSPECT   # set by counterfactual impact analysis
        weak = n >= 4 and r.stats.success_rate < 0.25
        if not (harmful or weak):
            continue
        Cn = clone(C)
        nr = Cn.rule(r.key)
        nr.status = RuleStatus.WITHDRAWN if harmful else RuleStatus.DEPRECATED
        out.append(HOTCandidate("DeprecateRule", Cn, [r.key], [r.key],
                                "harmful according to counterfactual analysis" if harmful else
                                f"low success rate {r.stats.success_rate:.2f} over {n} attempts"))
    return out


def hot_tune_selection(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    recent = [c for c in hc.K.candidates if c.kind == "executor"][-30:]
    lib = [c for c in recent if c.source == "library"]
    llm = [c for c in recent if c.source == "llm"]
    n_specific = sum(1 for r in C.active_rules() if r.kind == "specific")
    if C.selection.strategy == "llm" and n_specific >= 1:
        Cn = clone(C)
        Cn.selection.strategy = "hybrid"
        return [HOTCandidate("TuneSelectionPolicy", Cn, ["selection"], ["selection:hybrid"],
                             f"{n_specific} validated reusable rules available: rank them before asking the LLM")]
    if C.selection.strategy == "hybrid" and len(lib) >= 4 and len(llm) >= 2:
        acc = lambda xs: sum(x.accepted for x in xs) / len(xs)
        if acc(lib) + 0.25 < acc(llm):
            Cn = clone(C)
            Cn.selection.strategy = "llm"
            return [HOTCandidate("TuneSelectionPolicy", Cn, ["selection"], ["selection:llm"],
                                 f"library acceptance {acc(lib):.2f} < llm {acc(llm):.2f}")]
    return []


# ---------------------------------------------------------------------------
# diagnostic mining (deterministic search + optional LLM naming)
# ---------------------------------------------------------------------------

def _swe_atoms(use_oracle: bool, hc: "HOTContext") -> list[Condition]:
    a = [Condition("task.has_traceback", "==", True), Condition("task.mentions_path", "==", True),
         Condition("task.has_code", "==", True),
         Condition("obs.patch_empty", "==", True), Condition("obs.patch_valid", "==", False),
         Condition("obs.edit_failures", ">", 0), Condition("obs.format_errors", ">", 0),
         Condition("obs.locations", "==", 0), Condition("obs.forced_termination", "==", True)]
    repos = sorted({e.task_type for e in hc.K.evidence[-80:]})
    a += [Condition("task.repo", "==", r) for r in repos]
    for cap in ("ElementLocalization", "PatchValidation", "IssueAnalysis", "FileLocalization"):
        a.append(Condition("model.capabilities", "lacks", cap))
    if use_oracle:
        a += [Condition("oracle.localization_hit", "==", False), Condition("oracle.evidence_recall", "<", 1.0),
              Condition("oracle.synthesis_error", "==", True), Condition("oracle.applied", "==", False),
              Condition("oracle.f2p_frac", "==", 0.0), Condition("oracle.p2p_frac", "<", 1.0)]
    return a


def _atoms(use_oracle: bool, hc: "HOTContext | None" = None) -> list[Condition]:
    if hc is not None and hc.E.domain == "swe":
        return _swe_atoms(use_oracle, hc)
    a = [Condition("task.enumeration", "==", True), Condition("task.multi_constraint", "==", True),
         Condition("task.enumeration", "==", False),
         Condition("obs.verification_performed", "==", False), Condition("obs.verification_performed", "==", True),
         Condition("obs.answer_supported", "==", False), Condition("obs.verifier_complete", "==", True),
         Condition("obs.duplicate_query_rate", ">", 0.0), Condition("obs.budget_exhausted", "==", True),
         Condition("obs.insufficient", "==", True)]
    for cap in ("Decompose", "EvidenceVerification", "CoverageEstimation", "DeduplicateQueries"):
        a.append(Condition("model.capabilities", "lacks", cap))
    if use_oracle:
        a += [Condition("oracle.synthesis_error", "==", True), Condition("oracle.evidence_recall", "<", 1.0),
              Condition("oracle.recall", "<", 1.0), Condition("oracle.precision", "<", 1.0)]
    return a


def hot_mine_diagnostic(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    evs = [e for e in hc.K.evidence[-80:] if e.oracle is not None or not hc.use_oracle]
    if len(evs) < 6:
        return []
    fails = lambda e: (e.oracle or {}).get("score", 1.0) < 1.0
    ctxs = []
    for e in evs:
        E = hc.K.executors.get(e.executor_version, hc.E)
        ctxs.append(({**e.context(), **model_context(E)}, fails(e)))
    seed_ids = {d.id for d in C.diagnostics if d.origin == "seed"}
    existing = {canonical_json(d.conditions) for d in C.diagnostics}
    atoms = _atoms(hc.use_oracle, hc)
    best = None
    for combo in itertools.chain(((x,) for x in atoms), itertools.combinations(atoms, 2)):
        if len({c.feature for c in combo if c.op not in ("has", "lacks")}) < len([c for c in combo if c.op not in ("has", "lacks")]):
            continue
        conds = list(combo)
        m = [f for c, f in ctxs if all_hold(conds, c)]
        if len(m) < 3:
            continue
        support = sum(m)
        precision = support / len(m)
        if support < 2 or precision < 0.75:
            continue
        full = conds + ([Condition("oracle.score", "<", 1.0)] if hc.use_oracle else [])
        if canonical_json(full) in existing:
            continue
        # prefer conjunctions that explain failures currently only explained generically
        newly = 0
        for c, f in ctxs:
            if f and all_hold(conds, c):
                covered = any(d.enabled and d.id not in seed_ids and all_hold(d.conditions, c) for d in C.diagnostics)
                newly += not covered
        if newly < 2:
            continue
        score = newly * precision + 0.5 * (len(conds) == 2)
        if best is None or score > best[0]:
            best = (score, full, support, precision, newly)
    if best is None:
        return []
    _, conds, support, precision, newly = best
    meta = _name_diagnostic(conds, hc)
    Cn = clone(C)
    did = f"D{len(Cn.diagnostics) + 1}"
    Cn.diagnostics.append(DiagnosticRule(did, meta["name"], meta["failure_type"], conds, round(min(0.95, precision), 2),
                                         meta["implicated"], meta["description"], origin="hot:MineDiagnostic"))
    return [HOTCandidate("MineDiagnostic", Cn, ["diagnostics"], [did],
                         f"{meta['name']}: {' AND '.join(c.render() for c in conds)} "
                         f"(support {support}, precision {precision:.2f}, newly explained {newly})")]


def _name_diagnostic(conds: list[Condition], hc: HOTContext) -> dict[str, Any]:
    caps = [c.value for c in Capability]
    feats = [c for c in conds if c.op not in ("has", "lacks") and not c.feature.startswith("oracle.score")]
    fallback_ft = "".join(_camel(c.feature.split(".")[-1]) + ("" if c.value is True else "Not" if c.value is False else "")
                          for c in feats) + "Failure"
    lacks = [c.value for c in conds if c.op == "lacks"]
    out = {"name": f"Analyze{fallback_ft}", "failure_type": fallback_ft, "implicated": lacks,
           "description": "Failures where " + " and ".join(c.render() for c in conds)}
    if hc.llm is None:
        return out
    try:
        r = hc.llm.json("ROLE: CreatorNameDiagnostic\nYou name failure categories of "
                        + DOMAIN_TEXT.get(hc.E.domain, "an agent") + ". "
                        'Reply with JSON: {"failure_type": "CamelCaseName", "description": "...", '
                        '"implicated": ["<capability>"]}',
                        "Failure condition: " + " AND ".join(c.render() for c in conds)
                        + f"\nCapabilities: {caps}\nGive a short CamelCase failure type name (e.g. IncompleteCoverage, "
                          "UnverifiedAnswer), one-sentence description and the capabilities that could fix it.",
                        max_tokens=200)
        ft = "".join(ch for ch in str(r.get("failure_type", "")) if ch.isalnum())
        if 3 <= len(ft) <= 40:
            out["failure_type"], out["name"] = ft, f"Analyze{ft}"
        if isinstance(r.get("description"), str):
            out["description"] = r["description"][:200]
        imp = [c for c in (r.get("implicated") or []) if c in caps]
        out["implicated"] = list(dict.fromkeys(lacks + imp))[:4]
    except (ValueError, AttributeError):
        pass
    return out


# ---------------------------------------------------------------------------
# LLM-assisted rule synthesis / specialisation
# ---------------------------------------------------------------------------

RULE_EXAMPLE = {
    "name": "InsertEvidenceVerification",
    "description": "Verify evidence before answering and search again while evidence is incomplete.",
    "pattern": [{"var": "r", "capability": "EvidenceRetrieval"}, {"var": "q", "capability": "QueryGeneration"},
                {"var": "v0", "capability": "EvidenceVerification", "negative": True}],
    "guards": [],
    "actions": [{"op": "insert_after", "target": "r", "args": {"name": "VerifyEvidence", "capability": "EvidenceVerification", "bind": "v"}},
                {"op": "add_transition", "target": "v", "args": {"to": "q", "guard": "evidence_incomplete and budget_available"}}],
    "postconditions": ["precedes:EvidenceRetrieval:EvidenceVerification", "bounded"],
}

SWE_RULE_EXAMPLE = {
    "name": "InsertPatchValidationLoop",
    "description": "Validate generated edits and regenerate them while they do not apply or compile.",
    "pattern": [{"var": "g", "capability": "PatchGeneration"},
                {"var": "v0", "capability": "PatchValidation", "negative": True}],
    "guards": [],
    "actions": [{"op": "insert_after", "target": "g", "args": {"name": "CheckPatch", "capability": "PatchValidation", "bind": "v"}},
                {"op": "add_transition", "target": "v", "args": {"to": "g", "guard": "patch_invalid and budget_available"}}],
    "postconditions": ["precedes:PatchGeneration:PatchValidation", "bounded"],
}
GUARD_FEATURES = {"qa": "task.enumeration, task.multi_constraint",
                  "swe": "task.repo (e.g. == 'django'), task.has_traceback, task.mentions_path, task.has_code"}


def rule_example(domain: str) -> dict:
    return SWE_RULE_EXAMPLE if domain == "swe" else RULE_EXAMPLE


def action_doc(domain: str) -> str:
    return ACTION_DOC.replace("task.enumeration, task.multi_constraint", GUARD_FEATURES.get(domain, GUARD_FEATURES["qa"]))


ACTION_DOC = """Action language (targets are pattern variables or variables bound by earlier insert actions):
- insert_before / insert_after: target=<var>, args={name, capability, params?, instruction?, bind:<new var>}
- add_transition: target=<source var>, args={to:<var>, guard:<guard>}   (guard must contain budget_available for loops)
- remove_state: target=<var>
- set_param: target=<var>, args={key, value}
- append_instruction: target=<var>, args={text}
Pattern elements: {var, capability, negative?}. negative=true means "no state with this capability may exist".
Guards (optional): [{feature, op, value}] with features task.enumeration, task.multi_constraint."""


def _normalise_postconditions(items: Any, E: ExecutorHarness | None) -> list[str]:
    out = []
    for x in items if isinstance(items, list) else []:
        if not isinstance(x, str):
            continue
        parts = [p.strip() for p in x.split(":")]
        if parts[0] in ("precedes", "has", "lacks") and len(parts) == (3 if parts[0] == "precedes" else 2):
            caps = [_resolve_capability(p, E) for p in parts[1:]]
            if all(c in {c.value for c in Capability} for c in caps):
                out.append(":".join([parts[0], *caps]))
        elif x in ("verification_before_delivery", "bounded", "conformant"):
            out.append(x)
    return out


_OP_ALIASES = {"=": "==", "is": "==", "eq": "==", "equals": "==", "!=": "!=", "ne": "!=", "is not": "!=",
               "gt": ">", "ge": ">=", "lt": "<", "le": "<=", "==": "=="}


def _repair_bindings(d: dict, E: ExecutorHarness | None) -> None:
    """Model repair for LLM-written rules: untyped pattern elements are typed from their
    variable name when it denotes a state/capability (else dropped); action targets that
    name a state or capability instead of a variable get a typed pattern element."""
    caps = {c.value for c in Capability}
    pats = [p for p in d.get("pattern", []) if isinstance(p, dict)]
    for p in pats:
        if not p.get("capability") and not p.get("state_name"):
            c = _resolve_capability(p.get("var"), E)
            p["capability"] = c if c in caps else None
    pats = [p for p in pats if p.get("capability") in caps or p.get("state_name")]
    d["pattern"] = pats
    bound = {str(p.get("var")) for p in pats if not p.get("negative")}
    for a in d.get("actions", []):
        if not isinstance(a, dict):
            continue
        if a.get("op") in ("insert_before", "insert_after"):
            bound.add(str(a.get("args", {}).get("bind", "$new")))
    for a in d.get("actions", []):
        if not isinstance(a, dict):
            continue
        refs = [("target", a.get("target"))]
        if isinstance(a.get("args"), dict) and "to" in a["args"]:
            refs.append(("to", a["args"]["to"]))
        for slot, ref in refs:
            if ref is None or str(ref) in bound:
                continue
            c = _resolve_capability(ref, E)
            if c in caps:
                var = f"v_{c}"
                if var not in bound:
                    pats.append({"var": var, "capability": c, "state_name": None, "negative": False})
                    bound.add(var)
                if slot == "target":
                    a["target"] = var
                else:
                    a["args"]["to"] = var
        if a.get("op") in ("insert_before", "insert_after"):
            bound.add(str(a.get("args", {}).get("bind", "$new")))


def _parse_rule(d: dict, rid: str, addresses: list[str], origin: str,
                E: ExecutorHarness | None = None) -> TransformationRule:
    d = dict(d)
    for p in d.get("pattern", []):
        if isinstance(p, dict):
            if p.get("capability") is None and p.get("state_name"):
                p["capability"], p["state_name"] = _resolve_capability(p["state_name"], E), None
            p["capability"] = _resolve_capability(p.get("capability"), E)
    for a in d.get("actions", []):
        if isinstance(a, dict) and isinstance(a.get("args"), dict) and "capability" in a["args"]:
            a["args"]["capability"] = _resolve_capability(a["args"]["capability"], E)
    for p in d.get("pattern", []):
        if isinstance(p, dict):
            p.setdefault("negative", False)
    for a in d.get("actions", []):
        if isinstance(a, dict):
            a.setdefault("args", {})
            a.setdefault("target", None)
    _repair_bindings(d, E)
    r = from_dict(TransformationRule, {
        "id": rid, "name": str(d.get("name", rid))[:80], "kind": "specific",
        "description": str(d.get("description", ""))[:300], "addresses": addresses,
        "pattern": [{"var": str(p.get("var")), "capability": p.get("capability"), "state_name": p.get("state_name"),
                     "negative": bool(p.get("negative"))} for p in d.get("pattern", []) if isinstance(p, dict)],
        "guards": [{"feature": g.get("feature"), "op": _OP_ALIASES.get(str(g.get("op", "==")).strip().lower(),
                                                                  str(g.get("op", "=="))),
                    "value": g.get("value", True)}
                   for g in d.get("guards", []) if isinstance(g, dict) and g.get("feature")],
        "actions": [{"op": str(a.get("op")), "target": a.get("target"), "args": a.get("args") or {}}
                    for a in d.get("actions", []) if isinstance(a, dict)],
        "postconditions": _normalise_postconditions(d.get("postconditions", []), E),
        "origin": origin, "status": "proposed"})
    return r


def llm_rule(hc: HOTContext, C: CreatorHarness, problem: Problem, parent: TransformationRule | None,
             rid: str, origin: str, extra_guards: list[Condition]) -> tuple[TransformationRule | None, list[str]]:
    if hc.llm is None:
        return None, ["no llm"]
    task = ("Create a VARIANT of the parent rule adapted to these tasks' semantics. The executor ALREADY contains "
            "the parent's changes, so the variant must not require their absence (no negative pattern on capabilities "
            "the executor has); instead modify existing states (set_param, append_instruction, add_transition) or "
            "insert a capability the executor lacks." if parent else
            "Create a NEW transformation rule that fixes this failure type. Only use capabilities in negative "
            "pattern elements that the executor does NOT have.")
    user = "\n\n".join(x for x in [
        "Executor model:\n" + hc.E.summary(), catalog_text(hc.E.domain), action_doc(hc.E.domain),
        "Example rule:\n" + json.dumps(rule_example(hc.E.domain)),
        ("Parent rule:\n" + parent.render()) if parent else "",
        "Unresolved problem:\n" + problem.render(),
        "Existing rules that did not solve it: " + "; ".join(r.name for r in C.active_rules() if r.kind == "specific")[:600],
        task + " The rule must match the executor above (use its capabilities) and change it.",
    ] if x)
    system = ("ROLE: CreatorSynthesizeRule\nYou design model transformation rules for agent harnesses. "
              "Reply with JSON in exactly the format of the example rule.")
    problems = []
    for attempt in range(2):
        try:
            d = hc.llm.json(system, user + (("\n\nYour previous rule was invalid: " + "; ".join(problems[-3:])) if problems else ""),
                            max_tokens=700)
        except ValueError as e:
            problems.append(str(e)[:120])
            continue
        if not isinstance(d, dict):
            problems.append("not an object")
            continue
        try:
            r = _parse_rule(d, rid, [problem.failure_type], origin, hc.E)
        except (ValueError, TypeError, KeyError) as e:
            problems.append(f"parse error: {e}")
            continue
        r.guards = list({canonical_json(g): g for g in r.guards + extra_guards}.values())
        v = check_rule(r)
        if not v:
            bs = match(r, hc.E)
            if not bs:
                v = ["pattern does not match the executor"]
            else:
                res = apply_rule(r, hc.E, bs[0], "synth-check")
                v = res.violations
        if not v:
            return r, []
        problems.extend(v[:3])
    return None, problems


def _unresolved(hc: HOTContext, window: int = 12) -> dict[str, int]:
    recent = [c for c in hc.K.candidates if c.kind == "executor"][-window:]
    rej: dict[str, int] = {}
    acc: set[str] = set()
    for c in recent:
        if c.problem is None:
            continue
        if c.accepted:
            acc.add(c.problem)
        else:
            rej[c.problem] = rej.get(c.problem, 0) + 1
    return {k: v for k, v in rej.items() if k not in acc and v >= 2}


def hot_synthesize(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    unresolved = _unresolved(hc)
    out = []
    for p in hc.problems:
        if p.failure_type not in unresolved:
            continue
        if any(r.kind == "specific" and p.failure_type in r.addresses and r.origin.startswith("hot:Synth")
               and r.status == RuleStatus.PROPOSED for r in C.rules):
            continue
        if any(applicable(r, hc.E, p.context) for r in C.active_rules() if r.kind == "specific"
               and p.failure_type in r.addresses):
            continue
        rid = _next_rule_id(C)
        r, why = llm_rule(hc, C, p, None, rid, "hot:SynthesizeRule", derive_guards(p.context))
        if r is None:
            hc.log.append(f"SynthesizeRule failed for {p.failure_type}: {why[:3]}")
            continue
        if _known(C, r):
            hc.log.append(f"SynthesizeRule produced a duplicate of an existing rule for {p.failure_type}")
            continue
        Cn = clone(C)
        Cn.rules.append(r)
        out.append(HOTCandidate("SynthesizeRule", Cn, [p.failure_type], [r.key],
                                f"new rule {r.name} for unresolved {p.failure_type}"))
        break
    return out


def hot_specialize(C: CreatorHarness, hc: HOTContext) -> list[HOTCandidate]:
    """Resume-time HOT (Sec. 12.2): adapt a rule validated on other task semantics."""
    unresolved = _unresolved(hc, window=10)
    lineage_rules = set(hc.K.rule_versions_in_executor())
    out = []
    for p in hc.problems:
        sem = semantic_conditions(p.context)
        if not sem or p.failure_type not in unresolved:
            continue
        def specialised(r) -> bool:   # one specialisation per (parent, task semantics)
            return any(x.parent == r.key and any(g.feature == sem[0].feature and g.value == sem[0].value
                                                 for g in x.guards) for x in C.rules)
        parents = [r for r in C.active_rules() if r.kind == "specific" and r.stats.helped
                   and not any(h.get(sem[0].feature) == sem[0].value for h in r.stats.helped)
                   and not specialised(r)]
        parents.sort(key=lambda r: (r.parent not in lineage_rules, -r.stats.success_rate))
        # prefer verification-related rules: their semantics are most task dependent
        parents.sort(key=lambda r: not any(a.args.get("capability") in ("EvidenceVerification", "PatchValidation")
                                           or "verif" in r.name.lower() or "valid" in r.name.lower()
                                           for a in r.actions))
        if not parents:
            continue
        parent = parents[0]
        rid = f"{parent.id}s"
        while any(x.id == rid for x in C.rules):
            rid += "s"
        r, why = llm_rule(hc, C, p, parent, rid, f"hot:SpecializeForTaskSemantics<-{parent.key}", sem[:1])
        if r is None:
            hc.log.append(f"Specialize failed for {parent.key}: {why[:3]}")
            continue
        if _known(C, r):
            hc.log.append(f"Specialize produced a duplicate of an existing rule ({r.name})")
            continue
        r.parent = parent.key
        Cn = clone(C)
        Cn.rules.append(r)
        out.append(HOTCandidate("SpecializeForTaskSemantics", Cn, [parent.key], [r.key],
                                f"{parent.name} specialised for {sem[0].render()} tasks failing with {p.failure_type}"))
        break
    return out


HOT_IMPLS: dict[str, Callable[[CreatorHarness, HOTContext], list[HOTCandidate]]] = {
    "ReifyValidatedApplication": hot_reify,
    "GeneralizePattern": hot_generalize,
    "MineDiagnostic": hot_mine_diagnostic,
    "RefineGuard": hot_refine_guard,
    "ComposeRules": hot_compose,
    "IntroduceValidation": hot_introduce_validation,
    "ResolveConflict": hot_resolve_conflict,
    "DeprecateRule": hot_deprecate,
    "TuneSelectionPolicy": hot_tune_selection,
    "SynthesizeRule": hot_synthesize,
    "SpecializeForTaskSemantics": hot_specialize,
}


def evolve_creator(C: CreatorHarness, hc: HOTContext, max_hots: int = 6) -> tuple[CreatorHarness, list[HOTApplication], list[str]]:
    """Apply enabled HOTs one by one; each must pass creator validation (regression suite)."""
    from ..validation.creator_validation import build_cases, preservation, validate_creator
    cases = build_cases(hc.K)
    cur = clone(C)
    _, passed = preservation(cur, cases)
    apps: list[HOTApplication] = []
    notes: list[str] = []
    tried: set[str] = set()
    for h in C.hots:
        if not h.enabled or h.name not in HOT_IMPLS:
            continue
        while sum(a.status == "accepted" for a in apps) < max_hots:
            cands = [c for c in HOT_IMPLS[h.name](cur, hc)
                     if f"{c.hot}:{c.inputs}:{c.outputs}" not in tried]
            if not cands:
                break
            cand = cands[0]   # regenerate after every acceptance: candidates derive from `cur`
            tried.add(f"{cand.hot}:{cand.inputs}:{cand.outputs}")
            ok, why, cand_passed = validate_creator(cand.creator, cur, cases, passed)
            app = HOTApplication(hc.K.new_hot_id(), hc.step, cand.hot, cand.inputs, cand.outputs, C.version, None,
                                 cand.rationale + " | " + "; ".join(why), "accepted" if ok else "rejected")
            apps.append(app)
            base = cand.creator if ok else cur
            hh = base.hot(h.name)
            if hh:
                hh.applications += 1
                hh.accepted += int(ok)
            if ok:
                cur = cand.creator
                passed = cand_passed
            notes.append(f"{'+' if ok else '-'} {cand.hot}: {cand.rationale}")
    notes.extend(hc.log)
    return cur, apps, notes
