"""Unit tests of the MD-RHE building blocks (no LLM, no GPU)."""
import copy

import pytest

from mdrhe.creator.hots import _concat, compose
from mdrhe.creator.model import Creator, Knowledge, check_creator
from mdrhe.creator.preservation import PreservationSuite, pass_set
from mdrhe.evolution.contract import ContractParams, accept, sign_test_p
from mdrhe.evolution.controller import Controller, EvolutionState
from mdrhe.evolution.evaluation import Evaluation, TaskRecord
from mdrhe.evolution.provenance import Provenance
from mdrhe.executor import guards
from mdrhe.executor.conformance import check
from mdrhe.executor.metamodel import PORTFOLIO, Transition, running_example_e0
from mdrhe.model import to_dict
from mdrhe.transform.rules import Context, bind, find_matches, generic_by_id, model_hash, transform

G = generic_by_id()


def rule(gid, b, rid="R", ft="WrongFileLocalization"):
    return bind(G[gid], b, rid, [ft])


ANALYSIS = ("G_InsertBefore", {"target": "FileLocalization", "cap": "IssueAnalysis", "params": {}, "instruction": ""})
LOOP = ("G_AddRepairLoop", {"level": "tests", "retries": 2})
REPRO = ("G_InsertBefore", {"target": "PatchGeneration", "cap": "ReproductionTest", "params": {}, "instruction": ""})


# --------------------------------------------------------------------------- guards
def test_guard_language():
    v = {"patch_invalid": True, "retries_left": False}.get
    assert guards.evaluate("patch_invalid and not retries_left", v)
    assert not guards.evaluate("patch_invalid and retries_left", v)
    assert guards.atoms("(patch_invalid or patch_empty) and retries_left") == {"patch_invalid", "patch_empty", "retries_left"}
    with pytest.raises(Exception):
        guards.parse("patch_invalid and")


# ---------------------------------------------------------------------- conformance
@pytest.mark.parametrize("name", sorted(PORTFOLIO))
def test_portfolio_conforms(name):
    assert check(PORTFOLIO[name]()).ok


def test_c4_missing_input_detected():
    e = running_example_e0()
    e.states = [s for s in e.states if s.id != "ReadContext"]
    e.transitions = [t for t in e.transitions if "ReadContext" not in (t.source, t.target)]
    e.transitions.append(Transition("PickFile", "WritePatch"))
    rep = check(e)
    assert "C4" in rep.failed()


def test_c5_unbounded_loop_rejected():
    e = running_example_e0()
    e.transitions.append(Transition("WritePatch", "Search", guard="patch_empty", priority=0))
    assert "C5" in check(e).failed()


def test_c2_two_defaults_rejected():
    e = running_example_e0()
    e.transitions.append(Transition("Search", "ReadContext"))
    assert "C2" in check(e).failed()


# ---------------------------------------------------------------------- transformations
def test_insert_analysis_running_example():
    e0 = running_example_e0()
    r = rule(*ANALYSIS)
    tr = transform(r, e0, Context({"WrongFileLocalization"}, "datelib"), "TA1")
    assert tr is not None
    e1, ta = tr
    assert check(e1).ok
    assert e1.has_cap("IssueAnalysis") and ta.created and "PickFile" in ta.used
    assert transform(r, e1, None, "TA2") is None            # NAC: already present
    assert model_hash(e0) != model_hash(e1)


def test_repair_loop_is_bounded_and_conforms():
    e1, _ = transform(rule(*LOOP, ft="IncorrectFix"), running_example_e0(), None, "TA1")
    rep = check(e1)
    assert rep.ok, rep.summary()
    loop = [t for t in e1.transitions if t.consumes]
    assert len(loop) == 1 and "retries_left" in loop[0].guard


def test_guard_restricts_failure_type():
    r = rule(*ANALYSIS)
    r.guard = {"failure_types": ["WrongFileLocalization"]}
    assert not find_matches(r, running_example_e0(), Context({"IncorrectFix"}, None))
    assert find_matches(r, running_example_e0(), Context({"WrongFileLocalization"}, None))


def test_concat_unifies_same_capability_nodes():
    parts = [rule(*LOOP, "a", "IncorrectFix"), rule(*REPRO, "b", "IncorrectFix")]
    from mdrhe.creator.hots import _rename_vars
    parts = [_rename_vars(p, f"_{i}") for i, p in enumerate(parts)]
    d = _concat(parts)
    assert len(d["pattern"]) == 1
    from mdrhe.transform.rules import Rule
    comp = Rule("RC", "loop+repro", "composite", **d, failure_types=["IncorrectFix"])
    tr = transform(comp, running_example_e0(), None, "TA1")
    assert tr is not None and check(tr[0]).ok
    assert tr[0].has_cap("ReproductionTest") and tr[0].has_cap("PatchValidation")


# ---------------------------------------------------------------------- contract
def _ev(resolved: dict[str, bool], tokens=1000, calls=4) -> Evaluation:
    recs = {k: TaskRecord(k, "datelib", "SL", v, 1.0 if v else 0.0, True, True, "", calls, tokens, 5, {}, [])
            for k, v in resolved.items()}
    return Evaluation("m", recs)


