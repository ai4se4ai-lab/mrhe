"""Structural validation (Sec. 5.3, 9, 19.1-19.2).

These checks are part of the *stable infrastructure*: creators cannot modify them.
They implement the OCL-style invariants of MM_E plus graph analyses (reachability,
typed data flow, bounded execution, verification-before-delivery).
"""
from __future__ import annotations

from collections import deque

from ..metamodels.core import ConformanceError
from ..metamodels.executor import (DOMAIN_CAPS, GUARD_ATOMS, PARAM_SCHEMA, SIGNATURES, TERMINAL, Capability,
                                   ExecutorHarness, guard_atoms)

REQUIRED_TOOLS = {Capability.EVIDENCE_RETRIEVAL: "DocumentSearch", Capability.CODE_SEARCH: "RepositoryAccess",
                  Capability.CONTEXT_RETRIEVAL: "RepositoryAccess"}
GUARD_REQUIRES_SLOT = {"patch_valid": "validation", "patch_invalid": "validation", "has_locations": None,
                       "evidence_complete": "verdict", "evidence_incomplete": "verdict",
                       "coverage_sufficient": "coverage", "coverage_insufficient": "coverage",
                       "has_subquestions": None}


def _succ(E: ExecutorHarness) -> dict[str, list[str]]:
    g: dict[str, list[str]] = {s.name: [] for s in E.workflow.states}
    for t in E.workflow.transitions:
        if t.source in g:
            g[t.source].append(t.target)
    return g


def reachable(E: ExecutorHarness, start: str, removed: set[str] = frozenset(),
              edge_filter=None) -> set[str]:
    if start in removed or E.state(start) is None:
        return set()
    seen = {start}
    q = deque([start])
    while q:
        n = q.popleft()
        for t in E.outgoing(n):
            if edge_filter and not edge_filter(t):
                continue
            if t.target not in seen and t.target not in removed:
                seen.add(t.target)
                q.append(t.target)
    return seen


def available_slots(E: ExecutorHarness) -> dict[str, frozenset]:
    """Must-available data slots *before* each state (forward intersection analysis)."""
    names = [s.name for s in E.workflow.states]
    universe = frozenset().union(*(o for _, o in SIGNATURES.values()))
    before = {n: universe for n in names}
    before[E.workflow.initial] = frozenset()
    preds: dict[str, list[str]] = {n: [] for n in names}
    for t in E.workflow.transitions:
        if t.target in preds:
            preds[t.target].append(t.source)
    changed = True
    while changed:
        changed = False
        for s in E.workflow.states:
            if s.name == E.workflow.initial:
                continue
            ps = [p for p in preds[s.name] if E.state(p)]
            if not ps:
                new = frozenset()
            else:
                new = universe
                for p in ps:
                    new = new & (before[p] | SIGNATURES[E.state(p).capability][1])
            if new != before[s.name]:
                before[s.name] = new
                changed = True
    return before


def _has_cycle(nodes: list[str], edges: list[tuple[str, str]]) -> bool:
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
    color: dict[str, int] = {}

    def dfs(u: str) -> bool:
        color[u] = 1
        for v in adj.get(u, []):
            c = color.get(v, 0)
            if c == 1 or (c == 0 and dfs(v)):
                return True
        color[u] = 2
        return False

    return any(color.get(n, 0) == 0 and dfs(n) for n in nodes)


def is_bounded(E: ExecutorHarness) -> bool:
    """Every cycle must contain a transition guarded by ``budget_available``."""
    edges = [(t.source, t.target) for t in E.workflow.transitions
             if (True, "budget_available") not in guard_atoms(t.guard)]
    return not _has_cycle([s.name for s in E.workflow.states], edges)


def precedes(E: ExecutorHarness, a: Capability, b: Capability) -> bool:
    """Every path from the initial state to a ``b`` state passes through an ``a`` state."""
    a_states = {s.name for s in E.states_with(a)}
    if not E.states_with(b):
        return True
    reach = reachable(E, E.workflow.initial, removed=a_states)
    return not any(s.name in reach for s in E.states_with(b))


