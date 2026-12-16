"""Independent model-to-model transformation engine (Sec. 8).

The engine is part of the stable infrastructure. LLMs may *propose* rules or slot
values, but only this engine matches patterns, evaluates guards, applies rewrite
actions and checks postconditions and invariants.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Any

from ..metamodels.core import clone, content_hash, from_dict, to_dict
from ..metamodels.executor import (PARAM_SCHEMA, TERMINAL, Capability, ExecutorHarness, State,
                                   Transition)
from ..metamodels.transformation import (ACTION_OPS, Action, PatternElement, RuleStatus,
                                         TransformationRule, all_hold, substitute)
from ..validation.structural import check_executor, check_invariant, check_postcondition


class TransformationError(ValueError):
    pass


def structural_hash(E: ExecutorHarness) -> str:
    """Hash of the behaviour-defining structure (ignores provenance annotations, version and
    state names, which do not affect execution: states are renamed canonically by capability)."""
    d = to_dict(E.workflow)
    seen: dict[str, int] = {}
    canon: dict[str, str] = {}
    for s in d["states"]:
        k = seen.get(s["capability"], 0)
        seen[s["capability"]] = k + 1
        canon[s["name"]] = f"{s['capability']}#{k}"
    for s in d["states"]:
        s.pop("introduced_by", None)
        s["name"] = canon[s["name"]]
    for t in d["transitions"]:
        t.pop("introduced_by", None)
        t["source"], t["target"] = canon.get(t["source"], t["source"]), canon.get(t["target"], t["target"])
    d["initial"] = canon.get(d["initial"], d["initial"])
    return content_hash({"wf": d, "policy": to_dict(E.policy), "tools": E.tools})


@dataclass
class ApplyResult:
    model: ExecutorHarness | None
    ok: bool
    violations: list[str] = field(default_factory=list)
    binding: dict[str, str] = field(default_factory=dict)
    created: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Rule well-formedness (conformance of rules to the transformation metamodel)
# ---------------------------------------------------------------------------

def check_rule(rule: TransformationRule) -> list[str]:
    v: list[str] = []
    caps = {c.value for c in Capability}
    pos_vars = set()
    for p in rule.pattern:
        if rule.kind == "specific":
            if p.capability is None and p.state_name is None:
                v.append(f"PatternElementUntyped: {p.var}")
            if p.capability is not None and p.capability not in caps:
                v.append(f"UnknownCapability: {p.capability}")
        if not p.negative:
            pos_vars.add(p.var)
    created = set()
    for a in rule.actions:
        op = a.op
        if rule.kind == "specific" and op not in ACTION_OPS:
            v.append(f"UnknownAction: {op}")
            continue
        if op in ("insert_before", "insert_after"):
            if rule.kind == "specific" and a.args.get("capability") not in caps:
                v.append(f"InsertUnknownCapability: {a.args.get('capability')}")
            created.add(a.args.get("bind", "$new"))
        needs_target = op not in ("set_policy", "add_tool", "remove_tool")
        if needs_target and a.target not in pos_vars | created:
            v.append(f"UnboundActionTarget: {op}({a.target})")
        if op == "add_transition" and a.args.get("to") not in pos_vars | created:
            v.append(f"UnboundTransitionTarget: {a.args.get('to')}")
    for g in rule.guards:
        if g.op not in ("==", "!=", ">", ">=", "<", "<=", "in", "has", "lacks"):
            v.append(f"UnknownGuardOperator: {g.op}")
    if not rule.actions:
        v.append("NoActions")
    return v


def resolve_capability(value: Any, E: ExecutorHarness | None) -> Any:
    """Map LLM-written capability references onto the metamodel: exact or case-insensitive
    capability names, or names of states in the executor (generalised to their capability)."""
    if value is None:
        return None
    v = str(value).strip()
    caps = {c.value.lower(): c.value for c in Capability}
    if v.lower() in caps:
        return caps[v.lower()]
    if E is not None:
        st = E.state(v) or next((s for s in E.workflow.states if s.name.lower() == v.lower()), None)
        if st is not None:
            return st.capability.value
    squashed = v.lower().replace("_", "").replace(" ", "")
    for k, c in caps.items():
        if squashed == k or squashed.endswith(k) or k.endswith(squashed):
            return c
    return v



# ---------------------------------------------------------------------------
# Generic rule instantiation
# ---------------------------------------------------------------------------

def _coerce(value: Any, spec: dict[str, Any]) -> Any:
    t = spec.get("type")
    if t == "enum":
        if value not in spec["values"]:
            raise TransformationError(f"slot value {value!r} not in {spec['values']}")
        return value
    if t == "str":
        return "" if value is None else str(value)
    if t == "dict":
        return value if isinstance(value, dict) else {}
    if t == "any" and isinstance(value, str):
        s = value.strip()
        if s.lstrip("-").isdigit():
            return int(s)
        if s.lower() in ("true", "false"):
            return s.lower() == "true"
    return value


def instantiate(rule: TransformationRule, values: dict[str, Any], new_id: str | None = None,
                E: ExecutorHarness | None = None) -> TransformationRule:
    """Bind a generic rule's slots, yielding a ground (specific) rule. Capability-typed slot
    values written as state names of ``E`` are resolved to their capability."""
    if rule.kind != "generic":
        return clone(rule)
    caps = {c.value for c in Capability}
    values = {k: (resolve_capability(v, E) if isinstance(v, str) and set(rule.slots.get(k, {}).get("values", [])) & caps
                  else v) for k, v in values.items()}
    bound: dict[str, Any] = {}
    for name, spec in rule.slots.items():
        if name not in values or values[name] in (None, ""):
            if spec.get("optional"):
                bound[name] = {} if spec.get("type") == "dict" else ""
                continue
            raise TransformationError(f"missing slot {name} for {rule.name}")
        bound[name] = _coerce(values[name], spec)
    d = to_dict(rule)
    d = {**d, "pattern": substitute(d["pattern"], bound), "actions": substitute(d["actions"], bound),
         "postconditions": substitute(d["postconditions"], bound)}
    ground = from_dict(TransformationRule, d)
    ground.kind = "specific"
    ground.slots = {}
    ground.id = new_id or f"{rule.id}:{'|'.join(f'{k}={bound[k]}' for k in sorted(bound) if not isinstance(bound[k], dict) and len(str(bound[k])) < 40)}"
    ground.version = 1
    ground.parent = rule.key
    ground.origin = f"instance-of:{rule.key}"
    ground.status = RuleStatus.PROPOSED
    ground.stats = type(rule.stats)()
    # drop empty instruction/params args produced by optional slots
    for a in ground.actions:
        for k in ("instruction", "params"):
            if k in a.args and a.args[k] in ("", {}, None):
                del a.args[k]
    return ground


# ---------------------------------------------------------------------------
# Matching and guards
# ---------------------------------------------------------------------------

def _matches(el: PatternElement, s: State) -> bool:
    if el.state_name is not None and s.name != el.state_name:
        return False
    if el.capability is not None and s.capability.value != el.capability:
        return False
    return True


def match(rule: TransformationRule, E: ExecutorHarness) -> list[dict[str, str]]:
    """All injective bindings of the positive pattern that satisfy the NACs."""
    for el in rule.pattern:
        if el.negative and any(_matches(el, s) for s in E.workflow.states):
            return []
    pos = [el for el in rule.pattern if not el.negative]
    candidates = [[s.name for s in E.workflow.states if _matches(el, s)] for el in pos]
    out = []
    for combo in itertools.product(*candidates):
        if len(set(combo)) == len(combo):
            out.append({el.var: name for el, name in zip(pos, combo)})
    return out


def model_context(E: ExecutorHarness) -> dict[str, Any]:
    return {"model.capabilities": {s.capability.value for s in E.workflow.states},
            "model.architecture": E.architecture, "model.states": len(E.workflow.states)}


def applicable(rule: TransformationRule, E: ExecutorHarness, ctx: dict[str, Any]) -> list[dict[str, str]]:
    if not rule.usable or rule.kind == "generic":
        return []
    full = {**ctx, **model_context(E)}
    if not all_hold(rule.guards, full):
        return []
    return match(rule, E)


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

def _insert_transition(E: ExecutorHarness, t: Transition, position: str) -> None:
    trans = E.workflow.transitions
    idxs = [i for i, x in enumerate(trans) if x.source == t.source]
    if not idxs:
        trans.append(t)
    elif position == "first":
        trans.insert(idxs[0], t)
    else:  # before_default
        trans.insert(idxs[-1], t)


def _apply_action(E: ExecutorHarness, a: Action, b: dict[str, str], ta_id: str, created: list[str]) -> None:
    def state_of(var: str | None) -> State:
        if var is None or var not in b:
            raise TransformationError(f"unbound variable {var}")
        s = E.state(b[var])
        if s is None:
            raise TransformationError(f"state {b[var]} not found")
        return s

    op = a.op
    if op in ("insert_before", "insert_after"):
        target = state_of(a.target)
        try:
            cap = Capability(a.args["capability"])
        except (KeyError, ValueError) as e:
            raise TransformationError(f"bad capability in {op}: {e}") from e
        name = E.unique_name(str(a.args.get("name") or cap.value))
        params = dict(a.args.get("params") or {})
        new = State(name, cap, instruction=str(a.args.get("instruction") or ""), params=params,
                    introduced_by=ta_id)
        if op == "insert_before":
            if target.name == E.workflow.initial:
                raise TransformationError("cannot insert before the initial state")
            for t in E.workflow.transitions:
                if t.target == target.name:
                    t.target = name
            E.workflow.states.insert(E.workflow.states.index(target), new)
            E.workflow.transitions.append(Transition(name, target.name, "always", ta_id))
        else:
            if target.capability in TERMINAL:
                raise TransformationError("cannot insert after a terminal state")
            for t in E.workflow.transitions:
                if t.source == target.name:
                    t.source = name
            E.workflow.states.insert(E.workflow.states.index(target) + 1, new)
            E.workflow.transitions.append(Transition(target.name, name, "always", ta_id))
        b[a.args.get("bind", "$new")] = name
        created.append(name)
    elif op == "add_transition":
        src = state_of(a.target)
        dst = state_of(a.args.get("to"))
        if src.capability in TERMINAL:
            raise TransformationError("terminal states have no outgoing transitions")
        guard = str(a.args.get("guard", "always"))
        if guard == "always":
            raise TransformationError("added transitions must be guarded (the default already exists)")
        _insert_transition(E, Transition(src.name, dst.name, guard, ta_id), a.args.get("position", "first"))
        created.append(f"{src.name}->{dst.name}")
    elif op == "remove_state":
        victim = state_of(a.target)
        if victim.name == E.workflow.initial or victim.capability in TERMINAL:
            raise TransformationError("cannot remove initial or terminal states")
        out = E.outgoing(victim.name)
        if not out:
            raise TransformationError("cannot remove a dead-end state")
        succ = out[-1].target
        E.workflow.transitions = [t for t in E.workflow.transitions if t.source != victim.name]
        for t in E.workflow.transitions:
            if t.target == victim.name:
                t.target = succ
        E.workflow.transitions = [t for t in E.workflow.transitions if not (t.source == t.target)]
        E.workflow.states = [s for s in E.workflow.states if s.name != victim.name]
    elif op == "set_param":
        s = state_of(a.target)
        key = a.args.get("key")
        if key not in PARAM_SCHEMA.get(s.capability, {}):
            raise TransformationError(f"{s.capability.value} has no parameter {key!r}")
        s.params[key] = a.args.get("value")
    elif op == "scale_param":
        s = state_of(a.target)
        key = a.args["key"]
        if key not in PARAM_SCHEMA.get(s.capability, {}):
            raise TransformationError(f"{s.capability.value} has no parameter {key!r}")
        cur = s.param(key)
        s.params[key] = int(min(a.args.get("max", 10 ** 6), max(1, round(cur * float(a.args.get("factor", 2))))))
    elif op == "set_instruction":
        state_of(a.target).instruction = str(a.args.get("text", ""))
    elif op == "append_instruction":
        s = state_of(a.target)
        text = str(a.args.get("text", "")).strip()
        if text and text not in s.instruction:
            s.instruction = (s.instruction + "\n" + text).strip()
    elif op == "set_policy":
        key = a.args.get("key")
        if not hasattr(E.policy, key):
            raise TransformationError(f"unknown policy key {key}")
        setattr(E.policy, key, a.args.get("value"))
    elif op == "add_tool":
        if a.args["name"] not in E.tools:
            E.tools.append(a.args["name"])
    elif op == "remove_tool":
        E.tools = [t for t in E.tools if t != a.args["name"]]
    else:
        raise TransformationError(f"unknown action {op}")


def apply_rule(rule: TransformationRule, E: ExecutorHarness, binding: dict[str, str], ta_id: str,
               budget_limits: dict | None = None) -> ApplyResult:
    """Apply a ground rule under ``binding``; check conformance, postconditions, invariants."""
    wf = check_rule(rule)
    if wf:
        return ApplyResult(None, False, [f"IllFormedRule: {x}" for x in wf], binding)
    T = clone(E)
    b = dict(binding)
    created: list[str] = []
    deps = sorted({E.state(n).introduced_by for n in binding.values()
                   if E.state(n) is not None and E.state(n).introduced_by})
    try:
        for a in rule.actions:
            _apply_action(T, a, b, ta_id, created)
    except (TransformationError, KeyError, TypeError, ValueError) as e:
        return ApplyResult(None, False, [f"ActionFailed: {e}"], b)
    violations = check_executor(T)
    for q in rule.postconditions:
        if not check_postcondition(T, q):
            violations.append(f"PostconditionViolated: {q}")
    for inv in rule.invariants:
        if not check_invariant(E, T, inv, budget_limits):
            violations.append(f"InvariantViolated: {inv}")
    if violations:
        return ApplyResult(T, False, violations, b, created, deps)
    T.version = E.version + 1
    return ApplyResult(T, True, [], b, created, deps)


def replay(base: ExecutorHarness, rules: list[TransformationRule], ta_ids: list[str],
           budget_limits: dict | None = None) -> tuple[ExecutorHarness, list[str]]:
    """Re-apply a sequence of ground rules (counterfactual reconstruction, Sec. 13.3)."""
    E = clone(base)
    skipped = []
    for r, ta in zip(rules, ta_ids):
        bs = match(r, E)
        if not bs:
            skipped.append(ta)
            continue
        res = apply_rule(r, E, bs[0], ta, budget_limits)
        if not res.ok:
            skipped.append(ta)
            continue
        E = res.model
    return E, skipped
