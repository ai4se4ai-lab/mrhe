import importlib.util
import json

import pytest

from mdrhe.benchmarks.synthetic import build_world
from mdrhe.controller.mapek import Action, ControllerConfig, ControllerMemory, plan
from mdrhe.evaluation.creator_eval import creator_capability
from mdrhe.experiments.runner import Runner, make_config
from mdrhe.llm import Budget
from mdrhe.metamodels.core import clone
from mdrhe.metamodels.creator import initial_creator
from mdrhe.metamodels.executor import PORTFOLIO, sequential_executor
from mdrhe.metamodels.provenance import TransformationApplication
from mdrhe.metamodels.runtime import EvolutionState
from mdrhe.metamodels.transformation import RuleStatus
from mdrhe.mock_llm import HeuristicMockLLM
from mdrhe.provenance.store import FrozenCreatorError, KnowledgeRepository, ProvenanceError
from mdrhe.runtime.interpreter import run_executor
from mdrhe.transformations.higher_order import HOTContext, compose, evolve_creator, hot_refine_guard
from mdrhe.validation.creator_validation import build_cases, preservation


def run(baseline, tmp_path, **kw):
    cfg = make_config(baseline, steps=kw.pop("steps", 8), task_change_step=kw.pop("change", 4), **kw)
    r = Runner(cfg, HeuristicMockLLM(budget=Budget()), tmp_path / baseline, log=lambda *_: None)
    return r, r.run()


def test_mdrhe_end_to_end_with_mock(tmp_path):
    r, res = run("B9", tmp_path)
    K = r.K
    assert res["test"]["final"]["score"] > res["test"]["E0"]["score"]
    # provenance completeness: every non-base executor version has a TA or an explicit rollback record
    for v in K.executors:
        if v != 0:
            assert K.executor_ta[v]
    for ta in K.tas.values():
        assert ta.status in ("validated", "rolled_back") and ta.rule_snapshot
    # recursive improvement artefacts: reusable rules learned through HOTs
    assert any(r_.kind == "specific" and r_.origin.startswith("hot:Reify") for r_ in K.creator.rules)
    assert (tmp_path / "B9" / "provenance.json").exists()
    assert json.loads((tmp_path / "B9" / "summary.json").read_text())["final_creator"] >= 1


@pytest.mark.parametrize("b", ["B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8"])
def test_all_baselines_run(tmp_path, b):
    _, res = run(b, tmp_path, steps=4, change=2)
    assert "test" in res


def test_frozen_creator_consistency():
    K = KnowledgeRepository()
    K.init(initial_creator(), sequential_executor())
    K.freeze_creator()
    with pytest.raises(FrozenCreatorError):
        K.commit_creator(clone(K.creator), [])
    K.creator.rules[0].stats.accepted += 5      # statistics are observations: allowed
    K.assert_frozen_consistency()
    K.creator.rules[0].status = RuleStatus.DEPRECATED   # behaviour change: detected
    with pytest.raises(FrozenCreatorError):
        K.assert_frozen_consistency()


def test_provenance_required_for_commit():
    K = KnowledgeRepository()
    K.init(initial_creator(), sequential_executor())
    with pytest.raises(ProvenanceError):
        K.commit_executor(sequential_executor(), None)


def test_controller_policy_freeze_resume():
    cfg, mem = ControllerConfig(), ControllerMemory()
    base = dict(step=5, creator_version=2, executor_version=3, window_score=0.7, window_score_by_type={},
                best_validated_by_type={}, recent_executor_gain=0.05, remaining_budget=0.8, evidence_confidence=1.0,
                unresolved_failures=["X"])
    st = EvolutionState(creator_frozen=False, rule_coverage=0.9, failure_novelty=0.0, unresolved_streak=0,
                        creator_stall=1, **base)
    assert plan(st, mem, cfg)[0] == Action.FREEZE_CREATOR
    st = EvolutionState(creator_frozen=True, rule_coverage=0.9, failure_novelty=0.0, unresolved_streak=0,
                        creator_stall=0, **base)
    assert plan(st, mem, cfg)[0] == Action.EVOLVE_EXECUTOR
    st = EvolutionState(creator_frozen=True, rule_coverage=0.0, failure_novelty=1.0, unresolved_streak=3,
                        creator_stall=0, **base)
    assert plan(st, mem, cfg)[0] == Action.RESUME_CREATOR
    st = EvolutionState(creator_frozen=True, rule_coverage=0.9, failure_novelty=0.0, unresolved_streak=0,
                        creator_stall=0, regression_types=["single_fact"], **base)
    assert plan(st, mem, cfg)[0] == Action.ROLLBACK
    st = EvolutionState(creator_frozen=False, rule_coverage=0.9, failure_novelty=0.0, unresolved_streak=0,
                        creator_stall=0, pending_knowledge=2, **base)
    assert plan(st, mem, cfg)[0] == Action.CO_EVOLVE
    st = EvolutionState(creator_frozen=False, rule_coverage=0.9, failure_novelty=0.0, unresolved_streak=0,
                        creator_stall=0, **{**base, "remaining_budget": 0.01})
    assert plan(st, mem, cfg)[0] == Action.SUSPEND


