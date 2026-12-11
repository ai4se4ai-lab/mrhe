"""Runtime metamodel: execution evidence, failure models and evolution state (Sec. 7, 12.1).

Ground-truth information (``oracle``) is kept separate from observations that can be
computed without a trusted oracle, so the system can run in open-world mode.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExecutionEvidence:
    id: str
    task_id: str
    task_type: str
    executor_id: str
    executor_version: int
    executor_hash: str
    creator_version: int
    features: dict[str, Any] = field(default_factory=dict)       # task features (no oracle)
    observations: dict[str, Any] = field(default_factory=dict)   # behaviour (no oracle)
    oracle: dict[str, Any] | None = None                         # ground-truth derived
    answer: Any = None
    status: str = "answered"
    trace: list[dict[str, Any]] = field(default_factory=list)

    def context(self) -> dict[str, Any]:
        """Flat feature namespace used by guards and diagnostic conditions."""
        ctx: dict[str, Any] = {}
        ctx.update({f"task.{k}": v for k, v in self.features.items()})
        ctx.update({f"obs.{k}": v for k, v in self.observations.items()})
        if self.oracle:
            ctx.update({f"oracle.{k}": v for k, v in self.oracle.items()})
        ctx["task.type"] = self.task_type
        return ctx

    @property
    def score(self) -> float | None:
        return None if self.oracle is None else float(self.oracle.get("score", 0.0))


@dataclass
class FailureHypothesis:
    failure_type: str
    confidence: float
    diagnostic_id: str
    implicated: list[str] = field(default_factory=list)
    description: str = ""


@dataclass
class FailureModel:
    evidence_id: str
    task_type: str
    hypotheses: list[FailureHypothesis] = field(default_factory=list)

    @property
    def failed(self) -> bool:
        return bool(self.hypotheses)


@dataclass
class EvolutionState:
    """Monitored state Sigma_t summarised for the adaptation controller (Sec. 12.1, 14.1)."""
    step: int
    creator_version: int
    executor_version: int
    creator_frozen: bool
    window_score: float
    window_score_by_type: dict[str, float]
    best_validated_by_type: dict[str, float]
    rule_coverage: float          # fraction of recent failure types with an applicable validated rule
    failure_novelty: float        # fraction of recent failure types never addressed before
    recent_executor_gain: float
    unresolved_streak: int        # consecutive executor-evolution attempts without acceptance
    creator_stall: int            # creator evolution attempts without capability gain
    remaining_budget: float       # fraction
    evidence_confidence: float
    regression_types: list[str] = field(default_factory=list)
    new_task_types: list[str] = field(default_factory=list)
    unresolved_failures: list[str] = field(default_factory=list)
    suspect_rules: list[str] = field(default_factory=list)
    pending_knowledge: int = 0
