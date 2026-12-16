"""Deterministic heuristic stand-in for an LLM (offline tests / CI).

It plays a *weak* executor (answers with the first plausible entity unless verification
notes are available) and a plausible creator, so that the whole MDRHE loop can be
exercised end-to-end without a model server. It is not used for experimental claims.
"""
from __future__ import annotations

import json
import re

from .llm import CallableLLM

INST = r"([A-Z][a-z]+ (?:Institute|Laboratory|Research Center))"
STOP = {"which", "what", "who", "in", "the", "a", "of", "and", "as", "its", "did", "was", "list", "all", "that",
        "named", "between", "institute", "institutes", "project"}


def _role(system: str) -> str:
    m = re.match(r"ROLE: (\w+)", system)
    return m.group(1) if m else ""


def _field(user: str, label: str) -> str:
    m = re.search(rf"{label}:\s*(.*)", user)
    return m.group(1).strip() if m else ""


def _docs(user: str) -> list[tuple[str, str]]:
    return re.findall(r"\[(D\d+\w*)\] (.*)", user)


def _kw(text: str) -> str:
    return " ".join(w for w in re.findall(r"[A-Za-z0-9.]+", text) if w.lower() not in STOP)


def _parse_q(q: str) -> dict:
    out = {"project": None, "years": re.findall(r"\b(20\d\d)\b", q), "person": None, "inst": None}
    m = re.search(r"Project (\w+)", q)
    out["project"] = m.group(1) if m else None
    m = re.search(r"Dr\. ([A-Z][a-z]+ [A-Z][a-z]+)", q)
    out["person"] = m.group(1) if m else None
    m = re.search(INST, q)
    out["inst"] = m.group(1) if m else None
    return out


def _launches(docs, project):
    out = []
    for i, t in docs:
        if project and f"Project {project}" in t and "launch" in t:
            insts = re.findall(INST, t)
            ys = re.findall(r"\b(20\d\d)\b", t)
            if insts and ys:
                out.append((insts[0], ys[0], i))
    return out


def _executor(role: str, system: str, user: str) -> dict:
    q = _field(user, "Question")
    pq = _parse_q(q)
    docs = _docs(user)
    if role in ("Decompose", "Plan"):
        if " and " in q and pq["person"]:
            a, b = q.split(" and ", 1)
            return {"subquestions": [a.rstrip("?") + "?", "Which institute " + b]}
        return {"subquestions": [q]}
    if role == "QueryGeneration":
        missing = re.findall(r"^- (.*)$", user.split("Still missing evidence for:")[1], re.M) if "Still missing" in user else []
        subs = re.findall(r"^- (.*)$", user.split("Sub-questions:")[1].split("\n\n")[0], re.M) if "Sub-questions:" in user else []
        if missing:
            return {"queries": [_kw(m) for m in missing][:3]}
        if subs:
            return {"queries": [_kw(s) for s in subs]}
        return {"queries": [_kw(q)]}
    if role == "QueryExpansion":
        qs = re.findall(r"^- (.*)$", user, re.M)
        return {"queries": [" ".join(reversed(x.split())) + " news" for x in qs]}
    if role == "EvidenceFilter":
        return {"relevant_ids": [i for i, _ in docs[:2]]}
    if role == "EvidenceVerification":
        per_record = "COLLECTION" in system
        if per_record or re.search(r"\blist all\b", q.lower()):
            lo, hi = (int(pq["years"][0]), int(pq["years"][1])) if len(pq["years"]) >= 2 else (0, 9999)
            items = sorted({x for x, y, _ in _launches(docs, pq["project"]) if lo <= int(y) <= hi})
            return {"requirements": [{"requirement": f"{x} launched Project {pq['project']}", "supported": True}
                                     for x in items], "complete": False,
                    "missing": [f"other institutes that launched Project {pq['project']}"],
                    "candidate_answer": ", ".join(items)}
        if pq["person"] and len(pq["years"]) >= 2:
            y1, y2 = pq["years"][0], pq["years"][1]
            launch = {x for x, y, _ in _launches(docs, pq["project"]) if y == y1}
            director = set()
            for i, t in docs:
                if pq["person"] in t and "director" in t and y2 in t:
                    director.update(re.findall(INST, t))
            both = launch & director
            if both:
                return {"complete": True, "missing": [], "candidate_answer": sorted(both)[0],
                        "requirements": [{"requirement": "launch", "supported": True}]}
            missing = []
            if not launch:
                missing.append(f"institute that launched Project {pq['project']} in {y1}")
            if not director:
                missing.append(f"Dr. {pq['person']} appointed director in {y2}")
            return {"complete": False, "missing": missing or ["consistent institute"], "candidate_answer": ""}
        return {"complete": bool(docs), "missing": [], "candidate_answer": ""}
    if role == "CoverageEstimation":
        lo, hi = (int(pq["years"][0]), int(pq["years"][1])) if len(pq["years"]) >= 2 else (0, 9999)
        items = sorted({x for x, y, _ in _launches(docs, pq["project"]) if lo <= int(y) <= hi})
        return {"items_found": items, "likely_more": len(items) < 4,
                "next_queries": [f"Project {pq['project']} launched {k}" for k in ("institute", "laboratory", "research center")]}
    if role == "AnswerSynthesis":
        ver = _field(user, "Verified candidate")
        if ver:
            if "list all" in q.lower():
                return {"answer": [x.strip() for x in ver.split(",") if x.strip()]}
            return {"answer": ver}
        found = _field(user, "Items found so far")
        if found and "list all" in q.lower():
            return {"answer": [x.strip() for x in found.split(",")]}
        if "list all" in q.lower():
            return {"answer": sorted({x for x, _, _ in _launches(docs, pq["project"])})}
        if q.lower().startswith("in which year") and pq["inst"]:
            for _, t in docs:
                if pq["inst"] in t and pq["project"] and pq["project"] in t:
                    return {"answer": re.findall(r"\b(20\d\d)\b", t)[0]}
        if q.lower().startswith("who") and pq["inst"]:
            for _, t in docs:
                if pq["inst"] in t and "director" in t:
                    m = re.search(r"Dr\. ([A-Z][a-z]+ [A-Z][a-z]+)", t)
                    if m:
                        return {"answer": "Dr. " + m.group(1)}
        for _, t in docs:   # weak: first institute in a document mentioning the project
            if pq["project"] and pq["project"] in t:
                insts = re.findall(INST, t)
                if insts:
                    return {"answer": insts[0]}
        return {"answer": ""}
    return {}


