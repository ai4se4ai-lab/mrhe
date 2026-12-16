"""Non-MDE baselines (B1-B5): unrestricted harness editing and free-form creator
self-modification, as in autonomous creator-executor co-evolution.

The creator LLM rewrites the *whole* executor harness specification (JSON) and, for
creator evolution, rewrites its own instructions and lessons. There are no typed rules,
no structural pre-screening and no transformation knowledge; a candidate that cannot be
loaded or executed simply counts as an invalid modification.
"""
from __future__ import annotations

import json
from dataclasses import dataclass

from ..llm import LLM
from ..metamodels.core import clone, from_dict, to_dict
from ..metamodels.creator import CreatorHarness
from ..metamodels.executor import ExecutorHarness
from ..creator.catalog import catalog_text
from ..creator.diagnosis import Problem


@dataclass
class FreeEdit:
    model: ExecutorHarness | None
    rationale: str
    error: str | None = None


def _strip(E: ExecutorHarness) -> dict:
    d = to_dict(E)
    for s in d["workflow"]["states"]:
        s.pop("introduced_by", None)
    for t in d["workflow"]["transitions"]:
        t.pop("introduced_by", None)
    d.pop("metadata", None)
    return d


def propose_free_edits(C: CreatorHarness, E: ExecutorHarness, problems: list[Problem], llm: LLM, k: int,
                       avoid: list[str]) -> list[FreeEdit]:
    system = ("ROLE: NonMDEEdit\n" + C.system_prompt + "\n"
              + ("Lessons:\n" + "\n".join(f"- {n}" for n in C.notes) + "\n" if C.notes else "")
              + "You may freely rewrite the harness specification (states, transitions, instructions, params, policy). "
                'Reply with JSON: {"harness": <the complete modified harness JSON>, "rationale": "..."}')
    out: list[FreeEdit] = []
    previous: list[str] = []
    for i in range(k):
        user = "\n\n".join(x for x in [
            "Current harness JSON:\n" + json.dumps(_strip(E)),
            catalog_text(E.domain),
            "Observed problems:\n" + "\n".join(p.render() for p in problems),
            ("Previously tried without success: " + "; ".join(avoid[-6:])) if avoid else "",
            (f"Candidate #{i + 1}: make it different from: " + "; ".join(previous)) if previous else "",
            "Return the complete improved harness.",
        ] if x)
        try:
            d = llm.json(system, user, max_tokens=1500)
            h = d.get("harness") if isinstance(d, dict) else None
            if not isinstance(h, dict):
                out.append(FreeEdit(None, "", "no harness in reply"))
                continue
            h.setdefault("id", E.id)
            h.setdefault("version", E.version)
            h.setdefault("architecture", E.architecture)
            model = from_dict(ExecutorHarness, h)
            model.version = E.version + 1
            # the task domain is part of the environment, not of the editable harness
            model.metadata = {**dict(E.metadata), **{k: v for k, v in (model.metadata or {}).items() if k != "domain"}}
            why = str(d.get("rationale", ""))[:200]
            previous.append(why or f"candidate {i + 1}")
            out.append(FreeEdit(model, why))
        except (ValueError, TypeError, KeyError, AttributeError) as e:
            out.append(FreeEdit(None, "", f"unloadable harness: {str(e)[:120]}"))
    return out


def evolve_creator_free(C: CreatorHarness, outcomes: list[str], llm: LLM) -> CreatorHarness:
    system = ("ROLE: NonMDECreatorEvolve\nYou are a harness engineer improving your OWN instructions so that you "
              "become better at improving agent harnesses. "
              'Reply with JSON: {"system_prompt": "...", "notes": ["lesson", "..."]}')
    user = ("Your current instructions:\n" + C.system_prompt + "\nYour lessons:\n" + "\n".join(f"- {n}" for n in C.notes)
            + "\n\nRecent improvement attempts and outcomes:\n" + "\n".join(f"- {o}" for o in outcomes[-12:])
            + "\n\nRewrite your instructions and lessons (at most 8 lessons).")
    Cn = clone(C)
    try:
        d = llm.json(system, user, max_tokens=800)
        if isinstance(d.get("system_prompt"), str) and len(d["system_prompt"]) > 20:
            Cn.system_prompt = d["system_prompt"][:2000]
        if isinstance(d.get("notes"), list):
            Cn.notes = [str(x)[:300] for x in d["notes"] if str(x).strip()][:8]
    except (ValueError, AttributeError):
        pass
    return Cn
