"""MD-RHE engine: the three connected algorithms of the approach.

Algorithm 1  Orchestrate      monitor the stream, compute Sigma_t, plan an action (MAPE-K), execute it
Algorithm 2  EvolveExecutor   diagnose -> propose -> transform -> C1-C6 -> staged paired evaluation
                              -> contract B1-B5 -> commit with provenance (+ bounded lookahead)
Algorithm 3  EvolveCreator    HOT candidates gated by C' |= MM_C and Pass(C',S) >= Pass(C,S);
             + Rollback       dependency-closure counterfactual replay, suspect-rule marking

The same engine runs every controlled baseline by switching mechanisms off (see baselines.py),
so all configurations share the executor capabilities, the base model, tasks and budgets.
"""
from __future__ import annotations

import copy
import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from ..creator.hots import OPERATORS
from ..creator.model import HOT_NAMES, Creator, Knowledge, check_creator
from ..creator.preservation import PreservationSuite, pass_set
from ..creator.propose import Proposal, propose, relocate
from ..domains.base import Domain, Task
from ..executor.conformance import check as conformance_check
from ..executor.metamodel import Executor
from ..llm import LLM, BudgetExhausted
from ..model import to_dict
from ..transform.rules import TA, Context, find_matches, model_hash, transform
from .contract import ContractParams, Decision, accept, regressions
from .controller import Controller, EvolutionState, Thresholds
from .diagnosis import Diagnosis, diagnose, oracle_free_diagnostics, seed_diagnostics
from .evaluation import Evaluation, Evaluator
from .probe import Probe
from .provenance import Provenance


@dataclass
class Config:
    name: str = "B9"
    steps: int = 8
    batch: int = 6
    window: int = 2
    min_failures: int = 3               # widen the evidence window when it holds fewer failed runs
    candidates: int = 3
    schedule: str = "plateau"           # static | fixed | partial | full | adaptive | plateau
    rollback_falls_through: bool = False  # a rollback attempt that adopts nothing does not consume the step (B9R)
    plateau_k: int = 2                  # plateau: suspend after k rounds without acceptance and without new task types
    partial_until: int = 4
    representation: str = "model"       # model | freeform
    static_checks: bool = True
    contract: str = "paired"            # paired | none
    hots: list[str] = field(default_factory=lambda: list(HOT_NAMES))
    preservation: bool = True
    rollback: bool = True
    rollback_roots: str = "oldest"      # oldest | evidence
    rollback_width: int = 4
    tabu_tenure: int = 3          # steps a tried (rule, base executor) pair stays tabu
    lookahead: bool = True
    screening: bool = True
    oracle_diagnosis: bool = False      # diagnosis may not see the reference-fix files (Phase A2)
    explore: bool = True
    repair: bool = True                 # repair-before-reject of structurally invalid insertions (A4)
    rejection_memory: bool = True       # feed evaluated changes and rejection reasons to exploration (A3)
    phi_gate: bool = True               # creator changes must not lower the probe estimate Phi-hat (B1)
    probe_executors: tuple = ("narrow", "loop")
    probe_tasks: int = 10
    budget: float = float("inf")        # cost units (1 unit = 1k tokens)
    workers: int = 4
    contract_params: ContractParams = field(default_factory=ContractParams)
    thresholds: Thresholds = field(default_factory=Thresholds)
    # lifelong creator evolution (ACE); the defaults reproduce the single-run study exactly
    ta_prefix: str = ""                 # namespace for TA ids so ids stay unique across rounds
    keep_diagnostics: bool = False      # keep the creator's (possibly mined) diagnostic rules
    snapshot_steps: tuple = ()          # record the executor after these many steps (low-budget Phi)


@dataclass
class Splits:
    evo: list[Task]                     # ordered evolution stream (task-type phases)
    dev: list[Task]
    test: list[Task]
    phases: list[list[str]] = field(default_factory=list)