def _creator_select(system: str, user: str) -> dict:
    exec_part = user.split("Capabilities (state types)")[0]
    caps = set(re.findall(r"\[(\w+)\]", exec_part))
    problems = user.split("Observed problems")[1].split("Transformation rule library")[0] if "Observed problems" in user else ""
    library = user.split("Transformation rule library:")[1] if "Transformation rule library:" in user else ""
    tried = user.split("Already tried without success")[1] if "Already tried without success" in user else ""
    props = []
    for m in re.finditer(r"Rule (\S+)@v\d+ '(\w+)' \[specific", library):
        props.append({"rule": m.group(2), "slots": {}})
    multi = "'task.multi_constraint': True" in problems
    enum = "'task.enumeration': True" in problems
    if "Decompose" not in caps and "Plan" not in caps and multi:
        anchor = "QueryGeneration" if "QueryGeneration" in caps else "EvidenceRetrieval"
        props.append({"rule": "InsertWorkflowStep", "slots": {"capability": "Decompose", "anchor": anchor,
                                                              "position": "before"}})
    if "EvidenceVerification" not in caps:
        props.append({"rule": "InsertWorkflowStep", "slots": {"capability": "EvidenceVerification",
                                                              "anchor": "EvidenceRetrieval", "position": "after"}})
    elif "evidence_incomplete" not in exec_part and "QueryGeneration" in caps:
        props.append({"rule": "AddConditionalTransition", "slots": {
            "from_capability": "EvidenceVerification", "to_capability": "QueryGeneration",
            "guard": "evidence_incomplete and budget_available"}})
    if enum and "CoverageEstimation" not in caps:
        props.append({"rule": "TuneParameter", "slots": {"capability": "EvidenceRetrieval", "key": "top_k",
                                                         "value": 6}})
    if "EvidenceFilter" in caps:
        props.append({"rule": "RemoveWorkflowStep", "slots": {"capability": "EvidenceFilter"}})
    props.append({"rule": "TuneParameter", "slots": {"capability": "EvidenceRetrieval", "key": "top_k", "value": 5}})
    return {"proposals": [dict(p, rationale="heuristic") for p in props]}


def _creator_synth(user: str) -> dict:
    exec_part = user.split("Capabilities (state types)")[0]
    caps = set(re.findall(r"\[(\w+)\]", exec_part))
    if "EvidenceVerification" in caps and "CoverageEstimation" not in caps:
        return {"name": "PerRecordVerification", "description": "verify each record for collection tasks",
                "pattern": [{"var": "v", "capability": "EvidenceVerification"}],
                "actions": [{"op": "set_param", "target": "v", "args": {"key": "mode", "value": "per_record"}}],
                "postconditions": []}
    return {"name": "InsertEvidenceVerification",
            "pattern": [{"var": "r", "capability": "EvidenceRetrieval"},
                        {"var": "v0", "capability": "EvidenceVerification", "negative": True}],
            "actions": [{"op": "insert_after", "target": "r", "args": {"name": "Verify", "capability": "EvidenceVerification",
                                                                        "bind": "v"}}]}


def _nonmde_edit(user: str) -> dict:
    m = re.search(r"Current harness JSON:\n(\{.*\})", user)
    h = json.loads(m.group(1)) if m else {}
    for s in h.get("workflow", {}).get("states", []):
        if s.get("capability") == "EvidenceRetrieval":
            s.setdefault("params", {})["top_k"] = int(s.get("params", {}).get("top_k", 3)) + 2
    return {"harness": h, "rationale": "retrieve more documents"}


def mock_fn(system: str, user: str) -> str:
    role = _role(system)
    if role == "CreatorSelect":
        out = _creator_select(system, user)
    elif role == "CreatorSynthesizeRule":
        out = _creator_synth(user)
    elif role == "CreatorNameDiagnostic":
        out = {"failure_type": "IncompleteCoverage" if "task.enumeration == True" in user else
               ("UnverifiedMultiConstraint" if "task.multi_constraint == True" in user else "UnsupportedAnswer"),
               "description": "mock-named failure", "implicated": ["EvidenceVerification"]}
    elif role == "NonMDEEdit":
        out = _nonmde_edit(user)
    elif role == "NonMDECreatorEvolve":
        out = {"system_prompt": "You are a careful harness engineer. Prefer retrieval changes.",
               "notes": ["retrieving more documents helps"]}
    else:
        out = _executor(role, system, user)
    return json.dumps(out)


class HeuristicMockLLM(CallableLLM):
    def __init__(self, **kw):
        super().__init__(mock_fn, model="mock", **kw)
