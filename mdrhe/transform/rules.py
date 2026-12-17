"""Endogenous model-to-model transformation rules over MM_E (Step 5).

A rule is R = <P, N, g, A, Q, I, D>:

P  pattern: typed variables bound to states by *capability* (+ edge constraints)
N  negative application conditions: structures that must NOT hold for the match
g  guard: applicability w.r.t. the evolution context (diagnosed failure types, task type)
A  actions: graph-rewriting primitives (insert, set parameter, add repair loop, ...)
Q  postconditions: checked on the result of every application
I  invariants: static (C1-C6 always) and behavioural (e.g. a rule-specific cost bound)
D  failure types the rule is meant to address

Generic rules contain ``$placeholders`` that the creator binds (with the LLM, during
exploration); binding every placeholder yields a *specific* rule, which is reusable
improvement knowledge.  One use of a rule on one model is a transformation application (TA).
"""
from __future__ import annotations

import copy
import itertools
from dataclasses import dataclass, field
from typing import Any

from ..executor.conformance import check as conformance_check
from ..executor.metamodel import CAPABILITIES, Executor, State, Transition, check_param
from ..model import content_hash, to_dict


@dataclass
class PatternNode:
    var: str
    cap: str


@dataclass
class PatternEdge:
    src: str
    dst: str
    kind: str = "path"          # "next": direct transition, "path": reachable


@dataclass
class Condition:
    kind: str
    args: dict = field(default_factory=dict)


@dataclass
class Action:
    op: str
    args: dict = field(default_factory=dict)


@dataclass
class Rule:
    id: str
    name: str
    kind: str = "specific"               # generic | specific | composite
    pattern: list[PatternNode] = field(default_factory=list)
    edges: list[PatternEdge] = field(default_factory=list)
    nac: list[Condition] = field(default_factory=list)
    guard: dict = field(default_factory=dict)   # failure_types, include_task_types, exclude_task_types
    actions: list[Action] = field(default_factory=list)
    post: list[Condition] = field(default_factory=list)
    invariants: dict = field(default_factory=dict)  # e.g. {"cost_factor": 1.5}
    failure_types: list[str] = field(default_factory=list)
    placeholders: dict = field(default_factory=dict)  # generic: name -> domain spec
    bindings: dict = field(default_factory=dict)
    status: str = "validated"            # proposed | validated | suspect | deprecated
    origin: str = "seed"                 # seed | reify | compose | synthesize | specialize | ...
    provenance: list[str] = field(default_factory=list)
    parent: str | None = None
    priority: int = 0

    def semantic_key(self) -> str:
        """Identity of the rule's effect (ignores id/name/status/statistics)."""
        return content_hash({"p": to_dict(self.pattern), "e": to_dict(self.edges), "n": to_dict(self.nac),
                             "g": self.guard, "a": to_dict(self.actions)})

    def effect_key(self) -> str:
        """Identity of the structural change alone (ignores the guard): used to avoid re-evaluating it."""
        return content_hash({"p": to_dict(self.pattern), "e": to_dict(self.edges), "n": to_dict(self.nac),
                             "a": to_dict(self.actions)})


@dataclass
class Context:
    """What the rule guard can see: diagnosed failure types and the task type in focus."""
    failure_types: set[str] = field(default_factory=set)
    task_type: str | None = None


@dataclass
class TA:
    """Transformation application record (provenance unit, Step 5.19 / 12)."""
    id: str
    rule_id: str
    rule: dict
    match: dict
    source_hash: str
    target_hash: str
    created: list[str]
    modified: list[str]
    removed: list[str]
    used: list[str]
    step: int = 0
    creator_version: int = 0
    failure_types: list[str] = field(default_factory=list)
    task_type: str | None = None
    status: str = "proposed"            # proposed | accepted | rejected | rolled_back
    delta_q: float | None = None
    cost_ratio: float | None = None


def model_hash(e: Executor) -> str:
    d = to_dict(e)
    for k in ("id", "version", "metadata"):
        d.pop(k, None)
    return content_hash(d)


# ---------------------------------------------------------------------------
# Graph helpers
# ---------------------------------------------------------------------------

