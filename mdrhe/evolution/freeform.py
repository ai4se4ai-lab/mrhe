"""Non-model-driven baselines: the creator rewrites the executor as free-form text (JSON of the whole
workflow), in the style of autonomous harness self-improvement.  No rule library, no typed
transformations, no provenance dependency graph.  The same capabilities, evaluator and (optionally)
the same contract are used, so differences isolate the model-driven representation."""
from __future__ import annotations

import copy

from ..executor.conformance import check as conformance_check
from ..executor.metamodel import Executor
from ..llm import parse_json
from ..model import from_dict, to_dict
from ..transform.rules import TA, model_hash
from .contract import accept

FF_SYS = ("You improve the workflow (harness) of an automated program-repair agent. Reply with JSON only: the "
          "complete new workflow, in the same schema as the current one.")


def _prompt(engine, ev, diag) -> str:
    lines = [f"- {g.failure_type}: {g.n} runs" for g in diag.groups[:5]]
    return (f"Current workflow (JSON):\n{to_dict(engine.E)}\n\nRendered:\n{engine.E.render()}\n\n"
            f"Recent failures:\n" + "\n".join(lines) + f"\nSuccess rate on recent tasks: {ev.q():.2f}\n"
            + (f"Your notes from previous rounds:\n{engine.notes}\n" if engine.notes else "")
            + "Rewrite the workflow to fix these failures. Keep capability names and parameter names valid.")


def freeform_round(engine, t, ev, dev_ev, diag, rec) -> None:
    try:
        out = engine.llm.json(FF_SYS, _prompt(engine, ev, diag), 2500)
        E2 = from_dict(Executor, out) if isinstance(out, dict) and out.get("states") else None
    except (ValueError, TypeError, KeyError, AttributeError):
        E2 = None
    engine.counters["proposed"] += 1
    if E2 is None or model_hash(E2) == model_hash(engine.E):
        engine.counters["not_applicable"] += 1
        engine.u += 1
        rec["events"].append("freeform: no usable rewrite")
        return
    if engine.cfg.static_checks and not conformance_check(E2).ok:
        engine.counters["structural_reject"] += 1
        engine.u += 1
        rec["events"].append("freeform: rewrite violates C1-C6")
        return
    try:
        conformance_check(E2)
    except Exception:  # an ungated free-form rewrite that cannot even be analysed is unusable
        engine.u += 1
        return
    cand = engine.evaluator.evaluate(E2, engine._dev(), "dev_eval")
    engine.counters["dev_evaluated"] += 1
    dec = accept(dev_ev, cand, engine.cfg.contract_params)
    ok = dec.accepted or engine.cfg.contract == "none"
    rec["events"].append({"freeform": True, "dq": round(dec.dq, 3), "result": "committed" if ok else dec.reason})
    if not ok:
        engine.counters["contract_reject"] += 1
        engine.u += 1
        return
    ta = TA(engine._ta_id(), "freeform", {}, {}, model_hash(engine.E), model_hash(E2), [], [], [], [], t,
            engine.creator.version, status="accepted", delta_q=dec.dq)
    engine.prov.record(ta)
    engine.prov.accept(ta.id)
    v = engine.E.version + 1
    engine.E = E2
    engine.E.version = v
    engine.counters["accepted"] += 1
    engine.u = 0
    engine._update_best(cand)


def freeform_creator_round(engine, t, ev, diag, rec) -> None:
    """The free-form creator keeps natural-language notes about what worked (its own 'harness')."""
    exp = [x for x in rec["events"] if isinstance(x, dict) and "freeform" in x]
    user = (f"Your notes so far:\n{engine.notes or '(none)'}\nLatest outcome: {exp}\nFailures: "
            f"{[(g.failure_type, g.n) for g in diag.groups[:5]]}\nRewrite your notes (at most 120 words) to "
            'improve future workflow rewrites. Reply with JSON: {"notes": str}')
    try:
        out = engine.llm.json(FF_SYS, user, 300)
        if isinstance(out, dict) and isinstance(out.get("notes"), str):
            engine.notes = out["notes"][:1200]
            engine.creator = copy.deepcopy(engine.creator)
            engine.creator.version += 1
    except ValueError:
        pass
