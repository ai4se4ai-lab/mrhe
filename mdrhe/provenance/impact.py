"""Counterfactual transformation analysis (Sec. 13.2-13.3).

E = T_{R_n} ∘ ... ∘ T_{R_1}(E_base). For a transformation application TA_k we rebuild
the executor without TA_k *and its transitive dependents* by replaying the remaining
ground rules on the base model, then compare behaviour on a regression suite.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..metamodels.executor import ExecutorHarness
from ..provenance.store import KnowledgeRepository, rule_from_snapshot
from ..transformations.engine import replay
from ..validation.behavioral import BehavioralContract, EvalReport


@dataclass
class Counterfactual:
    excluded: list[str]
    model: ExecutorHarness
    skipped: list[str]
    report: EvalReport | None = None

    def row(self) -> dict[str, Any]:
        r = self.report
        return {"excluded": self.excluded, "skipped_on_replay": self.skipped,
                "score": round(r.score, 4) if r else None,
                "by_type": {k: round(v, 3) for k, v in r.by_type.items()} if r else None,
                "search_calls": round(r.search_calls, 2) if r else None}


@dataclass
class ImpactReport:
    current: EvalReport
    rows: list[Counterfactual] = field(default_factory=list)
    suspects: list[str] = field(default_factory=list)
    best: Counterfactual | None = None

    def table(self) -> list[dict[str, Any]]:
        out = [{"excluded": ["(current executor)"], "score": round(self.current.score, 4),
                "by_type": {k: round(v, 3) for k, v in self.current.by_type.items()},
                "search_calls": round(self.current.search_calls, 2)}]
        return out + [c.row() for c in self.rows]


def counterfactuals(K: KnowledgeRepository, limits: dict | None = None, max_configs: int = 4) -> list[Counterfactual]:
    lineage = K.lineage()
    base = K.executors[K.base_version()]
    out = []
    # older transformations first: harmful effects often originate earlier (Sec. 13.2)
    for ta in lineage[:max_configs]:
        excluded = [ta] + [x for x in lineage if x in K.dependents(ta)]
        keep = [x for x in lineage if x not in excluded]
        rules = [rule_from_snapshot(K.tas[x].rule_snapshot) for x in keep]
        model, skipped = replay(base, rules, keep, limits)
        out.append(Counterfactual(excluded, model, skipped))
    return out


def analyse(K: KnowledgeRepository, evaluate, contract: BehavioralContract, focus_types: list[str] | None = None,
            max_configs: int = 4) -> ImpactReport:
    """``evaluate(model) -> EvalReport`` on the regression suite."""
    current = evaluate(K.executor)
    rep = ImpactReport(current)
    for cf in counterfactuals(K, contract.limits(), max_configs):
        cf.report = evaluate(cf.model)
        rep.rows.append(cf)

    def objective(r: EvalReport) -> float:
        if focus_types:
            vals = [r.by_type.get(t, 0.0) for t in focus_types]
            return sum(vals) / len(vals)
        return r.score

    better = [cf for cf in rep.rows if cf.report and objective(cf.report) > objective(current) + contract.min_gain
              and cf.report.score >= current.score - contract.preservation_tolerance / 2]
    if better:
        rep.best = max(better, key=lambda c: (objective(c.report), -len(c.excluded)))
        rep.suspects = rep.best.excluded
    return rep