def reachable(e: Executor, src: str) -> set[str]:
    seen, stack = set(), list(e.succ(src))
    while stack:
        s = stack.pop()
        if s in seen:
            continue
        seen.add(s)
        stack.extend(e.succ(s))
    return seen


def ancestors(e: Executor, dst: str) -> set[str]:
    seen, stack = set(), list(e.pred(dst))
    while stack:
        s = stack.pop()
        if s in seen:
            continue
        seen.add(s)
        stack.extend(e.pred(s))
    return seen


def _cond_holds(c: Condition, e: Executor, m: dict) -> bool:
    a = c.args
    if c.kind == "exists_cap":
        return e.has_cap(a["cap"])
    if c.kind == "exists_cap_before":
        x = m[a["var"]]
        return any(e.state(s).capability == a["cap"] for s in ancestors(e, x) if e.state(s))
    if c.kind == "exists_cap_after":
        x = m[a["var"]]
        return any(e.state(s).capability == a["cap"] for s in reachable(e, x) if e.state(s))
    if c.kind == "param_eq":
        st = e.state(m[a["var"]])
        return st is not None and st.param(a["key"]) == a["value"]
    if c.kind == "param_ge":
        st = e.state(m[a["var"]])
        return st is not None and st.param(a["key"]) is not None and st.param(a["key"]) >= a["value"]
    if c.kind == "instruction_contains":
        st = e.state(m[a["var"]])
        return st is not None and a["text"].strip()[:60] in st.instruction
    if c.kind == "has_validation_after":
        x = m[a["var"]]
        return any(e.state(s).capability == "PatchValidation" for s in reachable(e, x) if e.state(s))
    if c.kind == "require_validation":
        return e.require_validation == a.get("value", True)
    if c.kind == "state_count_ge":
        return len(e.states) >= a["n"]
    raise ValueError(f"unknown condition {c.kind}")


CONDITION_KINDS = {"exists_cap", "exists_cap_before", "exists_cap_after", "param_eq", "param_ge",
                   "instruction_contains", "has_validation_after", "require_validation", "state_count_ge"}
ACTION_OPS = {"insert_before", "insert_after", "set_param", "set_instruction", "add_repair_loop",
              "remove_state", "set_require_validation", "set_llm_budget"}


# ---------------------------------------------------------------------------
# Matching:  Applicable(R, E, m) = pattern(m) and not NAC(m) and guard(ctx)
# ---------------------------------------------------------------------------

def guard_ok(rule: Rule, ctx: Context | None) -> bool:
    g = rule.guard or {}
    if ctx is None:
        return True
    fts = g.get("failure_types")
    if fts and not (set(fts) & ctx.failure_types):
        return False
    inc = g.get("include_task_types")
    if inc and ctx.task_type not in inc:
        return False
    exc = g.get("exclude_task_types")
    if exc and ctx.task_type in exc:
        return False
    return True


def find_matches(rule: Rule, e: Executor, ctx: Context | None = None, limit: int = 8) -> list[dict]:
    if not guard_ok(rule, ctx):
        return []
    domains = []
    for pn in rule.pattern:
        domains.append([s.id for s in e.states if s.capability == pn.cap])
    out = []
    for combo in itertools.product(*domains):
        if len(set(combo)) != len(combo):
            continue
        m = {pn.var: sid for pn, sid in zip(rule.pattern, combo)}
        ok = True
        for ed in rule.edges:
            a, b = m[ed.src], m[ed.dst]
            if ed.kind == "next" and b not in e.succ(a):
                ok = False
            elif ed.kind == "path" and b not in reachable(e, a):
                ok = False
        if not ok:
            continue
        if any(_cond_holds(c, e, m) for c in rule.nac):
            continue
        out.append(m)
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------------------
# Actions (graph rewriting primitives)
# ---------------------------------------------------------------------------

class ApplyError(ValueError):
    pass


def _new_state(e: Executor, cap: str, params: dict | None, instruction: str | None, base: str | None) -> State:
    if cap not in CAPABILITIES:
        raise ApplyError(f"unknown capability {cap}")
    for k, v in (params or {}).items():
        err = check_param(cap, k, v)
        if err:
            raise ApplyError(err)
    sid = e.unique_id(base or cap)
    st = State(sid, cap, instruction or "", dict(params or {}))
    e.states.append(st)
    return st


