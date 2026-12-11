"""Evolution knowledge K: versioned models, runtime evidence, transformation provenance,
HOT applications and controller decisions (Sec. 13, 19.3-19.4).

Invariants enforced here (stable infrastructure):
* Provenance completeness - an executor version can only be committed together with the
  provenance record of the transformation that produced it.
* Frozen-creator consistency - committing a new creator version while frozen raises.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import networkx as nx

from ..metamodels.core import clone, content_hash, from_dict, to_dict
from ..metamodels.creator import CreatorHarness
from ..metamodels.executor import ExecutorHarness
from ..metamodels.provenance import ControllerDecision, HOTApplication, TransformationApplication
from ..metamodels.runtime import ExecutionEvidence, FailureModel
from ..metamodels.transformation import TransformationRule


class FrozenCreatorError(RuntimeError):
    pass


class ProvenanceError(RuntimeError):
    pass


@dataclass
class CandidateRecord:
    step: int
    kind: str              # executor | creator
    source: str            # library | llm | synthesis | hot:<name> | nonmde
    rule_key: str | None
    accepted: bool
    gain: float
    reasons: list[str]
    creator_version: int
    cost: float = 0.0
    problem: str | None = None


@dataclass
class KnowledgeRepository:
    run_dir: Path | None = None
    executors: dict[int, ExecutorHarness] = field(default_factory=dict)
    executor_parent: dict[int, int | None] = field(default_factory=dict)
    executor_ta: dict[int, str | None] = field(default_factory=dict)
    creators: dict[int, CreatorHarness] = field(default_factory=dict)
    evidence: list[ExecutionEvidence] = field(default_factory=list)
    failures: list[FailureModel] = field(default_factory=list)
    tas: dict[str, TransformationApplication] = field(default_factory=dict)
    rejected_tas: list[TransformationApplication] = field(default_factory=list)
    hot_apps: list[HOTApplication] = field(default_factory=list)
    decisions: list[ControllerDecision] = field(default_factory=list)
    candidates: list[CandidateRecord] = field(default_factory=list)
    timeline: list[dict[str, Any]] = field(default_factory=list)
    eval_history: list[dict[str, Any]] = field(default_factory=list)
    frozen_hash: str | None = None
    rollback_lineage: dict[int, list[str]] = field(default_factory=dict)
    rollback_base: dict[int, int] = field(default_factory=dict)
    current_executor: int = 0
    current_creator: int = 0
    _ta_counter: int = 0
    _hot_counter: int = 0

    # -- ids ---------------------------------------------------------------
    def new_ta_id(self) -> str:
        self._ta_counter += 1
        return f"TA-{self._ta_counter:03d}"

    def new_hot_id(self) -> str:
        self._hot_counter += 1
        return f"HA-{self._hot_counter:03d}"

    # -- executors -----------------------------------------------------------
    def init(self, C: CreatorHarness, E: ExecutorHarness) -> None:
        self.creators[C.version] = clone(C)
        self.executors[E.version] = clone(E)
        self.executor_parent[E.version] = None
        self.executor_ta[E.version] = None
        self.current_creator, self.current_executor = C.version, E.version

    @property
    def executor(self) -> ExecutorHarness:
        return self.executors[self.current_executor]

    @property
    def creator(self) -> CreatorHarness:
        return self.creators[self.current_creator]

    def next_executor_version(self) -> int:
        return max(self.executors) + 1

    def commit_executor(self, E: ExecutorHarness, ta: TransformationApplication | None,
                        reason: str = "transformation") -> int:
        if ta is None and reason == "transformation":
            raise ProvenanceError("executor commits require a provenance record")
        v = self.next_executor_version()
        E = clone(E)
        E.version = v
        self.executor_parent[v] = self.current_executor
        self.executor_ta[v] = ta.id if ta else f"<{reason}>"
        self.executors[v] = E
        if ta:
            ta.target_version = v
            ta.target_executor = content_hash(E)
            ta.status = "validated"
            self.tas[ta.id] = ta
        self.current_executor = v
        return v

    def set_current_executor(self, version: int) -> None:
        self.current_executor = version

    def lineage(self, version: int | None = None) -> list[str]:
        """Ordered TA ids that produced executor ``version`` from its base model.
        A rollback version records the TAs it replayed, so lineages remain complete."""
        v = self.current_executor if version is None else version
        out: list[str] = []
        while v is not None and self.executor_parent.get(v) is not None:
            ta = self.executor_ta.get(v) or ""
            if ta.startswith("TA-"):
                out.append(ta)
            elif ta.startswith("<rollback"):
                return list(self.rollback_lineage.get(v, [])) + list(reversed(out))
            v = self.executor_parent[v]
        return list(reversed(out))

    def base_version(self, version: int | None = None) -> int:
        v = self.current_executor if version is None else version
        while self.executor_parent.get(v) is not None:
            if (self.executor_ta.get(v) or "").startswith("<rollback"):
                return self.rollback_base.get(v, v)
            v = self.executor_parent[v]
        return v

    def commit_rollback(self, E: ExecutorHarness, replayed: list[str], excluded: list[str]) -> int:
        base = self.base_version()
        v = self.commit_executor(E, None, reason=f"rollback:{','.join(excluded)}")
        self.executor_ta[v] = f"<rollback:{','.join(excluded)}>"
        self.rollback_lineage[v] = list(replayed)
        self.rollback_base[v] = base
        for x in excluded:
            if x in self.tas:
                self.tas[x].status = "rolled_back"
        return v

    # -- creators ------------------------------------------------------------
    def freeze_creator(self) -> None:
        self.creators[self.current_creator].frozen = True
        self.frozen_hash = content_hash(self._creator_behaviour(self.creator))

    def resume_creator(self) -> None:
        self.creators[self.current_creator].frozen = False
        self.frozen_hash = None

    @staticmethod
    def _creator_behaviour(C: CreatorHarness) -> dict:
        d = to_dict(C)
        d.pop("frozen", None)
        d.pop("metadata", None)
        for r in d["rules"]:   # statistics are external observations, not behaviour
            r.pop("stats", None)
        for dg in d["diagnostics"]:
            dg.pop("fires", None)
        for h in d["hots"]:
            h.pop("applications", None)
            h.pop("accepted", None)
        return d

    def assert_frozen_consistency(self) -> None:
        if self.frozen_hash is not None:
            if content_hash(self._creator_behaviour(self.creator)) != self.frozen_hash:
                raise FrozenCreatorError("frozen creator's behaviour-defining configuration changed")

    def commit_creator(self, C: CreatorHarness, hot_apps: list[HOTApplication]) -> int:
        if self.creator.frozen:
            raise FrozenCreatorError("cannot commit a new creator version while frozen")
        v = max(self.creators) + 1
        C = clone(C)
        C.version = v
        C.frozen = False
        self.creators[v] = C
        for h in hot_apps:
            h.creator_to = v
            h.status = "accepted"
        self.current_creator = v
        return v

    def update_creator_stats(self, C: CreatorHarness) -> None:
        """Statistics updates are observations: allowed even while frozen."""
        cur = self.creators[self.current_creator]
        byk = {r.key: r for r in C.rules}
        for r in cur.rules:
            if r.key in byk:
                r.stats = byk[r.key].stats

    # -- graph queries ---------------------------------------------------------
    def dependency_graph(self) -> nx.DiGraph:
        g = nx.DiGraph()
        for ta in self.tas.values():
            g.add_node(ta.id, rule=ta.rule_key, status=ta.status)
            for d in ta.dependencies:
                g.add_edge(d, ta.id)
        return g

    def dependents(self, ta_id: str) -> set[str]:
        g = self.dependency_graph()
        return set(nx.descendants(g, ta_id)) if ta_id in g else set()

    def rule_versions_in_executor(self, version: int | None = None) -> list[str]:
        return [self.tas[t].rule_key for t in self.lineage(version) if t in self.tas]

    # -- persistence -------------------------------------------------------------
    def save(self) -> None:
        if not self.run_dir:
            return
        d = Path(self.run_dir)
        (d / "models" / "executors").mkdir(parents=True, exist_ok=True)
        (d / "models" / "creators").mkdir(parents=True, exist_ok=True)
        for v, E in self.executors.items():
            (d / "models" / "executors" / f"E{v}.json").write_text(json.dumps(to_dict(E), indent=1))
        for v, C in self.creators.items():
            (d / "models" / "creators" / f"C{v}.json").write_text(json.dumps(to_dict(C), indent=1))
        (d / "provenance.json").write_text(json.dumps({
            "transformation_applications": [to_dict(t) for t in self.tas.values()],
            "rejected_applications": [to_dict(t) for t in self.rejected_tas],
            "hot_applications": [to_dict(h) for h in self.hot_apps],
            "executor_lineage": {v: {"parent": self.executor_parent[v], "ta": self.executor_ta[v]}
                                 for v in self.executors},
            "dependency_edges": list(self.dependency_graph().edges()),
        }, indent=1, default=str))
        (d / "decisions.json").write_text(json.dumps([to_dict(x) for x in self.decisions], indent=1, default=str))
        (d / "candidates.json").write_text(json.dumps([to_dict(x) for x in self.candidates], indent=1, default=str))
        (d / "timeline.json").write_text(json.dumps(self.timeline, indent=1, default=str))
        (d / "eval_history.json").write_text(json.dumps(self.eval_history, indent=1, default=str))
        with open(d / "evidence.jsonl", "w") as f:
            for ev in self.evidence:
                e = to_dict(ev)
                e.pop("trace", None)
                f.write(json.dumps(e, default=str) + "\n")


def load_creator(path: str | Path) -> CreatorHarness:
    return from_dict(CreatorHarness, json.loads(Path(path).read_text()))


def load_executor(path: str | Path) -> ExecutorHarness:
    return from_dict(ExecutorHarness, json.loads(Path(path).read_text()))


def rule_from_snapshot(d: dict) -> TransformationRule:
    return from_dict(TransformationRule, d)
