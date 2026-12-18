"""Creator quality Phi(C) on held-out executors (RQ2).

Phi(C) is the mean gain in test resolution rate that the creator C, frozen (no HOTs), achieves when it
evolves each executor of a held-out portfolio for a fixed number of steps on task types it has not
seen during its own evolution.  A creator version is loaded from a run directory (creators/C<v>.json).
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

from ..creator.model import Creator, Knowledge
from ..executor.metamodel import PORTFOLIO
from ..model import from_dict
from .engine import Config, Engine


def load_creator(run_dir: str | Path, version: int) -> tuple[Creator, Knowledge]:
    d = json.loads((Path(run_dir) / "creators" / f"C{version}.json").read_text())
    c = from_dict(Creator, d["creator"])
    kn = from_dict(Knowledge, d["knowledge"]) if d.get("knowledge") else Knowledge()
    for attr in ("seen_failure_types", "seen_task_types"):
        setattr(kn, attr, set(getattr(kn, attr) or []))
    return c, kn


def creator_versions(run_dir: str | Path) -> list[int]:
    return sorted(int(p.stem[1:]) for p in (Path(run_dir) / "creators").glob("C*.json"))


def phi(creator: Creator, knowledge: Knowledge, domain, llm, splits, executors: list[str], steps: int = 4,
        batch: int = 6, workers: int = 8, log=lambda *a: None) -> dict:
    """Frozen-creator adaptation of every portfolio executor; returns per-executor gains and their mean."""
    out = {}
    for name in executors:
        c = copy.deepcopy(creator)
        c.frozen = True
        kn = copy.deepcopy(knowledge)
        kn.seen_task_types = set()          # the held-out task types are new to the creator
        kn.pending = []
        cfg = Config(name=f"phi-{name}", steps=steps, batch=batch, schedule="fixed", hots=[], rollback=False, phi_gate=False,
                     workers=workers)
        eng = Engine(cfg, domain, llm, PORTFOLIO[name](), splits, None, creator=c, knowledge=kn, log=log)
        s = eng.run()
        out[name] = {"q0": s["test"]["q_initial"], "q": s["test"]["q"], "gain": s["test"]["q"] - s["test"]["q_initial"],
                     "accepted": s["counters"]["accepted"], "tokens": s["evolution_tokens"]}
    gains = [v["gain"] for v in out.values()]
    return {"phi": sum(gains) / len(gains) if gains else 0.0, "per_executor": out}
