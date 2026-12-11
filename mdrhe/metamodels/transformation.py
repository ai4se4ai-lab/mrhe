"""Transformation metamodel (Sec. 8.1, 10.3-10.5).

A first-order transformation rule is R = <P, G, A, Q, I, V>:

* P  pattern   - semantic pattern elements (capability-typed, with negative conditions)
* G  guards    - conditions over task features, runtime observations and model predicates
* A  actions   - primitive rewrite operations in a restricted declarative language
* Q  postconditions - structural predicates the result must satisfy
* I  invariants - properties that must be preserved
* V  validation - empirical expectations checked by the behavioural contract

Rules are themselves models, so higher-order transformations (HOTs) can rewrite them.
"""
from __future__ import annotations

import enum
import re
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Condition DSL (used by rule guards and declarative diagnostic strategies)
# ---------------------------------------------------------------------------

OPS = ("==", "!=", ">", ">=", "<", "<=", "in", "has", "lacks")


@dataclass
class Condition:
    feature: str
    op: str
    value: Any = True

    def evaluate(self, ctx: dict[str, Any]) -> bool:
        if self.op in ("has", "lacks"):
            caps = ctx.get("model.capabilities", set())
            present = str(self.value) in caps
            return present if self.op == "has" else not present
        if self.feature not in ctx:
            return False
        v = ctx[self.feature]
        try:
            if self.op == "==":
                return v == self.value
            if self.op == "!=":
                return v != self.value
            if self.op == ">":
                return v > self.value
            if self.op == ">=":
                return v >= self.value
            if self.op == "<":
                return v < self.value
            if self.op == "<=":
                return v <= self.value
            if self.op == "in":
                return v in self.value
        except TypeError:
            return False
        return False

    def render(self) -> str:
        if self.op in ("has", "lacks"):
            return f"model {self.op} {self.value}"
        return f"{self.feature} {self.op} {self.value!r}"


def all_hold(conds: list[Condition], ctx: dict[str, Any]) -> bool:
    return all(c.evaluate(ctx) for c in conds)


# ---------------------------------------------------------------------------
# First-order rules
# ---------------------------------------------------------------------------

class RuleStatus(str, enum.Enum):
    PROPOSED = "proposed"
    VALIDATED = "validated"
    SUSPECT = "suspect"
    DEPRECATED = "deprecated"
    WITHDRAWN = "withdrawn"


ACTION_OPS = {
    "insert_before",      # target=var, args: {name, capability, instruction?, params?, bind?}
    "insert_after",       # idem; new state takes over target's outgoing transitions
    "add_transition",     # target=source var, args: {to: var, guard, position: first|before_default}
    "remove_state",       # target=var (bypass: predecessors connected to its default successor)
    "set_param",          # target=var, args: {key, value}
    "scale_param",        # target=var, args: {key, factor, max}
    "set_instruction",    # target=var, args: {text}
    "append_instruction",  # target=var, args: {text}
    "set_policy",         # args: {key, value}
    "add_tool",           # args: {name}
    "remove_tool",        # args: {name}
}

POSTCONDITION_FORMS = ("precedes:A:B", "has:Cap", "lacks:Cap", "verification_before_delivery",
                       "bounded", "conformant")
INVARIANTS = ("conformant", "tools_preserved", "budget_preserved", "capabilities_preserved")


@dataclass
class PatternElement:
    var: str
    capability: str | None = None     # Capability value (string so generic slots can be bound)
    state_name: str | None = None
    negative: bool = False  # negative application condition (NAC)

    def render(self) -> str:
        what = self.capability if self.capability else f"state '{self.state_name}'"
        return f"{'NOT ' if self.negative else ''}{self.var}:{what}"


@dataclass
class Action:
    op: str
    target: str | None = None
    args: dict[str, Any] = field(default_factory=dict)

    def render(self) -> str:
        return f"{self.op}({self.target or ''}{', ' if self.target and self.args else ''}"\
               f"{', '.join(f'{k}={v!r}' for k, v in self.args.items())})"


