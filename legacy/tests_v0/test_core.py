import pytest

from mdrhe.benchmarks.synthetic import build_world, score, task_features
from mdrhe.llm import Budget, BudgetExhausted, parse_json
from mdrhe.metamodels.core import ConformanceError, clone, content_hash, from_dict, to_dict
from mdrhe.metamodels.creator import CreatorHarness, initial_creator
from mdrhe.metamodels.executor import (PORTFOLIO, Capability, ExecutorHarness, State, Transition,
                                       sequential_executor)
from mdrhe.metamodels.transformation import (Action, Condition, PatternElement, RuleStatus,
                                             TransformationRule)
from mdrhe.mock_llm import HeuristicMockLLM
from mdrhe.runtime.interpreter import run_executor
from mdrhe.transformations.conflicts import detect_conflicts
from mdrhe.transformations.engine import (apply_rule, applicable, check_rule, instantiate, match, replay,
                                          structural_hash)
from mdrhe.validation.structural import (assert_conformant, check_executor, check_postcondition, is_bounded,
                                         precedes)


def seed(name):
    return initial_creator().rule(name)


def test_roundtrip_serialisation():
    for f in PORTFOLIO.values():
        E = f()
        assert from_dict(ExecutorHarness, to_dict(E)) == E
    C = initial_creator()
    C2 = from_dict(CreatorHarness, to_dict(C))
    assert content_hash(C2) == content_hash(C)


def test_portfolio_conforms():
    for f in PORTFOLIO.values():
        assert check_executor(f()) == []


def test_structural_violations_detected():
    E = sequential_executor()
    E.workflow.transitions.append(Transition("GenerateAnswer", "Ghost"))
    assert any("DanglingTransition" in v for v in check_executor(E))
    E = sequential_executor()
    E.workflow.states[2].params["top_k"] = 99
    assert any("ParameterOutOfRange" in v for v in check_executor(E))
    E = sequential_executor()   # unbounded loop
    E.workflow.transitions.insert(3, Transition("GenerateAnswer", "GenerateQuery", "evidence_incomplete"))
    v = check_executor(E)
    assert "UnboundedCycle" in v and any("GuardTypeError" in x for x in v)
    E = sequential_executor()
    E.policy.require_verification = True
    assert "VerificationObligationViolated" in check_executor(E)
    with pytest.raises(ConformanceError):
        assert_conformant(E)


def _insert_decompose():
    return instantiate(seed("InsertWorkflowStep"), {"capability": "Decompose", "anchor": "QueryGeneration",
                                                    "position": "before"})


def test_instantiate_and_apply_decomposition():
    E = sequential_executor()
    r = _insert_decompose()
    assert r.kind == "specific" and check_rule(r) == []
    b = match(r, E)
    assert b == [{"anchor": "GenerateQuery"}]
    res = apply_rule(r, E, b[0], "TA-1")
    assert res.ok, res.violations
    E1 = res.model
    assert precedes(E1, Capability.DECOMPOSE, Capability.QUERY_GENERATION)
    assert E1.version == 1 and E1.state("DecomposeStep").introduced_by == "TA-1"
    # NAC: cannot insert a second Decompose
    assert match(r, E1) == []


def test_verification_loop_rule_and_postconditions():
    E = sequential_executor()
    ins = instantiate(seed("InsertWorkflowStep"), {"capability": "EvidenceVerification",
                                                   "anchor": "EvidenceRetrieval", "position": "after"})
    E1 = apply_rule(ins, E, match(ins, E)[0], "TA-1").model
    loop = instantiate(seed("AddConditionalTransition"), {"from_capability": "EvidenceVerification",
                                                          "to_capability": "QueryGeneration",
                                                          "guard": "evidence_incomplete and budget_available"})
    res = apply_rule(loop, E1, match(loop, E1)[0], "TA-2")
    assert res.ok, res.violations
    assert is_bounded(res.model)
    assert check_postcondition(res.model, "verification_before_delivery")
    assert res.dependencies == ["TA-1"]   # matched a state introduced by TA-1
    # an unbounded loop is rejected by the engine
    bad = instantiate(seed("AddConditionalTransition"), {"from_capability": "EvidenceVerification",
                                                         "to_capability": "QueryGeneration",
                                                         "guard": "budget_exhausted"})
    bad.postconditions = []
    r2 = apply_rule(bad, E1, match(bad, E1)[0], "TA-3")
    assert not r2.ok and "UnboundedCycle" in r2.violations


def test_invariants_and_slot_validation():
    tune = instantiate(seed("TuneParameter"), {"capability": "EvidenceRetrieval", "key": "top_k", "value": "7"})
    E = sequential_executor()
    res = apply_rule(tune, E, match(tune, E)[0], "TA-1")
    assert res.ok and res.model.state("RetrieveDocuments").params["top_k"] == 7
    from mdrhe.transformations.engine import TransformationError
    with pytest.raises(TransformationError):
        instantiate(seed("InsertWorkflowStep"), {"capability": "Teleport", "anchor": "QueryGeneration",
                                                 "position": "before"})
    pol = TransformationRule("X", "RaiseBudget", actions=[Action("set_policy", None, {"key": "max_search_calls", "value": 99})])
    res = apply_rule(pol, E, {}, "TA-2")
    assert not res.ok and "InvariantViolated: budget_preserved" in res.violations


