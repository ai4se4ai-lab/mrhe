"""Runtime implementations of the software-repair capability family (SWE-bench domain).

Edits use a SEARCH/REPLACE format; the delivered answer is a unified diff against the
repository at the base commit.  Nothing here runs repository tests: the executor only
gets oracle-free feedback (edit application, compilation, optional pyflakes lint).
"""
from __future__ import annotations

import ast
import difflib
import re
from dataclasses import dataclass, field
from typing import Any, Callable

from ..llm import LLM
from ..metamodels.executor import Capability, State
from .nodes import ExecutorStepLimit, RunContext, _strs

DEFAULT_INSTRUCTIONS = {
    Capability.FILE_LOCALIZATION: "Select the source files that must be edited to resolve the issue.",
    Capability.ELEMENT_LOCALIZATION: "Select the classes, methods or functions that must be edited to resolve the issue.",
    Capability.ISSUE_ANALYSIS: "Explain the root cause of the issue and how the code should be changed to fix it.",
    Capability.PATCH_GENERATION: "Fix the issue by editing the code shown. Make minimal, correct changes.",
}

FORMATS = {
    Capability.FILE_LOCALIZATION: 'Reply with JSON: {"files": ["path/to/file.py"]} using paths from the candidate list.',
    Capability.ELEMENT_LOCALIZATION: 'Reply with JSON: {"locations": [{"file": "path/to/file.py", "element": "ClassName.method_name"}]}',
    Capability.ISSUE_ANALYSIS: 'Reply with JSON: {"root_cause": "...", "fix_plan": "..."}',
    Capability.PATCH_GENERATION: (
        "Write each edit as a SEARCH/REPLACE block:\n"
        "FILE: path/to/file.py\n<<<<<<< SEARCH\n<exact existing lines, copied verbatim with indentation>\n"
        "=======\n<replacement lines>\n>>>>>>> REPLACE\n"
        "The SEARCH part must match the current file exactly (a few complete lines is enough). "
        "Do not include line numbers. Output only the blocks."),
}


@dataclass
class SWEContext(RunContext):
    candidate_files: list[str] = field(default_factory=list)
    files: list[str] = field(default_factory=list)
    locations: list[dict[str, str]] = field(default_factory=list)
    code_context: str = ""
    analysis: dict[str, Any] | None = None
    edits: list[dict[str, str]] = field(default_factory=list)
    validation: dict[str, Any] | None = None
    validation_rounds: int = 0
    generation_rounds: int = 0
    edit_failures: int = 0
    attempts: list[dict[str, Any]] = field(default_factory=list)   # every generated edit set


@dataclass
class SWEEnv:
    llm: LLM
    search: Callable[[str, int], list[str]]
    docs: dict[str, str]
    index: Any                                   # RepoIndex


def make_context(task, E) -> SWEContext:
    return SWEContext(task.question, E.policy.max_search_calls, E.policy.max_steps, E.policy.max_llm_calls)


def make_env(task, llm: LLM, charge_search: Callable[[int], None]) -> SWEEnv:
    from ..benchmarks.swebench_lite import repo_index
    idx = repo_index(task.id)

    def search(q: str, k: int) -> list[str]:
        charge_search(1)
        return idx.search(q, k)

    return SWEEnv(llm, search, {}, idx)


def _system(cap: Capability, state: State, extra: str = "") -> str:
    own = state.instruction.strip()
    instr = own[1:].strip() if own.startswith("!") else (DEFAULT_INSTRUCTIONS.get(cap, "") + "\n" + own).strip()
    return f"ROLE: {cap.value}\n{instr}\n{extra}\n{FORMATS.get(cap, '')}".strip()


def _count(ctx: RunContext) -> None:
    if ctx.llm_calls >= ctx.max_llm_calls:
        raise ExecutorStepLimit("executor LLM-call limit reached")
    ctx.llm_calls += 1


def _ask_json(ctx, env, state, user, extra="", max_tokens=500) -> dict:
    _count(ctx)
    try:
        out = env.llm.json(_system(state.capability, state, extra), user, max_tokens=max_tokens)
    except ValueError:
        ctx.format_errors += 1
        return {}
    if not isinstance(out, dict):
        ctx.format_errors += 1
        return {}
    return out


