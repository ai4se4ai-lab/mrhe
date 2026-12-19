"""Creator Evolution Controller: forward, retain or roll back the creator (policies P0-P5).

After every lifelong round the controller sees the active creator version, the child that the round
produced (if the HOTs changed anything) and the archive of earlier versions.  It decides with two kinds
of paired evidence:

* the *decision measure* Phi-dec, a vector of per-executor gains of a frozen creator on the decision
  portfolio (fixed executors and tasks, so the vector of a version is computed once);
* a *challenge*: the alternative creator adapts the current round's executor under the same budget as
  the active creator did, which gives a paired gain on the current environment.

Policies

  P0  fixed creator: never evolves (HOTs off), always retains
  P1  unconditional forward: adopts every child
  P2  selective: adopts a child only if it satisfies the creator contract W1-W3
  P3  P2 + rollback to the parent after deterioration, decided by a challenge
  P4  P2 + rollback to the best archived version after deterioration, decided by a challenge
  P5  P4 + context: challenges also when the environment changes, picks the challenger by context
      similarity, weights Phi-dec by similarity to the current executor and charges running cost

Creator contract for a child c of the active version a (decision executors e = 1..n):
  W1  c differs from a (content hash) and conforms to MM_C (checked when the HOT produced it)
  W2  the (weighted) mean of Phi-dec(c, e) - Phi-dec(a, e) is at least delta_c (+ cost penalty for P5)
  W3  on no decision executor does c lose more than one test task relative to a
"""
from __future__ import annotations

import math
from dataclasses import dataclass

POLICIES = ("P0", "P1", "P2", "P3", "P4", "P5")
POLICY_DESCRIPTIONS = {
    "P0": "fixed initial creator (HOTs off)",
    "P1": "unconditional forward evolution",
    "P2": "selective evolution (creator contract)",
    "P3": "selective evolution + predecessor rollback",
    "P4": "selective evolution + archive rollback",
    "P5": "adaptive: archive rollback with context, reactivation and cost",
}


@dataclass
class ControllerParams:
    delta_c: float = 0.03          # W2 and challenge margin (3 points)
    context_change: float = 0.85   # P5: cosine similarity below which the environment has changed
    temperature: float = 0.1       # P5: softmax temperature of the decision-executor weights
    cost_lambda: float = 0.05      # P5: points charged per +100% running tokens of adapted executors
    challenge_tabu: int = 2        # rounds before the same (active, alternative) pair is challenged again


def evolves(policy: str) -> bool:
    return policy != "P0"


def uses_decisions(policy: str) -> bool:
    return policy in ("P2", "P3", "P4", "P5")


def cosine(a: list[float], b: list[float]) -> float:
    num = sum(x * y for x, y in zip(a, b))
    den = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return num / den if den else 0.0


def softmax_weights(sims: dict[str, float], temperature: float) -> dict[str, float]:
    if not sims:
        return {}
    m = max(sims.values())
    ex = {k: math.exp((v - m) / temperature) for k, v in sims.items()}
    z = sum(ex.values())
    return {k: v / z for k, v in ex.items()}


def creator_contract(dec_child: dict, dec_active: dict, weights: dict[str, float] | None, n_tasks: int,
                     p: ControllerParams, cost_penalty: float = 0.0) -> tuple[bool, dict]:
    """W2 and W3 on two Phi-dec vectors (executor -> {"gain": g, ...})."""
    names = sorted(set(dec_child) & set(dec_active))
    if not names:
        return False, {"reason": "no common decision executors"}
    w = weights or {n: 1.0 / len(names) for n in names}
    z = sum(w.get(n, 0.0) for n in names) or 1.0
    diffs = {n: dec_child[n]["gain"] - dec_active[n]["gain"] for n in names}
    mean = sum(w.get(n, 0.0) * diffs[n] for n in names) / z
    one_task = 1.0 / max(1, n_tasks)
    w2 = mean - cost_penalty >= p.delta_c - 1e-9
    w3 = all(d >= -one_task - 1e-9 for d in diffs.values())
    return w2 and w3, {"mean_diff": round(mean, 4), "cost_penalty": round(cost_penalty, 4),
                       "min_diff": round(min(diffs.values()), 4), "W2": w2, "W3": w3}


def dec_mean(dec: dict | None, weights: dict[str, float] | None = None) -> float:
    if not dec:
        return 0.0
    if not weights:
        return sum(v["gain"] for v in dec.values()) / len(dec)
    z = sum(weights.get(n, 0.0) for n in dec) or 1.0
    return sum(weights.get(n, 0.0) * v["gain"] for n, v in dec.items()) / z


def dec_tokens(dec: dict | None) -> float:
    if not dec:
        return 0.0
    vals = [v.get("test_tokens", 0.0) for v in dec.values()]
    return sum(vals) / len(vals) if vals else 0.0


def choose_alternative(policy: str, archive, active_id: str, ctx: list[float], dec_w: dict | None) -> str | None:
    """The version a rollback would restore: parent (P3), best Phi-dec (P4), best in context (P5)."""
    eligible = [v for v in archive.eligible() if v.id != active_id]
    if not eligible:
        return None
    if policy == "P3":
        parent = archive.versions[active_id].parent
        return parent if parent and archive.versions[parent].eligible else None
    if policy == "P4":
        return max(eligible, key=lambda v: (dec_mean(v.dec), v.created_round)).id
    if policy == "P5":
        def score(v):
            seen = [cosine(ctx, c) * g for c, g in v.contexts] if v.contexts else []
            return (max(seen) if seen else 0.0) + dec_mean(v.dec, dec_w)
        return max(eligible, key=lambda v: (score(v), v.created_round)).id
    return None


def deteriorated(gain: float, alt_online: list[float], p: ControllerParams) -> bool:
    if gain <= 0.0:
        return True
    if alt_online:
        return gain < sum(alt_online) / len(alt_online) - p.delta_c
    return False

# Creator screening (all policies with decisions): before the full decision portfolio is measured, the child
# adapts only the two decision executors whose structure is closest to the current executor E_r. It is
# rejected if it improves either less than the active version does, or neither more (the creator-level
# analogue of executor screening, which requires a candidate to newly resolve a target run).
