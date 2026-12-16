"""Software-repair (SWE-bench) domain: offline tests (no Docker, no model server)."""
import json

from mdrhe.llm import Budget, CallableLLM
from mdrhe.metamodels.creator import initial_creator
from mdrhe.metamodels.executor import PORTFOLIO, Capability, State
from mdrhe.runtime import swe_nodes
from mdrhe.runtime.interpreter import run_executor
from mdrhe.runtime.swe_nodes import _apply_one, make_diff, parse_edits
from mdrhe.transformations.engine import apply_rule, instantiate, match
from mdrhe.validation.structural import check_executor, is_bounded

SRC = '''import re


class Validator:
    regex = r'^[a-z]+$'

    def __call__(self, value):
        if not re.match(self.regex, value):
            raise ValueError(value)


def helper(x):
    return x + 1
'''


class FakeIndex:
    def __init__(self):
        self.files = ["pkg/validators.py", "pkg/other.py"]
        self.code_files = list(self.files)
        self.text = {"pkg/validators.py": SRC, "pkg/other.py": "def other():\n    pass\n"}

    def read(self, p):
        return self.text.get(p)

    def search(self, q, k):
        return self.files[:k]

    def resolve(self, p):
        p = p.strip().lstrip("./")
        return next((f for f in self.files if f == p or f.endswith("/" + p)), None)


class FakeTask:
    id = "pkg__pkg-1"
    type = "pkg"
    question = "Validator accepts a trailing newline: use \\A and \\Z anchors in pkg/validators.py"
    kind = "swe"
    gold_docs = ["pkg/validators.py"]


def fake_llm():
    def fn(system, user):
        if "ROLE: FileLocalization" in system:
            return json.dumps({"files": ["pkg/validators.py"]})
        if "ROLE: ElementLocalization" in system:
            return json.dumps({"locations": [{"file": "pkg/validators.py", "element": "Validator"}]})
        if "ROLE: IssueAnalysis" in system:
            return json.dumps({"root_cause": "$ matches before newline", "fix_plan": "use \\A ... \\Z"})
        if "ROLE: PatchGeneration" in system:
            if "previous edits were rejected" in user:
                return ("FILE: pkg/validators.py\n<<<<<<< SEARCH\n    regex = r'^[a-z]+$'\n=======\n"
                        "    regex = r'\\A[a-z]+\\Z'\n>>>>>>> REPLACE")
            return "FILE: pkg/validators.py\n<<<<<<< SEARCH\n    regex = 'nope'\n=======\n    regex = 'x'\n>>>>>>> REPLACE"
        return "{}"
    return CallableLLM(fn, budget=Budget())


def test_parse_and_apply_edits():
    text = ("Here you go\nFILE: pkg/validators.py\n<<<<<<< SEARCH\n    regex = r'^[a-z]+$'\n=======\n"
            "    regex = r'\\A[a-z]+\\Z'\n>>>>>>> REPLACE\n")
    edits = parse_edits(text, None)
    assert edits == [{"file": "pkg/validators.py", "search": "    regex = r'^[a-z]+$'",
                      "replace": "    regex = r'\\A[a-z]+\\Z'"}]
    assert "\\A[a-z]+\\Z" in _apply_one(SRC, edits[0]["search"], edits[0]["replace"])
    # tolerant matching: indentation shift and trailing whitespace
    new = _apply_one(SRC, "def helper(x):\n  return x + 1   ", "def helper(x):\n  return x + 2")
    assert "    return x + 2" in new
    assert _apply_one(SRC, "not in file", "y") is None
    d = make_diff({"pkg/validators.py": (SRC, new)})
    assert d.startswith("diff --git a/pkg/validators.py b/pkg/validators.py\n--- a/pkg/validators.py")
    assert "+    return x + 2" in d


def test_swe_portfolio_conforms_and_domain_enforced():
    for arch in ("swe_pipeline", "swe_direct"):
        assert check_executor(PORTFOLIO[arch]()) == []
    E = PORTFOLIO["swe_pipeline"]()
    E.workflow.states.insert(2, State("Decompose", Capability.DECOMPOSE))
    assert any(v.startswith("CapabilityOutsideDomain") for v in check_executor(E))


def test_swe_creator_seed_rules_build_validation_loop():
    C = initial_creator("swe")
    ins = C.rule("InsertWorkflowStep")
    assert "PatchValidation" in ins.slots["capability"]["values"]
    assert "Decompose" not in ins.slots["capability"]["values"]
    E = PORTFOLIO["swe_pipeline"]()
    r1 = instantiate(ins, {"capability": "PatchValidation", "anchor": "PatchGeneration", "position": "after"})
    E1 = apply_rule(r1, E, match(r1, E)[0], "TA-1").model
    loop = instantiate(C.rule("AddConditionalTransition"), {"from_capability": "PatchValidation",
                                                            "to_capability": "PatchGeneration",
                                                            "guard": "patch_invalid and budget_available"})
    res = apply_rule(loop, E1, match(loop, E1)[0], "TA-2")
    assert res.ok, res.violations
    assert is_bounded(res.model) and check_executor(res.model) == []


def test_swe_executor_repairs_after_validation(monkeypatch):
    monkeypatch.setattr(swe_nodes, "make_env",
                        lambda task, llm, charge: swe_nodes.SWEEnv(llm, lambda q, k: [], {}, FakeIndex()))
    C = initial_creator("swe")
    E = PORTFOLIO["swe_pipeline"]()
    for slots, rule in [({"capability": "PatchValidation", "anchor": "PatchGeneration", "position": "after"},
                         "InsertWorkflowStep"),
                        ({"from_capability": "PatchValidation", "to_capability": "PatchGeneration",
                          "guard": "patch_invalid and budget_available"}, "AddConditionalTransition"),
                        ({"capability": "ElementLocalization", "anchor": "FileLocalization", "position": "after"},
                         "InsertWorkflowStep")]:
        r = instantiate(C.rule(rule), slots)
        E = apply_rule(r, E, match(r, E)[0], "TA").model
    res = run_executor(E, FakeTask(), None, fake_llm())
    assert res.status == "answered", res.error
    caps = [t["capability"] for t in res.ctx.trace]
    assert caps.count("PatchGeneration") == 2 and caps.count("PatchValidation") == 2
    assert res.ctx.validation["valid"] and res.ctx.locations
    assert "+    regex = r'\\A[a-z]+\\Z'" in res.answer


def test_nonmde_free_edit_keeps_domain():
    from mdrhe.baselines.nonmde import _strip, propose_free_edits
    E = PORTFOLIO["swe_pipeline"]()
    edited = _strip(E)
    edited["workflow"]["states"][1]["params"] = {"top_k": 15}
    llm = CallableLLM(lambda s, u: json.dumps({"harness": edited, "rationale": "more candidates"}), budget=Budget())
    out = propose_free_edits(initial_creator("swe"), E, [], llm, 1, [])
    assert out[0].model is not None and out[0].model.domain == "swe"