def test_contract_accepts_paired_improvement():
    ids = [f"t{i}" for i in range(10)]
    base = _ev({i: k < 3 for k, i in enumerate(ids)})
    cand = _ev({i: k < 6 for k, i in enumerate(ids)})
    d = accept(base, cand, ContractParams(), base_target=base.subset(ids[3:6]), cand_target=cand.subset(ids[3:6]))
    assert d.accepted and d.wins == 3 and d.losses == 0


def test_contract_rejects_regression_and_cost():
    ids = [f"t{i}" for i in range(10)]
    base = _ev({i: k < 5 for k, i in enumerate(ids)})
    worse = _ev({i: 2 <= k < 8 for k, i in enumerate(ids)})       # +1 net but 2 losses
    assert not accept(base, worse, ContractParams()).accepted
    costly = _ev({i: k < 7 for k, i in enumerate(ids)}, tokens=100000)
    assert not accept(base, costly, ContractParams()).conditions["B4"]


def test_contract_stratum_granularity():
    """One lost task in a 3-task stratum is tolerated; two are a regression."""
    ids = [f"t{i}" for i in range(20)]
    repo = {i: ("small" if k < 3 else "big") for k, i in enumerate(ids)}

    def ev(res):
        e = _ev(res)
        for k, r in e.records.items():
            r.repo = repo[k]
        return e
    base = ev({i: k in (0, 1, 2, 3, 4) for k, i in enumerate(ids)})
    one = ev({i: k in (1, 2, 3, 4, 5, 6, 7) for k, i in enumerate(ids)})          # loses t0, wins t5-t7
    two = ev({i: k in (2, 3, 4, 5, 6, 7, 8) for k, i in enumerate(ids)})          # loses t0, t1 (same stratum)
    tgt = ids[5:8]
    d1 = accept(base, one, ContractParams(), base_target=base.subset(tgt), cand_target=one.subset(tgt))
    d2 = accept(base, two, ContractParams(), base_target=base.subset(tgt), cand_target=two.subset(tgt))
    assert d1.accepted, d1.reason
    assert not d2.conditions["B3"]


def test_sign_test():
    assert sign_test_p(6, 0) < 0.05
    assert sign_test_p(1, 1) > 0.5


# ---------------------------------------------------------------------- provenance
def test_provenance_closure_and_replay():
    prov = Provenance(initial=to_dict(running_example_e0()))
    e = running_example_e0()
    tas = []
    for i, (gid, b) in enumerate([ANALYSIS, LOOP, REPRO]):
        e, ta = transform(rule(gid, b, f"R{i}"), e, None, f"TA{i + 1}", step=i)
        prov.record(ta)
        prov.accept(ta.id)
        tas.append(ta)
    final = model_hash(e)
    # removing the analysis insertion keeps the independent loop and reproduction test
    ecf, replayed, omitted = prov.replay(prov.closure("TA1"))
    assert "TA1" in omitted and set(replayed) >= {"TA2", "TA3"}
    assert not ecf.has_cap("IssueAnalysis") and ecf.has_cap("ReproductionTest") and check(ecf).ok
    assert model_hash(prov.replay(set())[0]) == final


# ---------------------------------------------------------------------- creator
def test_creator_conformance_and_preservation():
    c = Creator()
    assert check_creator(c) == []
    r = rule(*ANALYSIS, rid="R1")
    c.specific.append(r)
    suite = PreservationSuite()
    e1, ta = transform(r, running_example_e0(), Context({"WrongFileLocalization"}, None), "TA1")
    suite.add("TA1", running_example_e0(), e1, ["WrongFileLocalization"], None)
    assert pass_set(c, suite) == {"P1"}
    c2 = copy.deepcopy(c)
    c2.specific[0].status = "deprecated"
    assert pass_set(c2, suite) == set()                    # a HOT that loses this capability is refused
    c3 = copy.deepcopy(c)
    c3.delta_c = -0.5
    assert check_creator(c3)                               # non-weakening of the contract


# ---------------------------------------------------------------------- controller
def test_controller_priorities():
    ctl = Controller()
    base = dict(q=0.4, kappa=0.0, nu=1.0, u=0, z=0, rg={}, p=0, b=1.0, frozen=False, failures=5,
                new_task_type=True, runs=6, rollback_tried=False)
    assert ctl.plan(EvolutionState(**{**base, "b": 0.01}))[0] == "Suspend"
    assert ctl.plan(EvolutionState(**{**base, "rg": {"datelib": 0.2}}))[0] == "Rollback"
    assert ctl.plan(EvolutionState(**base))[0] == "CoEvolve"
    assert ctl.plan(EvolutionState(**{**base, "nu": 0.0, "kappa": 1.0, "z": 3}))[0] == "Freeze"
    assert ctl.plan(EvolutionState(**{**base, "q": 1.0, "failures": 0}))[0] in ("Freeze", "EvolveExecutor")
