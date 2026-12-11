"""MAPE-K runtime adaptation controller (Sec. 11.2, 14.4-14.5).

Monitor  -> EvolutionState (Sigma_t) computed from the knowledge repository K.
Analyze  -> locate the limitation (executor vs creator vs regression vs uncertainty).
Plan     -> deterministic guarded policy with hysteresis (a utility-based variant is
            provided for experimentation).
Execute  -> performed by the experiment runner (model transformations + validation).
"""
from __future__ import annotations

import enum
from collections import defaultdict
from dataclasses import dataclass, field

from ..metamodels.creator import CreatorHarness
from ..metamodels.executor import ExecutorHarness
from ..metamodels.runtime import EvolutionState
from ..transformations.engine import applicable
from ..creator.diagnosis import Problem


class Action(str, enum.Enum):
    EVOLVE_EXECUTOR = "EvolveExecutor"
    EVOLVE_CREATOR = "EvolveCreator"
    CO_EVOLVE = "CoEvolve"
    FREEZE_CREATOR = "FreezeCreator"
    RESUME_CREATOR = "ResumeCreator"
    VALIDATE = "Validate"
    ROLLBACK = "Rollback"
    SUSPEND = "SuspendEvolution"


@dataclass
class ControllerConfig:
    window: int = 12
    budget_reserve: float = 0.05
    target_score: float = 0.97
    coverage_freeze: float = 0.5
    novelty_resume: float = 0.5
    resume_after_unresolved: int = 2
    min_dwell: int = 1                  # hysteresis: steps before toggling freeze state again
    regression_tolerance: float = 0.15  # cumulative per-type drop that triggers impact analysis
    min_confidence: float = 0.5
    use_provenance: bool = True
    use_hot: bool = True


@dataclass
class ControllerMemory:
    last_toggle_step: int = -10
    unresolved_streak: int = 0
    creator_stall: int = 0
    seen_failure_types: set = field(default_factory=set)
    seen_task_types: dict = field(default_factory=dict)    # type -> first step seen
    last_rollback_step: int = -10
    regression_checked_version: int = -1


def monitor(K, C: CreatorHarness, E: ExecutorHarness, problems: list[Problem], step: int,
            remaining_budget: float, mem: ControllerMemory, cfg: ControllerConfig,
            dev_by_type: dict[str, float] | None = None) -> EvolutionState:
    evs = [e for e in K.evidence if e.executor_version == E.version][-cfg.window:]
    if len(evs) < 3:
        evs = K.evidence[-cfg.window:]
    by = defaultdict(list)
    for e in evs:
        t = e.features.get("inferred_type", e.task_type)
        by[t].append(e.oracle["score"] if e.oracle else float(e.observations.get("answer_supported", 0)))
    score = sum(sum(v) for v in by.values()) / max(1, sum(len(v) for v in by.values()))
    for t in by:
        mem.seen_task_types.setdefault(t, step)
    new_types = [t for t, s0 in mem.seen_task_types.items() if step - s0 <= 1 and s0 > 0]
    ftypes = [p.failure_type for p in problems]
    covered = [p for p in problems if any(applicable(r, E, p.context) for r in C.active_rules()
                                          if r.kind == "specific" and (not r.addresses or p.failure_type in r.addresses))]
    coverage = len(covered) / len(problems) if problems else 1.0
    novel = [f for f in ftypes if f not in mem.seen_failure_types or f == "Unexplained"]
    novelty = len(novel) / len(ftypes) if ftypes else 0.0
    # regression: compare dev per-type scores with the best validated per-type scores in K
    best: dict[str, float] = {}
    for h in K.eval_history:
        if h.get("kind") == "dev" and h.get("validated"):
            for t, v in h["by_type"].items():
                best[t] = max(best.get(t, 0.0), v)
    regress = []
    if dev_by_type:
        regress = [t for t, v in dev_by_type.items() if best.get(t, 0.0) - v > cfg.regression_tolerance]
    last_gain = 0.0
    for c in reversed(K.candidates[-10:]):
        if c.kind == "executor" and c.accepted:
            last_gain = c.gain
            break
    pending = sum(1 for ta in K.tas.values() if ta.status == "validated" and not ta.validation.get("reified"))
    st = EvolutionState(step=step, creator_version=C.version, executor_version=E.version, creator_frozen=C.frozen,
                        window_score=round(score, 4), window_score_by_type={k: round(sum(v) / len(v), 3) for k, v in by.items()},
                        best_validated_by_type=best, rule_coverage=round(coverage, 3), failure_novelty=round(novelty, 3),
                        recent_executor_gain=round(last_gain, 4), unresolved_streak=mem.unresolved_streak,
                        creator_stall=mem.creator_stall, remaining_budget=round(remaining_budget, 3),
                        evidence_confidence=round(min(1.0, len(evs) / max(1, cfg.window / 2)), 3),
                        regression_types=regress, new_task_types=new_types, unresolved_failures=ftypes,
                        suspect_rules=[r.key for r in C.rules if r.status.value == "suspect"],
                        pending_knowledge=pending)
    return st


