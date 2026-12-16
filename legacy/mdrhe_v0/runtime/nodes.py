"""Capability implementations used by generated/interpreted executor harnesses.

Each node = editable *instruction* (part of the executor model, evolvable) + fixed
*I/O contract* (part of the stable infrastructure, not evolvable). Every system prompt
starts with ``ROLE: <name>`` so mocks and trace analysis can identify the node.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Callable

from ..llm import LLM
from ..metamodels.executor import Capability, ExecutorHarness, State

DEFAULT_INSTRUCTIONS: dict[Capability, str] = {
    Capability.DECOMPOSE: "Break the question into the separate factual sub-questions that must each be answered.",
    Capability.PLAN: "Plan the distinct pieces of information that must be looked up to answer the question.",
    Capability.QUERY_GENERATION: "Write a short keyword search query to find documents answering the question.",
    Capability.QUERY_EXPANSION: "Write alternative phrasings of each search query to improve recall.",
    Capability.EVIDENCE_FILTER: "Select the documents that are relevant to the question.",
    Capability.EVIDENCE_VERIFICATION: "Check whether the documents support every requirement of the question.",
    Capability.COVERAGE_ESTIMATION: "Estimate whether all items requested by the question have been found.",
    Capability.ANSWER_SYNTHESIS: "Answer the question using only the documents.",
}

FORMATS: dict[Capability, str] = {
    Capability.DECOMPOSE: 'Reply with JSON: {"subquestions": ["...", "..."]}',
    Capability.PLAN: 'Reply with JSON: {"subquestions": ["...", "..."]}',
    Capability.QUERY_GENERATION: 'Reply with JSON: {"queries": ["..."]}',
    Capability.QUERY_EXPANSION: 'Reply with JSON: {"queries": ["...", "..."]}',
    Capability.EVIDENCE_FILTER: 'Reply with JSON: {"relevant_ids": ["D001", "..."]}',
    Capability.EVIDENCE_VERIFICATION: (
        'Reply with JSON: {"requirements": [{"requirement": "...", "supported": true, "doc_ids": ["D001"]}], '
        '"complete": true, "missing": ["requirement not yet supported"], "candidate_answer": "..."}'),
    Capability.COVERAGE_ESTIMATION: (
        'Reply with JSON: {"items_found": ["..."], "likely_more": true, "next_queries": ["..."]}'),
    Capability.ANSWER_SYNTHESIS: (
        'Reply with JSON: {"answer": "...", "supporting_doc_ids": ["D001"]}. If the question asks for '
        'several items, "answer" must be a JSON list of strings. Give only the answer entity, not a sentence.'),
}

PER_RECORD_SUFFIX = ("The question asks for a COLLECTION of items. Verify each candidate item separately "
                     "against all constraints, list items still to be searched for in \"missing\", and set "
                     "\"complete\" to true only if no further qualifying items are likely to exist.")


class ExecutorStepLimit(RuntimeError):
    pass


@dataclass
class RunContext:
    question: str
    max_search_calls: int
    max_steps: int
    max_llm_calls: int
    subquestions: list[str] = field(default_factory=list)
    queries: list[str] = field(default_factory=list)          # pending
    query_history: list[str] = field(default_factory=list)
    documents: dict[str, str] = field(default_factory=dict)
    verdict: dict[str, Any] | None = None
    coverage: dict[str, Any] | None = None
    answer: Any = None
    supporting: list[str] = field(default_factory=list)
    status: str = "running"
    search_calls: int = 0
    llm_calls: int = 0
    steps: int = 0
    verification_rounds: int = 0
    coverage_rounds: int = 0
    format_errors: int = 0
    trace: list[dict[str, Any]] = field(default_factory=list)

    @property
    def budget_available(self) -> bool:
        return (self.search_calls < self.max_search_calls and self.steps < self.max_steps - 3
                and self.llm_calls < self.max_llm_calls - 2)


@dataclass
class Env:
    llm: LLM
    search: Callable[[str, int], list[str]]
    docs: dict[str, str]


def _system(cap: Capability, state: State, extra: str = "") -> str:
    # A state instruction refines the default; a leading "!" replaces it entirely.
    own = state.instruction.strip()
    if own.startswith("!"):
        instr = own[1:].strip()
    else:
        instr = (DEFAULT_INSTRUCTIONS.get(cap, "") + "\n" + own).strip()
    return f"ROLE: {cap.value}\n{instr}\n{extra}\n{FORMATS.get(cap, '')}".strip()


def _ask(ctx: RunContext, env: Env, cap: Capability, state: State, user: str, extra: str = "",
         max_tokens: int = 400) -> dict | None:
    if ctx.llm_calls >= ctx.max_llm_calls:
        raise ExecutorStepLimit("executor LLM-call limit reached")
    ctx.llm_calls += 1
    try:
        out = env.llm.json(_system(cap, state, extra), user, max_tokens=max_tokens)
    except ValueError:
        ctx.format_errors += 1
        return None
    if not isinstance(out, dict):
        ctx.format_errors += 1
        return None
    return out


def _docs_block(ctx: RunContext, limit: int) -> str:
    items = list(ctx.documents.items())[:limit]
    if not items:
        return "(no documents)"
    return "\n".join(f"[{k}] {v}" for k, v in items)


def _strs(x: Any) -> list[str]:
    if isinstance(x, str):
        return [x] if x.strip() else []
    if isinstance(x, list):
        out = []
        for i in x:
            if isinstance(i, str) and i.strip():
                out.append(i.strip())
            elif isinstance(i, list):
                out.extend(_strs(i))
            elif isinstance(i, dict):
                v = next((vv for vv in i.values() if isinstance(vv, str)), None)
                if v:
                    out.append(v)
        return out
    return []


def _nq(q: str) -> str:
    return " ".join(sorted(set(re.findall(r"[a-z0-9]+", q.lower()))))


# ---------------------------------------------------------------------------
# node implementations
# ---------------------------------------------------------------------------

def n_intake(ctx, state, env):
    return {"question": ctx.question}


def n_decompose(ctx, state, env):
    k = state.param("max_subquestions")
    out = _ask(ctx, env, state.capability, state, f"Question: {ctx.question}",
               f"Return at most {k} sub-questions.")
    ctx.subquestions = _strs((out or {}).get("subquestions"))[:k]
    return {"subquestions": ctx.subquestions}


def n_query_generation(ctx, state, env):
    n = state.param("n_queries")
    parts = [f"Question: {ctx.question}"]
    if ctx.subquestions:
        parts.append("Sub-questions:\n" + "\n".join(f"- {s}" for s in ctx.subquestions))
        want = n * len(ctx.subquestions)
        extra = f"Write {n} query per sub-question ({want} queries in total)."
    else:
        want = n
        extra = f"Write {n} query." if n == 1 else f"Write {n} different queries."
    if ctx.verdict and ctx.verdict.get("missing"):
        parts.append("Still missing evidence for:\n" + "\n".join(f"- {m}" for m in _strs(ctx.verdict["missing"])))
        want = max(want, min(4, len(_strs(ctx.verdict["missing"]))))
        extra += " Focus the queries on the missing evidence."
    if ctx.coverage and ctx.coverage.get("items_found"):
        parts.append("Items already found: " + ", ".join(_strs(ctx.coverage["items_found"])))
        extra += " Target items not found yet."
    if ctx.query_history:
        parts.append("Queries already issued: " + "; ".join(ctx.query_history[-8:]))
    out = _ask(ctx, env, state.capability, state, "\n".join(parts), extra)
    qs = _strs((out or {}).get("queries"))[:max(1, want)]
    if not qs:
        qs = [ctx.question]
    ctx.queries = ctx.queries + qs
    return {"queries": qs}


def n_query_expansion(ctx, state, env):
    k = state.param("k")
    if not ctx.queries:
        return {"queries": []}
    out = _ask(ctx, env, state.capability, state,
               "Queries:\n" + "\n".join(f"- {q}" for q in ctx.queries),
               f"Write {k} alternative queries for each query.")
    extra = _strs((out or {}).get("queries"))[:k * len(ctx.queries)]
    ctx.queries = ctx.queries + extra
    return {"added": extra}


def n_dedup(ctx, state, env):
    seen = {_nq(q) for q in ctx.query_history}
    kept = []
    for q in ctx.queries:
        key = _nq(q)
        if key not in seen:
            kept.append(q)
            seen.add(key)
    removed = len(ctx.queries) - len(kept)
    ctx.queries = kept
    return {"removed": removed, "queries": kept}


def n_retrieve(ctx, state, env):
    k = state.param("top_k")
    pending = ctx.queries or [ctx.question]
    new_docs = []
    issued = []
    for q in pending:
        if ctx.search_calls >= ctx.max_search_calls:
            break
        ctx.search_calls += 1
        issued.append(q)
        for d in env.search(q, k):
            if d not in ctx.documents:
                ctx.documents[d] = env.docs[d]
                new_docs.append(d)
    ctx.query_history.extend(issued)
    ctx.queries = []
    return {"issued": issued, "new_docs": new_docs}


def n_filter(ctx, state, env):
    keep = state.param("keep")
    if not ctx.documents:
        return {"kept": []}
    out = _ask(ctx, env, state.capability, state,
               f"Question: {ctx.question}\nDocuments:\n{_docs_block(ctx, 30)}",
               f"Select at most {keep} documents.")
    ids = [i for i in _strs((out or {}).get("relevant_ids")) if i in ctx.documents][:keep]
    if ids:
        ctx.documents = {i: ctx.documents[i] for i in ids}
    return {"kept": list(ctx.documents)}


def n_aggregate(ctx, state, env):
    seen, docs = set(), {}
    for k, v in ctx.documents.items():
        if v not in seen:
            seen.add(v)
            docs[k] = v
    ctx.documents = docs
    return {"documents": len(docs)}


def n_verify(ctx, state, env):
    mode = state.param("mode")
    ctx.verification_rounds += 1
    parts = [f"Question: {ctx.question}"]
    if ctx.subquestions:
        parts.append("Sub-questions:\n" + "\n".join(f"- {s}" for s in ctx.subquestions))
    parts.append(f"Documents:\n{_docs_block(ctx, 30)}")
    out = _ask(ctx, env, state.capability, state, "\n".join(parts),
               PER_RECORD_SUFFIX if mode == "per_record" else "", max_tokens=600) or {}
    complete = bool(out.get("complete", False))
    missing = _strs(out.get("missing"))
    if missing and complete and mode == "per_record":
        complete = False
    ctx.verdict = {"complete": complete, "missing": missing,
                   "candidate_answer": out.get("candidate_answer"),
                   "requirements": out.get("requirements") if isinstance(out.get("requirements"), list) else [],
                   "round": ctx.verification_rounds}
    return {"complete": complete, "missing": missing}


def n_coverage(ctx, state, env):
    ctx.coverage_rounds += 1
    out = _ask(ctx, env, state.capability, state,
               f"Question: {ctx.question}\nDocuments:\n{_docs_block(ctx, 30)}\n"
               f"Queries already issued: {'; '.join(ctx.query_history[-8:])}", max_tokens=500) or {}
    items = _strs(out.get("items_found"))
    likely_more = bool(out.get("likely_more", False))
    nxt = [q for q in _strs(out.get("next_queries")) if _nq(q) not in {_nq(h) for h in ctx.query_history}][:3]
    sufficient = (not likely_more) or ctx.coverage_rounds >= state.param("max_rounds") or not nxt
    ctx.coverage = {"items_found": items, "sufficient": sufficient}
    if not sufficient:
        ctx.queries = ctx.queries + nxt
    return {"items_found": items, "sufficient": sufficient}


def n_synthesize(ctx, state, env):
    max_docs = state.param("max_docs")
    fmt = state.param("answer_format")
    parts = [f"Question: {ctx.question}", f"Documents:\n{_docs_block(ctx, max_docs)}"]
    if ctx.verdict:
        sup = [r for r in ctx.verdict.get("requirements", []) if isinstance(r, dict)]
        if sup:
            parts.append("Verification notes: " + json.dumps(sup)[:800])
        if ctx.verdict.get("candidate_answer"):
            parts.append(f"Verified candidate: {ctx.verdict['candidate_answer']}")
    if ctx.coverage and ctx.coverage.get("items_found"):
        parts.append("Items found so far: " + ", ".join(_strs(ctx.coverage["items_found"])))
    extra = {"single": "Give exactly one answer.", "list": "Give a list of all qualifying items."}.get(fmt, "")
    out = _ask(ctx, env, state.capability, state, "\n".join(parts), extra) or {}
    ans = out.get("answer")
    if isinstance(ans, list):
        ans = _strs(ans)
    elif ans is not None:
        ans = str(ans)
    ctx.answer = ans if ans not in (None, "") else (ctx.verdict or {}).get("candidate_answer") or ""
    ctx.supporting = [i for i in _strs(out.get("supporting_doc_ids")) if i in ctx.documents]
    return {"answer": ctx.answer}


def n_deliver(ctx, state, env):
    ctx.status = "answered"
    return {"status": "answered"}


def n_report_insufficient(ctx, state, env):
    if ctx.answer in (None, "", []):
        try:
            n_synthesize(ctx, State("fallback", Capability.ANSWER_SYNTHESIS), env)
        except ExecutorStepLimit:
            pass
    ctx.status = "insufficient"
    return {"status": "insufficient"}


NODE_IMPLS: dict[Capability, Callable] = {
    Capability.INTAKE: n_intake,
    Capability.DECOMPOSE: n_decompose,
    Capability.PLAN: n_decompose,
    Capability.QUERY_GENERATION: n_query_generation,
    Capability.QUERY_EXPANSION: n_query_expansion,
    Capability.DEDUPLICATE_QUERIES: n_dedup,
    Capability.EVIDENCE_RETRIEVAL: n_retrieve,
    Capability.EVIDENCE_FILTER: n_filter,
    Capability.AGGREGATION: n_aggregate,
    Capability.EVIDENCE_VERIFICATION: n_verify,
    Capability.COVERAGE_ESTIMATION: n_coverage,
    Capability.ANSWER_SYNTHESIS: n_synthesize,
    Capability.DELIVER: n_deliver,
    Capability.REPORT_INSUFFICIENT: n_report_insufficient,
}


def eval_guard_atom(atom: str, ctx: RunContext) -> bool:
    if atom == "always":
        return True
    if atom == "evidence_complete":
        return bool(ctx.verdict and ctx.verdict.get("complete"))
    if atom == "evidence_incomplete":
        return bool(ctx.verdict) and not ctx.verdict.get("complete")
    if atom == "coverage_sufficient":
        return bool(ctx.coverage and ctx.coverage.get("sufficient"))
    if atom == "coverage_insufficient":
        return bool(ctx.coverage) and not ctx.coverage.get("sufficient")
    if atom == "budget_available":
        return ctx.budget_available
    if atom == "budget_exhausted":
        return not ctx.budget_available
    if atom == "has_subquestions":
        return bool(ctx.subquestions)
    if atom in ("patch_valid", "patch_invalid", "has_locations"):
        from .swe_nodes import eval_guard_atom as swe_atom
        return bool(swe_atom(atom, ctx)) if hasattr(ctx, "edits") else False
    return False


def eval_guard(guard: str, ctx: RunContext) -> bool:
    from ..metamodels.executor import guard_atoms
    return all(eval_guard_atom(a, ctx) == pos for pos, a in guard_atoms(guard))


def next_state(E: ExecutorHarness, name: str, ctx: RunContext) -> str | None:
    for t in E.outgoing(name):
        if eval_guard(t.guard, ctx):
            return t.target
    return None