def _act(e: Executor, a: Action, m: dict, info: dict) -> None:
    args = a.args
    op = a.op
    if op == "insert_before":
        x = m[args["var"]]
        st = _new_state(e, args["cap"], args.get("params"), args.get("instruction"), args.get("name"))
        loop = reachable(e, x) | {x}
        for t in e.incoming(x):
            if t.source not in loop:         # keep back edges (retry loops) pointing at x
                t.target = st.id
        e.transitions.append(Transition(st.id, x))
        if e.initial == x:
            e.initial = st.id
        info["created"].append(st.id)
        if "new" in args:
            m[args["new"]] = st.id
    elif op == "insert_after":
        x = m[args["var"]]
        if CAPABILITIES[e.state(x).capability].terminal:
            raise ApplyError("cannot insert after a terminal state")
        st = _new_state(e, args["cap"], args.get("params"), args.get("instruction"), args.get("name"))
        for t in e.outgoing(x):
            t.source = st.id
        e.transitions.append(Transition(x, st.id))
        info["created"].append(st.id)
        if "new" in args:
            m[args["new"]] = st.id
    elif op == "set_param":
        st = e.state(m[args["var"]])
        err = check_param(st.capability, args["key"], args["value"])
        if err:
            raise ApplyError(err)
        st.params[args["key"]] = args["value"]
        info["modified"].append(st.id)
    elif op == "set_instruction":
        st = e.state(m[args["var"]])
        text = str(args["text"]).strip()[:400]
        st.instruction = text if args.get("mode") == "replace" or not st.instruction else (st.instruction + " " + text)
        info["modified"].append(st.id)
    elif op == "add_repair_loop":
        w = m[args["var"]]
        if e.state(w).capability != "PatchGeneration":
            raise ApplyError("repair loop must start at a PatchGeneration state")
        outs = e.outgoing(w)
        if len(outs) != 1:
            raise ApplyError("writer must have exactly one continuation")
        v = _new_state(e, "PatchValidation", {"level": args.get("level", "tests")}, None, args.get("name", "Validate"))
        succ = outs[0].target
        outs[0].source = v.id                    # v -> succ is the default continuation
        e.transitions.append(Transition(w, v.id))
        counter = "repair"
        i = 2
        while counter in e.counters:
            counter, i = f"repair{i}", i + 1
        e.counters[counter] = int(args.get("retries", 2))
        e.transitions.append(Transition(v.id, w, "patch_invalid and retries_left", priority=0, is_default=False,
                                        consumes=counter))
        info["created"].append(v.id)
        info["modified"].append(w)
        _ = succ
    elif op == "remove_state":
        x = m[args["var"]]
        st = e.state(x)
        if x == e.initial or CAPABILITIES[st.capability].terminal:
            raise ApplyError("cannot remove initial or terminal state")
        outs = e.outgoing(x)
        if len(outs) != 1:
            raise ApplyError("can only remove a state with a single continuation")
        y = outs[0].target
        for t in e.incoming(x):
            t.target = y
        e.transitions = [t for t in e.transitions if t.source != x]
        e.states = [s for s in e.states if s.id != x]
        info["removed"].append(x)
    elif op == "set_require_validation":
        e.require_validation = bool(args.get("value", True))
        info["modified"].append("<policy>")
    elif op == "set_llm_budget":
        val = int(args["value"])
        if not 4 <= val <= 40:
            raise ApplyError("LLM budget outside [4, 40]")
        e.budget.max_llm_calls = val
        info["modified"].append("<budget>")
    else:
        raise ApplyError(f"unknown action {op}")


def apply_rule(rule: Rule, e: Executor, m: dict) -> tuple[Executor, dict]:
    """Apply ``rule`` at match ``m``; returns (new executor, change info).  Raises ApplyError."""
    if rule.kind == "generic" and _unbound(rule):
        raise ApplyError("generic rule has unbound placeholders")
    out = copy.deepcopy(e)
    m = dict(m)
    info = {"created": [], "modified": [], "removed": [], "used": sorted(set(m.values()))}
    for a in rule.actions:
        _act(out, a, m, info)
    for c in rule.post:
        if not _cond_holds(c, out, m):
            raise ApplyError(f"postcondition {c.kind} {c.args} violated")
    out.version = e.version + 1
    return out, info