def test_guards_on_task_context():
    r = _insert_decompose()
    r.guards = [Condition("task.multi_constraint", "==", True)]
    r.status = RuleStatus.VALIDATED
    E = sequential_executor()
    assert applicable(r, E, {"task.multi_constraint": True})
    assert not applicable(r, E, {"task.multi_constraint": False})


def test_replay_counterfactual():
    E0 = sequential_executor()
    r1 = _insert_decompose()
    E1 = apply_rule(r1, E0, match(r1, E0)[0], "TA-1").model
    r2 = instantiate(seed("TuneParameter"), {"capability": "EvidenceRetrieval", "key": "top_k", "value": 6})
    E2 = apply_rule(r2, E1, match(r2, E1)[0], "TA-2").model
    full, skipped = replay(E0, [r1, r2], ["TA-1", "TA-2"])
    assert structural_hash(full) == structural_hash(E2) and not skipped
    without1, _ = replay(E0, [r2], ["TA-2"])
    assert not without1.has_capability(Capability.DECOMPOSE)
    assert without1.state("RetrieveDocuments").params["top_k"] == 6


def test_conflict_detection():
    rem = instantiate(seed("RemoveWorkflowStep"), {"capability": "EvidenceVerification"})
    rem.status = RuleStatus.VALIDATED
    loop = instantiate(seed("AddConditionalTransition"), {"from_capability": "EvidenceVerification",
                                                          "to_capability": "QueryGeneration",
                                                          "guard": "evidence_incomplete and budget_available"})
    loop.status = RuleStatus.VALIDATED
    kinds = {c.kind for c in detect_conflicts([rem, loop])}
    assert "delete-use" in kinds


def test_benchmark_and_scoring():
    w = build_world("evo", 0)
    assert {t.type for t in w.tasks} == {"single_fact", "multi_constraint", "enumeration"}
    assert set(build_world("dev", 0).institutes).isdisjoint(w.institutes)
    t = next(x for x in w.tasks if x.type == "enumeration")
    assert score(t, t.answer)["score"] == 1.0 and score(t, t.answer[:1])["score"] < 1.0
    m = next(x for x in w.tasks if x.type == "multi_constraint")
    assert score(m, m.answer)["score"] == 1.0
    assert score(m, f"{m.answer} or {[i for i in w.institutes if i != m.answer][0]}")["score"] == 0.0
    assert task_features(m.question)["inferred_type"] == "multi_constraint"
    assert task_features(t.question)["inferred_type"] == "enumeration"


def test_budget_enforced_before_call():
    b = Budget(total=0.3)
    llm = HeuristicMockLLM(budget=b)
    with pytest.raises(BudgetExhausted):
        llm.json("ROLE: Decompose", "Question: x")


def test_interpreter_runs_and_traces():
    w = build_world("evo", 0)
    llm = HeuristicMockLLM()
    r = run_executor(sequential_executor(), w.tasks[0], w, llm)
    assert r.status == "answered" and r.ctx.search_calls == 1
    assert [t["capability"] for t in r.ctx.trace][:2] == ["Intake", "QueryGeneration"]


def test_parse_json_tolerant():
    assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_json('Sure: {"a": [1, 2]} done') == {"a": [1, 2]}


def test_llm_rule_repair_dialects():
    """Repairs for the dialect errors observed with qwen2.5:7b in smoke runs."""
    from mdrhe.transformations.higher_order import _parse_rule
    E = sequential_executor()
    d = {"name": "Loop", "pattern": [{"var": "v0", "capability": "verify_evidence", "negative": True},
                                      {"var": "RetrieveDocuments"}],
         "guards": [{"feature": "task.enumeration", "op": "=", "value": True}],
         "actions": [{"op": "insert_after", "target": "RetrieveDocuments",
                      "args": {"name": "V", "capability": "EvidenceVerification", "bind": "v"}},
                     {"op": "add_transition", "target": "v",
                      "args": {"to": "GenerateQuery", "guard": "evidence_incomplete and budget_available"}}],
         "postconditions": ["precedes:RetrieveDocuments:EvidenceVerification", "max_subquestions=6"]}
    r = _parse_rule(d, "Rx", ["F"], "test", E)
    assert check_rule(r) == [], check_rule(r)
    assert r.guards[0].op == "=="
    assert r.postconditions == ["precedes:EvidenceRetrieval:EvidenceVerification"]
    res = apply_rule(r, E, match(r, E)[0], "TA")
    assert res.ok, res.violations
