"""Phi-gate probe: a cheap in-run estimate of creator quality (Phase B1).

Phi(C) (phi.py) measures how much a frozen creator improves held-out executors on held-out task types.
It is too expensive to compute for every HOT candidate, so creator evolution uses a proxy, Phi-hat.

For each probe executor P (never used to measure Phi) the probe
  1. runs P on a fixed-size, deterministic sample of the development tasks of the task types seen so far,
  2. diagnoses P's failed runs with the candidate creator's diagnostic rules,
  3. lets the creator propose its best-ranked *learned* rules for P (exploit only, no LLM call),
  4. applies each rule, checks conformance, and re-runs P' on P's failed sample tasks.
The gain of P is the largest share of sample tasks that one proposed rule newly resolves, and
Phi-hat(C) is the mean gain over the probe executors.  Gains are cached per (rule effect, executor, sample),
and every task run is memoised by the evaluator, so re-probing an unchanged creator costs nothing.

Probe gains are also stored as *transfer evidence* on the rule statistics, which the creator's ranking uses.
"""
from __future__ import annotations

import hashlib

from ..creator.propose import propose
from ..executor.conformance import check as conformance_check
from ..executor.metamodel import PORTFOLIO
from ..transform.rules import Context, model_hash, transform
from .diagnosis import diagnose


def _h(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


class Probe:
    def __init__(self, engine, names, n_tasks: int = 10):
        self.eng = engine
        self.execs = {n: PORTFOLIO[n]() for n in names}
        self.n = n_tasks
        self.gain: dict[tuple, float] = {}
        self.recorded: set[tuple] = set()

    def sample(self):
        dev = self.eng._dev()
        return sorted(dev, key=lambda t: _h(t.id))[: self.n]

    def phi_hat(self, creator, kn) -> tuple[float, dict]:
        eng = self.eng
        T = self.sample()
        if not T or not creator.usable():
            return 0.0, {}
        ids = tuple(sorted(t.id for t in T))
        per = {}
        diag_rules = [d for d in creator.diagnostics if d.status != "deprecated"]
        with eng.llm.budget.purpose("probe"):
            for name, P in self.execs.items():
                base = eng.evaluator.evaluate(P, T, "probe")
                failed = base.failed()
                if not failed:
                    per[name] = 0.0
                    continue
                diag = diagnose(failed, eng.tasks, diag_rules, eng.cfg.oracle_diagnosis,
                                lambda f: kn.type_success(f, creator), lambda f: 1.0)
                focus = diag.groups[0].main_repo if diag.groups else None
                props = propose(creator, kn, P, diag, base.records, eng.tasks, None, focus, "P",
                                creator.policy.max_candidates, allow_explore=False)
                ph = model_hash(P)
                best = 0.0
                for p in props:
                    key = (p.rule.effect_key(), ph, ids)
                    g = self.gain.get(key)
                    if g is None:
                        tr = transform(p.rule, P, Context({p.failure_type}, p.task_type), "probe")
                        if tr is None or not conformance_check(tr[0]).ok:
                            g = 0.0
                        else:
                            ft = [eng.tasks[r.task_id] for r in failed]
                            ev2 = eng.evaluator.evaluate(tr[0], ft, "probe")
                            g = sum(ev2.records[r.task_id].resolved for r in failed) / len(T)
                        self.gain[key] = g
                    tk = (p.rule.id, key)
                    if tk not in self.recorded:
                        self.recorded.add(tk)
                        kn.st(p.rule.id).transfer.append(g)
                    best = max(best, g)
                per[name] = best
        return sum(per.values()) / len(per), per
