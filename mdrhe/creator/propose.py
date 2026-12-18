"""Creator proposal procedure (Steps 7.20-7.22, 9.12-9.15).

For the prioritised failure groups the creator
  1. EXPLOITS learned specific rules that address the failure type and are applicable
     (pattern, NAC, guard), ranked by Score(R) = p_accept * mean gain / mean cost;
  2. EXPLORES by asking the LLM to *bind* generic rules (G_0) for the failure group.  The LLM
     only fills typed placeholders; it never edits the harness directly, so every proposal is
     a typed, checkable model transformation.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass

from ..executor.metamodel import CAPABILITIES, Executor
from ..llm import LLM
from ..transform.rules import (INSERTABLE, ApplyError, Context, Rule, bind, find_matches, generic_catalog,
                               model_hash, transform)
from .model import Creator, Knowledge


@dataclass
class Proposal:
    rule: Rule
    source: str                 # exploit | explore
    failure_type: str
    task_type: str | None
    rationale: str = ""


def _signature_doc() -> str:
    lines = []
    for cid, spec in CAPABILITIES.items():
        if spec.terminal or cid == "Intake":
            continue
        opt = f" (optional: {', '.join(spec.optional)})" if spec.optional else ""
        lines.append(f"  {cid}: needs {', '.join(spec.inputs) or '-'}{opt} -> produces {', '.join(spec.outputs)}")
    return "\n".join(lines)


def _param_doc() -> str:
    lines = []
    for cid, spec in CAPABILITIES.items():
        if spec.params:
            ps = ", ".join(f"{k}: {('one of ' + str(list(v[0]))) if isinstance(v[0], tuple) else v[0].__name__}"
                           + (f" in [{v[1]},{v[2]}]" if v[1] is not None else "") for k, v in spec.params.items())
            lines.append(f"  {cid}: {ps}")
    return "\n".join(lines)


CREATOR_SYS = ("You improve the harness (workflow model) of an automated program-repair agent. You cannot edit "
               "the harness directly: you choose and parameterise transformation rules from a fixed catalogue. "
               "Reply with JSON only.")


def _evidence_lines(group, diagnosis, records, tasks, n=3) -> str:
    out = []
    for tid in group.task_ids[:n]:
        r = records[tid]
        t = tasks[tid]
        s = r.summary
        out.append(f"- issue: {t.issue[:160]!r}\n  searched: {s.get('search_results', [])[:5]}\n"
                   f"  selected: {s.get('selected_files')}  edited: {r.edited_files}  "
                   f"validation: {s.get('validation')}  fixed tests: {round(r.f2p_frac, 2)}  "
                   f"broke other tests: {not r.p2p_ok}  error: {(r.harness_error or r.outcome_error)[:80]}")
    return "\n".join(out)


def explore_prompt(creator: Creator, e: Executor, group, diagnosis, records, tasks, k: int, avoid: list[str],
                   memory: bool = False) -> str:
    caps_present = sorted({s.capability for s in e.states})
    return (
        f"Current executor model:\n{e.render()}\n\n"
        f"Diagnosed recurring failure: {group.failure_type} (suspected capability: {group.capability}); "
        f"{group.n} failed runs, mostly in {group.main_repo}.\nExamples:\n"
        f"{_evidence_lines(group, diagnosis, records, tasks)}\n\n"
        "Rule catalogue (bindings in brackets):\n"
        f"  G_InsertBefore [target: capability present in the executor, cap: one of {INSERTABLE}, params: object, instruction: short text or \"\"]\n"
        f"  G_InsertAfter  [same bindings as G_InsertBefore]\n"
        "  G_SetParam [target: capability present, key: parameter name, value]\n"
        "  G_RefineInstruction [target: capability present, text: one or two sentences of extra guidance]\n"
        "  G_AddRepairLoop [level: apply|compile|tests, retries: 1..3]  (validate the patch and retry generation)\n"
        "  G_RemoveState [target: one of IssueAnalysis, ElementLocalization, ReproductionTest, PatchValidation, CodeSearch]\n"
        f"Capabilities present: {caps_present}\nData flow (an inserted state must have all its needed inputs "
        f"produced earlier on every path):\n{_signature_doc()}\nParameters:\n{_param_doc()}\n"
        "Notes: IssueAnalysis separates symptom from root cause; ReproductionTest writes an executable check that "
        "PatchValidation(level=tests) runs; ContextRetrieval.follow_calls also shows functions called by the selected "
        "code; FileLocalization.n_files>1 allows multi-file fixes. Instructions must be generic (never name a specific "
        "repository, file or function).\n"
        + (("Changes already evaluated on this or an earlier executor, with the reason each was rejected. Do not "
            "propose them again; propose a change that addresses the reason instead:\n" if memory else
            "Already tried (do not repeat them):\n") + "\n".join(f"  - {a}" for a in avoid) + "\n" if avoid else "")
        + f"Propose up to {k} different rule bindings most likely to fix this failure type.\n"
        'Reply with JSON: {"proposals": [{"rule": "G_...", "bindings": {...}, "rationale": "..."}]}'
    )


def _normalise_bindings(gid: str, b: dict) -> dict:
    b = dict(b or {})
    if gid in ("G_InsertBefore", "G_InsertAfter"):
        b.setdefault("params", {})
        b.setdefault("instruction", "")
        if b["params"] is None:
            b["params"] = {}
        if not isinstance(b.get("instruction"), str):
            b["instruction"] = ""
    if gid == "G_SetParam" and isinstance(b.get("value"), str):
        v = b["value"]
        if v.lower() in ("true", "false"):
            b["value"] = v.lower() == "true"
        elif v.isdigit():
            b["value"] = int(v)
    if gid == "G_AddRepairLoop":
        b.setdefault("level", "tests")
        b.setdefault("retries", 2)
        if isinstance(b["retries"], str) and b["retries"].isdigit():
            b["retries"] = int(b["retries"])
    return b


def explore(creator: Creator, e: Executor, group, diagnosis, records, tasks, llm: LLM, k: int,
            id_prefix: str, avoid: list[str], task_type: str | None, memory: bool = False) -> list[Proposal]:
    gens = {g.id: g for g in creator.generic}
    prompt = explore_prompt(creator, e, group, diagnosis, records, tasks, k, avoid, memory)
    try:
        out = llm.json(CREATOR_SYS, prompt, max_tokens=900)
    except ValueError:
        return []
    items = out.get("proposals", []) if isinstance(out, dict) else out if isinstance(out, list) else []
    props = []
    for i, it in enumerate(items[: max(k, 1) * 2]):
        if not isinstance(it, dict):
            continue
        gid = it.get("rule")
        if gid not in gens:
            continue
        b = _normalise_bindings(gid, it.get("bindings") or {})
        try:
            r = bind(gens[gid], b, f"{id_prefix}{i}", [group.failure_type])
        except (ApplyError, TypeError, KeyError):
            continue
        r.status, r.origin = "proposed", "explore"
        r.guard = {}
        props.append(Proposal(r, "explore", group.failure_type, task_type, str(it.get("rationale", ""))[:200]))
    return props


def propose(creator: Creator, kn: Knowledge, e: Executor, diagnosis, records, tasks, llm: LLM | None,
            task_type: str | None, id_prefix: str, k: int | None = None, allow_explore: bool = True,
            memory: list[str] | None = None) -> list[Proposal]:
    """``memory``: rejection memory (Phase A3), lines describing evaluated changes and why they were rejected.
    When given, it replaces the short list of recent outcomes in the exploration prompt."""
    k = k or creator.policy.max_candidates
    groups = [g for g in diagnosis.groups if g.failure_type not in ("Unclassified", "HarnessError")]
    exploit: list[tuple[float, Proposal]] = []
    seen_rules = set()
    for g in groups:
        ctx = Context({g.failure_type}, task_type)
        for r in creator.usable():
            if g.failure_type not in r.failure_types or r.id in seen_rules:
                continue
            if find_matches(r, e, ctx):
                seen_rules.add(r.id)
                exploit.append((kn.score(r, creator.policy.strategy) * (1 + 0.01 * g.priority),
                                Proposal(r, "exploit", g.failure_type, task_type)))
    exploit.sort(key=lambda x: -x[0])
    n_explore = math.ceil(k * creator.policy.explore_share) if allow_explore and llm is not None else 0
    if len(exploit) < k - n_explore:
        n_explore = k - len(exploit) if allow_explore and llm is not None else 0
    chosen = [p for _, p in exploit[: k - n_explore]]
    if n_explore > 0 and groups:
        tried = []
        if memory is not None:
            tried = list(memory)
        else:
            for x in kn.experiences[-16:]:
                line = f"{x['rule_name']}: {'accepted' if x['accepted'] else 'rejected'} ({x['reason']})"
                if line not in tried:
                    tried.append(line)
        for g in groups[:2]:
            if len(chosen) >= k:
                break
            more = explore(creator, e, g, diagnosis, records, tasks, llm, creator.policy.proposals_per_call,
                           f"{id_prefix}{g.failure_type[:4]}", tried, task_type, memory is not None)
            chosen.extend(more[: k - len(chosen)])
    # deduplicate by resulting model
    out, seen = [], set()
    for p in chosen:
        ms = find_matches(p.rule, e, Context({p.failure_type}, task_type))
        if not ms:
            continue
        key = p.rule.semantic_key()
        if key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out[:k]


def relocate(rule: Rule, e: Executor, ctx: Context, conforms) -> Rule | None:
    """Repair before reject (Phase A4).  An inserted state that violates a static check (typically C4: one of
    its inputs is produced later) is moved to the nearest position downstream of the intended one where the
    executor conforms.  Only insertions are repaired; the capability, parameters and instruction are kept."""
    if rule.parent not in ("G_InsertBefore", "G_InsertAfter"):
        return None
    b = rule.bindings
    order = [s for s in e.topo_order() if not CAPABILITIES[e.state(s).capability].terminal]
    caps = [e.state(s).capability for s in order]
    if b.get("target") not in caps:
        return None
    i0 = caps.index(b["target"])
    gens = {g.id: g for g in generic_catalog()}
    tried = []
    # downstream positions first (inputs that are missing are produced later), nearest first
    for j in list(range(i0, len(caps))) + list(range(i0 - 1, -1, -1)):
        for gid in ("G_InsertAfter", "G_InsertBefore"):
            nb = {**b, "target": caps[j]}
            if (gid, caps[j]) in tried or (gid == rule.parent and caps[j] == b["target"]):
                continue
            tried.append((gid, caps[j]))
            try:
                r = bind(gens[gid], nb, rule.id + "r", rule.failure_types)
            except (ApplyError, TypeError, KeyError):
                continue
            r.status, r.origin, r.guard = rule.status, "repair", dict(rule.guard)
            tr = transform(r, e, ctx, "repair")
            if tr is not None and conforms(tr[0]):
                return r
    return None