@dataclass
class ValidationSpec:
    metric: str
    direction: str = "increase"   # increase | no_decrease | max_increase
    tolerance: float = 0.0


@dataclass
class RuleStats:
    applications: int = 0
    accepted: int = 0
    rejected: int = 0
    not_applicable: int = 0
    total_gain: float = 0.0
    total_cost_delta: float = 0.0
    helped: list[dict[str, Any]] = field(default_factory=list)     # task-feature contexts
    no_gain: list[dict[str, Any]] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        n = self.accepted + self.rejected
        return (self.accepted + 1) / (n + 2)  # Laplace-smoothed

    @property
    def mean_gain(self) -> float:
        n = self.accepted + self.rejected
        return self.total_gain / n if n else 0.0


@dataclass
class TransformationRule:
    id: str
    name: str
    version: int = 1
    kind: str = "specific"           # generic (has slots) | specific (ground)
    description: str = ""
    addresses: list[str] = field(default_factory=list)  # failure types
    pattern: list[PatternElement] = field(default_factory=list)
    guards: list[Condition] = field(default_factory=list)
    actions: list[Action] = field(default_factory=list)
    postconditions: list[str] = field(default_factory=list)
    invariants: list[str] = field(default_factory=lambda: ["conformant", "tools_preserved", "budget_preserved"])
    validation: list[ValidationSpec] = field(default_factory=list)
    slots: dict[str, dict[str, Any]] = field(default_factory=dict)
    status: RuleStatus = RuleStatus.PROPOSED
    origin: str = "seed"
    parent: str | None = None
    stats: RuleStats = field(default_factory=RuleStats)

    @property
    def key(self) -> str:
        return f"{self.id}@v{self.version}"

    @property
    def usable(self) -> bool:
        return self.status in (RuleStatus.PROPOSED, RuleStatus.VALIDATED)

    def render(self) -> str:
        lines = [f"Rule {self.key} '{self.name}' [{self.kind}, {self.status.value}]"]
        if self.description:
            lines.append(f"  purpose: {self.description}")
        if self.addresses:
            lines.append(f"  addresses: {', '.join(self.addresses)}")
        if self.pattern:
            lines.append(f"  pattern: {'; '.join(p.render() for p in self.pattern)}")
        if self.guards:
            lines.append(f"  guards: {' AND '.join(g.render() for g in self.guards)}")
        if self.slots:
            lines.append(f"  parameters: {', '.join(f'{k} ({v.get('type')})' for k, v in self.slots.items())}")
        lines.append(f"  actions: {'; '.join(a.render() for a in self.actions)}")
        n = self.stats.accepted + self.stats.rejected
        if n:
            lines.append(f"  history: accepted {self.stats.accepted}/{n}, mean gain {self.stats.mean_gain:+.3f}")
        return "\n".join(lines)


_SLOT = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")


def substitute(obj: Any, values: dict[str, Any]) -> Any:
    """Replace ``{slot}`` placeholders in a rule dict (whole-string slots keep their type)."""
    if isinstance(obj, str):
        m = _SLOT.fullmatch(obj)
        if m and m.group(1) in values:
            return values[m.group(1)]
        return _SLOT.sub(lambda mm: str(values.get(mm.group(1), mm.group(0))), obj)
    if isinstance(obj, list):
        return [substitute(x, values) for x in obj]
    if isinstance(obj, dict):
        return {k: substitute(v, values) for k, v in obj.items()}
    return obj


# ---------------------------------------------------------------------------
# Higher-order transformations (Sec. 10.4)
# ---------------------------------------------------------------------------

@dataclass
class HigherOrderTransformation:
    id: str
    name: str
    input_type: str                 # TransformationRule | RuleLibrary | DiagnosticStrategy | SelectionPolicy
    purpose: str = ""
    conditions: list[str] = field(default_factory=list)
    actions: list[str] = field(default_factory=list)
    validation: list[str] = field(default_factory=list)
    uses_llm: bool = False
    enabled: bool = True
    applications: int = 0
    accepted: int = 0