def _issue(ctx, limit: int = 4000) -> str:
    q = ctx.question
    return q if len(q) <= limit else q[:limit] + "\n...(truncated)"


def skeleton(text: str, limit: int = 60, numbered: bool = False) -> list[str]:
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^(\s*)(class|def|async def)\s+(\w+)", line)
        if m:
            out.append((f"{i}: " if numbered else "") + line.rstrip().rstrip(":")[:110])
            if len(out) >= limit:
                break
    return out


# ---------------------------------------------------------------------------
# localisation
# ---------------------------------------------------------------------------

def n_code_search(ctx: SWEContext, state, env: SWEEnv):
    k = state.param("top_k")
    found = []
    if state.param("use_issue_paths") == "yes":
        for m in re.findall(r"([\w./-]+\.py)", ctx.question):
            f = env.index.resolve(m)
            if f and f not in found and f in env.index.code_files:
                found.append(f)
    if ctx.search_calls >= ctx.max_search_calls:
        raise ExecutorStepLimit("search budget exhausted")
    ctx.search_calls += 1
    for f in env.search(ctx.question, k):
        if f not in found:
            found.append(f)
    ctx.candidate_files = found[:max(k, len(found[:k]))]
    ctx.documents = {f: "" for f in ctx.candidate_files}       # retrieved artefacts (for evidence recall)
    return {"candidate_files": ctx.candidate_files[:10]}


def n_file_localization(ctx: SWEContext, state, env: SWEEnv):
    n = state.param("n_files")
    cands = ctx.candidate_files or []
    lines = []
    for f in cands[:30]:
        sk = [s.strip() for s in skeleton(env.index.read(f) or "", 12)]
        lines.append(f"- {f}: " + "; ".join(sk)[:300])
    out = _ask_json(ctx, env, state, f"Issue:\n{_issue(ctx)}\n\nCandidate files:\n" + "\n".join(lines),
                    f"Select at most {n} file(s).")
    picked = []
    for p in _strs(out.get("files")):
        f = env.index.resolve(p)
        if f and f not in picked:
            picked.append(f)
    if not picked:
        picked = cands[:n]
        ctx.format_errors += 0 if out else 1
    ctx.files = picked[:n]
    for f in ctx.files:
        ctx.documents.setdefault(f, "")
    return {"files": ctx.files}


def n_element_localization(ctx: SWEContext, state, env: SWEEnv):
    m = state.param("max_locations")
    files = ctx.files or ctx.candidate_files[:1]
    blocks = []
    for f in files[:4]:
        blocks.append(f"### {f}\n" + "\n".join(skeleton(env.index.read(f) or "", 120, numbered=True)))
    out = _ask_json(ctx, env, state, f"Issue:\n{_issue(ctx, 3000)}\n\nFile outlines:\n" + "\n\n".join(blocks),
                    f"Give at most {m} locations.")
    locs = []
    for x in out.get("locations") or []:
        if isinstance(x, dict) and x.get("element"):
            f = env.index.resolve(str(x.get("file") or (files[0] if files else ""))) or (files[0] if files else None)
            if f:
                locs.append({"file": f, "element": str(x["element"]).split("(")[0].strip()})
    ctx.locations = locs[:m]
    return {"locations": ctx.locations}


def _element_span(lines: list[str], element: str) -> tuple[int, int] | None:
    parts = [p for p in re.split(r"[.:]", element) if p]
    if not parts:
        return None
    start, indent = 0, -1
    for part in parts:
        hit = None
        for i in range(start, len(lines)):
            mm = re.match(r"^(\s*)(?:class|def|async def)\s+" + re.escape(part) + r"\b", lines[i])
            if mm and len(mm.group(1)) > indent:
                hit = (i, len(mm.group(1)))
                break
        if hit is None:
            if part is parts[-1] and start == 0:
                return None
            continue
        start, indent = hit
    end = start + 1
    while end < len(lines):
        ln = lines[end]
        if ln.strip() and (len(ln) - len(ln.lstrip())) <= indent and not ln.lstrip().startswith(("#", ")", "]", "}")):
            break
        end += 1
    return start, end


