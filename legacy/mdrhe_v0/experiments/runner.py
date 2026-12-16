"""Algorithm 1 - Model-Driven Recursive Harness Engineering (Sec. 15), plus the
controlled baselines B0-B9 (baselines.md Sec. 11) expressed as configurations of the
same loop so that every comparison isolates one mechanism.
"""
from __future__ import annotations

import json
import random
import time
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any, Callable

from ..baselines.nonmde import evolve_creator_free, propose_free_edits
from ..benchmarks.synthetic import Task, World, build_world
from ..controller.mapek import Action, ControllerConfig, ControllerMemory, monitor, plan
from ..creator.creator import describe, propose
from ..creator.diagnosis import Problem, build_problems, diagnose
from ..llm import LLM, Budget, BudgetExhausted
from ..metamodels.core import clone, content_hash, to_dict
from ..metamodels.creator import CreatorHarness, initial_creator
from ..metamodels.executor import PORTFOLIO, ExecutorHarness
from ..metamodels.provenance import ControllerDecision, HOTApplication, TransformationApplication
from ..metamodels.transformation import RuleStatus
from ..provenance.impact import analyse
from ..provenance.store import CandidateRecord, KnowledgeRepository
from ..runtime.interpreter import run_executor
from ..runtime.monitor import extract_evidence
from ..transformations.engine import apply_rule
from ..transformations.higher_order import HOTContext, evolve_creator
from ..validation.behavioral import BehavioralContract, EvalReport, check_contract, evaluate_executor, run_tasks


@dataclass
class RunConfig:
    name: str = "B9"
    mode: str = "mde"                 # mde | nonmde
    evolve_executor: bool = True
    creator_schedule: str = "adaptive"  # none | always | every:k | partial:k | adaptive
    gated: bool = True
    hot: bool = True
    provenance: bool = True
    adaptive: bool = True
    creator_gate: str = "regression"  # regression | portfolio | none
    executor: str = "sequential"
    steps: int = 10
    batch_size: int = 6
    task_change_step: int = 5         # enumeration tasks appear (Sec. 12)
    evo_per_type: int = 10
    dev_per_type: int = 4
    test_per_type: int = 6
    max_candidates: int = 3
    max_hots: int = 6
    budget: float = float("inf")
    seed: int = 0
    with_oracle: bool = True
    preservation_tolerance: float = 0.10
    min_gain: float = 0.02
    regression_tolerance: float = 0.15
    final_test: bool = True
    domain: str = "qa"                # qa (synthetic benchmark) | swe (SWE-bench Lite)
    swe_selection: str = ""           # JSON {evo:[ids], dev:[ids], test:[ids], first_repos:[...]}


BASELINES: dict[str, dict[str, Any]] = {
    "B0": dict(name="B0-static", evolve_executor=False, creator_schedule="none", hot=False, provenance=False,
               adaptive=False),
    "B1": dict(name="B1-fixed-creator", mode="nonmde", creator_schedule="none", gated=False, hot=False,
               provenance=False, adaptive=False),
    "B2": dict(name="B2-full-coevolution", mode="nonmde", creator_schedule="always", gated=False, hot=False,
               provenance=False, adaptive=False, creator_gate="none"),
    "B3": dict(name="B3-partial-coevolution", mode="nonmde", creator_schedule="partial:half", gated=False, hot=False,
               provenance=False, adaptive=False, creator_gate="none"),
    "B4": dict(name="B4-gated-coevolution", mode="nonmde", creator_schedule="always", gated=True, hot=False,
               provenance=False, adaptive=False, creator_gate="portfolio"),
    "B5": dict(name="B5-adaptive-nonmde", mode="nonmde", creator_schedule="adaptive", gated=True, hot=False,
               provenance=False, adaptive=True, creator_gate="portfolio"),
    "B6": dict(name="B6-mde-executor", creator_schedule="none", hot=False, provenance=False, adaptive=False),
    "B7": dict(name="B7-mde-recursive", creator_schedule="every:2", hot=True, provenance=False, adaptive=False),
    "B8": dict(name="B8-adaptive-mde", creator_schedule="adaptive", hot=True, provenance=False, adaptive=True),
    "B9": dict(name="B9-mdrhe", creator_schedule="adaptive", hot=True, provenance=True, adaptive=True),
}


