"""Higher-order transformations: creator evolution operators (Step 10).

Learning:      Reify, ComposeRules, GeneralizePattern
Maintenance:   RefineGuard, IntroduceValidation, ResolveConflict, DeprecateRule, TuneSelectionPolicy
LLM-assisted:  MineDiagnostic, SynthesizeRule, SpecializeForTask

Each operator maps (C, K, evidence) to candidate creators C'.  No candidate is committed
unless C' |= MM_C and Pass(C', S) >= Pass(C, S).  LLM-assisted operators are only invoked when
ordinary knowledge is demonstrably insufficient (a failure type unresolved for >= 2 steps,
or >= 2 unexplained failures), keeping expensive discovery selective (Step 10.8).
"""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass

from ..evolution.diagnosis import FAILURE_TYPES, FEATURES, OPS, DiagnosticRule
from ..llm import LLM
from ..model import from_dict
from ..transform.rules import (find_matches, Action, ApplyError, Condition, PatternNode, Rule, bind, describe,
                               validate_bindings)
from .model import Creator, Knowledge
from .propose import CREATOR_SYS, _normalise_bindings, _param_doc


@dataclass
class HOTCandidate:
    operator: str
    creator: Creator
    description: str
    llm_assisted: bool = False


def _next_id(c: Creator, prefix: str) -> str:
    n = len(c.specific) + 1
    ids = {r.id for r in c.specific}
    while f"{prefix}{n}" in ids:
        n += 1
    return f"{prefix}{n}"


# ---------------------------------------------------------------------------
# Learning operators
# ---------------------------------------------------------------------------

