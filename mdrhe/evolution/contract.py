"""Behavioural contract Acc_Omega(E', E) = B1 and B2 and B3 and B4 and B5 (Step 8).

B1 reliability       H(E') = 0 harness errors on the development tasks
B2 improvement       q' - q >= delta   or   (q'_{k*} - q_{k*} >= delta and q' >= q)
B3 regression        for every task type / category k with enough tasks: q'_k - q_k >= -max(epsilon, 1/n_k),
                     and at most max(1, round(epsilon * n)) paired task losses overall
B4 resources         mean tokens(E') <= (1 + lambda) * mean tokens(E), rule cost invariants, caps
B5 admissibility     identical task sets, no inadmissible patches (e.g. edits to tests)

Both executors are evaluated on the *same* development tasks (paired design), and the
incumbent's per-task records are memoised, so the comparison contains no baseline drift.
The protected thresholds (delta_0, epsilon, rho) are trusted configuration; a creator may only
tighten delta (non-weakening, Step 13): delta_effective = max(delta_0, delta_C).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .evaluation import Evaluation


@dataclass
class ContractParams:
    delta: float = 0.02
    epsilon: float = 0.10
    rho: float = 0.15
    lam: float = 1.0                  # max relative increase of mean tokens per accepted step
    max_mean_calls: float = 24.0
    max_mean_tokens: float = 60000.0
    min_group: int = 3                # B3 applies to strata with at least this many tasks
    require_target_win: bool = True   # the motivating failure group must contain >= 1 newly resolved task
    alpha: float | None = None        # optional one-sided paired sign test


@dataclass
class Decision:
    accepted: bool
    conditions: dict[str, bool]
    dq: float
    dq_target: float | None
    wins: int
    losses: int
    cost_ratio: float
    reason: str = ""
    details: dict = field(default_factory=dict)


def sign_test_p(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(wins, n + 1)) / 2 ** n


def accept(base: Evaluation, cand: Evaluation, params: ContractParams, delta_c: float = 0.0,
           base_target: Evaluation | None = None, cand_target: Evaluation | None = None,
           cost_factor: float | None = None) -> Decision:
    """``base``/``cand``: paired development evaluations.  ``*_target``: paired evaluations on the
    failed runs of the motivating failure group (k*), taken from the evolution evidence."""
    delta = max(params.delta, delta_c)
    ids = sorted(base.records)
    same_tasks = sorted(cand.records) == ids
    q, q2 = base.q(), cand.q()
    wins = sum(1 for i in ids if cand.records[i].resolved and not base.records[i].resolved)
    losses = sum(1 for i in ids if base.records[i].resolved and not cand.records[i].resolved)
    dq_t = None
    target_win = True
    if base_target is not None and cand_target is not None and base_target.n:
        t = sorted(base_target.records)
        dq_t = (sum(cand_target.records[i].r for i in t) - sum(base_target.records[i].r for i in t)) / len(t)
        target_win = any(cand_target.records[i].resolved and not base_target.records[i].resolved for i in t)
    b1 = cand.harness_errors() == 0
    b2 = (q2 - q >= delta - 1e-9) or (dq_t is not None and dq_t >= delta - 1e-9 and q2 >= q - 1e-9)
    if params.require_target_win and base_target is not None:
        b2 = b2 and target_win
    if params.alpha is not None:
        b2 = b2 and sign_test_p(wins, losses) <= params.alpha
    b3 = True
    worst = {}
    for attr in ("repo", "category"):
        qb, qc = base.q_by(attr), cand.q_by(attr)
        counts = {}
        for r in base.records.values():
            counts[getattr(r, attr)] = counts.get(getattr(r, attr), 0) + 1
        for k, n in counts.items():
            # granularity-aware: in a stratum of n tasks one task is worth 1/n, so a single lost task in a
            # small stratum is noise, not regression.  The stratum fails only if it loses more than
            # max(epsilon, one task); the paired loss bound below still caps the total number of losses.
            tol = max(params.epsilon, 1.0 / n)
            if n >= params.min_group and qc.get(k, 0.0) - qb.get(k, 0.0) < -tol - 1e-9:
                b3 = False
                worst[k] = round(qc.get(k, 0.0) - qb.get(k, 0.0), 3)
    # paired task-level non-regression: with deterministic decoding every loss is a real behaviour change
    max_losses = max(1, round(params.epsilon * len(ids)))
    if losses > max_losses:
        b3 = False
        worst["paired_losses"] = losses
    base_tok = max(base.mean_tokens(), 1.0)
    ratio = cand.mean_tokens() / base_tok
    limit = 1.0 + params.lam
    if cost_factor is not None:
        limit = min(limit, cost_factor)
    b4 = ratio <= limit + 1e-9 and cand.mean_calls() <= params.max_mean_calls and \
        cand.mean_tokens() <= params.max_mean_tokens
    b5 = same_tasks and cand.inadmissible() == 0
    cond = {"B1": b1, "B2": b2, "B3": b3, "B4": b4, "B5": b5}
    failed = [k for k, v in cond.items() if not v]
    return Decision(not failed, cond, q2 - q, dq_t, wins, losses, ratio,
                    "accepted" if not failed else "violates " + ",".join(failed),
                    {"q": q, "q_cand": q2, "regressed_strata": worst, "cost_limit": limit})


def regressions(history_best: dict[str, float], current: Evaluation, params: ContractParams) -> dict[str, float]:
    """Rg_t: task types whose current quality is more than rho below their best (Step 8.20)."""
    out = {}
    counts: dict[str, int] = {}
    for r in current.records.values():
        counts[r.repo] = counts.get(r.repo, 0) + 1
    for k, q in current.q_by("repo").items():
        best = history_best.get(k)
        if best is not None and counts[k] >= params.min_group and best - q > params.rho + 1e-9:
            out[k] = round(best - q, 3)
    return out
