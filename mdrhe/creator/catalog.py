"""Shared description of the executor modelling language shown to creator LLMs."""
from __future__ import annotations

from ..metamodels.executor import PARAM_SCHEMA, Capability

CAP_DOC = {
    Capability.INTAKE: "receives the question (initial state)",
    Capability.DECOMPOSE: "splits the question into separate factual sub-questions",
    Capability.PLAN: "plans the pieces of information to look up (like Decompose)",
    Capability.QUERY_GENERATION: "writes search queries (one per sub-question if sub-questions exist; targets missing evidence after verification)",
    Capability.QUERY_EXPANSION: "adds alternative phrasings of the queries",
    Capability.DEDUPLICATE_QUERIES: "drops queries already issued (no LLM call)",
    Capability.EVIDENCE_RETRIEVAL: "runs BM25 document search for each pending query",
    Capability.EVIDENCE_FILTER: "LLM keeps only documents it judges relevant",
    Capability.AGGREGATION: "merges duplicate documents (no LLM call)",
    Capability.EVIDENCE_VERIFICATION: "checks every requirement of the question is supported by documents; sets complete/missing (enables guards evidence_complete / evidence_incomplete)",
    Capability.COVERAGE_ESTIMATION: "for collection questions: estimates if all items were found and proposes next queries (enables guards coverage_sufficient / coverage_insufficient)",
    Capability.ANSWER_SYNTHESIS: "writes the final answer from the documents and verification notes",
    Capability.DELIVER: "returns the answer (terminal)",
    Capability.REPORT_INSUFFICIENT: "returns a best-effort answer flagged as insufficient (terminal)",
    Capability.CODE_SEARCH: "BM25 search over the repository's source files using the issue text (no LLM call); use_issue_paths='yes' puts files named in the issue/traceback first",
    Capability.FILE_LOCALIZATION: "LLM selects the n_files source files to edit from the search candidates (shown with their class/def outline)",
    Capability.ELEMENT_LOCALIZATION: "LLM selects the classes/functions to edit from the outlines of the localized files (makes ContextRetrieval show those elements; enables guard has_locations)",
    Capability.CONTEXT_RETRIEVAL: "reads code from the localized files: located elements if any, else the blocks most related to the issue (no LLM call)",
    Capability.ISSUE_ANALYSIS: "LLM explains root cause and fix plan; the plan is given to PatchGeneration",
    Capability.PATCH_GENERATION: "LLM writes SEARCH/REPLACE edits for the retrieved code; after a failed PatchValidation it receives the errors and its previous edits",
    Capability.PATCH_VALIDATION: "checks edits apply and the result compiles (check='lint' also flags new undefined names) without running tests; sets guards patch_valid / patch_invalid",
}

DOMAIN_TEXT = {
    "qa": "a question-answering search agent",
    "swe": "a software-repair agent that edits a Python repository to resolve a GitHub issue",
}
LOOP_TEXT = {
    "qa": ("Loop guards: 'evidence_incomplete and budget_available', 'coverage_insufficient and budget_available'. "
           "Every loop must include 'budget_available'."),
    "swe": ("Loop guards: 'patch_invalid and budget_available' (e.g. PatchValidation -> PatchGeneration repair loop). "
            "Every loop must include 'budget_available'."),
}


def param_doc(cap: Capability) -> str:
    out = []
    for k, spec in PARAM_SCHEMA.get(cap, {}).items():
        if isinstance(spec[0], tuple):
            out.append(f"{k} in {list(spec[0])} (default {spec[1]!r})")
        else:
            out.append(f"{k}: int {spec[1]}..{spec[2]} (default {spec[3]})")
    return ", ".join(out)


def catalog_text(domain: str = "qa") -> str:
    from ..metamodels.executor import domain_capabilities
    lines = [f"Executor domain: {DOMAIN_TEXT.get(domain, domain)}.",
             "Capabilities (state types) of the executor modelling language:"]
    for c in domain_capabilities(domain):
        p = param_doc(c)
        lines.append(f"- {c.value}: {CAP_DOC[c]}" + (f"; params: {p}" if p else ""))
    lines.append(LOOP_TEXT.get(domain, LOOP_TEXT["qa"]))
    return "\n".join(lines)