def test_hot_refine_guard_and_regression_suite(tmp_path):
    r, _ = run("B9", tmp_path)
    C = clone(r.K.creator)
    rule = next(x for x in C.rules if x.kind == "specific" and x.status == RuleStatus.VALIDATED)
    rule.stats.no_gain = [{"task.inferred_type": "single_fact", "task.enumeration": False,
                           "task.multi_constraint": False}] * 2
    for h in rule.stats.helped:
        h.setdefault("task.multi_constraint", True)
    hc = HOTContext(r.K, r.K.executor, None, [], 99)
    cands = hot_refine_guard(C, hc)
    assert cands, "RefineGuard should find a distinguishing feature"
    new = cands[0].creator
    assert any(x.parent == rule.key and len(x.guards) > len(rule.guards) for x in new.rules)
    cases = build_cases(r.K)
    p_old, _ = preservation(r.K.creator, cases)
    p0, _ = preservation(initial_creator(), cases)
    assert p_old >= p0


def test_compose_rules():
    from mdrhe.transformations.engine import apply_rule, instantiate, match
    C = initial_creator()
    a = instantiate(C.rule("InsertWorkflowStep"), {"capability": "EvidenceVerification", "anchor": "EvidenceRetrieval",
                                                   "position": "after"})
    b = instantiate(C.rule("AddConditionalTransition"), {"from_capability": "EvidenceVerification",
                                                         "to_capability": "QueryGeneration",
                                                         "guard": "evidence_incomplete and budget_available"})
    comp = compose(a, b)
    assert comp is not None
    E = sequential_executor()
    res = apply_rule(comp, E, match(comp, E)[0], "TA-c")
    assert res.ok, res.violations
    assert any(t.guard.startswith("evidence_incomplete") for t in res.model.workflow.transitions)


def test_creator_capability_phi(tmp_path):
    r, _ = run("B9", tmp_path)
    creators = {0: r.K.creators[0], max(r.K.creators): r.K.creator}
    res = creator_capability(creators, HeuristicMockLLM(), portfolio=["plan_parallel", "direct_rag"], rounds=2,
                             per_type=2, log=lambda *_: None)
    assert len(res["rows"]) == 2 and res["rows"][1]["delta"] is not None


@pytest.mark.skipif(importlib.util.find_spec("langgraph") is None, reason="langgraph not installed")
def test_codegen_langgraph_equivalence(tmp_path):
    import importlib.util as iu
    from mdrhe.runtime.codegen import generate_langgraph
    from mdrhe.runtime.nodes import Env
    from mdrhe.transformations.engine import apply_rule, instantiate, match
    C = initial_creator()
    E = sequential_executor()
    for slots, name in (({"capability": "EvidenceVerification", "anchor": "EvidenceRetrieval", "position": "after"},
                         "InsertWorkflowStep"),
                        ({"from_capability": "EvidenceVerification", "to_capability": "QueryGeneration",
                          "guard": "evidence_incomplete and budget_available"}, "AddConditionalTransition")):
        rr = instantiate(C.rule(name), slots)
        E = apply_rule(rr, E, match(rr, E)[0], "TA").model
    code = generate_langgraph(E)
    p = tmp_path / "gen_harness.py"
    p.write_text(code)
    spec = iu.spec_from_file_location("gen_harness", p)
    mod = iu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    w = build_world("evo", 0)
    for task in w.tasks[::4]:
        llm = HeuristicMockLLM()
        ref = run_executor(E, task, w, llm)
        env = Env(HeuristicMockLLM(), lambda q, k: w.index.search(q, k), w.docs)
        ctx = mod.run(task.question, env)
        assert ctx.answer == ref.answer
        assert [t["state"] for t in ctx.trace] == [t["state"] for t in ref.ctx.trace]


def test_ecore_export(tmp_path):
    pytest.importorskip("pyecore")
    from mdrhe.metamodels.ecore_export import export_all
    paths = export_all(tmp_path)
    assert all(p.exists() and "EClass" in p.read_text() for p in paths)
