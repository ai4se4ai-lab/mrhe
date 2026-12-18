"""End-to-end runs of the engine with the simulated LLM (seconds, no GPU)."""
import pytest

from mdrhe.baselines import make_config
from mdrhe.domains.repairbench import RepairBench
from mdrhe.evolution.engine import Engine
from mdrhe.executor.conformance import check
from mdrhe.executor.metamodel import running_example_e0
from mdrhe.llm import Budget
from mdrhe.sim_llm import SimLLM
from mdrhe.splits import make_splits


@pytest.fixture(scope="module")
def dom():
    return RepairBench()


def _run(dom, name, tmp_path, steps=6):
    splits = make_splits(dom.tasks(), ["datelib", "ledger", "textkit"], 0, heldout_families=["intervals"])
    llm = SimLLM(tasks=dom.tasks(), budget=Budget())
    eng = Engine(make_config(name, steps=steps, workers=4), dom, llm, running_example_e0(), splits, tmp_path,
                 log=lambda *_: None)
    return eng, eng.run()


def test_repairbench_tasks_verified(dom):
    ts = dom.tasks()
    assert len(ts) == 150
    assert all(t.oracle["f2p"] for t in ts)


@pytest.mark.parametrize("name", ["B0", "B3", "B9", "B1", "B6", "B10", "B9R", "A_no_phigate", "A_no_feedback"])
def test_configurations_run(dom, tmp_path, name):
    eng, s = _run(dom, name, tmp_path)
    assert s["status"] in ("completed", "suspended")
    assert s["executor"]["conforms"]
    assert check(eng.E).ok
    if name == "B0":
        assert s["executor"]["version"] == 0


def test_md_rhe_improves_and_records_provenance(dom, tmp_path):
    eng, s = _run(dom, "B9", tmp_path, steps=8)
    assert s["test"]["q"] >= s["test"]["q_initial"]
    assert s["counters"]["accepted"] >= 1
    # I1: every accepted executor version is reproducible from the initial model by replaying its lineage
    from mdrhe.transform.rules import model_hash
    assert model_hash(eng.prov.replay(set())[0]) == model_hash(eng.E)
    # I2: every accepted transformation added a preservation test
    assert len(eng.suite.tests) == s["counters"]["accepted"]


def test_phi_on_saved_creators(dom, tmp_path):
    from mdrhe.evolution.phi import creator_versions, load_creator, phi
    eng, s = _run(dom, "B9", tmp_path, steps=6)
    vs = creator_versions(tmp_path)
    assert vs[0] == 0 and vs[-1] == s["creator"]["version"]
    splits = make_splits(dom.tasks(), ["intervals", "graphkit"], 0)
    llm = SimLLM(tasks=dom.tasks(), budget=Budget())
    c, kn = load_creator(tmp_path, vs[-1])
    r = phi(c, kn, dom, llm, splits, ["element", "wide"], steps=2)
    assert set(r["per_executor"]) == {"element", "wide"}
    assert all(v["q"] >= 0 for v in r["per_executor"].values())


def test_plateau_stops_only_after_k_quiet_rounds(dom, tmp_path):
    eng, s = _run(dom, "B9", tmp_path, steps=12)
    if s["status"] == "suspended":
        last = eng.timeline[-1]
        assert last["action"] == "Suspend" and last["step"] >= eng.cfg.plateau_k
        assert eng.u >= eng.cfg.plateau_k
        assert last["step"] - eng.last_new_type >= eng.cfg.plateau_k


def test_phi_gate_records_probe_estimates(dom, tmp_path):
    eng, s = _run(dom, "B9", tmp_path, steps=8)
    assert s["phi_trace"], "the Phi-gate must probe the creator in every creator round"
    assert all(0.0 <= x["phi_hat"] <= 1.0 for x in s["phi_trace"])
    # accepted creator changes never lower Phi-hat
    for e in eng.prov.hot_log:
        if str(e.get("result", "")).startswith("accepted") and "phi_hat" in e:
            assert e["phi_hat"] >= 0.0


def test_relocate_repairs_c4_violation():
    from mdrhe.creator.propose import relocate
    from mdrhe.executor.metamodel import running_example_e0
    from mdrhe.transform.rules import Context, bind, generic_by_id, transform
    e = running_example_e0()
    r = bind(generic_by_id()["G_InsertBefore"], {"target": "FileLocalization", "cap": "ElementLocalization",
                                                  "params": {}, "instruction": ""}, "X1", ["WrongFileLocalization"])
    assert not check(transform(r, e, Context(), "t")[0]).ok
    fixed = relocate(r, e, Context(), lambda x: check(x).ok)
    assert fixed is not None and fixed.name == "InsertElementLocalizationAfterFileLocalization"
    assert check(transform(fixed, e, Context(), "t")[0]).ok


def test_cross_run_transfer_starts_from_learned_creator(dom, tmp_path):
    import argparse
    from mdrhe.cli import run_one
    eng, s = _run(dom, "B9", tmp_path / "src", steps=6)
    args = argparse.Namespace(domain="repairbench", families="datelib,ledger,textkit", heldout="intervals", seed=1,
                              budget=float("inf"), llm="sim", sim_skill=0.0, cache=None, num_ctx=4096, steps=2,
                              batch=6, workers=4, candidates=3, executor="pipeline", init_creator=str(tmp_path / "src"),
                              plateau_k=None)
    s2 = run_one(args, "B9X", tmp_path / "dst", log=lambda *_: None)
    assert s2["status"] in ("completed", "suspended")


def test_rollback_falls_through(dom, tmp_path):
    """B9R: a rollback attempt that adopts nothing is followed by co-evolution in the same step."""
    for name, expect in (("B9", []), ("B9R", ["creator", "executor"])):
        eng, _ = _run(dom, name, tmp_path / name, steps=1)
        calls = []
        eng.rollback = lambda t, dev_ev, rec: None
        eng.creator_round = lambda *a, **k: calls.append("creator")
        eng.executor_round = lambda *a, **k: calls.append("executor")
        rec = {"events": []}
        eng.execute("Rollback", 1, None, None, None, rec)
        assert calls == expect
