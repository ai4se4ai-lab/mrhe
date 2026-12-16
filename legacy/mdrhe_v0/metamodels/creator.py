"""Creator metamodel MM_C (Sec. 6).

C_i = (D_i, R_i, S_i): diagnostic strategies, transformation-rule library and
selection/evaluation/evolution strategies. All are explicit, versioned model elements
that higher-order transformations can rewrite.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .executor import Capability
from .transformation import (Action, Condition, HigherOrderTransformation, PatternElement,
                             RuleStatus, TransformationRule, ValidationSpec)


@dataclass
class DiagnosticRule:
    """Declarative diagnostic strategy: if all conditions hold on a runtime evidence
    model, emit a failure hypothesis of ``failure_type``."""
    id: str
    name: str
    failure_type: str
    conditions: list[Condition] = field(default_factory=list)
    confidence: float = 0.6
    implicated: list[str] = field(default_factory=list)  # capability names
    description: str = ""
    origin: str = "seed"
    enabled: bool = True
    fires: int = 0


@dataclass
class RuleSelectionPolicy:
    strategy: str = "llm"           # llm | evidence | hybrid
    exploration: float = 0.0
    max_rules_shown: int = 12
    instruction: str = ("Prefer the smallest structural change that directly addresses the most "
                        "frequent failure. Avoid changes that only increase cost.")


@dataclass
class EvaluationStrategy:
    dev_sample: int = 0             # 0 = full dev suite
    metrics: list[str] = field(default_factory=lambda: ["score", "evidence_recall", "search_calls"])
    min_gain: float = 0.01          # may only be *stricter* than the stable contract


@dataclass
class EvolutionPolicy:
    max_candidates: int = 3
    max_hots_per_step: int = 3
    allow_synthesis: bool = True


@dataclass
class CreatorHarness:
    id: str
    version: int
    diagnostics: list[DiagnosticRule] = field(default_factory=list)
    rules: list[TransformationRule] = field(default_factory=list)
    selection: RuleSelectionPolicy = field(default_factory=RuleSelectionPolicy)
    evaluation: EvaluationStrategy = field(default_factory=EvaluationStrategy)
    evolution: EvolutionPolicy = field(default_factory=EvolutionPolicy)
    hots: list[HigherOrderTransformation] = field(default_factory=list)
    workflow: list[str] = field(default_factory=lambda: ["diagnose", "select", "instantiate",
                                                         "structural_check", "behavioural_check", "record"])
    system_prompt: str = ("You are a harness engineer. You improve an LLM agent's harness (its workflow, "
                          "prompts and parameters) without changing the underlying model.")
    notes: list[str] = field(default_factory=list)  # free-text lessons (used by non-MDE baselines)
    frozen: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def rule(self, key_or_id: str) -> TransformationRule | None:
        for r in self.rules:
            if r.key == key_or_id:
                return r
        cands = [r for r in self.rules if r.id == key_or_id] or [r for r in self.rules if r.name == key_or_id]
        return max(cands, key=lambda r: r.version) if cands else None

    def active_rules(self) -> list[TransformationRule]:
        return [r for r in self.rules if r.usable]

    def hot(self, name: str) -> HigherOrderTransformation | None:
        return next((h for h in self.hots if h.name == name), None)

    def complexity(self) -> dict[str, int]:
        return {"rules": len(self.active_rules()), "specific_rules": sum(1 for r in self.active_rules() if r.kind == "specific"),
                "diagnostics": sum(1 for d in self.diagnostics if d.enabled), "notes": len(self.notes)}


# ---------------------------------------------------------------------------
# Initial creator C0 (Sec. 6.2)
# ---------------------------------------------------------------------------

INSERTABLE = [c.value for c in Capability if c not in (Capability.INTAKE, Capability.DELIVER)]
ALL_CAPS = [c.value for c in Capability]
LOOP_GUARDS = ["evidence_incomplete and budget_available", "coverage_insufficient and budget_available",
               "evidence_incomplete and budget_exhausted", "budget_exhausted"]


SWE_LOOP_GUARDS = ["patch_invalid and budget_available", "budget_exhausted"]
TUNE_DOC = {
    "qa": ("Set a typed parameter of a capability, e.g. EvidenceRetrieval.top_k (documents per query), "
           "QueryGeneration.n_queries (queries per sub-question), Decompose.max_subquestions, "
           "EvidenceVerification.mode, AnswerSynthesis.max_docs."),
    "swe": ("Set a typed parameter of a capability, e.g. CodeSearch.top_k (candidate files), "
            "CodeSearch.use_issue_paths ('yes' puts files named in the issue first), FileLocalization.n_files, "
            "ElementLocalization.max_locations, ContextRetrieval.context_lines / max_chars (code shown), "
            "PatchGeneration.max_edits, PatchValidation.check ('apply'|'compile'|'lint')."),
}


def _domain_lists(domain: str) -> tuple[list[str], list[str], list[str]]:
    from .executor import domain_capabilities
    caps = [c.value for c in domain_capabilities(domain)]
    insertable = [c for c in caps if c not in ("Intake", "Deliver")]
    return insertable, caps, (SWE_LOOP_GUARDS if domain == "swe" else LOOP_GUARDS)


def seed_rules(domain: str = "qa") -> list[TransformationRule]:
    INSERTABLE, ALL_CAPS, loop_guards = _domain_lists(domain)
    essential = "PatchGeneration" if domain == "swe" else "AnswerSynthesis"
    insert = TransformationRule(
        id="R_insert", name="InsertWorkflowStep", kind="generic",
        description="Insert a new workflow state with a given capability before or after an anchor state.",
        pattern=[PatternElement("anchor", capability="{anchor}"),
                 PatternElement("dup", capability="{capability}", negative=True)],
        slots={"capability": {"type": "enum", "values": INSERTABLE},
               "anchor": {"type": "enum", "values": ALL_CAPS},
               "position": {"type": "enum", "values": ["before", "after"]},
               "instruction": {"type": "str", "optional": True},
               "params": {"type": "dict", "optional": True}},
        actions=[Action("insert_{position}", "anchor", {"name": "{capability}Step", "capability": "{capability}",
                                                         "instruction": "{instruction}", "params": "{params}"})],
        postconditions=["has:{capability}"],
        validation=[ValidationSpec("score", "increase")],
        status=RuleStatus.VALIDATED)

    remove = TransformationRule(
        id="R_remove", name="RemoveWorkflowStep", kind="generic",
        description="Remove a state (its predecessors are connected to its successor).",
        pattern=[PatternElement("victim", capability="{capability}")],
        slots={"capability": {"type": "enum", "values": [c for c in INSERTABLE if c != essential]}},
        actions=[Action("remove_state", "victim")],
        postconditions=["lacks:{capability}"],
        invariants=["conformant", "tools_preserved", "budget_preserved"],
        validation=[ValidationSpec("score", "no_decrease"), ValidationSpec("cost", "decrease")],
        status=RuleStatus.VALIDATED)

    prompt = TransformationRule(
        id="R_prompt", name="RefinePrompt", kind="generic",
        description="Append guidance to the instruction of the state performing a capability.",
        pattern=[PatternElement("s", capability="{capability}")],
        slots={"capability": {"type": "enum", "values": ALL_CAPS}, "text": {"type": "str"}},
        actions=[Action("append_instruction", "s", {"text": "{text}"})],
        validation=[ValidationSpec("score", "increase")],
        status=RuleStatus.VALIDATED)

    tune = TransformationRule(
        id="R_tune", name="TuneParameter", kind="generic",
        description=TUNE_DOC.get(domain, TUNE_DOC["qa"]),
        pattern=[PatternElement("s", capability="{capability}")],
        slots={"capability": {"type": "enum", "values": ALL_CAPS}, "key": {"type": "str"},
               "value": {"type": "any"}},
        actions=[Action("set_param", "s", {"key": "{key}", "value": "{value}"})],
        validation=[ValidationSpec("score", "increase")],
        status=RuleStatus.VALIDATED)

    loop = TransformationRule(
        id="R_loop", name="AddConditionalTransition", kind="generic",
        description="Add a guarded transition (e.g. a bounded retry loop) between two capabilities.",
        pattern=[PatternElement("src", capability="{from_capability}"),
                 PatternElement("dst", capability="{to_capability}")],
        slots={"from_capability": {"type": "enum", "values": ALL_CAPS},
               "to_capability": {"type": "enum", "values": ALL_CAPS},
               "guard": {"type": "enum", "values": loop_guards}},
        actions=[Action("add_transition", "src", {"to": "dst", "guard": "{guard}", "position": "first"})],
        postconditions=["bounded"],
        validation=[ValidationSpec("score", "increase")],
        status=RuleStatus.VALIDATED)
    for r in (insert, remove, prompt, tune, loop):
        r.origin = "seed"
    return [insert, prompt, tune, remove, loop]


def seed_diagnostics(domain: str = "qa") -> list[DiagnosticRule]:
    if domain == "swe":
        return [
            DiagnosticRule("D_unresolved", "AnalyzeUnresolvedIssue", "UnresolvedIssue",
                           [Condition("oracle.score", "<", 1.0)], 0.5, ["PatchGeneration"],
                           "The submitted patch does not make the issue's failing tests pass."),
            DiagnosticRule("D_localization", "AnalyzeWrongLocalization", "WrongFileLocalization",
                           [Condition("oracle.localization_hit", "==", False)], 0.7,
                           ["CodeSearch", "FileLocalization"],
                           "The files chosen for editing are not the ones that need to change."),
            DiagnosticRule("D_empty", "AnalyzeEmptyPatch", "EmptyPatch",
                           [Condition("obs.patch_empty", "==", True)], 0.7, ["PatchGeneration"],
                           "No applicable edit was produced (malformed or non-matching SEARCH/REPLACE blocks)."),
        ]
    return [
        DiagnosticRule("D_incorrect", "AnalyzeIncorrectAnswer", "IncorrectAnswer",
                       [Condition("oracle.score", "<", 1.0)], 0.5, ["AnswerSynthesis"],
                       "The delivered answer does not match the reference."),
        DiagnosticRule("D_missing_evidence", "AnalyzeMissingEvidence", "MissingEvidence",
                       [Condition("oracle.evidence_recall", "<", 1.0)], 0.7,
                       ["QueryGeneration", "EvidenceRetrieval"],
                       "Some documents required to support the answer were never retrieved."),
        DiagnosticRule("D_cost", "AnalyzeExcessiveToolCalls", "ExcessiveToolCalls",
                       [Condition("obs.search_budget_used", ">=", 0.8)], 0.6, ["EvidenceRetrieval"],
                       "The executor used most of its search budget."),
    ]


def seed_hots() -> list[HigherOrderTransformation]:
    H = HigherOrderTransformation
    return [
        H("HOT_reify", "ReifyValidatedApplication", "TransformationRule",
          "Turn a validated instantiation of a generic rule into a reusable, guarded specific rule.",
          ["ApplicationValidated"], ["CreateSpecificRule", "DeriveGuardFromContexts"], ["CreatorRegressionSuite"]),
        H("HOT_generalize", "GeneralizePattern", "TransformationRule",
          "Replace architecture-specific state names with semantic capabilities.",
          ["PatternUsesStateNames"], ["ReplaceNameWithCapability"], ["CreatorRegressionSuite"]),
        H("HOT_refine_guard", "RefineGuard", "TransformationRule",
          "Refine applicability when a rule helps in some contexts but not others.",
          ["RuleUsefulInSomeContexts", "RuleUselessInOthers", "DistinguishingFeatureFound"],
          ["PreserveRewrite", "RefineApplicabilityGuard", "AddCostBenefitCondition"],
          ["PreservePreviouslyValidatedUseCases", "ReduceUnnecessaryApplications"]),
        H("HOT_compose", "ComposeRules", "RuleLibrary",
          "Combine complementary rules that are repeatedly accepted together.",
          ["RulesCoApplied"], ["MergePatterns", "ConcatenateActions"], ["CreatorRegressionSuite"]),
        H("HOT_validation", "IntroduceValidation", "TransformationRule",
          "Add validation checks for side effects observed after application (e.g. cost).",
          ["UnmeasuredSideEffect"], ["AddValidationSpec"], []),
        H("HOT_conflict", "ResolveConflict", "RuleLibrary",
          "Add negative application conditions to rules that interfere with each other.",
          ["StaticConflictDetected"], ["AddNegativeCondition"], ["CreatorRegressionSuite"]),
        H("HOT_deprecate", "DeprecateRule", "TransformationRule",
          "Withdraw rules whose supporting evidence no longer holds.",
          ["LowSuccessRate|Suspect"], ["ChangeLifecycle"], []),
        H("HOT_diagnostic", "MineDiagnostic", "DiagnosticStrategy",
          "Introduce a diagnostic strategy for failures not explained by existing diagnostics.",
          ["UnexplainedFailureCluster"], ["CreateDiagnosticRule"], ["CreatorRegressionSuite"], uses_llm=True),
        H("HOT_synthesize", "SynthesizeRule", "RuleLibrary",
          "Synthesize a new rule (in the transformation DSL) for an unresolved failure type.",
          ["UnresolvedFailureType"], ["CreateRule"], ["StructuralWellFormedness"], uses_llm=True),
        H("HOT_specialize", "SpecializeForTaskSemantics", "TransformationRule",
          "Create a task-semantics-specific variant of a rule that fails on a new task type.",
          ["RuleFailsOnNewTaskType"], ["CloneRule", "AdaptActions", "GuardByTaskSemantics"],
          ["CreatorRegressionSuite"], uses_llm=True),
        H("HOT_selection", "TuneSelectionPolicy", "SelectionPolicy",
          "Prefer evidence-based selection once validated specific rules outperform LLM choice.",
          ["SpecificRulesOutperformGeneric"], ["SwitchStrategy"], []),
    ]


def initial_creator(domain: str = "qa") -> CreatorHarness:
    C = CreatorHarness(id="RepairHarnessCreator" if domain == "swe" else "ResearchHarnessCreator", version=0,
                       diagnostics=seed_diagnostics(domain), rules=seed_rules(domain), hots=seed_hots())
    C.metadata["domain"] = domain
    return C
