"""Controlled configurations.  Every configuration runs on the same engine, capabilities, base model,
task splits and budgets; each one switches off exactly the mechanisms named in its description."""
from __future__ import annotations

import copy

from .creator.model import HOT_NAMES, LEARNING
from .evolution.engine import Config

DESCRIPTIONS = {
    "B0": "static initial executor (no evolution)",
    "B1": "ungated free-form rewriting (autonomous self-improvement)",
    "B2": "gated free-form rewriting (same contract, no model-driven representation)",
    "B3": "MDE executor evolution with a fixed creator (no HOTs)",
    "B4": "MDE executor evolution without the behavioural contract (ungated)",
    "B5": "partial co-evolution (creator frozen after a fixed number of steps)",
    "B6": "co-evolution at every step, never stopping (no plateau stop)",
    "B7": "MD-RHE without the preservation gate",
    "B8": "MD-RHE without provenance-based rollback",
    "B9": "MD-RHE (plateau-stopped co-evolution, all mechanisms)",
    "B9X": "MD-RHE started from the final creator of another run (cross-run transfer)",
    "B9R": "MD-RHE in which a rollback attempt that adopts nothing does not consume the step (post hoc)",
    "B10": "MD-RHE v1 (adaptive controller, oracle diagnosis, no rejection memory, no repair, no Phi-gate)",
    "A_adaptive": "MD-RHE with the adaptive MAPE-K controller instead of plateau stopping",
    "A_no_phigate": "MD-RHE without the Phi-gate on creator changes",
    "A_no_feedback": "MD-RHE without rejection memory and repair-before-reject",
    "A_oracle": "MD-RHE with oracle diagnosis (sees reference-fix files)",
    "A_learn_only": "MD-RHE with learning HOTs only",
    "A_no_lookahead": "MD-RHE without bounded lookahead",
    "A_no_screening": "MD-RHE without target-group screening",
    "A_no_oracle": "MD-RHE with oracle-free diagnosis",
    "A_no_explore": "MD-RHE without LLM-assisted exploration",
    "A_no_static": "MD-RHE without static conformance checks",
    "A_evidence_roots": "MD-RHE with evidence-ranked rollback roots",
}


def make_config(name: str, **over) -> Config:
    c = Config(name=name)
    if name == "B0":
        c.schedule, c.hots, c.phi_gate = "static", [], False
    elif name == "B1":
        c.representation, c.contract, c.static_checks, c.schedule = "freeform", "none", False, "full"
        c.rollback, c.phi_gate = False, False
    elif name == "B2":
        c.representation, c.schedule, c.phi_gate = "freeform", "full", False
    elif name == "B3":
        c.schedule, c.hots, c.phi_gate = "fixed", [], False
    elif name == "B4":
        c.schedule, c.contract, c.rollback = "fixed", "none", False
        c.hots, c.phi_gate = [], False
    elif name == "B5":
        c.schedule = "partial"
    elif name == "B6":
        c.schedule = "full"
    elif name == "B7":
        c.preservation = False
    elif name == "B8":
        c.rollback = False
    elif name in ("B9", "B9X"):
        pass
    elif name == "B9R":
        c.rollback_falls_through = True
    elif name == "B10":
        c.schedule, c.oracle_diagnosis, c.repair, c.rejection_memory, c.phi_gate = "adaptive", True, False, False, False
    elif name == "A_adaptive":
        c.schedule = "adaptive"
    elif name == "A_no_phigate":
        c.phi_gate = False
    elif name == "A_no_feedback":
        c.repair, c.rejection_memory = False, False
    elif name == "A_oracle":
        c.oracle_diagnosis = True
    elif name == "A_learn_only":
        c.hots = [h for h in HOT_NAMES if h in LEARNING]
    elif name == "A_no_lookahead":
        c.lookahead = False
    elif name == "A_no_screening":
        c.screening = False
    elif name == "A_no_oracle":
        c.oracle_diagnosis = False
    elif name == "A_no_explore":
        c.explore = False
    elif name == "A_no_static":
        c.static_checks = False
    elif name == "A_evidence_roots":
        c.rollback_roots = "evidence"
    else:
        raise KeyError(name)
    for k, v in over.items():
        if v is not None:
            setattr(c, k, copy.deepcopy(v))
    return c
