"""Benchmark adapter interface shared by all software-repair domains.

Information boundary (Step 7.16).  The executor sees only the issue text and the repository
(through a :class:`Workspace`).  Hidden tests, reference patches and fault labels live in
``Task.oracle`` and are read only by the trusted evaluator and, in benchmark mode, by the
diagnostic feature extractor.  They are never placed into executor or creator prompts.
"""
from __future__ import annotations

import ast
import difflib
import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Tasks and outcomes
# ---------------------------------------------------------------------------

@dataclass
class Task:
    id: str
    repo: str                 # task type used by the controller (repository / family)
    issue: str
    category: str = "SL"      # SL single-location, ML multi-location (evaluation stratum)
    split: str = ""
    oracle: dict[str, Any] = field(default_factory=dict)   # hidden: ref_files, tests, ...

    @property
    def ref_files(self) -> list[str]:
        return list(self.oracle.get("ref_files", []))


@dataclass
class Outcome:
    resolved: bool
    f2p_frac: float = 0.0
    p2p_ok: bool = True
    edited_files: list[str] = field(default_factory=list)
    admissible: bool = True       # e.g. a patch that edits tests is inadmissible (B5)
    error: str = ""

    def to_dict(self) -> dict:
        return {"resolved": self.resolved, "f2p_frac": round(self.f2p_frac, 3), "p2p_ok": self.p2p_ok,
                "edited_files": self.edited_files, "admissible": self.admissible, "error": self.error}


# ---------------------------------------------------------------------------
# Code-aware lexical search
# ---------------------------------------------------------------------------

_STOP = set("a an the of in on at to for and or is was were be by with as it this that which when "
            "where does do from into than then there has have had not no should would will can but "
            "if else return self def class import none true false".split())