def plan(st: EvolutionState, mem: ControllerMemory, cfg: ControllerConfig) -> tuple[Action, list[str]]:
    """Deterministic guarded adaptation policy (the 'interactive controller' of Sec. 14.5)."""
    r: list[str] = []
    pending = st.pending_knowledge
    dwell_ok = st.step - mem.last_toggle_step >= cfg.min_dwell
    if st.remaining_budget < cfg.budget_reserve:
        return Action.SUSPEND, [f"remaining budget {st.remaining_budget:.2f} below reserve"]
    if cfg.use_provenance and st.regression_types and st.step - mem.last_rollback_step > 1:
        return Action.ROLLBACK, [f"cumulative regression on {st.regression_types} vs best validated versions"]
    if st.evidence_confidence < cfg.min_confidence:
        return Action.VALIDATE, [f"evidence confidence {st.evidence_confidence:.2f} too low"]
    if st.window_score >= cfg.target_score and not st.new_task_types and not st.unresolved_failures:
        if cfg.use_hot and not st.creator_frozen and not st.pending_knowledge and dwell_ok:
            return Action.FREEZE_CREATOR, [f"objectives met (score {st.window_score:.2f}) and no pending knowledge: "
                                           "freeze creator, keep monitoring"]
        if cfg.use_hot and not st.creator_frozen and st.pending_knowledge:
            # Capture validated changes as reusable knowledge before freezing; otherwise SUSPEND would never
            # clear the pending count and the creator could not be frozen once objectives are met.
            return Action.EVOLVE_CREATOR, [f"objectives met (score {st.window_score:.2f}); {st.pending_knowledge} "
                                           "validated transformations still to be captured as rules"]
        return Action.SUSPEND, [f"objectives met (score {st.window_score:.2f}); monitoring only"]
    if not cfg.use_hot:
        return Action.EVOLVE_EXECUTOR, ["creator evolution unavailable"]
    if st.creator_frozen:
        if dwell_ok and st.new_task_types:
            return Action.RESUME_CREATOR, [f"task characteristics changed: new task types {st.new_task_types}"]
        if dwell_ok and st.unresolved_streak >= cfg.resume_after_unresolved:
            return Action.RESUME_CREATOR, [f"{st.unresolved_streak} consecutive executor evolutions failed: "
                                           "improvement mechanism inadequate"]
        if dwell_ok and st.failure_novelty >= cfg.novelty_resume and st.rule_coverage < cfg.coverage_freeze:
            return Action.RESUME_CREATOR, [f"novel failures ({st.failure_novelty:.2f}) not covered by rules "
                                           f"(coverage {st.rule_coverage:.2f})"]
        return Action.EVOLVE_EXECUTOR, [f"creator frozen; rule coverage {st.rule_coverage:.2f}"]
    # creator active
    if pending:
        r.append(f"{pending} validated executor transformations not yet captured as reusable knowledge")
        if st.unresolved_failures:
            return Action.CO_EVOLVE, r + ["failures remain: evolve creator, then executor"]
        return Action.EVOLVE_CREATOR, r
    if (dwell_ok and st.rule_coverage >= cfg.coverage_freeze and st.creator_stall >= 1
            and st.unresolved_streak == 0):
        return Action.FREEZE_CREATOR, [f"existing rules cover {st.rule_coverage:.0%} of failures and creator "
                                       f"evolution stalled ({st.creator_stall}); freeze creator and evolve executor"]
    if st.unresolved_streak >= cfg.resume_after_unresolved or (st.rule_coverage < cfg.coverage_freeze
                                                               and st.failure_novelty >= cfg.novelty_resume):
        return Action.CO_EVOLVE, [f"executor evolution unresolved ({st.unresolved_streak}) / low coverage "
                                  f"({st.rule_coverage:.2f}): improve creator then executor"]
    if st.creator_stall >= 2 and dwell_ok:
        return Action.FREEZE_CREATOR, [f"creator evolution stalled {st.creator_stall} times"]
    return Action.EVOLVE_EXECUTOR, [f"rule coverage {st.rule_coverage:.2f}; executor evolution expected to help"]


def utility_plan(st: EvolutionState, w_e=1.0, w_c=0.6, lam=0.3, mu=0.5, gamma=0.1) -> tuple[Action, dict]:
    """U(a|Sigma) = w_E E[dQ_E] + w_C E[dQ_C^(h)] - lambda Cost - mu Risk - gamma Complexity (Sec. 14.4).
    Heuristic estimates; intended as a starting point for a learned controller."""
    gap = max(0.0, 1 - st.window_score)
    est = {
        Action.EVOLVE_EXECUTOR: (gap * st.rule_coverage + 0.3 * gap, 0.0, 1.0, 0.2, 0.2),
        Action.EVOLVE_CREATOR: (0.0, gap * (1 - st.rule_coverage) + 0.2 * st.failure_novelty, 0.6, 0.3, 0.1),
        Action.CO_EVOLVE: (0.5 * gap, 0.5 * gap * (1 - st.rule_coverage), 1.6, 0.4, 0.3),
        Action.VALIDATE: (0.0, 0.0, 0.5, -0.3 * (1 - st.evidence_confidence), 0.0),
        Action.ROLLBACK: (0.3 * len(st.regression_types), 0.0, 1.0, 0.2, -0.2),
        Action.SUSPEND: (0.0, 0.0, 0.0, 0.0, 0.0),
    }
    if st.creator_frozen:
        for a in (Action.EVOLVE_CREATOR, Action.CO_EVOLVE):
            est.pop(a)
    u = {a: w_e * e + w_c * c - lam * cost - mu * risk - gamma * cx for a, (e, c, cost, risk, cx) in est.items()}
    return max(u, key=u.get), {a.value: round(v, 3) for a, v in u.items()}
