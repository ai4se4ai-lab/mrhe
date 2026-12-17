"""Creator preservation testing (Step 10.9).

A preservation test records a transformation capability the creator has demonstrated: the
source executor, the context (failure types, task type) and the structural signature of the
accepted target executor.  Creator C passes the test if one of its usable specific rules
reproduces the recorded change in that context (up to state renaming).  The check is
deterministic and needs neither the LLM nor task executions.

    Accept(C') = (C' |= MM_C)  and  Pass(C', S) >= Pass(C, S)
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ..executor.metamodel import Executor
from ..model import from_dict, to_dict
from ..transform.rules import ApplyError, Context, apply_rule, find_matches
from .model import Creator


@dataclass
class PreservationTest:
    id: str
    ta_id: str
    source: dict
    failure_types: list[str]
    task_type: str | None
    expected: str                    # name-insensitive signature of the accepted target
    active: bool = True


@dataclass
class PreservationSuite:
    tests: list[PreservationTest] = field(default_factory=list)

    def add(self, ta_id: str, source: Executor, target: Executor, failure_types, task_type) -> None:
        if any(t.ta_id == ta_id for t in self.tests):
            return
        self.tests.append(PreservationTest(f"P{len(self.tests) + 1}", ta_id, to_dict(source), list(failure_types),
                                           task_type, target.signature()))

    def retire(self, ta_ids: set[str]) -> list[str]:
        out = []
        for t in self.tests:
            if t.ta_id in ta_ids and t.active:
                t.active = False
                out.append(t.id)
        return out

    def active(self) -> list[PreservationTest]:
        return [t for t in self.tests if t.active]


def passes(c: Creator, test: PreservationTest) -> bool:
    src = from_dict(Executor, test.source)
    ctx = Context(set(test.failure_types), test.task_type)
    for r in c.usable():
        if test.failure_types and not (set(r.failure_types) & set(test.failure_types)):
            continue
        for m in find_matches(r, src, ctx):
            try:
                out, _ = apply_rule(r, src, m)
            except (ApplyError, KeyError):
                continue
            if out.signature() == test.expected:
                return True
    return False


def pass_set(c: Creator, suite: PreservationSuite) -> set[str]:
    return {t.id for t in suite.active() if passes(c, t)}