# ---------------------------------------------------------------------------
# Generic rules and binding
# ---------------------------------------------------------------------------

def _unbound(rule: Rule) -> bool:
    return "$" in str(to_dict(rule.actions)) or "$" in str(to_dict(rule.pattern))


def _subst(obj: Any, b: dict) -> Any:
    if isinstance(obj, str):
        if obj.startswith("$") and obj[1:] in b:
            return b[obj[1:]]
        return obj
    if isinstance(obj, list):
        return [_subst(x, b) for x in obj]
    if isinstance(obj, dict):
        return {k: _subst(v, b) for k, v in obj.items()}
    return obj


def bind(generic: Rule, bindings: dict, new_id: str, failure_types: list[str] | None = None) -> Rule:
    """Instantiate a generic rule into a specific rule (bindings are validated)."""
    err = validate_bindings(generic, bindings)
    if err:
        raise ApplyError(err)
    r = copy.deepcopy(generic)
    r.id = new_id
    r.kind = "specific"
    r.parent = generic.id
    r.bindings = dict(bindings)
    r.pattern = [PatternNode(_subst(p.var, bindings), _subst(p.cap, bindings)) for p in generic.pattern]
    r.nac = [Condition(c.kind, _subst(c.args, bindings)) for c in generic.nac]
    r.actions = [Action(a.op, _subst(a.args, bindings)) for a in generic.actions]
    r.post = [Condition(c.kind, _subst(c.args, bindings)) for c in generic.post]
    r.placeholders = {}
    r.failure_types = list(failure_types or generic.failure_types)
    r.name = describe(r)
    return r


def describe(r: Rule) -> str:
    b = r.bindings
    if r.parent == "G_InsertBefore":
        return f"Insert{b.get('cap')}Before{b.get('target')}"
    if r.parent == "G_InsertAfter":
        return f"Insert{b.get('cap')}After{b.get('target')}"
    if r.parent == "G_SetParam":
        return f"Set{b.get('target')}.{b.get('key')}={b.get('value')}"
    if r.parent == "G_RefineInstruction":
        return f"Refine{b.get('target')}Instruction"
    if r.parent == "G_AddRepairLoop":
        return f"AddRepairLoop({b.get('level')},{b.get('retries')})"
    if r.parent == "G_RemoveState":
        return f"Remove{b.get('target')}"
    if r.parent == "G_RequireValidation":
        return "RequireFreshValidation"
    return r.name


INSERTABLE = ["IssueAnalysis", "ElementLocalization", "ReproductionTest", "PatchValidation", "CodeSearch"]


def validate_bindings(g: Rule, b: dict) -> str | None:
    for name, spec in g.placeholders.items():
        if name not in b:
            return f"missing binding {name}"
        v = b[name]
        kind = spec.get("kind")
        if kind == "cap" and v not in CAPABILITIES:
            return f"{name}={v} is not a capability"
        if kind == "insertable" and v not in INSERTABLE:
            return f"{name}={v} cannot be inserted"
        if kind == "params" and not isinstance(v, dict):
            return f"{name} must be an object"
        if kind == "text" and (not isinstance(v, str) or not v.strip() or len(v) > 400):
            return f"{name} must be a non-empty instruction (<= 400 chars)"
        if kind == "int" and not (isinstance(v, int) and spec["lo"] <= v <= spec["hi"]):
            return f"{name} must be an int in [{spec['lo']},{spec['hi']}]"
        if kind == "enum" and v not in spec["values"]:
            return f"{name} must be one of {spec['values']}"
    if "key" in b and "target" in b:
        err = check_param(b["target"], b["key"], b.get("value"))
        if err:
            return err
    if "params" in b and "cap" in b and isinstance(b["params"], dict):
        for k, v in b["params"].items():
            err = check_param(b["cap"], k, v)
            if err:
                return err
    if "cap" in b and "target" in b and b["cap"] == b["target"] and g.id in ("G_InsertBefore", "G_InsertAfter"):
        return "cannot insert a capability next to itself"
    return None


