"""Simulated LLM for offline smoke tests and unit tests.

The simulator answers the prompts of the executor capabilities and of the creator.  It is not a
model of any real LLM.  Its only purpose is to make task success depend on the *harness structure*
in a controlled, deterministic way, so that the evolution machinery (diagnosis, rules, contract,
HOTs, rollback) can be exercised end to end without a GPU:

* localisation succeeds more often when an IssueAnalysis precedes it, when outlines are shown, and
  when the defective file is named in the issue;
* a correct patch needs every defective region to be visible in the retrieved context;
* validation feedback and a reproduction check raise the repair probability on retries.

Draws use common random numbers: one uniform per (task, decision), compared with a probability
that depends on the harness.  A structural improvement therefore raises success monotonically for
that decision instead of reshuffling unrelated outcomes.

All random draws are a hash of (seed, task, prompt fragment), hence fully reproducible.
"""
from __future__ import annotations

import hashlib
import json
import re

from .llm import LLM, LLMResponse


def _u(*parts) -> float:
    h = hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()
    return int(h[:12], 16) / float(1 << 48)


class SimLLM(LLM):
    model = "sim"

    def __init__(self, tasks=None, skill: float = 0.0, **kw):
        super().__init__(**kw)
        self.skill = skill
        self._tasks = None
        if tasks is not None:
            self._index(tasks)

    def _index(self, tasks) -> None:
        self._tasks = {t.issue.strip(): t for t in tasks}

    def _task(self, user: str):
        if self._tasks is None:
            from .domains.repairbench import build_tasks
            self._index(build_tasks(extended=True))
        m = re.search(r"Issue report:\n(.*?)\n\n", user, re.S)
        if not m:
            return None
        return self._tasks.get(m.group(1).strip())

    # ------------------------------------------------------------------ dispatch
    def _complete(self, messages, json_mode, max_tokens) -> LLMResponse:
        system = next((m["content"] for m in messages if m["role"] == "system"), "")
        user = [m["content"] for m in messages if m["role"] == "user"][-1]
        if "Separate the reported SYMPTOM" in user:
            out = json.dumps(self._analysis(user))
        elif "Select the file(s)" in user:
            out = json.dumps(self._files(user))
        elif "functions/methods that must change" in user:
            out = json.dumps(self._elements(user))
        elif "FAILS on the buggy code" in user:
            out = self._reproduction(user)
        elif "SEARCH must copy existing lines exactly" in user:
            out = self._patch(user)
        elif "Diagnosed recurring failure:" in user:
            out = json.dumps(self._explore(user))
        elif "has remained unresolved" in user:
            out = json.dumps(self._synth(user))
        elif "no diagnostic rule explains" in user:
            out = json.dumps(self._mine(user))
        elif "Propose alternative bindings" in user:
            out = json.dumps(self._specialise(user))
        else:
            out = "{}"
        pt = int(len((system + user).split()) * 1.3) + 1
        return LLMResponse(out, pt, int(len(out.split()) * 1.3) + 1)

    # ---------------------------------------------------------------- executor
    def _p(self, base: float) -> float:
        return min(0.98, max(0.0, base + self.skill))

    def _analysis(self, user: str) -> dict:
        t = self._task(user)
        if t is None:
            return {}
        refs = t.oracle["ref_files"]
        outlines = bool(re.search(r"^- \S+\.py: ", user, re.M))
        guided = "Additional guidance" in user
        p = self._p(0.55 + 0.25 * outlines + 0.1 * guided)
        ok = _u(self.seed, t.id, "analysis") < p
        files = list(refs) if ok else [t.oracle["mentioned_files"][0]] if t.oracle["mentioned_files"] else []
        if ok and len(refs) > 1 and _u(self.seed, t.id, "analysis-ml") < 0.3:
            files = refs[:1]
        return {"symptom": t.issue[:80], "root_cause": "defect in " + ", ".join(files),
                "suspect_files": files, "suspect_functions": [], "multiple_locations": len(files) > 1}

    def _files(self, user: str) -> dict:
        t = self._task(user)
        if t is None:
            return {"files": []}
        n = int(re.search(r"\(at most (\d+)\)", user).group(1))
        cands = re.findall(r"^- (\S+\.py)", user.split("Candidate files:", 1)[1], re.M)
        refs = [f for f in t.oracle["ref_files"] if f in cands]
        m = re.search(r"suspect_files: \[(.*?)\]", user)
        suspects = re.findall(r"'([^']+)'", m.group(1)) if m else []
        outlines = bool(re.search(r"^- \S+\.py: ", user, re.M))
        guided = "Additional guidance" in user
        if suspects:
            pick = [f for f in suspects if f in cands]
            if _u(self.seed, t.id, "files-follow") < self._p(0.9) and pick:
                return {"files": pick[:n]}
        if refs:
            local = t.oracle["distance"] == "local"
            p = self._p((0.75 if local else 0.25) + 0.15 * outlines + 0.1 * guided)
            if _u(self.seed, t.id, "files") < p:
                return {"files": refs[:n]}
        wrong = [f for f in t.oracle["mentioned_files"] if f in cands and f not in t.oracle["ref_files"]]
        wrong += [f for f in cands if f not in t.oracle["ref_files"]]
        return {"files": wrong[:1] or cands[:1]}

    def _elements(self, user: str) -> dict:
        t = self._task(user)
        if t is None:
            return {"elements": []}
        from .domains.base import outline_python
        files = re.findall(r"^(\S+\.py): ", user.split("selected files:", 1)[1], re.M)
        out = []
        for f, buggy, _ in t.oracle["reference_edits"]:
            if f not in files:
                continue
            src = t.oracle["files"][f]
            i = src.find(buggy)
            line = src[:i].count("\n") + 1
            for el in outline_python(src, f):
                if el.start <= line <= el.end:
                    out.append(f"{f}::{el.name}")
        if out and _u(self.seed, t.id, "elements") < self._p(0.85):
            return {"elements": out}
        return {"elements": []}

    def _reproduction(self, user: str) -> str:
        t = self._task(user)
        if t is None:
            return "```python\nassert True\n```"
        tests = dict(t.oracle["tests"])
        f2p = [n for n in t.oracle["f2p"] if n in tests]
        if f2p and _u(self.seed, t.id, "repro") < self._p(0.6):
            return "```python\n" + tests[f2p[0]] + "\n```"
        return "```python\nassert True\n```"

    def _patch(self, user: str) -> str:
        t = self._task(user)
        if t is None:
            return ""
        ctx = user.split("Relevant code:", 1)[1] if "Relevant code:" in user else ""
        feedback = "previous patch failed validation" in user
        repro = "A reproduction check" in user
        analysis = "Issue analysis:" in user
        guided = "Additional guidance" in user
        attempt = hashlib.sha256(user.encode()).hexdigest()[:8] if feedback else "0"
        visible = [(f, b, o) for f, b, o in t.oracle["reference_edits"] if b in ctx]
        if not visible:
            m = re.search(r"### (\S+\.py)[^\n]*\n```python\n(.*?)\n", ctx)
            if not m or _u(self.seed, t.id, "nopatch") < 0.3:
                return "I could not find the defect in the shown code."
            return self._fmt([(m.group(1), m.group(2), m.group(2) + "  # adjusted")])
        p = self._p(0.6 + 0.25 * feedback + 0.1 * repro + 0.1 * analysis + 0.05 * guided)
        r = _u(self.seed, t.id, "patch", attempt)
        if r < p:
            return self._fmt(visible)
        if r < p + (1 - p) * 0.25:
            f, b, _ = visible[0]
            return self._fmt([(f, b.replace(" ", "  ", 1) + "x", b)])   # malformed SEARCH
        f, b, o = visible[0]
        return self._fmt([(f, b, b.rstrip("\n") + "  # attempted fix\n")])  # plausible but wrong

    @staticmethod
    def _fmt(edits) -> str:
        return "\n".join(f"FILE: {f}\n<<<<<<< SEARCH\n{s.rstrip(chr(10))}\n=======\n{r.rstrip(chr(10))}\n>>>>>>> REPLACE"
                         for f, s, r in edits)

    # ----------------------------------------------------------------- creator
    PLAYBOOK = {
        "WrongFileLocalization": [
            ("G_InsertBefore", {"target": "FileLocalization", "cap": "IssueAnalysis", "params": {}, "instruction": ""}),
            ("G_SetParam", {"target": "FileLocalization", "key": "show_outlines", "value": True}),
            ("G_RefineInstruction", {"target": "FileLocalization", "text": "Prefer the file that computes the wrong value over the file where it is observed."}),
        ],
        "SearchMiss": [
            ("G_SetParam", {"target": "CodeSearch", "key": "top_k", "value": 15}),
            ("G_SetParam", {"target": "CodeSearch", "key": "use_issue_paths", "value": True}),
        ],
        "SymptomPatch": [
            ("G_InsertBefore", {"target": "FileLocalization", "cap": "IssueAnalysis", "params": {}, "instruction": ""}),
            ("G_SetParam", {"target": "ContextRetrieval", "key": "follow_calls", "value": True}),
        ],
        "IncompleteMultiLocation": [
            ("G_SetParam", {"target": "FileLocalization", "key": "n_files", "value": 2}),
            ("G_SetParam", {"target": "ContextRetrieval", "key": "follow_calls", "value": True}),
        ],
        "IncorrectFix": [
            ("G_AddRepairLoop", {"level": "tests", "retries": 2}),
            ("G_InsertBefore", {"target": "PatchGeneration", "cap": "ReproductionTest", "params": {}, "instruction": ""}),
        ],
        "MalformedPatch": [
            ("G_AddRepairLoop", {"level": "apply", "retries": 1}),
            ("G_RefineInstruction", {"target": "PatchGeneration", "text": "Copy SEARCH lines verbatim, including indentation."}),
        ],
        "RegressionIntroduced": [("G_AddRepairLoop", {"level": "tests", "retries": 2})],
        "EmptyPatch": [
            ("G_SetParam", {"target": "ContextRetrieval", "key": "max_chars", "value": 24000}),
            ("G_SetParam", {"target": "FileLocalization", "key": "n_files", "value": 2}),
        ],
        "ContextTruncated": [("G_SetParam", {"target": "ContextRetrieval", "key": "max_chars", "value": 30000})],
    }

    def _explore(self, user: str) -> dict:
        ft = re.search(r"Diagnosed recurring failure: (\w+)", user).group(1)
        caps = set(re.findall(r"'(\w+)'", user.split("Capabilities present:", 1)[1].split("\n", 1)[0]))
        avoid = user.split("Already tried", 1)[1] if "Already tried" in user else ""
        k = int(re.search(r"Propose up to (\d+)", user).group(1))
        props = []
        for gid, b in self.PLAYBOOK.get(ft, self.PLAYBOOK["IncorrectFix"]):
            tgt = b.get("target")
            if tgt and tgt not in caps:
                continue
            if b.get("cap") and b["cap"] in caps:
                continue
            props.append({"rule": gid, "bindings": b, "rationale": f"addresses {ft}"})
        props = [p for p in props if json.dumps(p["bindings"], sort_keys=True)[:40] not in avoid]
        return {"proposals": props[:k]}

    def _synth(self, user: str) -> dict:
        ft = re.search(r"failure type '(\w+)'", user).group(1)
        steps = [{"rule": g, "bindings": b} for g, b in self.PLAYBOOK.get(ft, self.PLAYBOOK["IncorrectFix"])[:2]]
        return {"steps": steps, "rationale": "composite"}

    def _mine(self, user: str) -> dict:
        rows = [json.loads(x) for x in re.findall(r"^\{.*\}$", user, re.M)]
        if not rows:
            return {}
        for feat in ("patch_empty", "syntax_error", "patch_apply_error", "validation_failed", "context_truncated"):
            if all(r.get(feat) is True for r in rows if feat in r) and any(feat in r for r in rows):
                return {"failure_type": "Mined" + feat.title().replace("_", ""), "capability": "PatchGeneration",
                        "predicate": [[feat, "==", True]]}
        return {"failure_type": "MinedUnresolved", "capability": "PatchGeneration",
                "predicate": [["resolved", "==", False]]}

    def _specialise(self, user: str) -> dict:
        m = re.search(r"with bindings (\{.*?\}) \(generic rule", user)
        b = json.loads(m.group(1)) if m else {}
        if "text" in b:
            b["text"] = b["text"] + " Check helper functions called by the reported function."
        elif "instruction" in b:
            b["instruction"] = "Focus on the helper that computes the wrong value."
        elif "value" in b and isinstance(b["value"], int) and not isinstance(b["value"], bool):
            b["value"] = b["value"] + 1
        return {"bindings": b, "rationale": "specialised"}
