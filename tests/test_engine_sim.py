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
    assert len(ts) == 120
    assert all(t.oracle["f2p"] for t in ts)


@pytest.mark.parametrize("name", ["B0", "B3", "B9", "B1"])
def test_configurations_run(dom, tmp_path, name):
    eng, s = _run(dom, name, tmp_path)
    assert s["status"] == "completed"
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
