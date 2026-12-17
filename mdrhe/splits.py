"""Deterministic task splits: per family, tasks are divided into evolution / development / test parts.
The evolution stream presents families in phases (one task type after another)."""
from __future__ import annotations

import hashlib

from .domains.base import Task
from .evolution.engine import Splits


def _h(seed: int, s: str) -> str:
    return hashlib.sha256(f"{seed}:{s}".encode()).hexdigest()


def make_splits(tasks: list[Task], families: list[str], seed: int = 0, evo: float = 0.4, dev: float = 0.3,
                heldout_families: list[str] | None = None) -> Splits:
    by: dict[str, list[Task]] = {}
    for t in tasks:
        by.setdefault(t.repo, []).append(t)
    s = Splits([], [], [], [])
    for fam in families:
        ts = sorted(by.get(fam, []), key=lambda t: _h(seed, t.id))
        n = len(ts)
        a, b = round(n * evo), round(n * (evo + dev))
        for t in ts[:a]:
            t.split = "evo"
        for t in ts[a:b]:
            t.split = "dev"
        for t in ts[b:]:
            t.split = "test"
        s.evo += ts[:a]
        s.dev += ts[a:b]
        s.test += ts[b:]
        s.phases.append([t.id for t in ts[:a]])
    for fam in heldout_families or []:
        s.test += sorted(by.get(fam, []), key=lambda t: t.id)
    return s
