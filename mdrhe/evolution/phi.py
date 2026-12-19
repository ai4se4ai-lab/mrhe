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


# ---------------------------------------------------------------------------
# Lifelong study (ACE): one measurement routine for Phi-eval and Phi-dec
# ---------------------------------------------------------------------------

def creator_key(creator: Creator, knowledge: Knowledge) -> str:
    """Content hash of everything that determines what a frozen creator proposes: its configuration
    Gamma(C) and the rule statistics that rank learned rules."""
    from ..model import content_hash, to_dict
    return content_hash({"c": creator.configuration(), "k": to_dict(knowledge.stats)}, 16)


def load_snapshot(path: str | Path) -> tuple[Creator, Knowledge]:
    d = json.loads(Path(path).read_text())
    c = from_dict(Creator, d["creator"])
    kn = from_dict(Knowledge, d["knowledge"]) if d.get("knowledge") else Knowledge()
    for attr in ("seen_failure_types", "seen_task_types"):
        setattr(kn, attr, set(getattr(kn, attr) or []))
    return c, kn


def _evolution_tokens(llm) -> int:
    rep = llm.budget.report()["by_purpose"]
    return sum(v["tokens"] for k, v in rep.items() if k not in ("final_test", "final_dev"))


def measure(creator: Creator, knowledge: Knowledge, domain, llm, split_list: list, executors: list[str],
            steps: int = 4, budgets: tuple[int, ...] | None = None, batch: int = 6, workers: int = 8,
            keep_diagnostics: bool = True, log=lambda *a: None) -> dict:
    """Frozen-creator adaptation of every executor on every split (fold).

    For each executor and fold the creator adapts the executor for ``steps`` steps on the fold's evolution
    and development tasks; the executor is scored on the fold's test tasks before adaptation and after
    each budget in ``budgets`` (default: ``steps`` only).  Gains are pooled over folds by task, so with
    cross-fitting every test task counts once.  Returns Phi per budget and the per-task outcomes needed
    for a crossed bootstrap.
    """
    from ..executor.generator import get_executor
    budgets = tuple(sorted(set(budgets or (steps,))))
    assert max(budgets) == steps, "the largest budget must equal the number of steps"
    per: dict[str, dict] = {}
    for name in executors:
        res0: dict[str, bool] = {}
        resk: dict[int, dict[str, bool]] = {k: {} for k in budgets}
        tokens = accepted = 0
        test_tokens: dict[int, list[float]] = {k: [] for k in budgets}
        for splits in split_list:
            c = copy.deepcopy(creator)
            c.frozen = True
            kn = copy.deepcopy(knowledge)
            kn.seen_task_types = set()
            kn.pending = []
            cfg = Config(name=f"measure-{name}", steps=steps, batch=batch, schedule="fixed", hots=[],
                         rollback=False, phi_gate=False, workers=workers, keep_diagnostics=keep_diagnostics,
                         snapshot_steps=tuple(k for k in budgets if k < steps))
            eng = Engine(cfg, domain, llm, get_executor(name), splits, None, creator=c, knowledge=kn, log=log)
            t0 = _evolution_tokens(llm)
            s = eng.run()
            t1 = _evolution_tokens(llm)
            base = eng.evaluator.evaluate(eng.E0, splits.test, "final_test")
            res0.update({i: r.resolved for i, r in base.records.items()})
            for k in budgets:
                ex = eng.E if k == steps else eng.snapshots[k]
                ev = eng.evaluator.evaluate(ex, splits.test, "final_test")
                resk[k].update({i: r.resolved for i, r in ev.records.items()})
                test_tokens[k].append(ev.mean_tokens())
            tokens += t1 - t0                  # the LLM budget is shared by all executors: count the difference
            accepted += s["counters"]["accepted"]
        n = max(1, len(res0))
        q0 = sum(res0.values()) / n
        per[name] = {"q0": q0, "n": len(res0), "tokens": tokens, "accepted": accepted,
                     "q": {k: sum(resk[k].values()) / n for k in budgets},
                     "gain": {k: sum(resk[k].values()) / n - q0 for k in budgets},
                     "test_tokens": {k: sum(v) / max(1, len(v)) for k, v in test_tokens.items()},
                     "resolved0": sorted(i for i, v in res0.items() if v),
                     "resolved": {k: sorted(i for i, v in resk[k].items() if v) for k in budgets}}
        log(f"  {name}: q0={q0:.3f} " + " ".join(f"k{k}={per[name]['q'][k]:.3f}" for k in budgets))
    phi_k = {k: sum(v["gain"][k] for v in per.values()) / max(1, len(per)) for k in budgets}
    return {"phi": phi_k, "per_executor": per, "key": creator_key(creator, knowledge)}
