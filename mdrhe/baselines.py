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
    "B6": "full co-evolution every step (no adaptive scheduling)",
    "B7": "MD-RHE without the preservation gate",
    "B8": "MD-RHE without provenance-based rollback",
    "B9": "MD-RHE (adaptive scheduling, all mechanisms)",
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
        c.schedule, c.hots = "static", []
    elif name == "B1":
        c.representation, c.contract, c.static_checks, c.schedule = "freeform", "none", False, "full"
        c.rollback = False
    elif name == "B2":
        c.representation, c.schedule = "freeform", "full"
    elif name == "B3":
        c.schedule, c.hots = "fixed", []
    elif name == "B4":
        c.schedule, c.contract, c.rollback = "fixed", "none", False
        c.hots = []
    elif name == "B5":
        c.schedule = "partial"
    elif name == "B6":
        c.schedule = "full"
    elif name == "B7":
        c.preservation = False
    elif name == "B8":
        c.rollback = False
    elif name == "B9":
        pass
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
