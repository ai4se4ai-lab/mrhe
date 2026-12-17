"""Provenance, transformation dependencies and counterfactual replay (Step 12).

G_dep = (V_TA, A_dep) with TA_i -> TA_j iff Used(TA_j) intersects Created(TA_i) or
Modified(TA_i).  Removing TA_i requires removing its dependency closure D(TA_i).  A
counterfactual executor E_{\\D(x)} is rebuilt from the initial model by re-applying the
remaining accepted TAs in chronological order; each replay re-checks the rule's pattern, NAC
and C1-C6, and an application that cannot be replayed removes its own dependants as well.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field

from ..executor.conformance import conforms
from ..executor.metamodel import Executor
from ..model import from_dict, to_dict
from ..transform.rules import TA, ApplyError, Rule, apply_rule, find_matches, model_hash


@dataclass
class Provenance:
    initial: dict = field(default_factory=dict)
    tas: dict[str, TA] = field(default_factory=dict)
    lineage: list[str] = field(default_factory=list)          # accepted TAs of the current executor, in order
    executor_versions: list[dict] = field(default_factory=list)
    creator_versions: list[dict] = field(default_factory=list)
    hot_log: list[dict] = field(default_factory=list)
    rollbacks: list[dict] = field(default_factory=list)

    def record(self, ta: TA) -> None:
        self.tas[ta.id] = ta

    def accept(self, ta_id: str) -> None:
        self.tas[ta_id].status = "accepted"
        self.lineage.append(ta_id)

    def accepted_lineage(self) -> list[TA]:
        return [self.tas[i] for i in self.lineage]

    # -- dependency graph ---------------------------------------------------
    def depends_on(self, later: TA, earlier: TA) -> bool:
        produced = set(earlier.created) | set(earlier.modified)
        return bool(set(later.used) & produced) or bool(set(later.modified) & set(earlier.created))

    def dependency_edges(self) -> list[tuple[str, str]]:
        lin = self.accepted_lineage()
        return [(a.id, b.id) for i, a in enumerate(lin) for b in lin[i + 1:] if self.depends_on(b, a)]

    def closure(self, root: str) -> set[str]:
        edges = self.dependency_edges()
        out, stack = {root}, [root]
        while stack:
            x = stack.pop()
            for a, b in edges:
                if a == x and b not in out:
                    out.add(b)
                    stack.append(b)
        return out

    # -- counterfactual replay ----------------------------------------------
    def replay(self, removed: set[str]) -> tuple[Executor, list[str], list[str]]:
        e = from_dict(Executor, self.initial)
        replayed, omitted = [], sorted(removed)
        failed: set[str] = set()
        for ta in self.accepted_lineage():
            if ta.id in removed:
                continue
            if any(self.depends_on(ta, self.tas[f]) for f in failed):
                failed.add(ta.id)
                omitted.append(ta.id)
                continue
            rule = from_dict(Rule, ta.rule)
            ms = find_matches(rule, e, None)
            m = next((x for x in ms if x == ta.match), ms[0] if ms else None)
            ok = False
            if m is not None:
                try:
                    e2, _ = apply_rule(rule, e, m)
                    ok = conforms(e2)
                except (ApplyError, KeyError):
                    ok = False
            if not ok:
                failed.add(ta.id)
                omitted.append(ta.id)
                continue
            e = e2
            replayed.append(ta.id)
        return e, replayed, omitted

    def roots(self, mode: str = "oldest", width: int = 4, scores: dict[str, float] | None = None) -> list[str]:
        lin = list(self.lineage)
        if mode == "evidence" and scores:
            return sorted(lin, key=lambda t: (-scores.get(t, 0.0), lin.index(t)))[:width]
        return lin[:width]

    def to_dict(self) -> dict:
        return {"initial": self.initial, "tas": {k: to_dict(v) for k, v in self.tas.items()},
                "lineage": self.lineage, "dependency_edges": self.dependency_edges(),
                "executor_versions": self.executor_versions, "creator_versions": self.creator_versions,
                "hot_log": self.hot_log, "rollbacks": self.rollbacks}
