"""Lifelong creator evolution (ACE): generator, splits, measurement, controller and the round loop."""
import json

import pytest

from mdrhe.domains.repairbench import RepairBench
from mdrhe.evolution import creator_controller as cc
from mdrhe.evolution.lifelong import Archive, LifelongRun
from mdrhe.evolution.phi import load_snapshot, measure
from mdrhe.executor.conformance import check
from mdrhe.executor.generator import FAMILIES, SPECS, family_of, generated, portfolio, stream
from mdrhe.llm import Budget
from mdrhe.sim_llm import SimLLM
from mdrhe.splits import make_crossfit_splits, make_round_splits

LIBS = ["datelib", "ledger", "textkit"]


@pytest.fixture(scope="module")
def dom():
    return RepairBench()


def test_generated_portfolio_is_valid_and_disjoint():
    assert len(SPECS) == 35
    sigs = set()
    for name in SPECS:
        e = generated(name)
        assert check(e).ok, name
        sigs.add(e.signature())
        assert not e.has_cap("ElementLocalization")
    assert len(sigs) == 35
    for fam in FAMILIES:
        assert len(portfolio("evo", (fam,))) == 3
        assert len(portfolio("dec", (fam,))) == (0 if fam == "D" else 2)
        assert len(portfolio("eval", (fam,))) == 2


def test_streams():
    assert len(set(stream("mixed", 3, 15))) == 15          # 15 evolution executors, no repeat within 15 rounds
    rec = stream("recurring", 0, 12)
    assert [family_of(x) for x in rec] == list("AABBCCAADDBB")
    assert len(set(rec)) == 10                      # a recurring family brings its unused variant (3 per family)
    assert [family_of(x) for x in stream("shift", 0, 15)] == [f for f in "ABCDE" for _ in range(3)]
    assert stream("mixed", 1, 15) == stream("mixed", 1, 15)


def test_crossfit_scores_every_task_once(dom):
    fams = ["intervals", "graphkit"]
    seen = []
    for f in (0, 1):
        s = make_crossfit_splits(dom.tasks(), fams, 4, f)
        ids = {t.id for t in s.test}
        assert not ids & {t.id for t in s.evo + s.dev}
        seen += list(ids)
    assert sorted(seen) == sorted(t.id for t in dom.tasks() if t.repo in fams)


def test_round_splits_rotate_and_cover_libraries(dom):
    a = make_round_splits(dom.tasks(), LIBS, 0, 0)
    b = make_round_splits(dom.tasks(), LIBS, 0, 6)
    assert {t.repo for t in a.evo[:6]} == set(LIBS)
    assert [t.id for t in a.evo] != [t.id for t in b.evo]
    assert {t.id for t in a.dev} == {t.id for t in b.dev}


def test_measure_budgets(dom):
    from mdrhe.creator.model import Creator, Knowledge
    llm = SimLLM(tasks=dom.tasks(), budget=Budget())
    s = make_crossfit_splits(dom.tasks(), ["intervals"], 0, 0)
    r = measure(Creator(), Knowledge(), dom, llm, [s], ["A6", "direct"], steps=2, budgets=(1, 2), workers=4)
    assert set(r["phi"]) == {1, 2}
    for e in r["per_executor"].values():
        assert e["n"] == len(s.test)
        assert set(e["resolved"]) == {1, 2}


def test_creator_contract():
    p = cc.ControllerParams()
    act = {"a": {"gain": 0.1}, "b": {"gain": 0.2}}
    ok, ev = cc.creator_contract({"a": {"gain": 0.2}, "b": {"gain": 0.2}}, act, None, 20, p)
    assert ok and ev["W2"] and ev["W3"]
    ok, ev = cc.creator_contract({"a": {"gain": 0.4}, "b": {"gain": 0.05}}, act, None, 20, p)
    assert not ok and ev["W2"] and not ev["W3"]          # loses three tasks on b
    w = cc.softmax_weights({"a": 1.0, "b": 0.2}, 0.1)
    assert w["a"] > 0.99


def _run(dom, tmp_path, policy, rounds, **kw):
    llm = SimLLM(tasks=dom.tasks(), budget=Budget())
    llm.model = "sim"
    run = LifelongRun(policy, dom, llm, 0, tmp_path / policy, "recurring", rounds, round_steps=2, dec_steps=1,
                      workers=4, checkpoints=(0, rounds), dec_cache=tmp_path / "dec", libraries=LIBS,
                      log=lambda *a: None, **kw)
    return run, run.run()


@pytest.mark.parametrize("policy", ["P0", "P1", "P2", "P4", "P5"])
def test_lifelong_policies(dom, tmp_path, policy):
    run, a = _run(dom, tmp_path, policy, 3)
    assert len(a.decisions) == 3 and a.round_done == 2
    assert a.versions[a.active].eligible
    for d in a.decisions:
        assert d["op"] in ("retain", "forward", "rollback", "reactivate")
        assert d["family"] == family_of(d["executor"])
        if d["op"] == "forward":
            assert d["active_after"] == d["child"]
    if policy == "P0":
        assert a.active == "V0" and all(d["child"] is None for d in a.decisions)
    if policy == "P1":
        assert all(d["op"] == "forward" for d in a.decisions if d["child"])
    snaps = [json.loads(x) for x in (tmp_path / policy / "snapshots.jsonl").read_text().splitlines()]
    assert [s["round"] for s in snaps] == [0, 3]
    c, kn = load_snapshot(snaps[-1]["path"])
    assert c is not None


def test_lifelong_resume(dom, tmp_path):
    _run(dom, tmp_path, "P1", 2)
    run, a = _run(dom, tmp_path, "P1", 4)
    assert [d["round"] for d in a.decisions] == [0, 1, 2, 3]
    assert Archive.from_json((tmp_path / "P1" / "archive.json").read_text()).round_done == 3


def test_ta_ids_are_namespaced_per_round(dom, tmp_path):
    run, a = _run(dom, tmp_path, "P1", 2)
    for v in a.versions.values():
        c, _, suite = run._load_version(v.id)
        for t in suite.tests:
            assert t.ta_id.startswith("R")


def test_extension_libraries_are_opt_in():
    base = RepairBench().tasks()
    ext = RepairBench(extended=True).tasks()
    assert len(base) == 150
    new = {t.repo for t in ext} - {t.repo for t in base}
    assert new == {"gradebook", "shipcalc", "exprcalc"}
    assert sum(t.repo in new for t in ext) == 48
    assert sum(t.repo in new and t.oracle["distance"] == "distant" for t in ext) >= 30