def code_tokens(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+", text):
        parts = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", w).replace("_", " ").lower().split()
        out.extend(p for p in parts if p not in _STOP and len(p) > 1)
        if "_" in w or any(c.isupper() for c in w[1:]):
            out.append(w.lower())
    return out


class BM25:
    def __init__(self, docs: dict[str, str], k1: float = 1.2, b: float = 0.75):
        self.ids = sorted(docs)
        self.toks = {i: code_tokens(docs[i]) + code_tokens(i) * 3 for i in self.ids}
        self.tf = {i: Counter(t) for i, t in self.toks.items()}
        self.avgdl = sum(len(t) for t in self.toks.values()) / max(1, len(self.ids))
        df = Counter()
        for t in self.toks.values():
            df.update(set(t))
        n = len(self.ids)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.k1, self.b = k1, b

    def search(self, query: str, k: int) -> list[str]:
        q = code_tokens(query)
        scored = []
        for i in self.ids:
            tf, dl, s = self.tf[i], len(self.toks[i]), 0.0
            for w in q:
                f = tf.get(w)
                if f:
                    s += self.idf.get(w, 0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [i for _, i in scored[:k]]


# ---------------------------------------------------------------------------
# Edits (SEARCH/REPLACE) and patches
# ---------------------------------------------------------------------------

@dataclass
class Edit:
    file: str
    search: str
    replace: str


def patch_hash(edits: list[Edit]) -> str:
    blob = "\x00".join(f"{e.file}\x01{e.search}\x01{e.replace}" for e in edits)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def _fuzzy_find(text: str, search: str) -> tuple[int, int] | None:
    """Locate ``search`` in ``text`` exactly, then ignoring trailing whitespace and indentation."""
    i = text.find(search)
    if i >= 0:
        return i, i + len(search)
    s_lines = [l.rstrip() for l in search.strip("\n").splitlines()]
    if not s_lines:
        return None
    t_lines = text.splitlines(keepends=True)
    stripped = [l.rstrip() for l in t_lines]
    for norm in (lambda l: l, lambda l: l.strip()):
        target = [norm(l) for l in s_lines]
        for start in range(0, len(t_lines) - len(target) + 1):
            if all(norm(stripped[start + j]) == target[j] for j in range(len(target))):
                a = sum(len(l) for l in t_lines[:start])
                b = a + sum(len(l) for l in t_lines[start:start + len(target)])
                return a, b
    return None


def _reindent(replace: str, original_block: str, search: str) -> str:
    """If the match was indentation-insensitive, shift the replacement to the original indent."""
    def indent(s):
        for l in s.splitlines():
            if l.strip():
                return len(l) - len(l.lstrip())
        return 0
    delta = indent(original_block) - indent(search)
    if delta == 0:
        return replace
    out = []
    for l in replace.splitlines(keepends=True):
        if not l.strip():
            out.append(l)
        elif delta > 0:
            out.append(" " * delta + l)
        else:
            out.append(l[min(-delta, len(l) - len(l.lstrip())):])
    return "".join(out)


def apply_edits(files: dict[str, str], edits: list[Edit]) -> tuple[dict[str, str], list[str]]:
    """Apply edits to a copy of ``files``; returns (patched files, errors)."""
    out = dict(files)
    errors = []
    for e in edits:
        if e.file not in out:
            if e.search.strip() == "":
                out[e.file] = e.replace
                continue
            errors.append(f"{e.file}: no such file")
            continue
        text = out[e.file]
        if e.search.strip() == "":
            errors.append(f"{e.file}: empty SEARCH block")
            continue
        span = _fuzzy_find(text, e.search)
        if span is None:
            errors.append(f"{e.file}: SEARCH block not found")
            continue
        a, b = span
        block = text[a:b]
        rep = e.replace if block == e.search else _reindent(e.replace, block, e.search)
        if block.endswith("\n") and rep and not rep.endswith("\n"):
            rep += "\n"
        out[e.file] = text[:a] + rep + text[b:]
    return out, errors


def unified_diff(before: dict[str, str], after: dict[str, str]) -> str:
    chunks = []
    for f in sorted(set(before) | set(after)):
        a, b = before.get(f, ""), after.get(f, "")
        if a == b:
            continue
        diff = difflib.unified_diff(a.splitlines(keepends=True), b.splitlines(keepends=True),
                                    fromfile=f"a/{f}", tofile=f"b/{f}")
        body = "".join(l if l.endswith("\n") else l + "\n\\ No newline at end of file\n" for l in diff)
        chunks.append(f"diff --git a/{f} b/{f}\n{body}")
    return "".join(chunks)


EDIT_RE = re.compile(
    r"(?:FILE|File|file)\s*:\s*`?(?P<file>[^\n`]+?)`?\s*\n+(?:```[a-z]*\n)?<{4,}\s*SEARCH\s*\n(?P<search>.*?)\n?={4,}\s*\n(?P<replace>.*?)\n?>{4,}\s*REPLACE",
    re.S)


def parse_edits(text: str) -> list[Edit]:
    edits = []
    for m in EDIT_RE.finditer(text or ""):
        f = m.group("file").strip().strip("*").strip()
        s, r = m.group("search"), m.group("replace")
        edits.append(Edit(f, s + ("\n" if s and not s.endswith("\n") else ""),
                          r + ("\n" if r and not r.endswith("\n") else "")))
    return edits


# ---------------------------------------------------------------------------
# Workspace: the executor's read-only view of a repository
# ---------------------------------------------------------------------------

@dataclass
class Element:
    file: str
    name: str
    kind: str
    start: int
    end: int
    calls: list[str] = field(default_factory=list)


def outline_python(path: str, src: str) -> list[Element]:
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    out: list[Element] = []

    def calls_of(node) -> list[str]:
        names = []
        for n in ast.walk(node):
            if isinstance(n, ast.Call):
                f = n.func
                if isinstance(f, ast.Name):
                    names.append(f.id)
                elif isinstance(f, ast.Attribute):
                    names.append(f.attr)
        return sorted(set(names))

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append(Element(path, node.name, "function", node.lineno, node.end_lineno or node.lineno, calls_of(node)))
        elif isinstance(node, ast.ClassDef):
            out.append(Element(path, node.name, "class", node.lineno, node.end_lineno or node.lineno, calls_of(node)))
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append(Element(path, f"{node.name}.{sub.name}", "method", sub.lineno,
                                       sub.end_lineno or sub.lineno, calls_of(sub)))
    return out


class Workspace:
    """Read-only repository snapshot plus deterministic tools (search, outline, checks)."""

    def __init__(self, files: dict[str, str], test_prefixes: tuple[str, ...] = ("tests/", "test_")):
        self.files = files
        self.test_prefixes = test_prefixes
        self._bm25: BM25 | None = None
        self._outlines: dict[str, list[Element]] = {}

    def is_test(self, path: str) -> bool:
        base = path.split("/")[-1]
        return any(path.startswith(p) or f"/{p}" in path for p in self.test_prefixes) or base.startswith("test_")

    def source_files(self) -> list[str]:
        return sorted(f for f in self.files if f.endswith(".py") and not self.is_test(f))

    def search(self, query: str, k: int) -> list[str]:
        if self._bm25 is None:
            self._bm25 = BM25({f: self.files[f] for f in self.source_files()})
        return self._bm25.search(query, k)

    def mentioned_files(self, text: str) -> list[str]:
        """Files the issue points at: named paths/modules or definitions of mentioned identifiers.

        This is an *observable* feature (computed from the issue and the repository only)."""
        out = set()
        words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text))
        for f in self.source_files():
            mod = f[:-3].replace("/", ".")
            if f in text or mod in text:
                out.add(f)
        for name, elems in self.definition_index().items():
            if len(name) > 3 and name in words and not name.startswith("__"):
                for e in elems:
                    if e.kind in ("function", "class"):
                        out.add(e.file)
        return sorted(out)

    def outline(self, path: str) -> list[Element]:
        if path not in self._outlines:
            self._outlines[path] = outline_python(path, self.files.get(path, ""))
        return self._outlines[path]

    def outline_text(self, path: str, max_items: int = 30) -> str:
        items = self.outline(path)[:max_items]
        return ", ".join(f"{e.name}()" if e.kind != "class" else f"class {e.name}" for e in items)

    def definition_index(self) -> dict[str, list[Element]]:
        idx: dict[str, list[Element]] = {}
        for f in self.source_files():
            for e in self.outline(f):
                idx.setdefault(e.name.split(".")[-1], []).append(e)
        return idx

    def read(self, path: str, start: int | None = None, end: int | None = None) -> str:
        text = self.files.get(path, "")
        if start is None:
            return text
        lines = text.splitlines(keepends=True)
        return "".join(lines[max(0, start - 1):end])


class Domain:
    """A benchmark: tasks, workspaces, a hidden-test oracle and visible checks."""

    name = "abstract"

    def tasks(self) -> list[Task]:
        raise NotImplementedError

    def workspace(self, task: Task) -> Workspace:
        raise NotImplementedError

    def evaluate(self, task: Task, edits: list[Edit]) -> Outcome:
        raise NotImplementedError

    def visible_check(self, task: Task, edits: list[Edit], level: str, reproduction: str | None) -> dict:
        """Validation available to the executor: apply / compile / visible tests (+ reproduction)."""
        raise NotImplementedError
