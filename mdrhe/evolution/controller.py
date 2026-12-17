"""Adaptive coordination: a MAPE-K controller over the evolution state (Step 11).

Sigma_t = (q_t, kappa_t, nu_t, u_t, z_t, Rg_t, p_t, b_t)
  q      recent executor quality on the development tasks
  kappa  coverage: share of current failures addressed by an applicable learned rule
  nu     novelty: share of current failures with a failure type or task type not seen before
  u      consecutive executor rounds without an accepted candidate
  z      consecutive creator rounds without an accepted HOT
  Rg     task types more than rho below their best quality (cumulative regression)
  p      accepted TAs not yet reified (pending consolidation)
  b      remaining budget fraction

Actions: EvolveExecutor, EvolveCreator, CoEvolve, Freeze, Resume, Rollback, Validate, Suspend.
The four prioritised decision rules follow the study guide (Protect, Consolidate, Frozen
creator, Active creator).  The controller is deterministic trusted code, not an LLM agent.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Thresholds:
    q_star: float = 0.97
    kappa_star: float = 0.50
    nu_star: float = 0.50
    u_star: int = 2
    z_star: int = 3
    reserve: float = 0.05
    min_runs: int = 1


@dataclass
class EvolutionState:
    q: float
    kappa: float
    nu: float
    u: int
    z: int
    rg: dict
    p: int
    b: float
    frozen: bool
    failures: int
    new_task_type: bool
    runs: int
    rollback_tried: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Controller:
    th: Thresholds = field(default_factory=Thresholds)

    def plan(self, s: EvolutionState) -> tuple[str, str]:
        th = self.th
        # Priority 1: protect
        if s.b < th.reserve:
            return "Suspend", "budget below reserve"
        if s.rg and not s.rollback_tried:
            return "Rollback", f"cumulative regression on {sorted(s.rg)}"
        if s.runs < th.min_runs:
            return "Validate", "insufficient evidence"
        # Priority 2: consolidate
        if s.failures == 0 and s.q >= th.q_star:
            if s.p > 0:
                return ("Resume" if s.frozen else "EvolveCreator"), "consolidate validated transformations"
            return ("EvolveExecutor" if s.frozen else "Freeze"), "executor adequate"
        # Priority 3: frozen creator
        if s.frozen:
            if s.new_task_type or s.u >= th.u_star or (s.nu >= th.nu_star and s.kappa < th.kappa_star):
                return "Resume", "new task type / stagnation / uncovered novelty"
            return "EvolveExecutor", "frozen creator knowledge suffices"
        # Priority 4: active creator
        if (s.p > 0 and s.failures > 0) or s.u >= th.u_star or (s.nu >= th.nu_star and s.kappa < th.kappa_star):
            return "CoEvolve", "pending knowledge, stagnation or uncovered novelty"
        if s.kappa >= th.kappa_star and s.z >= th.z_star:
            return "Freeze", "learned rules cover failures and creator evolution stalled"
        return "EvolveExecutor", "apply existing knowledge"
