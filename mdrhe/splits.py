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


def interleave(tasks: list[Task], offset: int = 0) -> list[Task]:
    """Round-robin over task types, rotated by ``offset``, so a short run sees every library."""
    by: dict[str, list[Task]] = {}
    for t in tasks:
        by.setdefault(t.repo, []).append(t)
    out: list[Task] = []
    i = 0
    while len(out) < len(tasks):
        for repo in by:
            if i < len(by[repo]):
                out.append(by[repo][i])
        i += 1
    if not out:
        return out
    k = offset % len(out)
    return out[k:] + out[:k]


def make_round_splits(tasks: list[Task], families: list[str], seed: int, offset: int = 0,
                      with_test: bool = True) -> Splits:
    """Splits for one lifelong round or one decision measurement on the evolution libraries.

    Evolution and development tasks are those of ``make_splits``.  The evolution tasks are interleaved
    across libraries and rotated by ``offset``, so successive rounds see different tasks of every
    library.  The test part holds the within-library test tasks (used only by the decision measure).
    """
    s = make_splits(tasks, families, seed)
    return Splits(interleave(s.evo, offset), list(s.dev), list(s.test) if with_test else [], [])


def make_crossfit_splits(tasks: list[Task], families: list[str], seed: int, fold: int, folds: int = 2,
                         evo: float = 0.6) -> Splits:
    """Cross-fitted splits for creator evaluation: every task is a test task in exactly one fold.

    Per library, tasks are ordered by a seeded hash and cut into ``folds`` parts.  Fold ``f`` tests on
    part ``f`` and adapts on the other parts, which are divided into evolution (``evo``) and development
    tasks.  With ``folds=1`` the function falls back to the 40/30/30 split of ``make_splits``.
    """
    if folds == 1:
        s = make_splits(tasks, families, seed)
        return Splits(interleave(s.evo), s.dev, s.test, [])
    by: dict[str, list[Task]] = {}
    for t in tasks:
        by.setdefault(t.repo, []).append(t)
    s = Splits([], [], [], [])
    for fam in families:
        ts = sorted(by.get(fam, []), key=lambda t: _h(seed, t.id))
        parts = [ts[i::folds] for i in range(folds)]
        test = parts[fold]
        rest = [t for i, p in enumerate(parts) if i != fold for t in p]
        a = round(len(rest) * evo)
        s.evo += rest[:a]
        s.dev += rest[a:]
        s.test += test
    s.evo = interleave(s.evo)
    return s