def generic_catalog() -> list[Rule]:
    """G_0: the generic transformation library of the initial creator."""
    return [
        Rule("G_InsertBefore", "InsertBefore", "generic",
             pattern=[PatternNode("x", "$target")],
             nac=[Condition("exists_cap_before", {"cap": "$cap", "var": "x"})],
             actions=[Action("insert_before", {"var": "x", "cap": "$cap", "params": "$params", "instruction": "$instruction"})],
             post=[Condition("exists_cap_before", {"cap": "$cap", "var": "x"})],
             placeholders={"target": {"kind": "cap"}, "cap": {"kind": "insertable"}, "params": {"kind": "params"},
                           "instruction": {"kind": "any"}}),
        Rule("G_InsertAfter", "InsertAfter", "generic",
             pattern=[PatternNode("x", "$target")],
             nac=[Condition("exists_cap_after", {"cap": "$cap", "var": "x"})],
             actions=[Action("insert_after", {"var": "x", "cap": "$cap", "params": "$params", "instruction": "$instruction"})],
             post=[Condition("exists_cap_after", {"cap": "$cap", "var": "x"})],
             placeholders={"target": {"kind": "cap"}, "cap": {"kind": "insertable"}, "params": {"kind": "params"},
                           "instruction": {"kind": "any"}}),
        Rule("G_SetParam", "SetParam", "generic",
             pattern=[PatternNode("x", "$target")],
             nac=[Condition("param_eq", {"var": "x", "key": "$key", "value": "$value"})],
             actions=[Action("set_param", {"var": "x", "key": "$key", "value": "$value"})],
             post=[Condition("param_eq", {"var": "x", "key": "$key", "value": "$value"})],
             placeholders={"target": {"kind": "cap"}, "key": {"kind": "any"}, "value": {"kind": "any"}}),
        Rule("G_RefineInstruction", "RefineInstruction", "generic",
             pattern=[PatternNode("x", "$target")],
             nac=[Condition("instruction_contains", {"var": "x", "text": "$text"})],
             actions=[Action("set_instruction", {"var": "x", "text": "$text", "mode": "append"})],
             post=[Condition("instruction_contains", {"var": "x", "text": "$text"})],
             placeholders={"target": {"kind": "cap"}, "text": {"kind": "text"}}),
        Rule("G_AddRepairLoop", "AddRepairLoop", "generic",
             pattern=[PatternNode("w", "PatchGeneration")],
             nac=[Condition("has_validation_after", {"var": "w"})],
             actions=[Action("add_repair_loop", {"var": "w", "level": "$level", "retries": "$retries"})],
             post=[Condition("has_validation_after", {"var": "w"})],
             invariants={"cost_factor": 2.0},
             placeholders={"level": {"kind": "enum", "values": ["apply", "compile", "tests"]},
                           "retries": {"kind": "int", "lo": 1, "hi": 3}}),
        Rule("G_RemoveState", "RemoveState", "generic",
             pattern=[PatternNode("x", "$target")],
             actions=[Action("remove_state", {"var": "x"})],
             placeholders={"target": {"kind": "insertable"}}),
    ]


def generic_by_id() -> dict[str, Rule]:
    return {g.id: g for g in generic_catalog()}


def transform(rule: Rule, e: Executor, ctx: Context | None, ta_id: str, step: int = 0,
              creator_version: int = 0, match_index: int = 0) -> tuple[Executor, TA] | None:
    """Applicable -> apply -> postconditions.  Returns (E', TA) or None if not applicable."""
    ms = find_matches(rule, e, ctx)
    if not ms:
        return None
    m = ms[min(match_index, len(ms) - 1)]
    try:
        e2, info = apply_rule(rule, e, m)
    except (ApplyError, KeyError) as ex:
        return None
    ta = TA(ta_id, rule.id, to_dict(rule), m, model_hash(e), model_hash(e2), info["created"], info["modified"],
            info["removed"], info["used"], step, creator_version,
            sorted(ctx.failure_types) if ctx else [], ctx.task_type if ctx else None)
    return e2, ta


def valid(e: Executor) -> tuple[bool, str]:
    rep = conformance_check(e)
    return rep.ok, rep.summary()