def reify(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    """Turn accepted transformation applications into validated specific rules."""
    out = []
    c2 = copy.deepcopy(c)
    changed = []
    for ta_id in kn.pending:
        ta = prov.tas.get(ta_id)
        if ta is None or ta.status != "accepted":
            continue
        r = from_dict(Rule, ta.rule)
        existing = c2.rule(r.id)
        if existing is not None:
            if existing.status == "proposed":
                existing.status = "validated"
                existing.provenance.append(ta_id)
                changed.append(existing.id)
            elif ta_id not in existing.provenance:
                existing.provenance.append(ta_id)
            continue
        if any(x.semantic_key() == r.semantic_key() and x.status in ("validated", "proposed") for x in c2.specific):
            continue
        r.id = _next_id(c2, "R")
        r.kind = "specific" if r.kind == "generic" else r.kind
        r.status, r.origin = "validated", "reify"
        r.provenance = [ta_id]
        r.failure_types = sorted(set(ta.failure_types) or set(r.failure_types))
        r.guard = {"failure_types": list(r.failure_types)} if r.failure_types else {}
        r.name = describe(r)
        c2.specific.append(r)
        changed.append(r.id)
    if changed:
        out.append(HOTCandidate("Reify", c2, f"reified {changed}"))
    return out


def _rename_vars(r: Rule, suffix: str) -> Rule:
    r = copy.deepcopy(r)
    ren = {p.var: p.var + suffix for p in r.pattern}
    for a in r.actions:
        if "new" in a.args:
            ren[a.args["new"]] = a.args["new"] + suffix
    r.pattern = [PatternNode(ren[p.var], p.cap) for p in r.pattern]
    for e in r.edges:
        e.src, e.dst = ren.get(e.src, e.src), ren.get(e.dst, e.dst)
    for cnd in r.nac + r.post:
        if "var" in cnd.args:
            cnd.args["var"] = ren.get(cnd.args["var"], cnd.args["var"])
    for a in r.actions:
        for k in ("var", "new"):
            if k in a.args:
                a.args[k] = ren.get(a.args[k], a.args[k])
    return r


def _concat(parts: list[Rule]) -> dict:
    """Sequential composition of rule parts.  Pattern nodes of later parts that match the same capability
    as an earlier node are unified with it (the parts act on the same state), keeping matching injective."""
    pattern, edges, nac, actions, post = [], [], [], [], []
    for r in parts:
        r = copy.deepcopy(r)
        ren = {}
        for pn in r.pattern:
            same = next((q for q in pattern if q.cap == pn.cap), None)
            if same is not None:
                ren[pn.var] = same.var
            else:
                pattern.append(pn)
        for e in r.edges:
            e.src, e.dst = ren.get(e.src, e.src), ren.get(e.dst, e.dst)
        for cnd in r.nac + r.post:
            if "var" in cnd.args:
                cnd.args["var"] = ren.get(cnd.args["var"], cnd.args["var"])
        for a in r.actions:
            if "var" in a.args:
                a.args["var"] = ren.get(a.args["var"], a.args["var"])
        edges += r.edges
        nac += r.nac
        actions += r.actions
        post += r.post
    return {"pattern": pattern, "edges": edges, "nac": nac, "actions": actions, "post": post}


def compose(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    """R12 = R2 o R1 for pairs of rules that were accepted together (same step / lookahead)."""
    out = []
    groups: dict[int, list] = {}
    for ta in prov.accepted_lineage():
        groups.setdefault(ta.step, []).append(ta)
    existing = {r.semantic_key() for r in c.specific}
    for step, tas in sorted(groups.items()):
        if len(tas) < 2:
            continue
        t1, t2 = tas[0], tas[1]
        r1, r2 = _rename_vars(from_dict(Rule, t1.rule), "_1"), _rename_vars(from_dict(Rule, t2.rule), "_2")
        dep = set(t2.used) & set(t1.created)
        if dep:   # r2 matched a state created by r1: bind through r1's "new" variable
            created_var = "n_1"
            for a in r1.actions:
                if a.op in ("insert_before", "insert_after", "add_repair_loop"):
                    a.args["new"] = created_var
            dep_vars = [p.var for p in r2.pattern if t2.match.get(p.var[:-2]) in dep]
            for dv in dep_vars:
                r2.pattern = [p for p in r2.pattern if p.var != dv]
                for a in r2.actions:
                    if a.args.get("var") == dv:
                        a.args["var"] = created_var
                for cnd in r2.nac + r2.post:
                    if cnd.args.get("var") == dv:
                        cnd.args["var"] = created_var
            r2.nac = [n for n in r2.nac if n.args.get("var") != created_var]
            r2.post = []
        comp = Rule(_next_id(c, "RC"), f"{from_dict(Rule, t1.rule).name}+{from_dict(Rule, t2.rule).name}", "composite",
                    **_concat([r1, r2]),
                    guard={"failure_types": sorted(set(t1.failure_types) | set(t2.failure_types))},
                    failure_types=sorted(set(t1.failure_types) | set(t2.failure_types)),
                    status="validated", origin="compose", provenance=[t1.id, t2.id])
        if comp.semantic_key() in existing:
            continue
        c2 = copy.deepcopy(c)
        c2.specific.append(comp)
        out.append(HOTCandidate("ComposeRules", c2, f"composed {t1.rule_id}+{t2.rule_id} -> {comp.id}"))
        break
    return out


def generalize(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    """Widen a rule's guard when it was accepted beyond the context it was learned for."""
    out = []
    for r in c.usable():
        s = kn.stats.get(r.id)
        if not s:
            continue
        acc_types = [t for t, (a, n) in s.by_type.items() if a > 0]
        inc = (r.guard or {}).get("include_task_types")
        if inc and len(set(acc_types) | set(inc)) >= 2 and len(acc_types) >= 2:
            c2 = copy.deepcopy(c)
            g = c2.rule(r.id).guard
            g.pop("include_task_types", None)
            out.append(HOTCandidate("GeneralizePattern", c2, f"dropped task-type restriction of {r.id}"))
            continue
        acc_fts = {x["failure_type"] for x in kn.experiences if x.get("rule_id") == r.id and x.get("accepted")}
        extra = acc_fts - set(r.failure_types)
        if extra:
            c2 = copy.deepcopy(c)
            rr = c2.rule(r.id)
            rr.failure_types = sorted(set(rr.failure_types) | extra)
            if rr.guard.get("failure_types"):
                rr.guard["failure_types"] = list(rr.failure_types)
            out.append(HOTCandidate("GeneralizePattern", c2, f"widened failure types of {r.id} by {sorted(extra)}"))
    return out[:2]


# ---------------------------------------------------------------------------
# Maintenance operators
# ---------------------------------------------------------------------------

def refine_guard(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    out = []
    for r in c.usable():
        s = kn.stats.get(r.id)
        if not s or s.accepted == 0:
            continue
        bad = sorted(t for t, (a, n) in s.by_type.items() if n >= 2 and a == 0)
        exc = set((r.guard or {}).get("exclude_task_types", []))
        new = [t for t in bad if t not in exc]
        if new:
            c2 = copy.deepcopy(c)
            c2.rule(r.id).guard["exclude_task_types"] = sorted(exc | set(new))
            out.append(HOTCandidate("RefineGuard", c2, f"{r.id} excluded for task types {new}"))
    return out[:2]


def introduce_validation(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    out = []
    for r in c.usable():
        s = kn.stats.get(r.id)
        if s and s.rejected_reasons.get("B4", 0) >= 1 and "cost_factor" not in r.invariants:
            c2 = copy.deepcopy(c)
            c2.rule(r.id).invariants["cost_factor"] = 1.5
            out.append(HOTCandidate("IntroduceValidation", c2, f"cost invariant (x1.5) on {r.id}"))
    return out[:2]


def _conflict(a: Rule, b: Rule) -> bool:
    for x in a.actions:
        for y in b.actions:
            if x.op == y.op == "set_param" and x.args.get("key") == y.args.get("key") and \
                    x.args.get("value") != y.args.get("value"):
                ca = next((p.cap for p in a.pattern if p.var == x.args.get("var")), None)
                cb = next((p.cap for p in b.pattern if p.var == y.args.get("var")), None)
                if ca == cb:
                    return True
            if {x.op, y.op} == {"insert_before", "remove_state"} or {x.op, y.op} == {"insert_after", "remove_state"}:
                ins = x if x.op != "remove_state" else y
                rem_rule = b if y.op == "remove_state" else a
                cap_removed = next((p.cap for p in rem_rule.pattern), None)
                if ins.args.get("cap") == cap_removed:
                    return True
    return False


def resolve_conflict(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    rules = c.usable()
    for i, a in enumerate(rules):
        for b in rules[i + 1:]:
            if set(a.failure_types) & set(b.failure_types) and _conflict(a, b):
                loser = a if kn.score(a) < kn.score(b) else b
                c2 = copy.deepcopy(c)
                c2.rule(loser.id).status = "deprecated"
                return [HOTCandidate("ResolveConflict", c2, f"critical pair {a.id}/{b.id}: deprecated {loser.id}")]
    return []


def deprecate(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    out = []
    for r in c.specific:
        s = kn.stats.get(r.id)
        weak = s is not None and s.evaluated >= 4 and s.p_accept < 0.25
        if r.status == "suspect" or (r.status in ("proposed", "validated") and weak):
            c2 = copy.deepcopy(c)
            c2.rule(r.id).status = "deprecated"
            out.append(HOTCandidate("DeprecateRule", c2, f"deprecated {r.id} ({'suspect' if r.status == 'suspect' else 'low acceptance'})"))
    return out[:3]


def tune_policy(c: Creator, kn: Knowledge, prov, **_) -> list[HOTCandidate]:
    recent = kn.experiences[-24:]
    ex = [x for x in recent if x.get("source") == "exploit"]
    xp = [x for x in recent if x.get("source") == "explore"]
    if len(ex) + len(xp) < 6:
        return []
    ra = (sum(x["accepted"] for x in ex) + 1) / (len(ex) + 2)
    rx = (sum(x["accepted"] for x in xp) + 1) / (len(xp) + 2)
    p = c.policy
    share = p.explore_share
    if rx > ra + 0.1:
        share = min(0.67, share + 0.17)
    elif ra > rx + 0.1:
        share = max(0.17, share - 0.17)
    if abs(share - p.explore_share) < 1e-9:
        return []
    c2 = copy.deepcopy(c)
    c2.policy.explore_share = round(share, 2)
    return [HOTCandidate("TuneSelectionPolicy", c2, f"explore share {p.explore_share} -> {share:.2f} "
                         f"(exploit acc {ra:.2f}, explore acc {rx:.2f})")]


# ---------------------------------------------------------------------------
# LLM-assisted operators
# ---------------------------------------------------------------------------

def mine_diagnostic(c: Creator, kn: Knowledge, prov, llm: LLM | None = None, diagnosis=None,
                    resolved_rows=None, **_) -> list[HOTCandidate]:
    if llm is None or diagnosis is None or len(diagnosis.unexplained) < 2:
        return []
    rows = [diagnosis.feature_rows[t] for t in diagnosis.unexplained[:6]]
    user = ("Failed repair runs that no diagnostic rule explains. Each row lists evidence features:\n"
            + "\n".join(json.dumps(r, sort_keys=True) for r in rows)
            + f"\n\nKnown failure types: {FAILURE_TYPES}\nFeatures: {sorted(FEATURES)}\nOperators: {sorted(OPS)}\n"
            "Propose ONE diagnostic rule: a conjunction of 1-3 feature conditions that holds for most of these rows, "
            "a failure type (existing name or a new CamelCase name) and the capability most likely responsible.\n"
            'Reply with JSON: {"failure_type": str, "capability": str, "predicate": [[feature, op, value], ...]}')
    try:
        out = llm.json(CREATOR_SYS, user, 300)
    except ValueError:
        return []
    if not isinstance(out, dict):
        return []
    pred = [p for p in out.get("predicate") or [] if isinstance(p, list) and len(p) == 3
            and p[0] in FEATURES and p[1] in OPS]
    if not pred:
        return []
    d = DiagnosticRule(f"DM{len(c.diagnostics) + 1}", str(out.get("failure_type") or "Mined")[:40],
                       out.get("capability") if out.get("capability") in
                       {"CodeSearch", "IssueAnalysis", "FileLocalization", "ElementLocalization", "ContextRetrieval",
                        "PatchGeneration", "PatchValidation", "ReproductionTest"} else None,
                       pred, origin="mined")
    cover = sum(1 for r in rows if d.holds(r))
    false_pos = sum(1 for r in (resolved_rows or []) if d.holds(r))
    if cover < 2 or false_pos > max(1, len(resolved_rows or []) // 5):
        return []
    c2 = copy.deepcopy(c)
    c2.diagnostics.append(d)
    return [HOTCandidate("MineDiagnostic", c2, f"mined {d.id}: {d.failure_type} <- {pred} (covers {cover})", True)]


def _synth_prompt(c: Creator, executor, failure_type: str, k: int) -> str:
    return (f"Current executor model:\n{executor.render()}\n\nThe failure type '{failure_type}' has remained "
            "unresolved for several improvement steps and no learned rule addresses it. Design ONE composite "
            "improvement as an ordered list of 1-3 generic rule bindings (applied in sequence).\n"
            "Generic rules: G_InsertBefore/G_InsertAfter [target, cap, params, instruction], G_SetParam [target, key, value], "
            "G_RefineInstruction [target, text], G_AddRepairLoop [level, retries].\n"
            f"Parameters:\n{_param_doc()}\nInstructions must be generic (no repository-specific names).\n"
            'Reply with JSON: {"steps": [{"rule": "G_...", "bindings": {...}}], "rationale": str}')


def synthesize_rule(c: Creator, kn: Knowledge, prov, llm: LLM | None = None, executor=None, **_) -> list[HOTCandidate]:
    if llm is None or executor is None:
        return []
    stuck = [f for f, n in sorted(kn.unresolved.items(), key=lambda x: -x[1])
             if n >= 2 and f not in ("Unclassified", "HarnessError")
             and not any(f in r.failure_types and r.origin == "synthesize" and r.status != "deprecated"
                         for r in c.specific)]
    if not stuck:
        return []
    f = stuck[0]
    try:
        out = llm.json(CREATOR_SYS, _synth_prompt(c, executor, f, 3), 700)
    except ValueError:
        return []
    steps = (out or {}).get("steps") if isinstance(out, dict) else None
    if not steps:
        return []
    gens = {g.id: g for g in c.generic}
    parts = []
    for i, s in enumerate(steps[:3]):
        gid = s.get("rule") if isinstance(s, dict) else None
        if gid not in gens:
            continue
        try:
            r = bind(gens[gid], _normalise_bindings(gid, s.get("bindings") or {}), f"tmp{i}", [f])
        except (ApplyError, TypeError, KeyError):
            continue
        if not find_matches(r, executor, None):
            continue          # this part is already realised in the executor (its NAC holds)
        parts.append(_rename_vars(r, f"_{i}"))
    if not parts:
        return []
    comp = Rule(_next_id(c, "RS"), "+".join(describe(p) for p in parts), "composite" if len(parts) > 1 else "specific",
                **{k: v for k, v in _concat(parts).items() if k != "post"},
                guard={"failure_types": [f]},
                failure_types=[f], status="proposed", origin="synthesize")
    # a synthesised rule must add something: not an existing rule, and not a change already tried and rejected
    if any(r.effect_key() == comp.effect_key() for r in c.specific if r.status != "deprecated"):
        return []
    if any(e.get("rule_name") == comp.name and not e.get("accepted") for e in kn.experiences[-32:]):
        return []
    c2 = copy.deepcopy(c)
    c2.specific.append(comp)
    return [HOTCandidate("SynthesizeRule", c2, f"synthesised {comp.id} ({comp.name}) for {f}", True)]


def specialize(c: Creator, kn: Knowledge, prov, llm: LLM | None = None, executor=None, task_type=None,
               **_) -> list[HOTCandidate]:
    if llm is None or executor is None or task_type is None:
        return []
    gens = {g.id: g for g in c.generic}
    for r in c.usable():
        s = kn.stats.get(r.id)
        if not s or r.parent not in gens or s.accepted == 0:
            continue
        a, n = s.by_type.get(task_type, [0, 0])
        if n >= 1 and a == 0 and not any(x.parent == r.parent and (x.guard or {}).get("include_task_types") == [task_type]
                                         for x in c.specific):
            g = gens[r.parent]
            user = (f"The rule {r.name} with bindings {json.dumps(r.bindings)} (generic rule {g.id}, placeholders "
                    f"{list(g.placeholders)}) improved executors on other task types but was rejected on task type "
                    f"'{task_type}'.\nCurrent executor:\n{executor.render()}\nParameters:\n{_param_doc()}\n"
                    "Propose alternative bindings of the same generic rule specialised for this task type. "
                    "Instructions must stay generic.\n"
                    'Reply with JSON: {"bindings": {...}, "rationale": str}')
            try:
                out = llm.json(CREATOR_SYS, user, 400)
            except ValueError:
                return []
            b = _normalise_bindings(g.id, (out or {}).get("bindings") if isinstance(out, dict) else {})
            if validate_bindings(g, b):
                return []
            sr = bind(g, b, _next_id(c, "RT"), r.failure_types)
            sr.guard = {"failure_types": list(r.failure_types), "include_task_types": [task_type]}
            sr.status, sr.origin, sr.provenance = "proposed", "specialize", [r.id]
            if sr.semantic_key() == r.semantic_key():
                return []
            c2 = copy.deepcopy(c)
            c2.specific.append(sr)
            return [HOTCandidate("SpecializeForTask", c2, f"specialised {r.id} for {task_type} -> {sr.id}", True)]
    return []


OPERATORS = [("Reify", reify), ("ComposeRules", compose), ("GeneralizePattern", generalize),
             ("RefineGuard", refine_guard), ("IntroduceValidation", introduce_validation),
             ("ResolveConflict", resolve_conflict), ("DeprecateRule", deprecate),
             ("TuneSelectionPolicy", tune_policy), ("MineDiagnostic", mine_diagnostic),
             ("SynthesizeRule", synthesize_rule), ("SpecializeForTask", specialize)]
