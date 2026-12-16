"""Creator capability evaluation (Sec. 17).

Phi(C_i) = mean_{E in E_test} [ Q(Improve(C_i, E), D_E^test) - Q(E, D_E^test) ]

Every creator generation is *frozen* and given the same unseen executors, the same
adaptation tasks and the same improvement budget; the improved executors are measured on
held-out test tasks. We report Phi, inter-generation differences Delta_i, cumulative
gains G_i, negative transitions, discovery efficiency (candidates needed for the first
accepted improvement) and preservation (creator regression suite).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..benchmarks.synthetic import Task, World, build_world
from ..creator.creator import propose
from ..creator.diagnosis import build_problems, diagnose
from ..llm import LLM
from ..metamodels.core import clone, content_hash
from ..metamodels.creator import CreatorHarness
from ..metamodels.executor import PORTFOLIO, ExecutorHarness
from ..transformations.engine import apply_rule
from ..validation.behavioral import BehavioralContract, check_contract, evaluate_executor

TEST_PORTFOLIO = ["plan_parallel", "expansion_rag", "direct_rag"]


@dataclass
class ImproveStats:
    candidates: int = 0
    accepted: int = 0
    first_accept_at: int | None = None
    invalid: int = 0
    rules_used: list[str] = field(default_factory=list)


def improve(C: CreatorHarness, E: ExecutorHarness, tasks: list[Task], world: World, llm: LLM, rounds: int,
            contract: BehavioralContract, cache: dict | None = None, mode: str = "mde",
            k: int | None = None) -> tuple[ExecutorHarness, ImproveStats]:
    """Improve(C, E): the frozen creator C improves E using adaptation tasks only."""
    C = clone(C)
    C.frozen = True
    st = ImproveStats()
    k = k or C.evolution.max_candidates
    check = mode == "mde"
    tabu: set[str] = set()
    avoid: list[str] = []
    for _ in range(rounds):
        inc = evaluate_executor(E, tasks, world, llm, C.version, check=check, cache=cache)
        fails = [e for e in inc.evidences if e.oracle["score"] < 1.0]
        if not fails:
            break
        fms = [diagnose(C, E, e) for e in fails]
        qs = {t.id: (t.question, t.answer) for t in tasks}
        problems = build_problems(C, fails, fms, qs)
        best = None
        if mode == "mde":
            props, ps = propose(C, E, problems, llm, k, tabu, avoid, contract.limits())
            st.invalid += ps.structurally_invalid + ps.ill_formed
            for p in props:
                res = apply_rule(p.rule, E, p.binding, f"improve-{st.candidates}", contract.limits())
                if not res.ok:
                    continue
                st.candidates += 1
                rep = evaluate_executor(res.model, tasks, world, llm, C.version, cache=cache)
                focus = [p.problem.context.get("task.inferred_type")]
                dec = check_contract(rep, inc, contract, C.evaluation.min_gain, p.rule.validation, focus)
                if dec.accepted:
                    if st.first_accept_at is None:
                        st.first_accept_at = st.candidates
                    if best is None or dec.gain > best[0]:
                        best = (dec.gain, res.model, p.rule.name)
                else:
                    tabu.add(p.preview_hash)
                    avoid.append(p.rule.name)
        else:
            from ..baselines.nonmde import propose_free_edits
            for ed in propose_free_edits(C, E, problems, llm, k, avoid):
                if ed.model is None:
                    st.invalid += 1
                    continue
                st.candidates += 1
                rep = evaluate_executor(ed.model, tasks, world, llm, C.version, check=False, cache=cache)
                dec = check_contract(rep, inc, contract, 0.0, None, [problems[0].context.get("task.inferred_type")])
                if dec.accepted:
                    if st.first_accept_at is None:
                        st.first_accept_at = st.candidates
                    if best is None or dec.gain > best[0]:
                        best = (dec.gain, ed.model, "FreeEdit")
                else:
                    avoid.append(ed.rationale[:80])
        if best is None:
            break
        E = clone(best[1])
        st.accepted += 1
        st.rules_used.append(best[2])
    return E, st


def creator_capability(creators: dict[int, CreatorHarness], llm: LLM, seed: int = 0,
                       portfolio: list[str] | None = None, rounds: int = 2, per_type: int = 3,
                       contract: BehavioralContract | None = None, mode: str = "mde",
                       log=print) -> dict[str, Any]:
    portfolio = portfolio or TEST_PORTFOLIO
    contract = contract or BehavioralContract()
    n = {"single_fact": per_type, "multi_constraint": per_type, "enumeration": per_type}
    adapt_w = build_world("probe", seed, n_tasks=n)
    test_w = build_world("test", seed, n_tasks={k: per_type * 2 for k in n})
    cache: dict = {}
    base_scores = {}
    for arch in portfolio:
        E = PORTFOLIO[arch]()
        base_scores[arch] = evaluate_executor(E, test_w.tasks, test_w, llm, cache=cache).score
    rows = []
    for v in sorted(creators):
        C = creators[v]
        per = {}
        stats = {}
        for arch in portfolio:
            E = PORTFOLIO[arch]()
            E2, st = improve(C, E, adapt_w.tasks, adapt_w, llm, rounds, contract, cache,
                             mode=C.metadata.get("mode", mode))
            q = evaluate_executor(E2, test_w.tasks, test_w, llm, cache=cache,
                                  check=C.metadata.get("mode", mode) == "mde").score
            per[arch] = round(q - base_scores[arch], 4)
            stats[arch] = {"candidates": st.candidates, "accepted": st.accepted, "first_accept_at": st.first_accept_at,
                           "invalid": st.invalid, "rules": st.rules_used}
            log(f"  Phi C{v} on {arch}: base={base_scores[arch]:.3f} improved={q:.3f} ({st.rules_used})")
        phi = sum(per.values()) / len(per)
        rows.append({"creator": v, "phi": round(phi, 4), "per_executor": per, "stats": stats,
                     "complexity": C.complexity()})
    for i, r in enumerate(rows):
        r["delta"] = None if i == 0 else round(r["phi"] - rows[i - 1]["phi"], 4)
        r["cumulative"] = round(r["phi"] - rows[0]["phi"], 4)
    deltas = [r["delta"] for r in rows[1:]]
    return {"portfolio": portfolio, "base_scores": base_scores, "rows": rows,
            "negative_transitions": sum(1 for d in deltas if d is not None and d < 0),
            "monotonic": all(d is not None and d >= 0 for d in deltas)}


def load_creators(run_dir: str | Path) -> dict[int, CreatorHarness]:
    from ..provenance.store import load_creator
    d = Path(run_dir) / "models" / "creators"
    out = {}
    for p in sorted(d.glob("C*.json")):
        out[int(p.stem[1:])] = load_creator(p)
    return out