def check_executor(E: ExecutorHarness) -> list[str]:
    v: list[str] = []
    names = [s.name for s in E.workflow.states]
    if len(set(names)) != len(names):
        v.append("DuplicateStateNames")
    if E.state(E.workflow.initial) is None:
        v.append(f"InvalidInitialState: {E.workflow.initial}")
        return v
    if E.state(E.workflow.initial).capability != Capability.INTAKE:
        v.append("InitialStateMustBeIntake")
    if not any(s.capability in TERMINAL for s in E.workflow.states):
        v.append("NoTerminalState")
    for s in E.workflow.states:
        if not isinstance(s.capability, Capability):
            v.append(f"UnknownCapability: {s.name}")
            continue
        if s.capability.value not in DOMAIN_CAPS.get(E.domain, DOMAIN_CAPS["qa"]):
            v.append(f"CapabilityOutsideDomain: {s.name} [{s.capability.value}] not in domain '{E.domain}'")
        schema = PARAM_SCHEMA.get(s.capability, {})
        for k, val in s.params.items():
            if k not in schema:
                v.append(f"UnknownParameter: {s.name}.{k}")
                continue
            spec = schema[k]
            if isinstance(spec[0], tuple):
                if val not in spec[0]:
                    v.append(f"InvalidParameterValue: {s.name}.{k}={val!r}")
            elif spec[0] is int:
                if not isinstance(val, int) or isinstance(val, bool) or not (spec[1] <= val <= spec[2]):
                    v.append(f"ParameterOutOfRange: {s.name}.{k}={val!r} (allowed {spec[1]}..{spec[2]})")
        tool = REQUIRED_TOOLS.get(s.capability)
        if tool and tool not in E.tools:
            v.append(f"MissingTool: {s.name} requires {tool}")
    # ValidTransitions (the OCL invariant of Sec. 5.3)
    for t in E.workflow.transitions:
        if E.state(t.source) is None or E.state(t.target) is None:
            v.append(f"DanglingTransition: {t.source}->{t.target}")
        for _, atom in guard_atoms(t.guard):
            if atom not in GUARD_ATOMS:
                v.append(f"UnknownGuard: {t.guard}")
    if v:
        return v
    # deterministic completeness: non-terminal states end with an unguarded default transition
    for s in E.workflow.states:
        out = E.outgoing(s.name)
        if s.capability in TERMINAL:
            if out:
                v.append(f"TerminalHasOutgoing: {s.name}")
        elif not out:
            v.append(f"DeadEnd: {s.name}")
        elif out[-1].guard != "always":
            v.append(f"MissingDefaultTransition: {s.name}")
    reach = reachable(E, E.workflow.initial)
    for s in E.workflow.states:
        if s.name not in reach:
            v.append(f"UnreachableState: {s.name}")
        elif s.capability not in TERMINAL:
            r = reachable(E, s.name)
            if not any(E.state(n).capability in TERMINAL for n in r):
                v.append(f"CannotTerminate: {s.name}")
    # typed data flow
    before = available_slots(E)
    for s in E.workflow.states:
        if s.name not in reach:
            continue
        missing = SIGNATURES[s.capability][0] - before[s.name]
        if missing:
            v.append(f"TypeError: {s.name} requires {sorted(missing)}")
    for t in E.workflow.transitions:
        src = E.state(t.source)
        after = before[t.source] | SIGNATURES[src.capability][1]
        for pos, atom in guard_atoms(t.guard):
            slot = GUARD_REQUIRES_SLOT.get(atom)
            if slot and slot not in after:
                v.append(f"GuardTypeError: {t.source}->{t.target} uses {atom} without {slot}")
    if not is_bounded(E):
        v.append("UnboundedCycle")
    if E.policy.require_verification and not precedes(E, Capability.EVIDENCE_VERIFICATION, Capability.DELIVER):
        v.append("VerificationObligationViolated")
    if E.policy.max_search_calls < 1 or E.policy.max_steps < 2:
        v.append("InvalidPolicy")
    return v


def assert_conformant(E: ExecutorHarness) -> None:
    v = check_executor(E)
    if v:
        raise ConformanceError(v)


def check_postcondition(E: ExecutorHarness, cond: str) -> bool:
    parts = cond.split(":")
    try:
        if parts[0] == "precedes":
            return precedes(E, Capability(parts[1]), Capability(parts[2]))
        if parts[0] == "has":
            return E.has_capability(Capability(parts[1]))
        if parts[0] == "lacks":
            return not E.has_capability(Capability(parts[1]))
    except ValueError:
        return False
    if cond == "verification_before_delivery":
        return precedes(E, Capability.EVIDENCE_VERIFICATION, Capability.DELIVER)
    if cond == "bounded":
        return is_bounded(E)
    if cond == "conformant":
        return not check_executor(E)
    return False


def check_invariant(src: ExecutorHarness, tgt: ExecutorHarness, inv: str,
                    budget_limits: dict | None = None) -> bool:
    if inv == "conformant":
        return not check_executor(tgt)
    if inv == "tools_preserved":
        return set(src.tools) <= set(tgt.tools)
    if inv == "budget_preserved":
        lim = budget_limits or {}
        return (tgt.policy.max_search_calls <= lim.get("max_search_calls", src.policy.max_search_calls)
                and tgt.policy.max_steps <= lim.get("max_steps", src.policy.max_steps)
                and tgt.policy.max_llm_calls <= lim.get("max_llm_calls", src.policy.max_llm_calls))
    if inv == "capabilities_preserved":
        return {s.capability for s in src.workflow.states} <= {s.capability for s in tgt.workflow.states}
    return False