def _blocks(text: str) -> list[tuple[int, int]]:
    """Split a file into top-level / method-level blocks."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if re.match(r"^(\s{0,4})(class|def|async def)\s+\w+", l)]
    if not starts or starts[0] != 0:
        starts = [0] + starts
    return [(s, (starts[k + 1] if k + 1 < len(starts) else len(lines))) for k, s in enumerate(starts)]


def _tokens(s: str) -> set[str]:
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    return {t for t in re.findall(r"[a-z_][a-z0-9_]{2,}", s.lower())}


def n_context_retrieval(ctx: SWEContext, state, env: SWEEnv):
    cl = state.param("context_lines")
    budget = state.param("max_chars")
    files = ctx.files or ctx.candidate_files[:1]
    if ctx.search_calls >= ctx.max_search_calls:
        raise ExecutorStepLimit("search budget exhausted")
    ctx.search_calls += 1
    parts: list[str] = []
    per_file = max(800, budget // max(1, len(files)))
    issue_toks = _tokens(ctx.question)
    for f in files:
        text = env.index.read(f) or ""
        lines = text.splitlines()
        spans = []
        for loc in ctx.locations:
            if loc["file"] == f:
                sp = _element_span(lines, loc["element"])
                if sp:
                    spans.append((max(0, sp[0] - cl // 4), min(len(lines), sp[1], sp[0] + 3 * cl + 20)))
        if not spans:
            if len(text) <= per_file:
                spans = [(0, len(lines))]
            else:
                ranked = sorted(_blocks(text), key=lambda b: -len(issue_toks & _tokens("\n".join(lines[b[0]:b[1]]))))
                used = 0
                for b in ranked:
                    seg = b[0], min(b[1], b[0] + 3 * cl + 20)
                    size = sum(len(x) + 1 for x in lines[seg[0]:seg[1]])
                    if used + size > per_file and spans:
                        continue
                    spans.append(seg)
                    used += size
                    if used >= per_file:
                        break
        spans.sort()
        merged: list[list[int]] = []
        for a, b in spans:
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        chunk = []
        for a, b in merged:
            if a > 0:
                chunk.append("...")
            chunk.extend(lines[a:b])
        if merged and merged[-1][1] < len(lines):
            chunk.append("...")
        body = "\n".join(chunk)
        parts.append(f"FILE: {f}\n{body[:per_file + 2000]}")
    ctx.code_context = "\n\n".join(parts)[:budget + 4000]
    return {"files": files, "chars": len(ctx.code_context)}


def n_issue_analysis(ctx: SWEContext, state, env: SWEEnv):
    user = f"Issue:\n{_issue(ctx)}"
    if ctx.code_context:
        user += f"\n\nRelevant code:\n{ctx.code_context[:6000]}"
    out = _ask_json(ctx, env, state, user, max_tokens=500)
    ctx.analysis = {k: str(out.get(k, ""))[:1500] for k in ("root_cause", "fix_plan")} if out else None
    return {"analysis": ctx.analysis}


# ---------------------------------------------------------------------------
# patching
# ---------------------------------------------------------------------------

_BLOCK = re.compile(r"(?:FILE:\s*(?P<file>\S+)\s*\n)?(?:```\w*\n)?<<<<<<<\s*SEARCH[^\n]*\n(?P<search>.*?)\n?=======\s*\n"
                    r"(?P<replace>.*?)\n?>>>>>>>\s*REPLACE", re.S)


def parse_edits(text: str, default_file: str | None) -> list[dict[str, str]]:
    edits = []
    last_file = default_file
    for m in _BLOCK.finditer(text or ""):
        f = m.group("file") or last_file
        if not f:
            continue
        f = f.strip("`*:")
        last_file = f
        edits.append({"file": f, "search": _unfence(m.group("search")), "replace": _unfence(m.group("replace"))})
    return edits


def _unfence(block: str) -> str:
    lines = block.split("\n")
    while lines and lines[0].strip().startswith("```"):
        lines.pop(0)
    while lines and lines[-1].strip().startswith("```"):
        lines.pop()
    return "\n".join(lines)


def _apply_one(text: str, search: str, replace: str) -> str | None:
    if search and search in text:
        return text.replace(search, replace, 1)
    lines = text.split("\n")
    s_lines = [l for l in search.split("\n")]
    while s_lines and not s_lines[0].strip():
        s_lines.pop(0)
    while s_lines and not s_lines[-1].strip():
        s_lines.pop()
    if not s_lines:
        return None
    r_lines = replace.split("\n")
    n = len(s_lines)
    # tolerate trailing whitespace differences
    for i in range(len(lines) - n + 1):
        if [l.rstrip() for l in lines[i:i + n]] == [l.rstrip() for l in s_lines]:
            return "\n".join(lines[:i] + r_lines + lines[i + n:])
    # tolerate indentation differences: map each SEARCH indentation level to the file's level
    ind = lambda l: len(l) - len(l.lstrip())
    for i in range(len(lines) - n + 1):
        if [l.strip() for l in lines[i:i + n]] == [l.strip() for l in s_lines]:
            level = {}
            for a, b in zip(s_lines, lines[i:i + n]):
                if a.strip():
                    level.setdefault(ind(a), ind(b))
            known = sorted(level)

            def reindent(l: str) -> str:
                if not l.strip():
                    return l
                k = ind(l)
                if k in level:
                    return " " * level[k] + l.lstrip()
                below = [x for x in known if x < k]
                base = below[-1] if below else known[0]
                return " " * max(0, level[base] + (k - base)) + l.lstrip()

            return "\n".join(lines[:i] + [reindent(l) for l in r_lines] + lines[i + n:])
    return None


def apply_edits(index, edits: list[dict[str, str]]) -> tuple[dict[str, tuple[str, str]], list[str]]:
    """Returns {file: (original, new)} for edits that apply, plus error messages."""
    files: dict[str, tuple[str, str]] = {}
    errors = []
    for e in edits:
        f = index.resolve(e["file"])
        if not f:
            errors.append(f"file not found: {e['file']}")
            continue
        orig = files[f][0] if f in files else index.read(f)
        cur = files[f][1] if f in files else orig
        new = _apply_one(cur, e["search"], e["replace"])
        if new is None:
            first = next((l.strip() for l in e["search"].split("\n") if l.strip()), "")
            hint = (" - SEARCH must be copied verbatim; '...' elisions are not allowed"
                    if any(l.strip() in ("...", "# ...") for l in e["search"].split("\n")) else "")
            errors.append(f"SEARCH block not found in {f} (starts with: {first[:80]!r}){hint}")
            continue
        if new == cur:
            errors.append(f"edit to {f} changes nothing")
            continue
        files[f] = (orig, new)
    return files, errors


def make_diff(files: dict[str, tuple[str, str]]) -> str:
    out = []
    for f in sorted(files):
        a, b = files[f]
        if a == b:
            continue
        if not a.endswith("\n"):
            a += "\n"
        if not b.endswith("\n"):
            b += "\n"
        d = list(difflib.unified_diff(a.splitlines(True), b.splitlines(True), f"a/{f}", f"b/{f}", n=3))
        if d:
            out.append(f"diff --git a/{f} b/{f}\n" + "".join(d))
    return "".join(out)


def _compile_errors(files: dict[str, tuple[str, str]], lint: bool) -> list[str]:
    errs = []
    for f, (orig, new) in files.items():
        try:
            ast.parse(new)
        except SyntaxError as e:
            bad = new.split("\n")[e.lineno - 1].strip()[:100] if e.lineno and e.lineno <= new.count("\n") + 1 else ""
            errs.append(f"syntax error in {f} line {e.lineno}: {e.msg} (line: {bad!r})")
            continue
        if lint:
            try:
                from pyflakes.api import check
                from pyflakes.reporter import Reporter
                import io

                def msgs(src: str) -> set[str]:
                    buf = io.StringIO()
                    check(src, f, Reporter(buf, io.StringIO()))
                    return {re.sub(r"^.*?:\d+:(\d+:)?\s*", "", l) for l in buf.getvalue().splitlines()}

                for msg in sorted(msgs(new) - msgs(orig)):
                    if "undefined name" in msg or "redefinition" in msg:
                        errs.append(f"{f}: {msg}")
            except ImportError:
                pass
    return errs


def n_patch_generation(ctx: SWEContext, state, env: SWEEnv):
    me = state.param("max_edits")
    parts = [f"Issue:\n{_issue(ctx)}"]
    if ctx.analysis and any(ctx.analysis.values()):
        parts.append(f"Analysis:\nRoot cause: {ctx.analysis.get('root_cause')}\nFix plan: {ctx.analysis.get('fix_plan')}")
    parts.append(f"Code:\n{ctx.code_context or '(no code retrieved)'}")
    if ctx.validation and not ctx.validation.get("valid"):
        prev = "\n".join(f"FILE: {e['file']}\n<<<<<<< SEARCH\n{e['search']}\n=======\n{e['replace']}\n>>>>>>> REPLACE"
                         for e in ctx.edits)[:3000]
        parts.append("Your previous edits were rejected:\n" + "\n".join(ctx.validation.get("errors", [])[:6]) +
                     f"\nPrevious edits:\n{prev}\nWrite corrected edits.")
    _count(ctx)
    ctx.generation_rounds += 1
    sysmsg = _system(state.capability, state, f"Use at most {me} edit blocks.")
    resp = env.llm.chat([{"role": "system", "content": sysmsg}, {"role": "user", "content": "\n\n".join(parts)}],
                        json_mode=False, max_tokens=1500)
    default = (ctx.files or ctx.candidate_files or [None])[0]
    edits = parse_edits(resp.text, default)[:me]
    if not edits:
        ctx.format_errors += 1
    ctx.edits = edits
    files, errors = apply_edits(env.index, edits)
    ctx.edit_failures += len(errors)
    ctx.attempts.append({"edits": edits, "applies": bool(files),
                         "compiles": bool(files) and not _compile_errors(files, lint=False)})
    ctx.answer = make_diff(files)
    ctx.validation = None
    return {"edits": len(edits), "applied_files": sorted(files), "errors": errors[:3]}


def n_patch_validation(ctx: SWEContext, state, env: SWEEnv):
    check = state.param("check")
    files, errors = apply_edits(env.index, ctx.edits)
    if not ctx.edits:
        errors.append("no SEARCH/REPLACE edit blocks were produced")
    if check in ("compile", "lint"):
        errors += _compile_errors(files, lint=check == "lint")
    ctx.validation_rounds += 1
    ctx.validation = {"valid": not errors and bool(files), "errors": errors}
    return {"valid": ctx.validation["valid"], "errors": errors[:3]}


def best_attempt(ctx: SWEContext) -> list[dict[str, str]]:
    """Deliver the latest edit set that applies and compiles, else the latest that applies.
    (Repair rounds must not lose an earlier, better attempt.)"""
    for key in ("compiles", "applies"):
        for a in reversed(ctx.attempts):
            if a[key]:
                return a["edits"]
    return ctx.edits


def n_swe_deliver(ctx: SWEContext, state, env: SWEEnv):
    ctx.edits = best_attempt(ctx)
    files, _ = apply_edits(env.index, ctx.edits)
    ctx.answer = make_diff(files)
    ctx.status = "answered" if state.capability == Capability.DELIVER else "insufficient"
    return {"status": ctx.status, "patch_files": sorted(files)}


NODE_IMPLS = {
    Capability.INTAKE: lambda ctx, state, env: {"issue_chars": len(ctx.question)},
    Capability.CODE_SEARCH: n_code_search,
    Capability.FILE_LOCALIZATION: n_file_localization,
    Capability.ELEMENT_LOCALIZATION: n_element_localization,
    Capability.CONTEXT_RETRIEVAL: n_context_retrieval,
    Capability.ISSUE_ANALYSIS: n_issue_analysis,
    Capability.PATCH_GENERATION: n_patch_generation,
    Capability.PATCH_VALIDATION: n_patch_validation,
    Capability.DELIVER: n_swe_deliver,
    Capability.REPORT_INSUFFICIENT: n_swe_deliver,
}


def eval_guard_atom(atom: str, ctx: SWEContext) -> bool | None:
    if atom == "patch_valid":
        return bool(ctx.validation and ctx.validation.get("valid"))
    if atom == "patch_invalid":
        return bool(ctx.validation) and not ctx.validation.get("valid")
    if atom == "has_locations":
        return bool(ctx.locations)
    return None
