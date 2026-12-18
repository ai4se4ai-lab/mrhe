"""Creator metamodel MM_C (Step 9):  C_i = <D_i, G_i, R_i, Pi_i, H_i, f_i>,  K_i = <U_i, V_i, P_i>.

D  diagnostic rule library           R  specific (learned) rule library with status
G  generic transformation rules      Pi selection policy (exploit / explore split, k)
H  enabled higher-order operators    f  frozen flag (+ delta_C, the creator's own acceptance margin)

Knowledge K (statistics, experiences, provenance) is kept outside the creator *configuration*
Gamma(C): freezing the creator fixes Gamma(C); statistics may still accumulate, and for strict
evaluation (Phi) a knowledge snapshot is used per episode (Step 9.25).
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field

from ..executor.metamodel import CAPABILITIES
from ..model import content_hash, to_dict
from ..transform.rules import ACTION_OPS, CONDITION_KINDS, Rule, generic_catalog
from ..evolution.diagnosis import FAILURE_TYPES, FEATURES, OPS, DiagnosticRule, seed_diagnostics

HOT_NAMES = ["Reify", "ComposeRules", "GeneralizePattern", "RefineGuard", "IntroduceValidation",
             "ResolveConflict", "DeprecateRule", "TuneSelectionPolicy", "MineDiagnostic", "SynthesizeRule",
             "SpecializeForTask"]
LEARNING = {"Reify", "ComposeRules", "GeneralizePattern"}
MAINTENANCE = {"RefineGuard", "IntroduceValidation", "ResolveConflict", "DeprecateRule", "TuneSelectionPolicy"}
LLM_ASSISTED = {"MineDiagnostic", "SynthesizeRule", "SpecializeForTask"}


@dataclass
class SelectionPolicy:
    max_candidates: int = 3
    explore_share: float = 0.34        # fraction of candidate slots reserved for LLM exploration
    strategy: str = "gain_per_cost"    # gain_per_cost | acceptance | gain
    proposals_per_call: int = 3


@dataclass
class Creator:
    version: int = 0
    diagnostics: list[DiagnosticRule] = field(default_factory=seed_diagnostics)
    generic: list[Rule] = field(default_factory=generic_catalog)
    specific: list[Rule] = field(default_factory=list)
    policy: SelectionPolicy = field(default_factory=SelectionPolicy)
    hots: list[str] = field(default_factory=lambda: list(HOT_NAMES))
    frozen: bool = False
    delta_c: float = 0.0

    def rule(self, rid: str) -> Rule | None:
        return next((r for r in self.specific if r.id == rid), None)

    def usable(self) -> list[Rule]:
        return [r for r in self.specific if r.status in ("validated", "proposed")]

    def configuration(self) -> str:
        """Gamma(C): hash of everything the frozen flag protects."""
        d = to_dict(self)
        d.pop("version", None)
        d.pop("frozen", None)
        return content_hash(d)


@dataclass
class RuleStats:
    evaluated: int = 0
    accepted: int = 0
    gains: list[float] = field(default_factory=list)       # delta-q of every evaluated application
    costs: list[float] = field(default_factory=list)       # evaluation cost (task runs) per application
    by_type: dict[str, list[int]] = field(default_factory=dict)   # task type -> [accepted, evaluated]
    rejected_reasons: dict[str, int] = field(default_factory=dict)
    transfer: list[float] = field(default_factory=list)    # Phi-gate probe gains on other executors

    @property
    def transfer_factor(self) -> float:
        """Rules that also improved the probe executors rank higher on executors they were not learned on."""
        if not self.transfer:
            return 1.0
        return 0.5 + 5.0 * sum(self.transfer) / len(self.transfer) + 0.5 * (max(self.transfer) > 0)

    @property
    def p_accept(self) -> float:          # Laplace / Beta(1,1)
        return (self.accepted + 1) / (self.evaluated + 2)

    @property
    def mean_gain(self) -> float:
        acc = [g for g in self.gains if g > 0]
        return sum(acc) / len(acc) if acc else 0.05

    @property
    def mean_cost(self) -> float:
        return sum(self.costs) / len(self.costs) if self.costs else 1.0


@dataclass
class Knowledge:
    stats: dict[str, RuleStats] = field(default_factory=dict)
    experiences: list[dict] = field(default_factory=list)        # V: evaluated proposals and outcomes
    unresolved: dict[str, int] = field(default_factory=dict)      # failure type -> consecutive unresolved steps
    seen_failure_types: set[str] = field(default_factory=set)
    seen_task_types: set[str] = field(default_factory=set)
    pending: list[str] = field(default_factory=list)              # accepted TA ids not yet reified

    def st(self, rid: str) -> RuleStats:
        return self.stats.setdefault(rid, RuleStats())

    def score(self, rule: Rule, strategy: str = "gain_per_cost") -> float:
        s = self.stats.get(rule.id) or RuleStats()
        if strategy == "acceptance":
            return s.p_accept
        if strategy == "gain":
            return s.mean_gain
        return s.p_accept * s.mean_gain / max(s.mean_cost, 1e-6) * s.transfer_factor

    def type_success(self, failure_type: str, creator: Creator) -> float:
        rules = [r for r in creator.usable() if failure_type in r.failure_types]
        if not rules:
            return 0.5
        return max(self.st(r.id).p_accept for r in rules)

    def snapshot(self) -> "Knowledge":
        return copy.deepcopy(self)


# ---------------------------------------------------------------------------
# Creator conformance  C |= MM_C
# ---------------------------------------------------------------------------

def check_creator(c: Creator, delta_0: float = 0.02) -> list[str]:
    v: list[str] = []
    ids = [r.id for r in c.specific] + [g.id for g in c.generic]
    if len(ids) != len(set(ids)):
        v.append("duplicate rule ids")
    for r in c.specific:
        if r.kind not in ("specific", "composite"):
            v.append(f"{r.id}: specific library holds a {r.kind} rule")
        if "$" in str(to_dict(r.actions)) or "$" in str(to_dict(r.pattern)):
            v.append(f"{r.id}: unbound placeholder")
        if r.status not in ("proposed", "validated", "suspect", "deprecated"):
            v.append(f"{r.id}: bad status {r.status}")
        vars_ = {p.var for p in r.pattern}
        for p in r.pattern:
            if p.cap not in CAPABILITIES:
                v.append(f"{r.id}: unknown capability {p.cap}")
        for a in r.actions:
            if a.op not in ACTION_OPS:
                v.append(f"{r.id}: unknown action {a.op}")
            var = a.args.get("var")
            if var is not None and var not in vars_:
                v.append(f"{r.id}: action uses unbound variable {var}")
            if "cap" in a.args and a.args["cap"] not in CAPABILITIES:
                v.append(f"{r.id}: action inserts unknown capability")
            if "new" in a.args:
                vars_.add(a.args["new"])
        for cnd in r.nac + r.post:
            if cnd.kind not in CONDITION_KINDS:
                v.append(f"{r.id}: unknown condition {cnd.kind}")
        for ft in r.failure_types:
            if ft not in c_failure_types(c):
                v.append(f"{r.id}: unknown failure type {ft}")
        cf = r.invariants.get("cost_factor")
        if cf is not None and not (1.0 <= cf <= 3.0):
            v.append(f"{r.id}: cost invariant out of range")
    dids = [d.id for d in c.diagnostics]
    if len(dids) != len(set(dids)):
        v.append("duplicate diagnostic ids")
    for d in c.diagnostics:
        if not d.predicate:
            v.append(f"{d.id}: empty predicate")
        for feat, op, _ in d.predicate:
            if feat not in FEATURES or op not in OPS:
                v.append(f"{d.id}: bad predicate atom {feat} {op}")
        if d.capability is not None and d.capability not in CAPABILITIES:
            v.append(f"{d.id}: unknown capability")
    p = c.policy
    if not (1 <= p.max_candidates <= 6 and 0.0 <= p.explore_share <= 1.0 and 1 <= p.proposals_per_call <= 6):
        v.append("selection policy out of range")
    if p.strategy not in ("gain_per_cost", "acceptance", "gain"):
        v.append("unknown selection strategy")
    if any(h not in HOT_NAMES for h in c.hots):
        v.append("unknown HOT")
    if c.delta_c < 0 or max(delta_0, c.delta_c) < delta_0:
        v.append("non-weakening violated")
    return v


def c_failure_types(c: Creator) -> set[str]:
    return set(FAILURE_TYPES) | {d.failure_type for d in c.diagnostics}
