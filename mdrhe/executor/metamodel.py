"""Executor metamodel MM_E (study guide, Step 4).

An executor is E = <S, T, s0, F, cap, Theta, U, B_E>:

* S      states; each state performs one *capability* (cap: S -> Cap)
* T      guarded transitions (source, guard, target) with a priority and a default flag
* s0     initial state, F terminal states (derived from terminal capabilities)
* Theta  per-state parameters and instruction text
* U      tools, B_E execution budget (max steps, max LLM calls) and bounded retry counters

Capabilities carry typed data-flow signatures (required inputs, optional inputs, outputs,
killed slots).  Rules and diagnostics refer to capabilities, never to state names, which is
what lets one rule transfer across executors with different state names (Sec. 4.7).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Slots (typed units of information in the runtime store sigma)
# ---------------------------------------------------------------------------

SLOT_TYPES: dict[str, str] = {
    "issue": "IssueText",
    "search_results": "FileList",
    "analysis": "IssueAnalysisReport",
    "selected_files": "FileList",
    "elements": "ElementList",
    "context": "SourceContext",
    "reproduction": "ReproductionTest",
    "patch": "Patch",
    "validation": "ValidationResult",
    "submission": "RepairSubmission",
}


@dataclass(frozen=True)
class CapabilitySpec:
    """c = <id, in_c, out_c, P_c, U_c> plus optional inputs and killed slots."""

    id: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    optional: tuple[str, ...] = ()
    kills: tuple[str, ...] = ()
    params: dict[str, tuple] = field(default_factory=dict)   # name -> (type|enum, lo, hi, default)
    tools: tuple[str, ...] = ()
    uses_llm: bool = False
    terminal: bool = False
    role: str = ""            # "writer" (produces patches), "validator", "deliver", "abort"
    description: str = ""


def _p(kind, lo=None, hi=None, default=None):
    return (kind, lo, hi, default)


CAPABILITIES: dict[str, CapabilitySpec] = {c.id: c for c in [
    CapabilitySpec("Intake", (), ("issue",), description="read the issue report"),
    CapabilitySpec("CodeSearch", ("issue",), ("search_results",), optional=("analysis",),
                   params={"top_k": _p(int, 1, 30, 8), "use_issue_paths": _p(bool, default=False)},
                   tools=("repo_search",), description="lexical search over repository files"),
    CapabilitySpec("IssueAnalysis", ("issue", "search_results"), ("analysis",), uses_llm=True,
                   params={"show_outlines": _p(bool, default=True)},
                   description="separate the reported symptom from its likely root cause"),
    CapabilitySpec("FileLocalization", ("issue", "search_results"), ("selected_files",),
                   optional=("analysis",), uses_llm=True,
                   params={"n_files": _p(int, 1, 5, 1), "show_outlines": _p(bool, default=True)},
                   description="select the file(s) to edit"),
    CapabilitySpec("ElementLocalization", ("issue", "selected_files"), ("elements",),
                   optional=("analysis",), uses_llm=True,
                   params={"max_elements": _p(int, 1, 8, 3)},
                   description="select functions/classes to edit"),
    CapabilitySpec("ContextRetrieval", ("selected_files",), ("context",), optional=("elements",),
                   params={"follow_calls": _p(bool, default=False), "max_chars": _p(int, 1000, 40000, 12000)},
                   tools=("read_file",), description="read source code for the patch writer"),
    CapabilitySpec("ReproductionTest", ("issue",), ("reproduction",), optional=("analysis",), uses_llm=True,
                   description="write an executable check that reproduces the issue"),
    CapabilitySpec("PatchGeneration", ("issue", "context"), ("patch",),
                   optional=("analysis", "validation", "reproduction"), kills=("validation",), uses_llm=True,
                   params={"max_edits": _p(int, 1, 8, 4)}, role="writer",
                   description="write SEARCH/REPLACE edits"),
    CapabilitySpec("PatchValidation", ("patch",), ("validation",), optional=("reproduction",),
                   params={"level": _p(("apply", "compile", "tests"), default="tests")},
                   tools=("test_runner",), role="validator",
                   description="apply the patch and run visible checks (never hidden tests)"),
    CapabilitySpec("Deliver", ("patch",), ("submission",), terminal=True, role="deliver",
                   description="submit the patch"),
    CapabilitySpec("Abort", (), ("submission",), terminal=True, role="abort",
                   description="give up without a patch"),
]}

# Guard language G:  G ::= true | atom | not G | G and G | G or G
GUARD_ATOMS = {
    "true", "patch_valid", "patch_invalid", "patch_empty", "patch_nonempty",
    "analysis_set", "retries_left", "budget_available",
}


def param_default(cap: str, key: str) -> Any:
    spec = CAPABILITIES[cap].params.get(key)
    return None if spec is None else spec[3]


def check_param(cap: str, key: str, value: Any) -> str | None:
    """Return an error message if ``value`` is not admissible for ``cap.key``."""
    spec = CAPABILITIES.get(cap)
    if spec is None:
        return f"unknown capability {cap}"
    if key not in spec.params:
        return f"{cap} has no parameter {key}"
    kind, lo, hi, _ = spec.params[key]
    if isinstance(kind, tuple):
        return None if value in kind else f"{cap}.{key}={value!r} not in {kind}"
    if kind is bool:
        return None if isinstance(value, bool) else f"{cap}.{key} must be bool"
    if kind is int:
        if not isinstance(value, int) or isinstance(value, bool):
            return f"{cap}.{key} must be int"
        if (lo is not None and value < lo) or (hi is not None and value > hi):
            return f"{cap}.{key}={value} outside [{lo},{hi}]"
    return None


# ---------------------------------------------------------------------------
# Model elements
# ---------------------------------------------------------------------------

@dataclass
class State:
    id: str
    capability: str
    instruction: str = ""
    params: dict[str, Any] = field(default_factory=dict)

    def param(self, key: str) -> Any:
        return self.params[key] if key in self.params else param_default(self.capability, key)


@dataclass
class Transition:
    source: str
    target: str
    guard: str = "true"
    priority: int = 0
    is_default: bool = True
    consumes: str | None = None      # bounded counter decremented when the transition fires

    @property
    def key(self) -> str:
        return f"{self.source}->{self.target}[{self.guard}]"


@dataclass
class Budget:
    max_steps: int = 24
    max_llm_calls: int = 16


@dataclass
class Executor:
    id: str
    version: int
    architecture: str
    initial: str
    states: list[State] = field(default_factory=list)
    transitions: list[Transition] = field(default_factory=list)
    tools: list[str] = field(default_factory=lambda: ["repo_search", "read_file", "test_runner"])
    budget: Budget = field(default_factory=Budget)
    counters: dict[str, int] = field(default_factory=dict)      # counter -> bound (ranking function)
    require_validation: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    # -- model queries -------------------------------------------------------
    def state(self, sid: str) -> State | None:
        return next((s for s in self.states if s.id == sid), None)

    def with_cap(self, cap: str) -> list[State]:
        return [s for s in self.states if s.capability == cap]

    def has_cap(self, cap: str) -> bool:
        return any(s.capability == cap for s in self.states)

    def outgoing(self, sid: str) -> list[Transition]:
        return [t for t in self.transitions if t.source == sid]

    def incoming(self, sid: str) -> list[Transition]:
        return [t for t in self.transitions if t.target == sid]

    @property
    def finals(self) -> list[str]:
        return [s.id for s in self.states if CAPABILITIES.get(s.capability, CAPABILITIES["Abort"]).terminal]

    def succ(self, sid: str) -> list[str]:
        return [t.target for t in self.transitions if t.source == sid]

    def pred(self, sid: str) -> list[str]:
        return [t.source for t in self.transitions if t.target == sid]

    def unique_id(self, base: str) -> str:
        ids = {s.id for s in self.states}
        if base not in ids:
            return base
        i = 2
        while f"{base}{i}" in ids:
            i += 1
        return f"{base}{i}"

    def topo_order(self) -> list[str]:
        """States in BFS order from s0 (stable rendering order)."""
        seen, order, queue = set(), [], [self.initial]
        while queue:
            s = queue.pop(0)
            if s in seen or self.state(s) is None:
                continue
            seen.add(s)
            order.append(s)
            outs = sorted(self.outgoing(s), key=lambda t: (t.is_default, t.priority))
            queue.extend(t.target for t in outs)
        order.extend(s.id for s in self.states if s.id not in seen)
        return order

    def complexity(self) -> dict[str, int]:
        return {"states": len(self.states), "transitions": len(self.transitions),
                "guarded": sum(1 for t in self.transitions if not t.is_default),
                "instruction_chars": sum(len(s.instruction) for s in self.states)}

    def signature(self) -> str:
        """Name-insensitive structural signature (capabilities, params, edges)."""
        order = self.topo_order()
        idx = {sid: i for i, sid in enumerate(order)}
        parts = []
        for sid in order:
            s = self.state(sid)
            parts.append(f"{idx[sid]}:{s.capability}:{sorted(s.params.items())}:{hash(s.instruction) & 0xffff}")
        for t in sorted(self.transitions, key=lambda t: (idx.get(t.source, -1), idx.get(t.target, -1), t.guard)):
            parts.append(f"{idx.get(t.source)}>{idx.get(t.target)}:{t.guard}:{t.consumes}")
        return "|".join(parts)

    def render(self) -> str:
        """Compact textual rendering used in creator prompts and reports."""
        lines = [f"Executor {self.id} v{self.version} ({self.architecture}); initial={self.initial}"]
        for sid in self.topo_order():
            s = self.state(sid)
            p = f" params={s.params}" if s.params else ""
            ins = f' instruction="{s.instruction[:120]}"' if s.instruction else ""
            lines.append(f"  state {s.id} [{s.capability}]{p}{ins}")
        for t in self.transitions:
            g = "" if t.guard == "true" else f" if {t.guard}"
            d = " (default)" if t.is_default else f" (priority {t.priority})"
            c = f" consumes {t.consumes}<= {self.counters.get(t.consumes)}" if t.consumes else ""
            lines.append(f"  {t.source} -> {t.target}{g}{d}{c}")
        if self.require_validation:
            lines.append("  policy: delivery requires a fresh PASS validation")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Executor portfolio (heterogeneous architectures; Step 3 / Step 14)
# ---------------------------------------------------------------------------

def linear(id_: str, arch: str, chain: list[tuple[str, str, dict]]) -> Executor:
    states = [State(n, c, params=dict(p)) for n, c, p in chain]
    trans = [Transition(chain[i][0], chain[i + 1][0]) for i in range(len(chain) - 1)]
    return Executor(id=id_, version=0, architecture=arch, initial=chain[0][0], states=states, transitions=trans)


def running_example_e0() -> Executor:
    """H_0 of the running example: Intake -> Search -> PickFile -> ReadContext -> WritePatch -> Deliver."""
    return linear("RepairAgent", "pipeline", [
        ("Intake", "Intake", {}),
        ("Search", "CodeSearch", {}),
        ("PickFile", "FileLocalization", {}),
        ("ReadContext", "ContextRetrieval", {}),
        ("WritePatch", "PatchGeneration", {}),
        ("Deliver", "Deliver", {}),
    ])


def direct_executor() -> Executor:
    """No LLM localisation: the top search hits are read and patched directly."""
    e = linear("DirectRepair", "direct", [
        ("Issue", "Intake", {}),
        ("Retrieve", "CodeSearch", {"top_k": 2}),
        ("Choose", "FileLocalization", {"n_files": 1, "show_outlines": False}),
        ("Read", "ContextRetrieval", {"max_chars": 6000}),
        ("Edit", "PatchGeneration", {"max_edits": 2}),
        ("Done", "Deliver", {}),
    ])
    return e


def element_executor() -> Executor:
    """Agentless-style: file then element localisation, element-focused context."""
    return linear("ElementRepair", "element", [
        ("Start", "Intake", {}),
        ("Find", "CodeSearch", {"top_k": 6}),
        ("SelectFile", "FileLocalization", {}),
        ("SelectElement", "ElementLocalization", {"max_elements": 2}),
        ("Gather", "ContextRetrieval", {}),
        ("Fix", "PatchGeneration", {}),
        ("Submit", "Deliver", {}),
    ])


def validate_executor() -> Executor:
    """A cautious executor: compile-level validation before delivery, no repair loop."""
    return linear("CheckedRepair", "checked", [
        ("ReadIssue", "Intake", {}),
        ("Lookup", "CodeSearch", {"top_k": 4}),
        ("Locate", "FileLocalization", {}),
        ("Context", "ContextRetrieval", {"max_chars": 8000}),
        ("Patch", "PatchGeneration", {}),
        ("Check", "PatchValidation", {"level": "compile"}),
        ("Ship", "Deliver", {}),
    ])


def wide_executor() -> Executor:
    """Reads many files but has a weak (outline-free) localiser."""
    return linear("WideRepair", "wide", [
        ("In", "Intake", {}),
        ("Grep", "CodeSearch", {"top_k": 12}),
        ("Pick", "FileLocalization", {"n_files": 1, "show_outlines": False}),
        ("Load", "ContextRetrieval", {"max_chars": 20000}),
        ("Write", "PatchGeneration", {"max_edits": 3}),
        ("Out", "Deliver", {}),
    ])


def analysis_executor() -> Executor:
    """Analyses the issue before localising, with a moderately wide search."""
    return linear("AnalysisRepair", "analysis", [
        ("Read", "Intake", {}),
        ("Search", "CodeSearch", {"top_k": 8}),
        ("Analyse", "IssueAnalysis", {}),
        ("Localise", "FileLocalization", {}),
        ("Context", "ContextRetrieval", {}),
        ("Patch", "PatchGeneration", {}),
        ("Submit", "Deliver", {}),
    ])


def repro_executor() -> Executor:
    """Writes a reproduction check first and validates the patch against it (no retry)."""
    return linear("ReproRepair", "repro", [
        ("Read", "Intake", {}),
        ("Reproduce", "ReproductionTest", {}),
        ("Search", "CodeSearch", {"top_k": 6}),
        ("Localise", "FileLocalization", {}),
        ("Context", "ContextRetrieval", {}),
        ("Patch", "PatchGeneration", {}),
        ("Validate", "PatchValidation", {"level": "tests"}),
        ("Submit", "Deliver", {}),
    ])


def narrow_executor() -> Executor:
    """Probe executor: few search hits, small context, few edits."""
    return linear("NarrowRepair", "narrow", [
        ("Issue", "Intake", {}),
        ("Search", "CodeSearch", {"top_k": 3}),
        ("Pick", "FileLocalization", {"n_files": 1}),
        ("Read", "ContextRetrieval", {"max_chars": 5000}),
        ("Write", "PatchGeneration", {"max_edits": 2}),
        ("Deliver", "Deliver", {}),
    ])


def loop_executor() -> Executor:
    """Probe executor: the pipeline with an apply-level retry loop around patch generation."""
    e = linear("LoopRepair", "loop", [
        ("Issue", "Intake", {}),
        ("Search", "CodeSearch", {"top_k": 10}),
        ("Pick", "FileLocalization", {"n_files": 2}),
        ("Read", "ContextRetrieval", {}),
        ("Write", "PatchGeneration", {}),
        ("Check", "PatchValidation", {"level": "apply"}),
        ("Deliver", "Deliver", {}),
    ])
    e.counters["repair"] = 2
    e.transitions.append(Transition("Check", "Write", "patch_invalid and retries_left", priority=0,
                                    is_default=False, consumes="repair"))
    return e


def engineered_executor() -> Executor:
    """Hand-engineered baseline that uses every capability of the library: reproduction test, issue
    analysis, wide search, multi-file and element localisation, test-level validation with a repair loop."""
    e = linear("EngineeredRepair", "engineered", [
        ("Issue", "Intake", {}),
        ("Reproduce", "ReproductionTest", {}),
        ("Search", "CodeSearch", {"top_k": 8}),
        ("Analyse", "IssueAnalysis", {}),
        ("PickFiles", "FileLocalization", {"n_files": 3}),
        ("PickElements", "ElementLocalization", {"max_elements": 3}),
        ("Read", "ContextRetrieval", {}),
        ("Write", "PatchGeneration", {"max_edits": 6}),
        ("Check", "PatchValidation", {"level": "tests"}),
        ("Deliver", "Deliver", {}),
    ])
    e.counters["repair"] = 2
    e.transitions.append(Transition("Check", "Write", "patch_invalid and retries_left", priority=0,
                                    is_default=False, consumes="repair"))
    return e


PORTFOLIO = {
    "pipeline": running_example_e0,
    "engineered": engineered_executor,
    "direct": direct_executor,
    "element": element_executor,
    "checked": validate_executor,
    "wide": wide_executor,
    "analysis": analysis_executor,
    "repro": repro_executor,
    "narrow": narrow_executor,
    "loop": loop_executor,
}
# executors used by the Phi-gate probe during evolution; never used to measure Phi
PROBE_EXECUTORS = ("narrow", "loop")
PHI_EXECUTORS = ("direct", "element", "checked", "wide", "analysis", "repro")
