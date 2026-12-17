"""Trusted model interpreter and capability registry (Steps 4.14, 6.13-6.14, 7.5).

Runtime configuration gamma = <s, sigma, b>: current state, runtime store (slot -> value) and
remaining resources.  One step executes cap(s) on sigma, records an instrumentation event,
then selects the next state: guarded transitions in priority order, otherwise the unique
default.  Counter-consuming transitions fire only while the counter is positive (C5's ranking
function at run time).  The interpreter, the capability implementations and the
instrumentation are trusted infrastructure: creators can change executor *models* only.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Any

from ..domains.base import Domain, Edit, Task, Workspace, parse_edits, patch_hash
from ..llm import LLM, BudgetExhausted, parse_json
from . import guards
from .metamodel import CAPABILITIES, Executor, State


class HarnessError(RuntimeError):
    """Interpreter-level failure (counted by contract condition B1)."""


class CallLimit(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# Per-run LLM proxy: enforces B_E.max_llm_calls and accounts tokens for this run
# ---------------------------------------------------------------------------

class RunLLM:
    def __init__(self, llm: LLM, limit: int):
        self.llm, self.limit = llm, limit
        self.calls = self.prompt_tokens = self.completion_tokens = 0
        self.parse_errors = 0

    def _charge(self, resp):
        self.calls += 1
        self.prompt_tokens += resp.prompt_tokens
        self.completion_tokens += resp.completion_tokens

    def text(self, system: str, user: str, max_tokens: int = 1500) -> str:
        if self.calls >= self.limit:
            raise CallLimit("LLM call budget of the executor exhausted")
        resp = self.llm.chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                             json_mode=False, max_tokens=max_tokens)
        self._charge(resp)
        return resp.text

    def json(self, system: str, user: str, max_tokens: int = 600) -> Any:
        if self.calls >= self.limit:
            raise CallLimit("LLM call budget of the executor exhausted")
        resp = self.llm.chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                             json_mode=True, max_tokens=max_tokens)
        self._charge(resp)
        try:
            return parse_json(resp.text)
        except ValueError:
            self.parse_errors += 1
            return None

    @property
    def tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


@dataclass
class Env:
    task: Task
    ws: Workspace
    domain: Domain
    llm: RunLLM


# ---------------------------------------------------------------------------
# Capability implementations (trusted registry)
# ---------------------------------------------------------------------------

SYS = ("You are a careful software engineer working on a Python repository. "
       "Follow the requested output format exactly.")


def _extra(state: State) -> str:
    return f"\nAdditional guidance: {state.instruction.strip()}\n" if state.instruction.strip() else ""


def _candidates_block(env: Env, files: list[str], outlines: bool) -> str:
    lines = []
    for f in files:
        lines.append(f"- {f}" + (f": {env.ws.outline_text(f)}" if outlines else ""))
    return "\n".join(lines)


def cap_intake(state, sigma, env):
    return {"issue": env.task.issue}


def cap_code_search(state, sigma, env):
    k = state.param("top_k")
    query = sigma["issue"]
    a = sigma.get("analysis") or {}
    if a:
        query += " " + " ".join(str(x) for x in (a.get("suspect_functions") or []) + (a.get("suspect_files") or []))
    hits = env.ws.search(query, k)
    if state.param("use_issue_paths"):
        mentioned = env.ws.mentioned_files(sigma["issue"])
        hits = mentioned + [h for h in hits if h not in mentioned]
        hits = hits[:max(k, len(mentioned))]
    if not hits:
        hits = env.ws.source_files()[:k]
    return {"search_results": hits}


def _analysis_text(a: dict | None) -> str:
    if not a:
        return ""
    keys = ("symptom", "root_cause", "suspect_files", "suspect_functions", "multiple_locations")
    return "Issue analysis:\n" + "\n".join(f"  {k}: {a.get(k)}" for k in keys if a.get(k) not in (None, "", []))


def cap_issue_analysis(state, sigma, env):
    cands = sigma["search_results"]
    listed = env.ws.source_files()
    if len(listed) > 40:      # large repositories: list the search results and the files the issue points at
        listed = list(dict.fromkeys(list(cands) + env.ws.mentioned_files(sigma["issue"])))[:40]
    user = (f"Issue report:\n{sigma['issue']}\n\nRepository files (with their functions):\n"
            f"{_candidates_block(env, listed, state.param('show_outlines'))}\n\n"
            "Separate the reported SYMPTOM (where the problem is observed) from its likely ROOT CAUSE "
            "(the code that actually computes the wrong value). The function named in the issue often only "
            "calls the defective helper. Consider whether several places share the defect.\n"
            f"Search results (most relevant first): {', '.join(cands)}\n{_extra(state)}"
            'Reply with JSON: {"symptom": str, "root_cause": str, "suspect_files": [paths], '
            '"suspect_functions": [names], "multiple_locations": bool}')
    out = env.llm.json(SYS, user, 500)
    if not isinstance(out, dict):
        out = {"symptom": "", "root_cause": "", "suspect_files": [], "suspect_functions": []}
    files = [f for f in (out.get("suspect_files") or []) if isinstance(f, str) and f in env.ws.files]
    out["suspect_files"] = files
    return {"analysis": out}


def cap_file_localization(state, sigma, env):
    n = state.param("n_files")
    cands = list(sigma["search_results"])
    a = sigma.get("analysis")
    for f in (a or {}).get("suspect_files", []):
        if f not in cands:
            cands.append(f)
    user = (f"Issue report:\n{sigma['issue']}\n\n{_analysis_text(a)}\n\nCandidate files:\n"
            f"{_candidates_block(env, cands, state.param('show_outlines'))}\n\n"
            f"Select the file(s) that must be edited to fix the issue (at most {n}).{_extra(state)}\n"
            'Reply with JSON: {"files": [paths]}')
    out = env.llm.json(SYS, user, 200)
    files = []
    if isinstance(out, dict):
        for f in out.get("files") or []:
            if isinstance(f, str):
                f = f.strip().lstrip("./")
                if f in env.ws.files and f not in files and not env.ws.is_test(f):
                    files.append(f)
    if not files:
        files = cands[:1]
    return {"selected_files": files[:n]}


def cap_element_localization(state, sigma, env):
    m = state.param("max_elements")
    blocks = []
    for f in sigma["selected_files"]:
        blocks.append(f"{f}: " + ", ".join(e.name for e in env.ws.outline(f)))
    user = (f"Issue report:\n{sigma['issue']}\n\n{_analysis_text(sigma.get('analysis'))}\n\n"
            "Functions and classes in the selected files:\n" + "\n".join(blocks) +
            f"\n\nSelect at most {m} functions/methods that must change.{_extra(state)}\n"
            'Reply with JSON: {"elements": ["path::name", ...]}')
    out = env.llm.json(SYS, user, 200)
    els = []
    if isinstance(out, dict):
        for x in out.get("elements") or []:
            if isinstance(x, str) and "::" in x:
                f, name = x.split("::", 1)
                f = f.strip()
                if any(e.name == name.strip() for e in env.ws.outline(f)):
                    els.append(f"{f}::{name.strip()}")
    return {"elements": els[:m]}


def cap_context_retrieval(state, sigma, env):
    budget = state.param("max_chars")
    files = sigma["selected_files"]
    elements = sigma.get("elements") or []
    parts, used = [], 0
    shown_defs: set[str] = set()

    def add(title, text):
        nonlocal used
        if used >= budget:
            return False
        text = text[: max(0, budget - used)]
        parts.append(f"### {title}\n```python\n{text}\n```")
        used += len(text)
        shown_defs.add(title)
        return True

    for f in files:
        els = [e.split("::", 1)[1] for e in elements if e.startswith(f + "::")]
        if els:
            for el in env.ws.outline(f):
                if el.name in els:
                    add(f"{f} ({el.name}, lines {el.start}-{el.end})", env.ws.read(f, max(1, el.start - 2), el.end + 1))
        else:
            add(f, env.ws.read(f))
    if state.param("follow_calls"):
        idx = env.ws.definition_index()
        called = set()
        for f in files:
            for el in env.ws.outline(f):
                called.update(el.calls)
        for name in sorted(called):
            for d in idx.get(name, []):
                if d.file in files:
                    continue
                add(f"{d.file} ({d.name}, called from the selected code)", env.ws.read(d.file, d.start, d.end))
    return {"context": "\n\n".join(parts), "context_truncated": used >= budget}


def _code_block(text: str) -> str:
    m = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
    return (m.group(1) if m else text).strip()


def cap_reproduction(state, sigma, env):
    mods = ", ".join(f[:-3].replace("/", ".") for f in env.ws.source_files() if not f.endswith("__init__.py"))
    user = (f"Issue report:\n{sigma['issue']}\n\nModules: {mods}\n\nWrite a short self-contained Python "
            "snippet (imports + assert statements, no test framework) that FAILS on the buggy code and "
            "PASSES once the issue is fixed. Only check behaviour stated in the issue." + _extra(state) +
            "\nReply with a single ```python code block.")
    code = _code_block(env.llm.text(SYS, user, 400))
    try:
        compile(code, "reproduction", "exec")
    except SyntaxError:
        code = ""
    return {"reproduction": code}


def cap_patch_generation(state, sigma, env):
    feedback = ""
    v = sigma.get("validation")
    if v and v.get("status") == "FAIL":
        feedback = ("\nYour previous patch failed validation:\n" + "\n".join(v.get("messages", [])[:4]) +
                    "\nPrevious patch:\n" + sigma.get("patch_text", "")[:2000] + "\nWrite a corrected patch.\n")
    repro = sigma.get("reproduction")
    user = (f"Issue report:\n{sigma['issue']}\n\n{_analysis_text(sigma.get('analysis'))}\n\n"
            f"Relevant code:\n{sigma['context']}\n"
            + (f"\nA reproduction check for this issue:\n```python\n{repro}\n```\n" if repro else "")
            + feedback +
            f"\nFix the root cause of the issue with at most {state.param('max_edits')} edits. Do not edit tests."
            f"{_extra(state)}\nUse this exact format for every edit (SEARCH must copy existing lines exactly):\n"
            "FILE: path/to/file.py\n<<<<<<< SEARCH\nexisting lines\n=======\nnew lines\n>>>>>>> REPLACE\n")
    text = env.llm.text(SYS, user, 1500)
    edits = [e for e in parse_edits(text) if not env.ws.is_test(e.file)][: state.param("max_edits")]
    return {"patch": [e.__dict__ for e in edits], "patch_text": text if edits else ""}


def cap_patch_validation(state, sigma, env):
    edits = [Edit(**e) for e in sigma["patch"]]
    res = env.domain.visible_check(env.task, edits, state.param("level"), sigma.get("reproduction"))
    return {"validation": res}


def cap_deliver(state, sigma, env):
    return {"submission": {"patch": sigma["patch"], "validated": _fresh_pass(sigma)}}


def cap_abort(state, sigma, env):
    return {"submission": {"patch": [], "validated": False}}


REGISTRY = {
    "Intake": cap_intake, "CodeSearch": cap_code_search, "IssueAnalysis": cap_issue_analysis,
    "FileLocalization": cap_file_localization, "ElementLocalization": cap_element_localization,
    "ContextRetrieval": cap_context_retrieval, "ReproductionTest": cap_reproduction,
    "PatchGeneration": cap_patch_generation, "PatchValidation": cap_patch_validation,
    "Deliver": cap_deliver, "Abort": cap_abort,
}


def _fresh_pass(sigma) -> bool:
    v = sigma.get("validation")
    if not v or v.get("status") != "PASS":
        return False
    edits = [Edit(**e) for e in sigma.get("patch") or []]
    return v.get("patch_hash") == patch_hash(edits)


# ---------------------------------------------------------------------------
# Interpreter
# ---------------------------------------------------------------------------

@dataclass
class RunResult:
    task_id: str
    edits: list[Edit]
    trace: list[dict]
    steps: int
    llm_calls: int
    tokens: int
    harness_error: str = ""
    terminal: str = ""
    validated: bool = False
    store_summary: dict = field(default_factory=dict)
    seconds: float = 0.0


def _atom_value(atom: str, sigma: dict, llm: RunLLM, e: Executor) -> bool:
    if atom == "patch_valid":
        return _fresh_pass(sigma)
    if atom == "patch_invalid":
        return "validation" in sigma and not _fresh_pass(sigma)
    if atom == "patch_empty":
        return not sigma.get("patch")
    if atom == "patch_nonempty":
        return bool(sigma.get("patch"))
    if atom == "analysis_set":
        return bool(sigma.get("analysis"))
    if atom == "budget_available":
        return llm.calls < e.budget.max_llm_calls
    raise HarnessError(f"unknown guard atom {atom}")


def _summarize(v: Any) -> Any:
    if isinstance(v, str):
        return v[:160]
    if isinstance(v, list):
        return [_summarize(x) for x in v[:8]]
    if isinstance(v, dict):
        return {k: _summarize(x) for k, x in list(v.items())[:8]}
    return v


def run(e: Executor, task: Task, domain: Domain, llm: LLM) -> RunResult:
    """Execute executor model ``e`` on ``task`` (one episode)."""
    ws = domain.workspace(task)
    rl = RunLLM(llm, e.budget.max_llm_calls)
    env = Env(task, ws, domain, rl)
    sigma: dict[str, Any] = {}
    counters = dict(e.counters)
    trace: list[dict] = []
    s = e.initial
    steps, err, t0 = 0, "", time.time()
    try:
        while True:
            steps += 1
            if steps > e.budget.max_steps:
                raise HarnessError("step budget exhausted")
            state = e.state(s)
            spec = CAPABILITIES[state.capability]
            missing = [x for x in spec.inputs if x not in sigma]
            if missing:
                raise HarnessError(f"{s}: missing inputs {missing}")
            calls0, tok0 = rl.calls, rl.tokens
            ev = {"state": s, "cap": state.capability}
            try:
                out = REGISTRY[state.capability](state, sigma, env)
            except CallLimit as ex:
                ev["error"] = str(ex)
                out = {}
                if spec.terminal is False and state.capability == "PatchGeneration" and "patch" not in sigma:
                    out = {"patch": [], "patch_text": ""}
            for k in spec.kills:
                sigma.pop(k, None)
            sigma.update(out)
            ev.update({"outputs": {k: _summarize(v) for k, v in out.items()},
                       "llm_calls": rl.calls - calls0, "tokens": rl.tokens - tok0})
            trace.append(ev)
            if spec.terminal:
                break
            nxt = None
            for t in sorted((t for t in e.outgoing(s) if not t.is_default), key=lambda t: t.priority):
                if t.consumes is not None and counters.get(t.consumes, 0) <= 0:
                    continue
                ok = guards.evaluate(t.guard, lambda a, t=t: (counters.get(t.consumes, 0) > 0) if a == "retries_left"
                                     else _atom_value(a, sigma, rl, e))
                if ok:
                    if t.consumes is not None:
                        counters[t.consumes] -= 1
                    nxt = t.target
                    break
            if nxt is None:
                defaults = [t for t in e.outgoing(s) if t.is_default]
                if len(defaults) != 1:
                    raise HarnessError(f"{s}: no unique default continuation")
                nxt = defaults[0].target
            s = nxt
    except BudgetExhausted:
        raise
    except HarnessError as ex:
        err = str(ex)
    except Exception as ex:  # capability crash = harness error
        err = f"{type(ex).__name__}: {ex}"
    edits = [Edit(**d) for d in (sigma.get("submission") or {}).get("patch", sigma.get("patch") or [])] \
        if not err else [Edit(**d) for d in sigma.get("patch") or []]
    summary = {
        "search_results": sigma.get("search_results", []),
        "selected_files": sigma.get("selected_files", []),
        "elements": sigma.get("elements", []),
        "analysis_files": (sigma.get("analysis") or {}).get("suspect_files", []),
        "has_analysis": bool(sigma.get("analysis")),
        "has_reproduction": bool(sigma.get("reproduction")),
        "validation": (sigma.get("validation") or {}).get("status"),
        "validation_messages": (sigma.get("validation") or {}).get("messages", [])[:2],
        "context_truncated": bool(sigma.get("context_truncated")),
        "patch_files": sorted({x.file for x in edits}),
        "attempts": sum(1 for ev in trace if ev["cap"] == "PatchGeneration"),
        "parse_errors": rl.parse_errors,
        "call_limit_hit": any("error" in ev for ev in trace),
    }
    return RunResult(task.id, edits, trace, steps, rl.calls, rl.tokens, err,
                     trace[-1]["cap"] if trace else "", _fresh_pass(sigma), summary, time.time() - t0)
