"""Executor metamodel MM_E (Sec. 5).

An executor harness is a guarded finite-state workflow whose states perform *semantic
capabilities* (decomposition, retrieval, verification, ...). Transformation rules match
capabilities rather than concrete state names, which is what makes them transferable
across executor architectures (Sec. 10.2).
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any


class Capability(str, enum.Enum):
    INTAKE = "Intake"
    DECOMPOSE = "Decompose"
    PLAN = "Plan"
    QUERY_GENERATION = "QueryGeneration"
    QUERY_EXPANSION = "QueryExpansion"
    DEDUPLICATE_QUERIES = "DeduplicateQueries"
    EVIDENCE_RETRIEVAL = "EvidenceRetrieval"
    EVIDENCE_FILTER = "EvidenceFilter"
    AGGREGATION = "Aggregation"
    EVIDENCE_VERIFICATION = "EvidenceVerification"
    COVERAGE_ESTIMATION = "CoverageEstimation"
    ANSWER_SYNTHESIS = "AnswerSynthesis"
    DELIVER = "Deliver"
    REPORT_INSUFFICIENT = "ReportInsufficient"
    # -- software-repair capability family (SWE-bench domain) --------------------
    CODE_SEARCH = "CodeSearch"
    FILE_LOCALIZATION = "FileLocalization"
    ELEMENT_LOCALIZATION = "ElementLocalization"
    CONTEXT_RETRIEVAL = "ContextRetrieval"
    ISSUE_ANALYSIS = "IssueAnalysis"
    PATCH_GENERATION = "PatchGeneration"
    PATCH_VALIDATION = "PatchValidation"


SHARED_CAPS = {"Intake", "Deliver", "ReportInsufficient"}
SWE_CAPS = {"CodeSearch", "FileLocalization", "ElementLocalization", "ContextRetrieval", "IssueAnalysis",
            "PatchGeneration", "PatchValidation"}
# Each executor belongs to a domain; its states may only use the domain's capability family.
DOMAIN_CAPS: dict[str, set[str]] = {
    "qa": {c.value for c in Capability} - SWE_CAPS,
    "swe": SHARED_CAPS | SWE_CAPS,
}


def domain_capabilities(domain: str) -> list["Capability"]:
    allowed = DOMAIN_CAPS.get(domain, DOMAIN_CAPS["qa"])
    return [c for c in Capability if c.value in allowed]


TERMINAL = {Capability.DELIVER, Capability.REPORT_INSUFFICIENT}

# Typed data-flow signature of every capability: (required input slots, produced slots).
SIGNATURES: dict[Capability, tuple[frozenset, frozenset]] = {
    Capability.INTAKE: (frozenset(), frozenset({"question"})),
    Capability.DECOMPOSE: (frozenset({"question"}), frozenset({"subquestions"})),
    Capability.PLAN: (frozenset({"question"}), frozenset({"subquestions"})),
    Capability.QUERY_GENERATION: (frozenset({"question"}), frozenset({"queries"})),
    Capability.QUERY_EXPANSION: (frozenset({"queries"}), frozenset({"queries"})),
    Capability.DEDUPLICATE_QUERIES: (frozenset({"queries"}), frozenset({"queries"})),
    Capability.EVIDENCE_RETRIEVAL: (frozenset({"question"}), frozenset({"documents"})),
    Capability.EVIDENCE_FILTER: (frozenset({"documents"}), frozenset({"documents"})),
    Capability.AGGREGATION: (frozenset({"documents"}), frozenset({"documents"})),
    Capability.EVIDENCE_VERIFICATION: (frozenset({"documents"}), frozenset({"verdict"})),
    Capability.COVERAGE_ESTIMATION: (frozenset({"documents"}), frozenset({"coverage"})),
    Capability.ANSWER_SYNTHESIS: (frozenset({"documents"}), frozenset({"answer"})),
    Capability.DELIVER: (frozenset({"answer"}), frozenset()),
    Capability.REPORT_INSUFFICIENT: (frozenset(), frozenset({"answer"})),
    Capability.CODE_SEARCH: (frozenset({"question"}), frozenset({"candidate_files"})),
    Capability.FILE_LOCALIZATION: (frozenset({"candidate_files"}), frozenset({"files"})),
    Capability.ELEMENT_LOCALIZATION: (frozenset({"candidate_files"}), frozenset({"locations"})),
    Capability.CONTEXT_RETRIEVAL: (frozenset({"candidate_files"}), frozenset({"code_context"})),
    Capability.ISSUE_ANALYSIS: (frozenset({"question"}), frozenset({"analysis"})),
    Capability.PATCH_GENERATION: (frozenset({"code_context"}), frozenset({"edits", "answer"})),
    Capability.PATCH_VALIDATION: (frozenset({"edits"}), frozenset({"validation"})),
}

# Typed parameters: name -> (type, min, max, default) or (enum-values tuple, default)
PARAM_SCHEMA: dict[Capability, dict[str, tuple]] = {
    Capability.DECOMPOSE: {"max_subquestions": (int, 1, 6, 4)},
    Capability.PLAN: {"max_subquestions": (int, 1, 6, 4)},
    Capability.QUERY_GENERATION: {"n_queries": (int, 1, 6, 1)},
    Capability.QUERY_EXPANSION: {"k": (int, 1, 6, 2)},
    Capability.EVIDENCE_RETRIEVAL: {"top_k": (int, 1, 20, 3)},
    Capability.EVIDENCE_FILTER: {"keep": (int, 1, 20, 5)},
    Capability.EVIDENCE_VERIFICATION: {"mode": (("answer", "per_record"), "answer")},
    Capability.COVERAGE_ESTIMATION: {"max_rounds": (int, 1, 6, 3)},
    Capability.ANSWER_SYNTHESIS: {"max_docs": (int, 1, 30, 8),
                                  "answer_format": (("auto", "single", "list"), "auto")},
    Capability.CODE_SEARCH: {"top_k": (int, 1, 50, 10), "use_issue_paths": (("no", "yes"), "no")},
    Capability.FILE_LOCALIZATION: {"n_files": (int, 1, 5, 1)},
    Capability.ELEMENT_LOCALIZATION: {"max_locations": (int, 1, 8, 3)},
    Capability.CONTEXT_RETRIEVAL: {"context_lines": (int, 5, 200, 40), "max_chars": (int, 1000, 30000, 8000)},
    Capability.PATCH_GENERATION: {"max_edits": (int, 1, 6, 3)},
    Capability.PATCH_VALIDATION: {"check": (("apply", "compile", "lint"), "compile")},
}

# Guard atoms understood by the runtime. A guard is a conjunction "a and not b ...".
GUARD_ATOMS = {
    "always", "evidence_complete", "evidence_incomplete", "coverage_sufficient",
    "coverage_insufficient", "budget_available", "budget_exhausted", "has_subquestions",
    "patch_valid", "patch_invalid", "has_locations",
}


def guard_atoms(guard: str) -> list[tuple[bool, str]]:
    """Parse ``"a and not b"`` into [(True,'a'), (False,'b')]."""
    out = []
    for part in guard.split(" and "):
        part = part.strip()
        if not part:
            continue
        if part.startswith("not "):
            out.append((False, part[4:].strip()))
        else:
            out.append((True, part))
    return out


@dataclass
class State:
    name: str
    capability: Capability
    instruction: str = ""
    params: dict[str, Any] = field(default_factory=dict)
    introduced_by: str | None = None

    def param(self, key: str) -> Any:
        if key in self.params:
            return self.params[key]
        spec = PARAM_SCHEMA.get(self.capability, {}).get(key)
        if spec is None:
            return None
        return spec[-1]


@dataclass
class Transition:
    source: str
    target: str
    guard: str = "always"
    introduced_by: str | None = None


@dataclass
class Workflow:
    initial: str
    states: list[State] = field(default_factory=list)
    transitions: list[Transition] = field(default_factory=list)


@dataclass
class ExecutionPolicy:
    max_search_calls: int = 20
    max_steps: int = 30
    max_llm_calls: int = 30
    require_verification: bool = False


@dataclass
class ExecutorHarness:
    id: str
    version: int
    architecture: str
    workflow: Workflow
    tools: list[str] = field(default_factory=lambda: ["DocumentSearch", "FullDocumentRetrieval"])
    memory: str = "ConversationMemory"
    policy: ExecutionPolicy = field(default_factory=ExecutionPolicy)
    metadata: dict[str, Any] = field(default_factory=dict)

    # -- navigation helpers (model queries) ----------------------------------
    def state(self, name: str) -> State | None:
        return next((s for s in self.workflow.states if s.name == name), None)

    def states_with(self, cap: Capability) -> list[State]:
        return [s for s in self.workflow.states if s.capability == cap]

    @property
    def domain(self) -> str:
        return self.metadata.get("domain", "qa")

    def has_capability(self, cap: Capability) -> bool:
        return any(s.capability == cap for s in self.workflow.states)

    def outgoing(self, name: str) -> list[Transition]:
        return [t for t in self.workflow.transitions if t.source == name]

    def incoming(self, name: str) -> list[Transition]:
        return [t for t in self.workflow.transitions if t.target == name]

    def unique_name(self, base: str) -> str:
        names = {s.name for s in self.workflow.states}
        if base not in names:
            return base
        i = 2
        while f"{base}{i}" in names:
            i += 1
        return f"{base}{i}"

    def complexity(self) -> dict[str, int]:
        return {"states": len(self.workflow.states), "transitions": len(self.workflow.transitions),
                "guarded_transitions": sum(1 for t in self.workflow.transitions if t.guard != "always"),
                "prompt_chars": sum(len(s.instruction) for s in self.workflow.states)}

    def summary(self) -> str:
        """Compact textual rendering used in creator prompts."""
        lines = [f"Executor {self.id} v{self.version} ({self.architecture})", "States:"]
        for s in self.workflow.states:
            p = f" params={s.params}" if s.params else ""
            lines.append(f"  - {s.name} [{s.capability.value}]{p}")
        lines.append("Transitions:")
        for t in self.workflow.transitions:
            g = "" if t.guard == "always" else f" if {t.guard}"
            lines.append(f"  - {t.source} -> {t.target}{g}")
        lines.append(f"Policy: max_search_calls={self.policy.max_search_calls}, max_steps={self.policy.max_steps}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Executor portfolio: heterogeneous architectures (Sec. 17.1 / 18.3 level 2)
# ---------------------------------------------------------------------------

def _linear(id_: str, arch: str, chain: list[tuple[str, Capability, dict]]) -> ExecutorHarness:
    states = [State(n, c, params=p) for n, c, p in chain]
    trans = [Transition(chain[i][0], chain[i + 1][0]) for i in range(len(chain) - 1)]
    return ExecutorHarness(id=id_, version=0, architecture=arch,
                           workflow=Workflow(initial=chain[0][0], states=states, transitions=trans))


def sequential_executor() -> ExecutorHarness:
    """E0 of the running example: Receive -> Query -> Retrieve -> Answer."""
    return _linear("ResearchAssistant", "sequential", [
        ("ReceiveQuestion", Capability.INTAKE, {}),
        ("GenerateQuery", Capability.QUERY_GENERATION, {}),
        ("RetrieveDocuments", Capability.EVIDENCE_RETRIEVAL, {"top_k": 3}),
        ("GenerateAnswer", Capability.ANSWER_SYNTHESIS, {}),
        ("Deliver", Capability.DELIVER, {}),
    ])


def plan_parallel_executor() -> ExecutorHarness:
    """Plan -> parallel retrieval -> aggregate -> respond (Sec. 10.2)."""
    return _linear("PlannerAgent", "plan_parallel", [
        ("Start", Capability.INTAKE, {}),
        ("Plan", Capability.PLAN, {"max_subquestions": 2}),
        ("WriteQueries", Capability.QUERY_GENERATION, {}),
        ("ParallelSearch", Capability.EVIDENCE_RETRIEVAL, {"top_k": 2}),
        ("Aggregate", Capability.AGGREGATION, {}),
        ("Respond", Capability.ANSWER_SYNTHESIS, {}),
        ("Return", Capability.DELIVER, {}),
    ])


def expansion_rag_executor() -> ExecutorHarness:
    """Aggressive query expansion with an LLM filter (the harmful-rule scenario, Sec. 13.2)."""
    return _linear("ExpansionRAG", "expansion_rag", [
        ("In", Capability.INTAKE, {}),
        ("Q", Capability.QUERY_GENERATION, {}),
        ("Expand", Capability.QUERY_EXPANSION, {"k": 3}),
        ("Search", Capability.EVIDENCE_RETRIEVAL, {"top_k": 2}),
        ("Filter", Capability.EVIDENCE_FILTER, {"keep": 3}),
        ("Synthesize", Capability.ANSWER_SYNTHESIS, {}),
        ("Out", Capability.DELIVER, {}),
    ])


def direct_rag_executor() -> ExecutorHarness:
    """Question used verbatim as the query."""
    return _linear("DirectRAG", "direct_rag", [
        ("Input", Capability.INTAKE, {}),
        ("Lookup", Capability.EVIDENCE_RETRIEVAL, {"top_k": 4}),
        ("Reply", Capability.ANSWER_SYNTHESIS, {}),
        ("Emit", Capability.DELIVER, {}),
    ])


# -- software-repair (SWE-bench) executors ------------------------------------------

def _swe(h: ExecutorHarness) -> ExecutorHarness:
    h.metadata["domain"] = "swe"
    h.tools = ["RepositoryAccess"]
    h.policy = ExecutionPolicy(max_search_calls=20, max_steps=30, max_llm_calls=12)
    return h


def swe_pipeline_executor() -> ExecutorHarness:
    """SWE E0: retrieve -> pick a file -> read it -> write SEARCH/REPLACE edits -> deliver."""
    return _swe(_linear("RepairAgent", "swe_pipeline", [
        ("ReadIssue", Capability.INTAKE, {}),
        ("SearchCode", Capability.CODE_SEARCH, {"top_k": 10}),
        ("PickFile", Capability.FILE_LOCALIZATION, {"n_files": 1}),
        ("ReadCode", Capability.CONTEXT_RETRIEVAL, {}),
        ("WritePatch", Capability.PATCH_GENERATION, {}),
        ("Submit", Capability.DELIVER, {}),
    ]))


def swe_direct_executor() -> ExecutorHarness:
    """Held-out architecture for creator-capability measurement: no LLM localisation."""
    return _swe(_linear("DirectRepair", "swe_direct", [
        ("Issue", Capability.INTAKE, {}),
        ("Retrieve", Capability.CODE_SEARCH, {"top_k": 3}),
        ("Read", Capability.CONTEXT_RETRIEVAL, {"max_chars": 6000}),
        ("Edit", Capability.PATCH_GENERATION, {}),
        ("Done", Capability.DELIVER, {}),
    ]))


PORTFOLIO = {
    "swe_pipeline": swe_pipeline_executor,
    "swe_direct": swe_direct_executor,
    "sequential": sequential_executor,
    "plan_parallel": plan_parallel_executor,
    "expansion_rag": expansion_rag_executor,
    "direct_rag": direct_rag_executor,
}