class Engine:
    def __init__(self, cfg: Config, domain: Domain, llm: LLM, executor: Executor, splits: Splits,
                 out_dir: str | Path | None = None, creator: Creator | None = None,
                 knowledge: Knowledge | None = None, log=print):
        self.cfg, self.domain, self.llm = cfg, domain, llm
        self.splits = splits
        self.tasks = {t.id: t for t in splits.evo + splits.dev + splits.test}
        self.evaluator = Evaluator(domain, llm, cfg.workers)
        self.creator = creator or Creator()
        if not cfg.oracle_diagnosis and not (cfg.keep_diagnostics and creator is not None):
            self.creator.diagnostics = oracle_free_diagnostics()
        self.creator.hots = [h for h in self.creator.hots if h in cfg.hots]
        self.kn = knowledge or Knowledge()
        self.prov = Provenance(initial=to_dict(executor))
        self.suite = PreservationSuite()
        self.ctrl = Controller(cfg.thresholds)
        self.E = copy.deepcopy(executor)
        self.E0 = copy.deepcopy(executor)
        self.best_q: dict[str, float] = {}
        self.u = self.z = 0
        self.rollback_tried = False
        self.timeline: list[dict] = []
        self.counters = {"proposed": 0, "not_applicable": 0, "structural_reject": 0, "screened_out": 0,
                         "dev_evaluated": 0, "contract_reject": 0, "accepted": 0, "lookahead_accepted": 0,
                         "hot_candidates": 0, "hot_accepted": 0, "hot_rejected_conformance": 0,
                         "hot_rejected_preservation": 0, "rollbacks": 0, "rollback_attempts": 0}
        self.ta_n = 0
        # (rule effect, base model hash) -> step it was tried.  Entries expire after cfg.tabu_tenure steps so a
        # rule can be retried once the evidence stream has moved on; a new base executor clears it implicitly.
        self.tabu: dict[tuple[str, str], int] = {}
        self.out = Path(out_dir) if out_dir else None
        self.log = log
        self.notes = ""     # free-form creator "harness" (only used by the freeform baselines)
        self.t = 0
        self.last_new_type = 0
        self.memory: dict[str, tuple[int, str]] = {}    # rejection memory: rule name -> (step, outcome line)
        self.probe = Probe(self, cfg.probe_executors, cfg.probe_tasks) if cfg.phi_gate else None
        self.phi_trace: list[dict] = []
        self.snapshots: dict[int, Executor] = {}
        if self.out:
            (self.out / "creators").mkdir(parents=True, exist_ok=True)
            (self.out / "executors").mkdir(parents=True, exist_ok=True)
            self._save_creator()
            self._save_executor()

    # ------------------------------------------------------------------ utils
    def _ta_id(self) -> str:
        self.ta_n += 1
        return f"{self.cfg.ta_prefix}TA{self.ta_n}"

    def _save_creator(self):
        if self.out:
            (self.out / "creators" / f"C{self.creator.version}.json").write_text(
                json.dumps({"creator": to_dict(self.creator), "knowledge": to_dict(self.kn), "step": self.t}, default=list))

    def _save_executor(self):
        if self.out:
            (self.out / "executors" / f"E{self.E.version}.json").write_text(json.dumps(to_dict(self.E)))

    def _batch(self, t: int) -> list[Task]:
        b = self.cfg.batch
        evo = self.splits.evo
        if not evo:
            return []
        start = (t * b) % len(evo)
        return [evo[(start + i) % len(evo)] for i in range(b)]

    def _evidence(self, t: int) -> list[Task]:
        seen, out = set(), []
        for k in range(max(0, t - self.cfg.window + 1), t + 1):
            for x in self._batch(k):
                if x.id not in seen:
                    seen.add(x.id)
                    out.append(x)
        return out

    def _seen_evolution(self, t: int) -> list[Task]:
        seen, out = set(), []
        for k in range(0, t + 1):
            for x in self._batch(k):
                if x.id not in seen:
                    seen.add(x.id)
                    out.append(x)
        return out

    def _dev(self) -> list[Task]:
        return [x for x in self.splits.dev if x.repo in self.kn.seen_task_types]

    def _tabu_key(self, p: Proposal, base: Executor) -> tuple[str, str]:
        return (p.rule.effect_key(), model_hash(base))

    def _is_tabu(self, p: Proposal, base: Executor, t: int) -> bool:
        s = self.tabu.get(self._tabu_key(p, base))
        return s is not None and t - s < self.cfg.tabu_tenure

    def _diagnose(self, ev: Evaluation) -> Diagnosis:
        return diagnose(ev.failed(), self.tasks, [d for d in self.creator.diagnostics if d.status != "deprecated"],
                        self.cfg.oracle_diagnosis, lambda f: self.kn.type_success(f, self.creator),
                        lambda f: 1.0)

    def _update_best(self, dev_ev: Evaluation):
        for k, q in dev_ev.q_by("repo").items():
            self.best_q[k] = max(self.best_q.get(k, 0.0), q)

    # ---------------------------------------------------------- Algorithm 1
    def state(self, ev: Evaluation, dev_ev: Evaluation, diag: Diagnosis, new_types: set[str]) -> EvolutionState:
        groups = [g for g in diag.groups]
        total = sum(g.n for g in groups) or 1
        covered = 0
        for g in groups:
            ctx = Context({g.failure_type}, g.main_repo)
            if any(g.failure_type in r.failure_types and find_matches(r, self.E, ctx) for r in self.creator.usable()):
                covered += g.n
        failed = ev.failed()
        novel = 0
        for rec in failed:
            fts = {h.failure_type for h in diag.hypotheses if h.task_id == rec.task_id}
            if rec.repo in new_types or not (fts & self.kn.seen_failure_types):
                novel += 1
        rg = regressions(self.best_q, dev_ev, self.cfg.contract_params) if self.cfg.rollback else {}
        return EvolutionState(q=dev_ev.q(), kappa=covered / total, nu=novel / max(1, len(failed)), u=self.u,
                              z=self.z, rg=rg, p=len(self.kn.pending), b=self.llm.budget.remaining_fraction,
                              frozen=self.creator.frozen, failures=len(failed), new_task_type=bool(new_types),
                              runs=ev.n, rollback_tried=self.rollback_tried)

    def schedule(self, s: EvolutionState, t: int) -> tuple[str, str]:
        sch = self.cfg.schedule
        if s.b < self.cfg.thresholds.reserve:
            return "Suspend", "budget below reserve"
        if sch == "adaptive":
            return self.ctrl.plan(s)
        if sch == "plateau":
            # Protect, then stop on a plateau, otherwise co-evolve (Phase A1)
            if s.rg and self.cfg.rollback and not s.rollback_tried:
                return "Rollback", f"cumulative regression on {sorted(s.rg)}"
            k = self.cfg.plateau_k
            if t >= k and self.u >= k and t - self.last_new_type >= k:
                return "Suspend", f"plateau: {self.u} rounds without an accepted change and no new task type"
            return "CoEvolve", "co-evolution"
        if s.rg and self.cfg.rollback and not s.rollback_tried:
            return "Rollback", "cumulative regression"
        if sch == "static":
            return "Validate", "static executor"
        if sch == "fixed":
            return "EvolveExecutor", "fixed creator"
        if sch == "partial":
            return ("CoEvolve", "partial: creator active") if t < self.cfg.partial_until else \
                ("EvolveExecutor", "partial: creator frozen")
        return "CoEvolve", "full co-evolution"

    def run(self) -> dict:
        t_start = time.time()
        status = "completed"
        try:
            for t in range(self.cfg.steps):
                self.t = t
                if t in self.cfg.snapshot_steps:
                    self.snapshots[t] = copy.deepcopy(self.E)
                batch = self._batch(t)
                types = {x.repo for x in batch}
                new_types = types - self.kn.seen_task_types
                self.kn.seen_task_types |= types
                if new_types:
                    self.rollback_tried = False
                    self.last_new_type = t
                evidence = self._evidence(t)
                with self.llm.budget.purpose("evidence"):
                    ev = self.evaluator.evaluate(self.E, evidence, "evidence")
                    if len(ev.failed()) < self.cfg.min_failures:
                        # too little failure evidence in the window: widen it to every evolution task seen so far
                        # (runs of the current executor are memoised, so only unseen tasks cost anything)
                        seen = self._seen_evolution(t)
                        if len(seen) > len(evidence):
                            ev = self.evaluator.evaluate(self.E, seen, "evidence")
                dev = self._dev()
                dev_ev = self.evaluator.evaluate(self.E, dev, "dev")
                self._update_best(dev_ev)
                diag = self._diagnose(ev)
                s = self.state(ev, dev_ev, diag, new_types)
                action, why = self.schedule(s, t)
                rec = {"step": t, "state": s.to_dict(), "action": action, "why": why, "executor_version": self.E.version,
                       "creator_version": self.creator.version, "q_dev": round(dev_ev.q(), 4), "q_evidence": round(ev.q(), 4),
                       "groups": [(g.failure_type, g.n) for g in diag.groups], "events": []}
                self.log(f"[{self.cfg.name}] t={t} q_dev={dev_ev.q():.3f} q_evid={ev.q():.3f} fails={s.failures} "
                         f"kappa={s.kappa:.2f} nu={s.nu:.2f} u={s.u} z={s.z} p={s.p} rg={s.rg} -> {action} ({why})")
                if action == "Suspend":
                    status = "suspended"
                    self.timeline.append(rec)
                    break
                self.execute(action, t, ev, dev_ev, diag, rec)
                self.kn.seen_failure_types |= diag.failure_types()
                self.timeline.append(rec)
                if self.out:
                    with open(self.out / "timeline.jsonl", "a") as f:
                        f.write(json.dumps(rec, default=str) + "\n")
        except BudgetExhausted:
            status = "budget_exhausted"
        for k in self.cfg.snapshot_steps:
            self.snapshots.setdefault(k, copy.deepcopy(self.E))     # suspended early: the executor stayed put
        return self.finish(status, time.time() - t_start)

    def execute(self, action: str, t: int, ev, dev_ev, diag, rec) -> None:
        if action == "Rollback":
            before = self.counters["rollbacks"]
            self.rollback(t, dev_ev, rec)
            if self.cfg.rollback_falls_through and self.counters["rollbacks"] == before:
                rec["events"].append("rollback adopted nothing: co-evolving in the same step")
                self.creator_round(t, ev, diag, rec)
                self.executor_round(t, ev, dev_ev, diag, rec)
            return
        if action == "Freeze":
            self.creator.frozen = True
            rec["events"].append("creator frozen")
            self.executor_round(t, ev, dev_ev, diag, rec)
            return
        if action == "Resume":
            self.creator.frozen = False
            rec["events"].append("creator resumed")
            self.creator_round(t, ev, diag, rec)
            self.executor_round(t, ev, self.evaluator.evaluate(self.E, self._dev(), "dev"), diag, rec)
            return
        if action == "EvolveCreator":
            self.creator_round(t, ev, diag, rec)
            return
        if action == "CoEvolve":
            self.creator_round(t, ev, diag, rec)
            self.executor_round(t, ev, dev_ev, diag, rec)
            return
        if action == "EvolveExecutor":
            self.executor_round(t, ev, dev_ev, diag, rec)
            return
        # Validate: evidence already collected this step

    # ---------------------------------------------------------- Algorithm 2
    def _focus_type(self, diag: Diagnosis) -> str | None:
        return diag.groups[0].main_repo if diag.groups else None

    def _remember(self, name: str, t: int, line: str) -> None:
        self.memory[name] = (t, f"{name} (executor E{self.E.version}): {line}")

    def _memory_lines(self, n: int = 20) -> list[str] | None:
        if not self.cfg.rejection_memory:
            return None
        return [x for _, x in sorted(self.memory.values(), key=lambda v: -v[0])[:n]]

    def _record_stats(self, p: Proposal, dec: Decision | None, accepted: bool, reason: str, cost: float, t: int):
        st = self.kn.st(p.rule.id)
        st.evaluated += 1
        st.accepted += int(accepted)
        st.gains.append(dec.dq if dec else 0.0)
        st.costs.append(cost)
        tt = p.task_type or "-"
        a_n = st.by_type.setdefault(tt, [0, 0])
        a_n[0] += int(accepted)
        a_n[1] += 1
        if dec and not accepted:
            for k, v in dec.conditions.items():
                if not v:
                    st.rejected_reasons[k] = st.rejected_reasons.get(k, 0) + 1
        self.kn.experiences.append({"step": t, "rule_id": p.rule.id, "rule_name": p.rule.name, "source": p.source,
                                    "failure_type": p.failure_type, "task_type": p.task_type, "accepted": accepted,
                                    "dq": dec.dq if dec else None, "reason": reason})

    def _candidate(self, p: Proposal, base: Executor, t: int, dev_ev: Evaluation, base_target: Evaluation | None,
                   target_tasks: list[Task], rec: dict, base_for_contract: Evaluation | None = None) -> dict | None:
        """Transform -> static checks -> screening -> dev evaluation -> contract.  Returns a result dict."""
        self.counters["proposed"] += 1
        self.tabu[self._tabu_key(p, base)] = t
        ctx = Context({p.failure_type}, p.task_type)
        tr = transform(p.rule, base, ctx, self._ta_id(), t, self.creator.version)
        if tr is None:
            self.counters["not_applicable"] += 1
            return None
        E2, ta = tr
        ta.failure_types = [p.failure_type]
        self.prov.record(ta)
        entry = {"ta": ta.id, "rule": p.rule.name, "source": p.source, "failure_type": p.failure_type}
        if self.cfg.static_checks:
            rep = conformance_check(E2)
            if not rep.ok and self.cfg.repair:
                fixed = relocate(p.rule, base, ctx, lambda x: conformance_check(x).ok)
                tr2 = transform(fixed, base, ctx, self._ta_id(), t, self.creator.version) if fixed else None
                if tr2 is not None:
                    self.counters["repaired"] = self.counters.get("repaired", 0) + 1
                    self._remember(p.rule.name, t, f"violated a static check ({rep.summary()[:110]}); "
                                                   f"repaired as {fixed.name}")
                    ta.status = "rejected"
                    entry["result"] = f"repaired: {p.rule.name} -> {fixed.name}"
                    rec["events"].append(entry)
                    p = Proposal(fixed, p.source, p.failure_type, p.task_type, p.rationale)
                    self.tabu[self._tabu_key(p, base)] = t
                    E2, ta = tr2
                    ta.failure_types = [p.failure_type]
                    self.prov.record(ta)
                    entry = {"ta": ta.id, "rule": p.rule.name, "source": p.source, "failure_type": p.failure_type,
                             "repaired": True}
                    rep = conformance_check(E2)
            if not rep.ok:
                self.counters["structural_reject"] += 1
                ta.status = "rejected"
                entry["result"] = f"structural: {rep.summary()[:120]}"
                rec["events"].append(entry)
                self._record_stats(p, None, False, "violates " + rep.summary()[:90], 0.0, t)
                self._remember(p.rule.name, t, f"rejected, violates a static check: {rep.summary()[:140]}")
                return None
        runs0 = self.evaluator.task_runs
        cand_target = None
        if base_target is not None and target_tasks:
            with self.llm.budget.purpose("screening"):
                cand_target = self.evaluator.evaluate(E2, target_tasks, "screening")
            win = any(cand_target.records[i].resolved and not base_target.records[i].resolved for i in base_target.records)
            if self.cfg.screening and not win:
                self.counters["screened_out"] += 1
                ta.status = "rejected"
                entry["result"] = "screened out (no target task newly resolved)"
                rec["events"].append(entry)
                self._record_stats(p, None, False, "resolved no target task", self.evaluator.task_runs - runs0, t)
                b, c = base_target.records, cand_target.records
                edited = sorted({f for i in c for f in c[i].edited_files})[:4]
                more = sum(c[i].f2p_frac > b[i].f2p_frac + 1e-9 for i in b)
                self._remember(p.rule.name, t, f"rejected, resolved none of the {len(b)} failed runs it targeted "
                                               f"({more} fixed more failing tests; patches edited {edited})")
                no_loss = not any(b[i].resolved and not c[i].resolved for i in b)
                # progress short of resolution: more failing tests fixed, or the patch moved to another file
                progress = any(c[i].f2p_frac > b[i].f2p_frac + 1e-9
                               or set(c[i].edited_files) - set(b[i].edited_files) for i in b)
                no_loss = no_loss and progress
                return {"p": p, "E": E2, "ta": ta, "dec": None, "dev": None, "target": cand_target,
                        "screened": True, "no_loss": no_loss, "cost": self.evaluator.task_runs - runs0}
        with self.llm.budget.purpose("dev_eval"):
            cand_dev = self.evaluator.evaluate(E2, self._dev(), "dev_eval")
        self.counters["dev_evaluated"] += 1
        dec = accept(base_for_contract or dev_ev, cand_dev, self.cfg.contract_params, self.creator.delta_c,
                     base_target, cand_target, p.rule.invariants.get("cost_factor"))
        ta.delta_q = dec.dq
        ta.cost_ratio = dec.cost_ratio
        if dec.accepted:
            self._remember(p.rule.name, t, f"accepted (+{dec.dq:.2f} on development tasks); already applied")
        else:
            why = {"B1": "caused harness errors", "B2": "too small a gain on the development tasks",
                   "B3": f"lost {dec.losses} development tasks", "B4": "too costly", "B5": "edited tests"}
            self._remember(p.rule.name, t, "rejected by the contract: " +
                           "; ".join(why[k] for k, v in dec.conditions.items() if not v) + f" (dq {dec.dq:+.2f})")
        entry.update({"dq": round(dec.dq, 3), "dq_target": None if dec.dq_target is None else round(dec.dq_target, 3),
                      "wins": dec.wins, "losses": dec.losses, "cost_ratio": round(dec.cost_ratio, 2),
                      "result": dec.reason})
        rec["events"].append(entry)
        return {"p": p, "E": E2, "ta": ta, "dec": dec, "dev": cand_dev, "target": cand_target,
                "cost": self.evaluator.task_runs - runs0}

    def _commit(self, res: dict, t: int, rec: dict, base: Executor) -> None:
        ta: TA = res["ta"]
        ta.status = "accepted"
        self.prov.accept(ta.id)
        old = self.E
        self.E = res["E"]
        self.E.version = old.version + 1
        self.kn.pending.append(ta.id)
        if self.cfg.preservation:
            self.suite.add(ta.id, base, res["E"], ta.failure_types, ta.task_type)
        self._update_best(res["dev"])
        self.counters["accepted"] += 1
        self.rollback_tried = False
        self.prov.executor_versions.append({"version": self.E.version, "step": t, "ta": ta.id, "rule": res["p"].rule.name,
                                            "q_dev": res["dev"].q(), "hash": model_hash(self.E)})
        rec["events"].append(f"committed {ta.id} ({res['p'].rule.name}) -> E{self.E.version}")
        self._save_executor()

    def executor_round(self, t: int, ev: Evaluation, dev_ev: Evaluation, diag: Diagnosis, rec: dict) -> None:
        if self.cfg.representation == "freeform":
            from .freeform import freeform_round
            freeform_round(self, t, ev, dev_ev, diag, rec)
            return
        focus = self._focus_type(diag)
        props = propose(self.creator, self.kn, self.E, diag, ev.records, self.tasks,
                        self.llm if self.cfg.explore else None, focus, f"X{t}_", 3 * self.cfg.candidates,
                        allow_explore=self.cfg.explore, memory=self._memory_lines())
        fresh, seen = [], set()
        for p in props:                      # drop repeats within the round and recently tried changes
            k = p.rule.effect_key()
            if k not in seen and not self._is_tabu(p, self.E, t):
                fresh.append(p)
            seen.add(k)
        self.counters["tabu_skipped"] = self.counters.get("tabu_skipped", 0) + len(props) - len(fresh)
        props = fresh[: self.cfg.candidates]
        groups = {g.failure_type: g for g in diag.groups}
        results, accepted_types = [], set()
        for p in props:
            g = groups.get(p.failure_type)
            target_tasks = [self.tasks[i] for i in (g.task_ids if g else [])]
            base_target = self.evaluator.evaluate(self.E, target_tasks, "screening") if target_tasks else None
            if self.cfg.contract == "none":
                # ungated (autonomous) variant: commit the creator's first applicable, valid proposal
                ctx = Context({p.failure_type}, p.task_type)
                tr = transform(p.rule, self.E, ctx, self._ta_id(), t, self.creator.version)
                if tr is None:
                    continue
                E2, ta = tr
                ta.failure_types = [p.failure_type]
                self.prov.record(ta)
                if self.cfg.static_checks and not conformance_check(E2).ok:
                    self.counters["structural_reject"] += 1
                    continue
                d = self.evaluator.evaluate(E2, self._dev(), "dev_eval")
                dec = accept(dev_ev, d, self.cfg.contract_params)
                self._record_stats(p, dec, True, "ungated", 0, t)
                self._commit({"p": p, "E": E2, "ta": ta, "dev": d, "dec": dec}, t, rec, self.E)
                accepted_types.add(p.failure_type)
                break
            r = self._candidate(p, self.E, t, dev_ev, base_target, target_tasks, rec)
            if r is not None:
                results.append(r)
        if self.cfg.contract != "none":
            evaluated = [r for r in results if r["dec"] is not None]
            adm = [r for r in evaluated if r["dec"].accepted]
            for r in evaluated:
                self._record_stats(r["p"], r["dec"], r["dec"].accepted, r["dec"].reason, r["cost"], t)
                if not r["dec"].accepted:
                    self.counters["contract_reject"] += 1
                    r["ta"].status = "rejected"
            if adm:
                best = max(adm, key=lambda r: (r["dev"].q(), r["dev"].partial(), -r["dev"].mean_tokens()))
                self._commit(best, t, rec, self.E)
                accepted_types.add(best["p"].failure_type)
            elif self.cfg.lookahead and results:
                if self._lookahead(t, results, dev_ev, diag, rec, focus):
                    accepted_types.add("lookahead")
        self.u = 0 if accepted_types else self.u + 1
        for g in diag.groups:
            if g.failure_type in accepted_types or "lookahead" in accepted_types:
                self.kn.unresolved[g.failure_type] = 0
            else:
                self.kn.unresolved[g.failure_type] = self.kn.unresolved.get(g.failure_type, 0) + 1
        for f in list(self.kn.unresolved):
            if f not in {g.failure_type for g in diag.groups}:
                self.kn.unresolved.pop(f)

    def _lookahead(self, t, results, dev_ev, diag, rec, focus) -> bool:
        """Bounded lookahead (depth 2).  A rejected candidate that loses no task, neither on the target group
        nor on the development set, may be an 'enabler' whose benefit only appears together with a second
        transformation.  Each enabler is combined with the other candidates of this round and with fresh
        exploit proposals; the pair is screened and checked against the contract as one change."""
        def enabler(r):
            if r["dec"] is None:
                return r.get("no_loss", False)
            d = r["dec"]
            return all(d.conditions[k] for k in ("B1", "B4", "B5")) and d.losses == 0 and (d.dq_target or 0) >= 0
        ens = [r for r in results if enabler(r)][:2]
        groups = {g.failure_type: g for g in diag.groups}
        tried = 0
        for n in ens:
            others = [r["p"] for r in results if r is not n]
            others += propose(self.creator, self.kn, n["E"], diag, {}, self.tasks, None, focus, f"L{t}_", 2,
                              allow_explore=False)
            used = {n["p"].rule.semantic_key()}
            for p in others:
                if tried >= 3:
                    return False
                if p.rule.semantic_key() in used or self._is_tabu(p, n["E"], t):
                    continue
                used.add(p.rule.semantic_key())
                ctx = Context({p.failure_type}, p.task_type)
                comb, alone = transform(p.rule, n["E"], ctx, "probe"), transform(p.rule, self.E, ctx, "probe")
                if comb is None or (alone is not None and model_hash(comb[0]) == model_hash(alone[0])):
                    continue      # the second change overrides the enabler: not a genuine pair
                g = groups.get(p.failure_type) or groups.get(n["p"].failure_type)
                ids = sorted(set(g.task_ids if g else []) | set(groups[n["p"].failure_type].task_ids
                                                                 if n["p"].failure_type in groups else []))
                target_tasks = [self.tasks[i] for i in ids]
                base_target = self.evaluator.evaluate(self.E, target_tasks, "screening") if target_tasks else None
                tried += 1
                k0 = len(rec["events"])
                r2 = self._candidate(p, n["E"], t, dev_ev, base_target, target_tasks, rec, base_for_contract=dev_ev)
                for e in rec["events"][k0:]:
                    if isinstance(e, dict):
                        e["pair"] = f"{n['p'].rule.name} + {p.rule.name}"
                if r2 is None or r2["dec"] is None:
                    continue
                self._record_stats(r2["p"], r2["dec"], r2["dec"].accepted, "lookahead:" + r2["dec"].reason,
                                   r2["cost"], t)
                if r2["dec"].accepted:
                    self._commit({**n, "dev": r2["dev"]}, t, rec, self.E)
                    self._commit(r2, t, rec, n["E"])
                    self.counters["lookahead_accepted"] += 1
                    rec["events"].append(f"lookahead: {n['p'].rule.name} + {p.rule.name}")
                    return True
        return False

    # ---------------------------------------------------------- Algorithm 3
    def creator_round(self, t: int, ev: Evaluation, diag: Diagnosis, rec: dict) -> None:
        if self.creator.frozen or self.cfg.representation == "freeform":
            if self.cfg.representation == "freeform":
                from .freeform import freeform_creator_round
                freeform_creator_round(self, t, ev, diag, rec)
            return
        accepted = 0
        resolved_rows = []
        from .diagnosis import features
        for r in list(ev.records.values()):
            if r.resolved:
                resolved_rows.append(features(r, self.tasks[r.task_id], self.cfg.oracle_diagnosis))
        before = pass_set(self.creator, self.suite) if self.cfg.preservation else set()
        phi_cur = None
        if self.probe is not None:
            phi_cur, per = self.probe.phi_hat(self.creator, self.kn)
            rec["phi_hat"] = round(phi_cur, 4)
            self.phi_trace.append({"step": t, "creator": self.creator.version, "phi_hat": round(phi_cur, 4), "per": per})
        for name, op in OPERATORS:
            if name not in self.creator.hots:
                continue
            with self.llm.budget.purpose("creator"):
                cands = op(self.creator, self.kn, self.prov, llm=self.llm if self.cfg.explore else None,
                           diagnosis=diag, executor=self.E, task_type=self._focus_type(diag),
                           resolved_rows=resolved_rows)
            for hc in cands:
                self.counters["hot_candidates"] += 1
                viol = check_creator(hc.creator, self.cfg.contract_params.delta)
                ok_p, lost = True, set()
                if not viol and self.cfg.preservation:
                    after = pass_set(hc.creator, self.suite)
                    lost = before - after
                    ok_p = not lost
                entry = {"step": t, "operator": hc.operator, "description": hc.description, "llm": hc.llm_assisted}
                ph = None
                if not viol and ok_p and self.probe is not None:
                    ph, _ = self.probe.phi_hat(hc.creator, self.kn)
                    entry["phi_hat"] = round(ph, 4)
                if viol:
                    self.counters["hot_rejected_conformance"] += 1
                    entry["result"] = "rejected (MM_C): " + "; ".join(viol[:2])
                elif not ok_p:
                    self.counters["hot_rejected_preservation"] += 1
                    entry["result"] = f"rejected (preservation lost {sorted(lost)})"
                elif ph is not None and ph < phi_cur - 1e-9:
                    self.counters["hot_rejected_phi"] = self.counters.get("hot_rejected_phi", 0) + 1
                    entry["result"] = f"rejected (Phi-hat {phi_cur:.3f} -> {ph:.3f})"
                else:
                    if ph is not None:
                        phi_cur = ph
                    old_rules = {r.id for r in self.creator.specific}
                    hc.creator.version = self.creator.version + 1
                    self.creator = hc.creator
                    if hc.operator == "Reify":
                        for r in self.creator.specific:
                            if r.id not in old_rules or r.provenance:
                                for ta_id in r.provenance:
                                    ta = self.prov.tas.get(ta_id)
                                    if ta is not None and r.id not in old_rules:
                                        st = self.kn.st(r.id)
                                        st.evaluated, st.accepted = 1, 1
                                        st.gains, st.costs = [ta.delta_q or 0.0], [1.0]
                                        st.by_type[ta.task_type or "-"] = [1, 1]
                        self.kn.pending = []
                    if self.cfg.preservation:
                        before = pass_set(self.creator, self.suite)
                    accepted += 1
                    self.counters["hot_accepted"] += 1
                    entry["result"] = f"accepted -> C{self.creator.version}"
                    self._save_creator()
                self.prov.hot_log.append(entry)
                rec["events"].append(entry)
        self.z = 0 if accepted else self.z + 1
        self.prov.creator_versions.append({"version": self.creator.version, "step": t,
                                           "rules": len(self.creator.usable()),
                                           "diagnostics": len(self.creator.diagnostics)})

    def rollback(self, t: int, dev_ev: Evaluation, rec: dict) -> None:
        self.counters["rollback_attempts"] += 1
        scores = None
        if self.cfg.rollback_roots == "evidence":
            scores = self._attribution(dev_ev)
        roots = self.prov.roots(self.cfg.rollback_roots, self.cfg.rollback_width, scores)
        best = None
        for root in roots:
            removed = self.prov.closure(root)
            ecf, replayed, omitted = self.prov.replay(removed)
            if model_hash(ecf) == model_hash(self.E) or not conformance_check(ecf).ok:
                continue
            with self.llm.budget.purpose("rollback"):
                cf_dev = self.evaluator.evaluate(ecf, self._dev(), "rollback")
            gain = cf_dev.q() - dev_ev.q()
            rec["events"].append({"rollback_root": root, "removed": sorted(set(omitted)), "dq": round(gain, 3)})
            if gain > self.cfg.contract_params.delta and cf_dev.harness_errors() == 0 and \
                    (best is None or gain > best[0]):
                best = (gain, ecf, replayed, omitted, root, cf_dev)
        if best is None:
            self.rollback_tried = True
            rec["events"].append("rollback: no counterfactual improves the executor")
            return
        gain, ecf, replayed, omitted, root, cf_dev = best
        version = self.E.version + 1
        self.E = ecf
        self.E.version = version
        self.prov.lineage = list(replayed)
        for x in omitted:
            self.prov.tas[x].status = "rolled_back"
        suspect = [r.id for r in self.creator.specific if set(r.provenance) & set(omitted)
                   and r.status in ("validated", "proposed")]
        retired = self.suite.retire(set(omitted))
        if suspect:
            c2 = copy.deepcopy(self.creator)
            for rid in suspect:
                c2.rule(rid).status = "suspect"
            c2.version = self.creator.version + 1
            self.creator = c2
            self._save_creator()
        self.kn.pending = [x for x in self.kn.pending if x not in set(omitted)]
        self.best_q = {}
        self._update_best(cf_dev)
        self.counters["rollbacks"] += 1
        self.rollback_tried = False
        entry = {"step": t, "root": root, "removed": sorted(set(omitted)), "gain": round(gain, 3),
                 "suspect_rules": suspect, "retired_tests": retired, "executor_version": self.E.version}
        self.prov.rollbacks.append(entry)
        rec["events"].append({"rollback": entry})
        self._save_executor()

    def _attribution(self, dev_ev: Evaluation) -> dict[str, float]:
        """Evidence-ranked roots: TAs whose created/modified states appear in runs of regressed tasks."""
        rg = regressions(self.best_q, dev_ev, self.cfg.contract_params)
        scores: dict[str, float] = {}
        for ta in self.prov.accepted_lineage():
            states = set(ta.created) | set(ta.modified)
            for rec in dev_ev.records.values():
                if rec.repo in rg and not rec.resolved:
                    if any(ev.get("state") in states for ev in rec.trace):
                        scores[ta.id] = scores.get(ta.id, 0.0) + 1.0
        return scores

    # ------------------------------------------------------------- results
    def finish(self, status: str, seconds: float) -> dict:
        with self.llm.budget.purpose("final_test"):
            test_ev = self.evaluator.evaluate(self.E, self.splits.test, "final_test")
            base_test = self.evaluator.evaluate(self.E0, self.splits.test, "final_test")
        dev_ev = self.evaluator.evaluate(self.E, [x for x in self.splits.dev], "final_dev")
        rep = self.llm.budget.report()
        evol_tokens = sum(v["tokens"] for k, v in rep["by_purpose"].items() if k not in ("final_test", "final_dev"))
        summary = {
            "config": {k: v for k, v in asdict(self.cfg).items()},
            "status": status, "seconds": round(seconds, 1), "steps_done": len(self.timeline),
            "test": {"q": test_ev.q(), "q_initial": base_test.q(), "by_repo": test_ev.q_by("repo"),
                     "by_category": test_ev.q_by("category"), "partial": test_ev.partial(),
                     "mean_tokens": test_ev.mean_tokens(), "mean_calls": test_ev.mean_calls(),
                     "resolved": sorted(test_ev.resolved_ids()), "resolved_initial": sorted(base_test.resolved_ids()),
                     "harness_errors": test_ev.harness_errors()},
            "dev": {"q": dev_ev.q(), "by_repo": dev_ev.q_by("repo")},
            "executor": {"version": self.E.version, "render": self.E.render(), "complexity": self.E.complexity(),
                         "conforms": conformance_check(self.E).ok},
            "creator": {"version": self.creator.version, "frozen": self.creator.frozen,
                        "rules": [{"id": r.id, "name": r.name, "status": r.status, "origin": r.origin,
                                   "failure_types": r.failure_types, "guard": r.guard,
                                   "stats": asdict(self.kn.stats[r.id]) if r.id in self.kn.stats else None}
                                  for r in self.creator.specific],
                        "diagnostics": [d.id for d in self.creator.diagnostics],
                        "policy": asdict(self.creator.policy)},
            "counters": self.counters,
            "evolution_tokens": evol_tokens,
            "budget": rep,
            "task_runs": self.evaluator.task_runs,
            "llm_cache_hits": getattr(self.llm, "cache_hits", 0),
            "llm_calls": getattr(self.llm, "calls_made", 0),
            "fresh_llm_seconds": round(getattr(self.llm, "fresh_seconds", 0.0), 1),
            "preservation_tests": len(self.suite.tests),
            "phi_trace": self.phi_trace,
            "rollbacks": self.prov.rollbacks,
            "actions": [x["action"] for x in self.timeline],
            "q_dev_trajectory": [x["q_dev"] for x in self.timeline],
        }
        if self.out:
            (self.out / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
            (self.out / "provenance.json").write_text(json.dumps(self.prov.to_dict(), default=str))
            (self.out / "preservation.json").write_text(json.dumps(to_dict(self.suite)))
            (self.out / "final_executor.json").write_text(json.dumps(to_dict(self.E)))
            self._save_creator()
        return summary