def make_config(baseline: str = "B9", **overrides) -> RunConfig:
    return replace(RunConfig(**BASELINES[baseline]), **overrides)


class Runner:
    def __init__(self, cfg: RunConfig, llm: LLM, run_dir: str | Path | None = None,
                 log: Callable[[str], None] = print, creator_llm: LLM | None = None):
        self.cfg = cfg
        self.llm = llm
        # The design assumes one base model M for creator and executor; a separate creator model
        # (sharing the same budget) is offered as an explicit experimental variant.
        self.cllm = creator_llm or llm
        self.log = log
        self.run_dir = Path(run_dir) if run_dir else None
        if self.run_dir:
            self.run_dir.mkdir(parents=True, exist_ok=True)
        if cfg.domain == "swe":
            from ..benchmarks.swebench_lite import build_worlds
            sel = json.loads(Path(cfg.swe_selection).read_text())
            self.worlds = build_worlds({k: sel[k] for k in ("evo", "dev", "test")})
            self.first_types = sel.get("first_repos") or [self.worlds["evo"].tasks[0].type]
            if cfg.executor == "sequential":
                cfg.executor = "swe_pipeline"
        else:
            per = {"single_fact": cfg.evo_per_type, "multi_constraint": cfg.evo_per_type, "enumeration": cfg.evo_per_type}
            self.worlds = {"evo": build_world("evo", cfg.seed, n_tasks=per),
                           "dev": build_world("dev", cfg.seed, n_tasks={k: cfg.dev_per_type for k in per}),
                           "test": build_world("test", cfg.seed, n_tasks={k: cfg.test_per_type for k in per})}
            self.first_types = ["single_fact", "multi_constraint"]
        self.questions = {t.id: (t.question, t.answer) for w in self.worlds.values() for t in w.tasks}
        self.K = KnowledgeRepository(self.run_dir)
        C0 = initial_creator(cfg.domain)
        C0.evolution.max_candidates = cfg.max_candidates
        C0.metadata["mode"] = cfg.mode
        self.K.init(C0, PORTFOLIO[cfg.executor]())
        self.contract = BehavioralContract(preservation_tolerance=cfg.preservation_tolerance, min_gain=cfg.min_gain)
        self.ccfg = ControllerConfig(use_provenance=cfg.provenance, use_hot=cfg.hot or cfg.mode == "nonmde",
                                     regression_tolerance=cfg.regression_tolerance)
        self.mem = ControllerMemory()
        self.cache: dict = {}
        self.tabu: dict[str, set[str]] = {}
        self.avoid: dict[str, list[str]] = {}
        self.seen_types: list[str] = []
        self.counters = {"proposals": 0, "ill_formed": 0, "not_applicable": 0, "structurally_invalid": 0,
                         "invalid_executions": 0, "candidates_evaluated": 0}
        self.step = 0

    # ------------------------------------------------------------------ data
    def stream(self, step: int) -> list[Task]:
        rng = random.Random(f"stream-{self.cfg.seed}-{step}")
        w = self.worlds["evo"]
        early = [t for t in w.tasks if t.type in self.first_types]
        if step < self.cfg.task_change_step:
            return rng.sample(early, min(self.cfg.batch_size, len(early)))
        new = [t for t in w.tasks if t.type not in self.first_types]
        k = self.cfg.batch_size // 2
        return rng.sample(new, min(k, len(new))) + rng.sample(early, min(self.cfg.batch_size - k, len(early)))

    def dev_suite(self) -> list[Task]:
        return [t for t in self.worlds["dev"].tasks if t.type in self.seen_types]

    def evaluate(self, E: ExecutorHarness, tasks: list[Task] | None = None, world: str = "dev",
                 check: bool = True) -> EvalReport:
        with self.llm.budget.purpose("validation"):
            return evaluate_executor(E, tasks if tasks is not None else self.dev_suite(), self.worlds[world],
                                     self.llm, self.K.current_creator, check=check, cache=self.cache)

    # ------------------------------------------------------------------ main loop
    def run(self) -> dict[str, Any]:
        t0 = time.time()
        cfg = self.cfg
        self.log(f"== {cfg.name}: mode={cfg.mode} steps={cfg.steps} model={self.llm.model}")
        try:
            for step in range(1, cfg.steps + 1):
                self.step = step
                self.K.assert_frozen_consistency()
                batch = self.stream(step)
                for t in batch:
                    tt = t.type
                    if tt not in self.seen_types:
                        self.seen_types.append(tt)
                evs, fms = self.execute_batch(batch)
                window_evs = [e for e in self.K.evidence if e.executor_version == self.K.current_executor][-12:]
                window_fms = [f for f in self.K.failures if f.evidence_id in {e.id for e in window_evs}]
                problems = build_problems(self.K.creator, window_evs, window_fms, self.questions)
                action, reasons, st = self.decide(problems)
                self.log(f"[t{step}] C{self.K.current_creator}{'*' if self.K.creator.frozen else ''} "
                         f"E{self.K.current_executor} window={self._window_score(evs):.2f} "
                         f"problems={[p.failure_type for p in problems]} -> {action.value}: {reasons[0] if reasons else ''}")
                outcome = self.act(action, problems)
                for p in problems:
                    self.mem.seen_failure_types.add(p.failure_type)
                dev = self.evaluate(self.K.executor) if cfg.evolve_executor or step == cfg.steps else None
                self.K.timeline.append({
                    "step": step, "action": action.value, "reasons": reasons, "outcome": outcome,
                    "creator_version": self.K.current_creator, "creator_frozen": self.K.creator.frozen,
                    "executor_version": self.K.current_executor,
                    "window_score": round(self._window_score(evs), 4),
                    "dev": dev.summary() if dev else None, "budget_spent": round(self.llm.budget.spent, 2),
                    "state": {k: v for k, v in asdict(st).items() if k not in ("best_validated_by_type",)} if st else None,
                    "creator_complexity": self.K.creator.complexity(), "executor_complexity": self.K.executor.complexity()})
                self.K.save()
        except BudgetExhausted as e:
            self.log(f"budget exhausted at step {self.step}: {e}")
        return self.finish(time.time() - t0)

    def _window_score(self, evs) -> float:
        return sum(e.oracle["score"] for e in evs) / len(evs) if evs and evs[0].oracle else 0.0

    def execute_batch(self, batch: list[Task]):
        evs, fms = [], []
        E, C = self.K.executor, self.K.creator
        with self.llm.budget.purpose("execution"):
            for t, r, _ in run_tasks(E, batch, self.worlds["evo"], self.llm, check=self.cfg.mode == "mde"):
                ev = extract_evidence(t, r, E, C.version, with_oracle=self.cfg.with_oracle)
                fm = diagnose(C, E, ev)
                evs.append(ev)
                fms.append(fm)
        self.K.evidence.extend(evs)
        self.K.failures.extend(fms)
        return evs, fms

    # ------------------------------------------------------------------ planning
    def decide(self, problems: list[Problem]):
        cfg = self.cfg
        if not cfg.evolve_executor:
            return Action.SUSPEND, ["static baseline: no evolution"], None
        if cfg.adaptive:
            dev = self.evaluate(self.K.executor) if self.K.eval_history else None
            st = monitor(self.K, self.K.creator, self.K.executor, problems, self.step,
                         self.llm.budget.remaining_fraction, self.mem, self.ccfg,
                         dev.by_type if dev else None)
            action, reasons = plan(st, self.mem, self.ccfg)
            self.K.decisions.append(ControllerDecision(self.step, action.value, reasons,
                                                       {k: v for k, v in asdict(st).items()},
                                                       self.K.current_creator, self.K.current_executor))
            return action, reasons, st
        sched = cfg.creator_schedule
        creator_now = False
        if sched == "always":
            creator_now = True
        elif sched.startswith("every:"):
            creator_now = self.step % int(sched.split(":")[1]) == 0
        elif sched.startswith("partial:"):
            creator_now = self.step <= cfg.steps // 2
        if creator_now and (cfg.hot or cfg.mode == "nonmde"):
            return Action.CO_EVOLVE, [f"fixed schedule '{sched}'"], None
        return Action.EVOLVE_EXECUTOR, [f"fixed schedule '{sched}'"], None

    def act(self, action: Action, problems: list[Problem]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if action == Action.EVOLVE_EXECUTOR:
            out["executor"] = self.evolve_executor(problems)
        elif action == Action.EVOLVE_CREATOR:
            out["creator"] = self.evolve_creator(problems)
        elif action == Action.CO_EVOLVE:
            out["creator"] = self.evolve_creator(problems)
            out["executor"] = self.evolve_executor(self.rediagnose())
        elif action == Action.FREEZE_CREATOR:
            self.K.freeze_creator()
            self.mem.last_toggle_step = self.step
            out["executor"] = self.evolve_executor(problems)
        elif action == Action.RESUME_CREATOR:
            self.K.resume_creator()
            self.mem.last_toggle_step = self.step
            self.mem.creator_stall = 0
            out["creator"] = self.evolve_creator(problems)
            out["executor"] = self.evolve_executor(self.rediagnose())
        elif action == Action.VALIDATE:
            extra = self.stream(self.step + 1000)
            self.execute_batch(extra)
            out["validate"] = f"collected {len(extra)} additional executions"
        elif action == Action.ROLLBACK:
            out["rollback"] = self.rollback()
        return out

    def rediagnose(self) -> list[Problem]:
        evs = [e for e in self.K.evidence if e.executor_version == self.K.current_executor][-12:]
        C, E = self.K.creator, self.K.executor
        fms = [diagnose(C, E, e) for e in evs]
        return build_problems(C, evs, fms, self.questions)

    # ------------------------------------------------------------------ executor evolution
    def evolve_executor(self, problems: list[Problem]) -> dict[str, Any]:
        cfg = self.cfg
        if not problems:
            return {"status": "no failures to address"}
        C, E = self.K.creator, self.K.executor
        h = content_hash(E)
        with self.llm.budget.purpose("validation"):
            inc = self.evaluate(E, check=cfg.mode == "mde")
        if not self.K.eval_history:
            self.K.eval_history.append({"kind": "dev", "step": 0, "version": E.version, "score": inc.score,
                                        "by_type": inc.by_type, "validated": True})
        if cfg.mode == "nonmde":
            res = self._evolve_executor_free(C, E, problems, inc)
        else:
            res = self._evolve_executor_mde(C, E, problems, inc)
        if res.get("accepted"):
            self.mem.unresolved_streak = 0
        else:
            self.mem.unresolved_streak += 1
        return res

    def _evolve_executor_mde(self, C: CreatorHarness, E: ExecutorHarness, problems: list[Problem],
                             inc: EvalReport) -> dict[str, Any]:
        cfg = self.cfg
        h = content_hash(E)
        with self.llm.budget.purpose("creator"):
            props, ps = propose(C, E, problems, self.cllm, C.evolution.max_candidates, self.tabu.get(h),
                                self.avoid.get(h), self.contract.limits())
        for k in ("ill_formed", "not_applicable", "structurally_invalid"):
            self.counters[k] += getattr(ps, k)
        self.counters["proposals"] += ps.llm_proposals + sum(1 for p in props if p.source == "library")
        results = []
        lib = self.K.creator   # statistics live on the current creator (observations, allowed while frozen)
        for p in props:
            ta_id = self.K.new_ta_id()
            res = apply_rule(p.rule, E, p.binding, ta_id, self.contract.limits())
            if not res.ok:
                continue
            rep = self.evaluate(res.model)
            self.counters["candidates_evaluated"] += 1
            focus = [p.problem.context.get("task.inferred_type")] if p.problem.context.get("task.inferred_type") else None
            dec = check_contract(rep, inc, self.contract, C.evaluation.min_gain, p.rule.validation, focus)
            ctx = {k: v for k, v in p.problem.context.items() if not k.startswith("model.")}
            ta = TransformationApplication(
                ta_id, self.step, C.version, p.rule.key, to_dict(p.rule), res.binding, h, content_hash(res.model),
                E.version, None, [p.problem.failure_type], p.problem.evidence_ids[:6],
                {"gain": round(dec.gain, 4), "deltas": {k: round(v, 3) for k, v in dec.deltas.items()},
                 "reasons": dec.reasons, "context": ctx, "lib_key": p.library_key, "source": p.source,
                 "search_calls_delta": round(rep.search_calls - inc.search_calls, 2),
                 "tokens_delta": round(rep.tokens - inc.tokens, 1), "dev": rep.summary(),
                 "summary": describe(p.rule)},
                res.dependencies, res.created, "proposed")
            accepted = dec.accepted if cfg.gated else True
            self.K.candidates.append(CandidateRecord(self.step, "executor", p.source, p.library_key, accepted,
                                                     dec.gain, dec.reasons, C.version, rep.tokens, p.problem.failure_type))
            r = lib.rule(p.library_key)
            if r is not None:
                r.stats.applications += 1
                if accepted:
                    r.stats.accepted += 1
                    r.stats.helped.append(ctx)
                else:
                    r.stats.rejected += 1
                    r.stats.no_gain.append(ctx)
                r.stats.total_gain += dec.gain
                r.stats.total_cost_delta += rep.tokens - inc.tokens
            results.append((accepted, dec, res, ta, rep, p))
            self.log(f"     cand {p.source}:{describe(p.rule)[:110]} -> {'ACCEPT' if accepted else 'reject'} "
                     f"gain={dec.gain:+.3f} dev={rep.score:.3f} {'' if accepted else dec.reasons[0][:80]}")
        if not props:
            self.log(f"     no candidates: llm_proposals={ps.llm_proposals} tabu={ps.tabu} duplicates={ps.duplicates} "
                     f"invalid={ps.structurally_invalid + ps.ill_formed} not_applicable={ps.not_applicable} "
                     f"{ps.invalid_reasons[:2]}")
        acc = [x for x in results if x[0]]
        for x in results:
            if not (acc and x is max(acc, key=lambda y: y[1].gain)):
                x[3].status = "rejected"
                self.K.rejected_tas.append(x[3])
                self.tabu.setdefault(h, set()).add(x[5].preview_hash)
                self.avoid.setdefault(h, []).append(describe(x[5].rule)[:120])
        if not acc:
            return {"accepted": False, "candidates": len(results), "invalid": ps.structurally_invalid + ps.ill_formed,
                    "notes": ps.invalid_reasons[:4]}
        best = max(acc, key=lambda y: y[1].gain)
        _, dec, res, ta, rep, p = best
        v = self.K.commit_executor(res.model, ta)
        self.K.eval_history.append({"kind": "dev", "step": self.step, "version": v, "score": rep.score,
                                    "by_type": rep.by_type, "validated": True})
        return {"accepted": True, "ta": ta.id, "rule": p.rule.key, "gain": round(dec.gain, 4), "new_executor": v,
                "candidates": len(results)}

    def _evolve_executor_free(self, C, E, problems, inc) -> dict[str, Any]:
        cfg = self.cfg
        h = content_hash(E)
        with self.llm.budget.purpose("creator"):
            edits = propose_free_edits(C, E, problems, self.cllm, C.evolution.max_candidates, self.avoid.get(h, []))
        results = []
        for ed in edits:
            self.counters["proposals"] += 1
            if ed.model is None:
                self.counters["ill_formed"] += 1
                self.K.candidates.append(CandidateRecord(self.step, "executor", "nonmde", None, False, 0.0,
                                                         [ed.error or "invalid"], C.version, 0.0, problems[0].failure_type))
                continue
            rep = self.evaluate(ed.model, check=False)
            self.counters["candidates_evaluated"] += 1
            self.counters["invalid_executions"] += rep.invalid
            dec = check_contract(rep, inc, self.contract, 0.0, None,
                                 [problems[0].context.get("task.inferred_type")])
            accepted = dec.accepted if cfg.gated else rep.invalid < rep.n
            self.K.candidates.append(CandidateRecord(self.step, "executor", "nonmde", None, accepted, dec.gain,
                                                     dec.reasons, C.version, rep.tokens, problems[0].failure_type))
            results.append((accepted, dec, ed, rep))
            self.log(f"     cand free-edit:{ed.rationale[:90]!r} -> {'ACCEPT' if accepted else 'reject'} "
                     f"gain={dec.gain:+.3f} dev={rep.score:.3f}")
            if accepted and not cfg.gated:
                break   # autonomous: the creator's first runnable modification replaces the harness
        acc = [x for x in results if x[0]]
        for x in results:
            if not x[0]:
                self.avoid.setdefault(h, []).append(x[2].rationale[:100])
        if not acc:
            return {"accepted": False, "candidates": len(results)}
        _, dec, ed, rep = max(acc, key=lambda y: y[1].gain)
        ta = TransformationApplication(self.K.new_ta_id(), self.step, C.version, "FreeEdit", {}, {}, h, "",
                                       E.version, None, [problems[0].failure_type], [],
                                       {"gain": dec.gain, "rationale": ed.rationale, "source": "nonmde"})
        v = self.K.commit_executor(ed.model, ta)
        self.K.eval_history.append({"kind": "dev", "step": self.step, "version": v, "score": rep.score,
                                    "by_type": rep.by_type, "validated": True})
        return {"accepted": True, "gain": round(dec.gain, 4), "new_executor": v}

    # ------------------------------------------------------------------ creator evolution
    def evolve_creator(self, problems: list[Problem]) -> dict[str, Any]:
        cfg = self.cfg
        C = self.K.creator
        if C.frozen:
            return {"status": "creator frozen"}
        if cfg.mode == "nonmde":
            return self._evolve_creator_free(C)
        if not cfg.hot:
            return {"status": "HOTs disabled"}
        hc = HOTContext(self.K, self.K.executor, self.cllm, problems, self.step, use_oracle=cfg.with_oracle)
        with self.llm.budget.purpose("creator_evolution"):
            Cn, apps, notes = evolve_creator(C, hc, cfg.max_hots)
        self.K.hot_apps.extend(apps)
        for ta in self.K.tas.values():
            if ta.status == "validated":
                ta.validation["reified"] = True
        accepted = [a for a in apps if a.status == "accepted"]
        for n in notes:
            self.log(f"     {n[:150]}")
        if not accepted:
            self.mem.creator_stall += 1
            return {"accepted": False, "hots": len(apps)}
        self.mem.creator_stall = 0
        v = self.K.commit_creator(Cn, accepted)
        return {"accepted": True, "new_creator": v, "hots": [a.hot for a in accepted]}

    def _evolve_creator_free(self, C: CreatorHarness) -> dict[str, Any]:
        outcomes = [f"{'accepted' if c.accepted else 'rejected'} (gain {c.gain:+.3f}): {c.reasons[0][:100] if c.reasons else ''}"
                    for c in self.K.candidates if c.kind == "executor"][-12:]
        with self.llm.budget.purpose("creator_evolution"):
            Cn = evolve_creator_free(C, outcomes, self.cllm)
        if self.cfg.creator_gate == "portfolio":
            from ..evaluation.creator_eval import improve
            probe = [t for t in self.worlds["dev"].tasks if t.type in self.seen_types]
            base_E = PORTFOLIO["swe_direct" if self.cfg.domain == "swe" else "direct_rag"]()
            g_old = self._gate_gain(C, base_E, probe)
            g_new = self._gate_gain(Cn, base_E, probe)
            self.K.candidates.append(CandidateRecord(self.step, "creator", "nonmde", None, g_new > g_old,
                                                     g_new - g_old, [f"portfolio gain {g_new:.3f} vs {g_old:.3f}"],
                                                     C.version))
            if g_new <= g_old:
                self.mem.creator_stall += 1
                return {"accepted": False, "portfolio_gain": [g_old, g_new]}
        v = self.K.commit_creator(Cn, [HOTApplication(self.K.new_hot_id(), self.step, "FreeSelfModification", [],
                                                      [], C.version, None, "free-form rewrite", "accepted")])
        self.mem.creator_stall = 0
        return {"accepted": True, "new_creator": v}

    def _gate_gain(self, C, E, tasks) -> float:
        from ..evaluation.creator_eval import improve
        with self.llm.budget.purpose("creator_validation"):
            E2, _ = improve(C, E, tasks, self.worlds["dev"], self.llm, rounds=1, contract=self.contract,
                            cache=self.cache, mode=self.cfg.mode)
            a = self.evaluate(E, tasks, check=False).score
            b = self.evaluate(E2, tasks, check=False).score
        return b - a

    # ------------------------------------------------------------------ provenance-based recovery
    def rollback(self) -> dict[str, Any]:
        self.mem.last_rollback_step = self.step
        lineage = self.K.lineage()
        if not lineage:
            return {"status": "nothing to analyse"}
        st_types = [t for t in self.seen_types]
        rep = analyse(self.K, lambda m: self.evaluate(m), self.contract, None, max_configs=4)
        table = rep.table()
        for row in table:
            self.log(f"     counterfactual {row['excluded']}: score={row['score']} {row.get('by_type')}")
        if not rep.best:
            return {"status": "no harmful transformation identified", "table": table}
        excluded = rep.best.excluded
        keep = [x for x in lineage if x not in excluded]
        # mark the responsible rules suspect: an explicit (logged) creator change
        C = self.K.creator
        resumed = False
        if C.frozen:
            self.K.resume_creator()
            resumed = True
        Cn = clone(self.K.creator)
        marked = []
        for x in excluded:
            lib_key = self.K.tas[x].validation.get("lib_key")
            for r in Cn.rules:
                if r.kind == "specific" and (r.key == lib_key or (r.parent == self.K.tas[x].rule_key)):
                    r.status = RuleStatus.SUSPECT
                    marked.append(r.key)
        if marked:
            app = HOTApplication(self.K.new_hot_id(), self.step, "MarkSuspect", excluded, marked, C.version, None,
                                 "counterfactual analysis attributes the regression to these transformations")
            self.K.hot_apps.append(app)
            self.K.commit_creator(Cn, [app])
        if resumed:
            self.K.freeze_creator()
        v = self.K.commit_rollback(rep.best.model, keep, excluded)
        self.K.eval_history.append({"kind": "dev", "step": self.step, "version": v, "score": rep.best.report.score,
                                    "by_type": rep.best.report.by_type, "validated": True, "rollback": excluded})
        return {"status": "rolled back", "excluded": excluded, "new_executor": v, "suspect_rules": marked,
                "table": table}

    # ------------------------------------------------------------------ results
    def finish(self, seconds: float) -> dict[str, Any]:
        K = self.K
        out: dict[str, Any] = {"config": asdict(self.cfg), "model": self.llm.model, "creator_model": self.cllm.model, "seconds": round(seconds, 1),
                               "final_executor": K.current_executor, "final_creator": K.current_creator,
                               "counters": self.counters, "budget": self.llm.budget.report()}
        if self.cfg.final_test:
            test = self.worlds["test"].tasks
            with self.llm.budget.purpose("final_test"):
                self.llm.budget.total = float("inf")   # held-out measurement is outside the evolution budget
                e0 = evaluate_executor(K.executors[0], test, self.worlds["test"], self.llm, -1, cache=self.cache)
                ef = evaluate_executor(K.executor, test, self.worlds["test"], self.llm, -1,
                                       check=self.cfg.mode == "mde", cache=self.cache)
            out["test"] = {"E0": e0.summary(), "final": ef.summary(), "gain": round(ef.score - e0.score, 4)}
        out["creator_complexity"] = K.creator.complexity()
        out["executor_complexity"] = K.executor.complexity()
        out["committed_executor_transformations"] = len(K.tas)
        out["accepted_executor_candidates"] = sum(1 for c in K.candidates if c.kind == "executor" and c.accepted)
        out["executor_candidates"] = sum(1 for c in K.candidates if c.kind == "executor")
        out["hot_applications"] = {"accepted": sum(1 for h in K.hot_apps if h.status == "accepted"),
                                   "rejected": sum(1 for h in K.hot_apps if h.status == "rejected")}
        out["actions"] = [t["action"] for t in K.timeline]
        if self.run_dir:
            K.save()
            (self.run_dir / "summary.json").write_text(json.dumps(out, indent=1, default=str))
        return out
