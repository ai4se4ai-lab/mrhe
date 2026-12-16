"""Structural conformance C1-C6 (Step 6):  Conforms(E) = C1 and ... and C6.

C1 structural validity and typing     C4 must data-flow availability (fixed point)
C2 control-flow completeness          C5 bounded iteration (ranking functions)
C3 forward/backward reachability      C6 validation dominance and freshness

All checks are deterministic graph analyses; none needs an LLM or a task execution, so an
invalid candidate is rejected before any behavioural evaluation is paid for.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import guards
from .metamodel import CAPABILITIES, SLOT_TYPES, Executor, check_param

MAX_COUNTER = 5          # protected upper bound on any retry counter


@dataclass
class ConformanceReport:
    violations: dict[str, list[str]] = field(default_factory=dict)

    def add(self, cond: str, msg: str) -> None:
        self.violations.setdefault(cond, []).append(msg)

    @property
    def ok(self) -> bool:
        return not self.violations

    def failed(self) -> list[str]:
        return sorted(self.violations)

    def summary(self) -> str:
        return "; ".join(f"{c}: {', '.join(v[:2])}" for c, v in sorted(self.violations.items())) or "conforms"


# ---------------------------------------------------------------------------
# C1 structural validity and typing
# ---------------------------------------------------------------------------

def c1(e: Executor, r: ConformanceReport) -> None:
    ids = [s.id for s in e.states]
    if len(ids) != len(set(ids)):
        r.add("C1", "duplicate state ids")
    if e.state(e.initial) is None:
        r.add("C1", f"initial state {e.initial} missing")
    for s in e.states:
        spec = CAPABILITIES.get(s.capability)
        if spec is None:
            r.add("C1", f"{s.id}: unregistered capability {s.capability}")
            continue
        for k, v in s.params.items():
            err = check_param(s.capability, k, v)
            if err:
                r.add("C1", f"{s.id}: {err}")
        for tool in spec.tools:
            if tool not in e.tools:
                r.add("C1", f"{s.id}: tool {tool} not available")
    for t in e.transitions:
        if e.state(t.source) is None or e.state(t.target) is None:
            r.add("C1", f"transition {t.key}: endpoint missing")
        try:
            guards.parse(t.guard)
        except guards.GuardError as ex:
            r.add("C1", f"transition {t.key}: {ex}")
        if t.consumes is not None:
            bound = e.counters.get(t.consumes)
            if bound is None:
                r.add("C1", f"transition {t.key}: unknown counter {t.consumes}")
            elif not (1 <= bound <= MAX_COUNTER):
                r.add("C1", f"counter {t.consumes} bound {bound} outside [1,{MAX_COUNTER}]")
    if not e.finals:
        r.add("C1", "no terminal state")
    for f in e.finals:
        if e.outgoing(f):
            r.add("C1", f"terminal state {f} has outgoing transitions")
    if e.budget.max_steps < 1 or e.budget.max_llm_calls < 1:
        r.add("C1", "execution budget must be positive")


# ---------------------------------------------------------------------------
# C2 control-flow completeness: exactly one default continuation per non-terminal state
# ---------------------------------------------------------------------------

def c2(e: Executor, r: ConformanceReport) -> None:
    finals = set(e.finals)
    for s in e.states:
        if s.id in finals:
            continue
        outs = e.outgoing(s.id)
        defaults = [t for t in outs if t.is_default]
        if len(defaults) != 1:
            r.add("C2", f"{s.id}: {len(defaults)} default continuations")
        for t in defaults:
            if t.guard != "true":
                r.add("C2", f"{s.id}: default transition must be unguarded")
        prios = [t.priority for t in outs if not t.is_default]
        if len(prios) != len(set(prios)):
            r.add("C2", f"{s.id}: ambiguous priorities among guarded transitions")


# ---------------------------------------------------------------------------
# C3 reachability: every state reachable from s0 and able to reach a terminal state
# ---------------------------------------------------------------------------

def _reach(start: list[str], nbrs) -> set[str]:
    seen, stack = set(), list(start)
    while stack:
        s = stack.pop()
        if s in seen:
            continue
        seen.add(s)
        stack.extend(nbrs(s))
    return seen


def c3(e: Executor, r: ConformanceReport) -> None:
    if e.state(e.initial) is None:
        return
    fwd = _reach([e.initial], e.succ)
    bwd = _reach(e.finals, e.pred)
    for s in e.states:
        if s.id not in fwd:
            r.add("C3", f"{s.id} unreachable from {e.initial}")
        if s.id not in bwd:
            r.add("C3", f"{s.id} cannot reach a terminal state")


# ---------------------------------------------------------------------------
# C4 must data-flow analysis:  IN(s) = /\ OUT(p),  OUT(s) = (IN(s) - Kill(s)) u Gen(s),  Req(s) <= IN(s)
# ---------------------------------------------------------------------------

def must_availability(e: Executor) -> dict[str, set[str]]:
    universe = set(SLOT_TYPES)
    IN = {s.id: set(universe) for s in e.states}
    OUT = {s.id: set(universe) for s in e.states}
    if e.state(e.initial) is not None:
        IN[e.initial] = set()
    changed = True
    while changed:
        changed = False
        for s in e.states:
            spec = CAPABILITIES.get(s.capability)
            if spec is None:
                continue
            preds = e.pred(s.id)
            if s.id == e.initial:
                new_in = set()
                if preds:   # loops back to the entry intersect with the empty boundary
                    new_in = set()
            elif preds:
                new_in = set.intersection(*(OUT[p] for p in preds))
            else:
                new_in = set()      # unreachable: nothing is guaranteed
            new_out = (new_in - set(spec.kills)) | set(spec.outputs)
            if new_in != IN[s.id] or new_out != OUT[s.id]:
                IN[s.id], OUT[s.id] = new_in, new_out
                changed = True
    return IN


def c4(e: Executor, r: ConformanceReport) -> None:
    IN = must_availability(e)
    for s in e.states:
        spec = CAPABILITIES.get(s.capability)
        if spec is None:
            continue
        missing = [x for x in spec.inputs if x not in IN.get(s.id, set())]
        if missing:
            r.add("C4", f"{s.id} [{s.capability}] may run without {', '.join(missing)}")


# ---------------------------------------------------------------------------
# C5 bounded iteration: removing every counter-consuming edge must leave an acyclic graph
# ---------------------------------------------------------------------------

def _has_cycle(nodes: list[str], edges: list[tuple[str, str]]) -> list[str]:
    adj = {n: [] for n in nodes}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
    color, cyc = {n: 0 for n in adj}, []

    def dfs(u, path):
        color[u] = 1
        for v in adj.get(u, []):
            if color.get(v, 0) == 1:
                cyc.extend(path[path.index(v):] if v in path else [u, v])
                return True
            if color.get(v, 0) == 0 and dfs(v, path + [v]):
                return True
        color[u] = 2
        return False

    for n in list(adj):
        if color[n] == 0 and dfs(n, [n]):
            return cyc
    return []


def c5(e: Executor, r: ConformanceReport) -> None:
    kept = [(t.source, t.target) for t in e.transitions if t.consumes is None]
    cyc = _has_cycle([s.id for s in e.states], kept)
    if cyc:
        r.add("C5", "cycle without a decreasing counter: " + " -> ".join(cyc))
    for t in e.transitions:
        if t.consumes is not None and "retries_left" not in guards.atoms(t.guard):
            r.add("C5", f"{t.key}: counter-consuming transition must be guarded by retries_left")


# ---------------------------------------------------------------------------
# C6 validation ordering: dominance (if required) and freshness (always)
# ---------------------------------------------------------------------------

def dominators(e: Executor) -> dict[str, set[str]]:
    nodes = [s.id for s in e.states]
    reach = _reach([e.initial], e.succ)
    dom = {n: set(reach) for n in reach}
    if e.initial in dom:
        dom[e.initial] = {e.initial}
    changed = True
    while changed:
        changed = False
        for n in nodes:
            if n == e.initial or n not in reach:
                continue
            preds = [p for p in e.pred(n) if p in reach]
            new = {n} | (set.intersection(*(dom[p] for p in preds)) if preds else set())
            if new != dom[n]:
                dom[n], changed = new, True
    return dom


def c6(e: Executor, r: ConformanceReport) -> None:
    validators = {s.id for s in e.states if CAPABILITIES.get(s.capability) and CAPABILITIES[s.capability].role == "validator"}
    writers = {s.id for s in e.states if CAPABILITIES.get(s.capability) and CAPABILITIES[s.capability].role == "writer"}
    delivers = {s.id for s in e.states if s.capability == "Deliver"}
    if e.require_validation:
        if not validators:
            r.add("C6", "validation required but no PatchValidation state")
        else:
            dom = dominators(e)
            for d in delivers:
                if d in dom and not (dom[d] & validators):
                    r.add("C6", f"{d} not dominated by a validation state")
    # freshness: no path validator ~> writer ~> deliver that avoids re-validation
    if validators:
        after_v = _reach([x for v in validators for x in e.succ(v)], lambda s: [] if s in validators else e.succ(s))
        stale_writers = writers & after_v
        no_val = lambda s: [x for x in e.succ(s) if x not in validators]
        for w in stale_writers:
            if _reach([w], no_val) & delivers:
                r.add("C6", f"patch rewritten by {w} after validation can be delivered unvalidated")


def check(e: Executor) -> ConformanceReport:
    r = ConformanceReport()
    c1(e, r)
    if "C1" in r.violations:      # later analyses assume a well-typed graph
        return r
    for c in (c2, c3, c4, c5, c6):
        c(e, r)
    return r


def conforms(e: Executor) -> bool:
    return check(e).ok
