"""Lifelong creator evolution (ACE): the creator meets a stream of unfamiliar executors.

Round r of a run
  1. take executor E_r from the stream (generated weakness families, see executor/generator.py);
  2. the active creator version adapts E_r for ``round_steps`` steps with HOTs enabled (policy P0: off),
     inheriting the version's knowledge and preservation suite; accepted executor changes that were not
     yet learned are reified at the end of the round, so the round leaves a *child* creator;
  3. the online gain g_r = q(adapted E_r; dev) - q(E_r; dev) is recorded for the active version;
  4. the Creator Evolution Controller (creator_controller.py) forwards, retains or rolls back.

Every produced version is stored in ``versions/V<n>.json`` (creator, knowledge, preservation suite), the
archive and all decisions in ``archive.json``, and the versions active at the checkpoint rounds in
``snapshots.jsonl``.  The final evaluation (Phi-eval) runs later, as separate jobs, on those snapshots.
Runs are resumable: a run continues after the last completed round of ``archive.json``.
"""
from __future__ import annotations

import copy
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ..baselines import make_config
from ..creator.hots import reify
from ..creator.model import Creator, Knowledge, check_creator
from ..creator.preservation import PreservationSuite, pass_set, passes
from ..executor.generator import family_of, get_executor, portfolio, stream, structural_features
from ..model import from_dict, to_dict
from ..splits import make_round_splits
from . import creator_controller as cc
from .diagnosis import FAILURE_TYPES, diagnose, oracle_free_diagnostics
from .engine import Engine
from .phi import creator_key, measure

EVO_LIBRARIES = "datelib,ledger,inventory,textkit,geometry,units,confkit,jobqueue,csvtools".split(",")


@dataclass
class Version:
    id: str
    parent: str | None
    created_round: int
    origin: str                                   # initial | child
    key: str
    eligible: bool = False                        # ever active (may be restored)
    online: list = field(default_factory=list)    # [round, executor, gain] while active
    contexts: list = field(default_factory=list)  # [context vector, gain] while active
    dec: dict | None = None                       # Phi-dec per decision executor
    rules: int = 0


@dataclass
class Archive:
    policy: str
    seed: int
    model: str
    stream_kind: str
    rounds: int
    versions: dict = field(default_factory=dict)  # id -> Version
    active: str = "V0"
    round_done: int = -1
    decisions: list = field(default_factory=list)
    stream: list = field(default_factory=list)

    def eligible(self) -> list[Version]:
        return [v for v in self.versions.values() if v.eligible]

    def to_json(self) -> str:
        d = asdict(self)
        return json.dumps(d, indent=1, default=list)

    @classmethod
    def from_json(cls, text: str) -> "Archive":
        d = json.loads(text)
        vs = {k: Version(**v) for k, v in d.pop("versions").items()}
        a = cls(**d)
        a.versions = vs
        return a


def _atomic_write(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + f".tmp{os.getpid()}")
    tmp.write_text(text)
    tmp.replace(path)


class LifelongRun:
    def __init__(self, policy: str, domain, llm, seed: int, out: str | Path, stream_kind: str = "mixed",
                 rounds: int = 15, round_steps: int = 4, dec_steps: int = 3, batch: int = 6, workers: int = 8,
                 checkpoints: tuple[int, ...] = (0, 5, 10, 15), dec_cache: str | Path | None = None,
                 params: cc.ControllerParams | None = None, libraries: list[str] | None = None, log=print):
        assert policy in cc.POLICIES, policy
        self.policy, self.dom, self.llm, self.seed = policy, domain, llm, seed
        self.out = Path(out)
        (self.out / "versions").mkdir(parents=True, exist_ok=True)
        self.stream_kind, self.rounds = stream_kind, rounds
        self.round_steps, self.dec_steps, self.batch, self.workers = round_steps, dec_steps, batch, workers
        self.checkpoints = tuple(sorted(set(checkpoints)))
        self.p = params or cc.ControllerParams()
        self.libs = libraries or EVO_LIBRARIES
        self.log = log
        self.tasks = domain.tasks()
        self.dec_execs = portfolio("dec")
        self.dec_cache = Path(dec_cache) if dec_cache else self.out / "dec_cache"
        self.dec_cache.mkdir(parents=True, exist_ok=True)
        self._dec_splits = make_round_splits(self.tasks, self.libs, seed, 0, with_test=True)
        self._dec_ctx = {n: list(structural_features(get_executor(n)).values()) for n in self.dec_execs}
        self.challenged: dict[tuple[str, str], int] = {}

    # ------------------------------------------------------------ storage
    def _vpath(self, vid: str) -> Path:
        return self.out / "versions" / f"{vid}.json"

    def _save_version(self, vid: str, c: Creator, kn: Knowledge, suite: PreservationSuite) -> None:
        _atomic_write(self._vpath(vid), json.dumps({"creator": to_dict(c), "knowledge": to_dict(kn),
                                                    "suite": to_dict(suite)}, default=list))

    def _load_version(self, vid: str) -> tuple[Creator, Knowledge, PreservationSuite]:
        d = json.loads(self._vpath(vid).read_text())
        c = from_dict(Creator, d["creator"])
        kn = from_dict(Knowledge, d["knowledge"]) if d.get("knowledge") else Knowledge()
        for attr in ("seen_failure_types", "seen_task_types"):
            setattr(kn, attr, set(getattr(kn, attr) or []))
        suite = from_dict(PreservationSuite, d.get("suite") or {"tests": []})
        return c, kn, suite

    def _save_archive(self) -> None:
        _atomic_write(self.out / "archive.json", self.archive.to_json())

    def _snapshot(self, rnd: int, tag: str = "checkpoint") -> None:
        v = self.archive.versions[self.archive.active]
        line = {"round": rnd, "tag": tag, "version": v.id, "key": v.key, "path": str(self._vpath(v.id)),
                "policy": self.policy, "seed": self.seed, "model": self.archive.model,
                "stream": self.stream_kind}
        with open(self.out / "snapshots.jsonl", "a") as f:
            f.write(json.dumps(line) + "\n")

    def _tokens(self) -> int:
        return sum(v["tokens"] for v in self.llm.budget.report()["by_purpose"].values())

    # ------------------------------------------------------------ measures
    def phi_dec(self, vid: str, executors: list[str] | None = None) -> dict:
        """Phi-dec of a version on ``executors`` (default: the whole decision portfolio).

        Results are cached per executor on disk by content key, so the policies of one seed share them and
        a screened child only pays for the executors it is measured on."""
        v = self.archive.versions[vid]
        want = list(executors or self.dec_execs)
        path = self.dec_cache / f"{self.archive.model.replace(':', '_')}_s{self.seed}_{v.key}.json"
        dec = dict(v.dec or {})
        if path.exists():
            dec.update(json.loads(path.read_text()))
        missing = [n for n in want if n not in dec]
        if missing:
            c, kn, _ = self._load_version(vid)
            r = measure(c, kn, self.dom, self.llm, [self._dec_splits], missing, steps=self.dec_steps,
                        batch=self.batch, workers=self.workers)
            k = self.dec_steps
            for n, e in r["per_executor"].items():
                dec[n] = {"gain": e["gain"][k], "q0": e["q0"], "q": e["q"][k], "test_tokens": e["test_tokens"][k],
                          "tokens": e["tokens"]}
            if path.exists():                       # another policy may have added executors meanwhile
                dec = {**json.loads(path.read_text()), **dec}
            _atomic_write(path, json.dumps(dec))
        v.dec = dec
        return {n: dec[n] for n in want}

    def _context(self, eng, splits) -> list[float]:
        """Structural features of E_r and the histogram of its diagnosed failures on development tasks."""
        base = eng.evaluator.evaluate(eng.E0, splits.dev, "dev")
        d = diagnose(base.failed(), eng.tasks, oracle_free_diagnostics(), False)
        hist = {f: 0.0 for f in FAILURE_TYPES}
        for h in d.hypotheses:
            hist[h.failure_type] += 1.0
        z = sum(hist.values()) or 1.0
        return list(structural_features(eng.E0).values()) + [x / z for x in hist.values()]

    # ------------------------------------------------------------ one adaptation
    def adapt(self, vid: str, executor: str, rnd: int, tag: str, hots: bool) -> dict:
        """The version ``vid`` adapts ``executor`` for one round; returns the gain and the resulting creator."""
        c, kn, suite = self._load_version(vid)
        c.frozen = not hots
        kn.seen_task_types, kn.pending = set(), []
        splits = make_round_splits(self.tasks, self.libs, self.seed, rnd * self.round_steps * self.batch,
                                   with_test=False)
        cfg = make_config("B6" if hots else "B3", steps=self.round_steps, batch=self.batch, workers=self.workers)
        cfg.phi_gate, cfg.keep_diagnostics, cfg.ta_prefix = False, True, f"R{rnd}{tag}."
        cfg.name = f"{self.policy}-r{rnd}{tag}"
        t0 = self._tokens()
        eng = Engine(cfg, self.dom, self.llm, get_executor(executor), splits, None, creator=c, knowledge=kn,
                     log=lambda *a: None)
        eng.suite = suite
        s = eng.run()
        if hots:
            self._consolidate(eng)
        base = eng.evaluator.evaluate(eng.E0, splits.dev, "dev")
        gain = s["dev"]["q"] - base.q()
        return {"gain": gain, "q0": base.q(), "q": s["dev"]["q"], "creator": eng.creator, "knowledge": eng.kn,
                "suite": eng.suite, "context": self._context(eng, splits), "accepted": s["counters"]["accepted"],
                "hot_accepted": s["counters"]["hot_accepted"], "tokens": self._tokens() - t0,
                "executor_final": eng.E.render()}

    @staticmethod
    def _consolidate(eng) -> None:
        """Reify executor changes accepted in the last step of the round, under the same gates."""
        for hc in reify(eng.creator, eng.kn, eng.prov):
            if check_creator(hc.creator, eng.cfg.contract_params.delta):
                continue
            if not pass_set(eng.creator, eng.suite) <= pass_set(hc.creator, eng.suite):
                continue
            old = {r.id for r in eng.creator.specific}
            hc.creator.version = eng.creator.version + 1
            eng.creator = hc.creator
            for r in eng.creator.specific:
                if r.id in old:
                    continue
                for ta_id in r.provenance:
                    ta = eng.prov.tas.get(ta_id)
                    if ta is not None:
                        st = eng.kn.st(r.id)
                        st.evaluated, st.accepted = 1, 1
                        st.gains, st.costs = [ta.delta_q or 0.0], [1.0]
                        st.by_type[ta.task_type or "-"] = [1, 1]
            eng.kn.pending = []

    # ------------------------------------------------------------ the loop
    def _init_archive(self, model: str) -> None:
        path = self.out / "archive.json"
        if path.exists():
            self.archive = Archive.from_json(path.read_text())
            a = self.archive
            assert (a.policy, a.seed, a.stream_kind) == (self.policy, self.seed, self.stream_kind), "archive mismatch"
            if self.rounds > a.rounds:                  # extend the horizon (streams are prefix-consistent)
                a.rounds, a.stream = self.rounds, stream(self.stream_kind, self.seed, self.rounds)
            self.log(f"[{self.policy}] resuming after round {a.round_done}")
            return
        self.archive = Archive(self.policy, self.seed, model, self.stream_kind, self.rounds,
                               stream=stream(self.stream_kind, self.seed, self.rounds))
        c, kn = Creator(), Knowledge()
        c.diagnostics = oracle_free_diagnostics()
        self._save_version("V0", c, kn, PreservationSuite())
        self.archive.versions["V0"] = Version("V0", None, -1, "initial", creator_key(c, kn), eligible=True,
                                              rules=len(c.usable()))
        self._save_archive()
        if 0 in self.checkpoints:
            self._snapshot(0)

    def run(self) -> Archive:
        self._init_archive(getattr(self.llm, "model", "?"))
        a = self.archive
        if cc.uses_decisions(self.policy):
            self.phi_dec(a.active)
        for rnd in range(a.round_done + 1, self.rounds):
            self.round(rnd)
            a.round_done = rnd
            self._save_archive()
            if rnd + 1 in self.checkpoints:
                self._snapshot(rnd + 1)
        return a

    def _new_version(self, parent: str, rnd: int, res: dict) -> str:
        a = self.archive
        vid = f"V{len(a.versions)}"
        self._save_version(vid, res["creator"], res["knowledge"], res["suite"])
        a.versions[vid] = Version(vid, parent, rnd, "child", creator_key(res["creator"], res["knowledge"]),
                                  rules=len(res["creator"].usable()))
        return vid

    def round(self, rnd: int) -> None:
        a, p, pol = self.archive, self.p, self.policy
        name = a.stream[rnd]
        active = a.active
        t0 = self._tokens()
        res = self.adapt(active, name, rnd, "", hots=cc.evolves(pol))
        ctx, gain = res["context"], res["gain"]
        va = a.versions[active]
        prev_ctx = va.contexts[-1][0] if va.contexts else None
        va.online.append([rnd, name, gain])
        va.contexts.append([ctx, gain])
        rec = {"round": rnd, "executor": name, "family": family_of(name), "active_before": active,
               "gain": round(gain, 4), "q0": round(res["q0"], 4), "q": round(res["q"], 4),
               "accepted": res["accepted"], "hot_accepted": res["hot_accepted"], "child": None,
               "op": "retain", "evidence": {}}
        child = None
        if cc.evolves(pol) and creator_key(res["creator"], res["knowledge"]) != va.key:
            child = self._new_version(active, rnd, res)
            rec["child"] = child
        dec_w = None
        if pol == "P5":
            sims = {n: cc.cosine(ctx[:len(c)], c) for n, c in self._dec_ctx.items()}
            dec_w = cc.softmax_weights(sims, p.temperature)
            rec["evidence"]["dec_weights"] = {k: round(v, 3) for k, v in dec_w.items()}
        decided = False
        # ---- rollback by challenge (P3-P5)
        if pol in ("P3", "P4", "P5"):
            alt = cc.choose_alternative(pol, a, active, ctx, dec_w)
            if alt is not None:
                alt_online = [g for _, _, g in a.versions[alt].online]
                changed = prev_ctx is not None and cc.cosine(prev_ctx, ctx) < p.context_change
                trigger = cc.deteriorated(gain, alt_online, p) or (pol == "P5" and changed)
                last = self.challenged.get((active, alt))
                if trigger and (last is None or rnd - last >= p.challenge_tabu or changed):
                    self.challenged[(active, alt)] = rnd
                    ch = self.adapt(alt, name, rnd, "c", hots=True)
                    da, dalt = dec_mean(self.phi_dec(active), dec_w), dec_mean(self.phi_dec(alt), dec_w)
                    ok = ch["gain"] - gain >= p.delta_c - 1e-9 and dalt >= da - p.delta_c - 1e-9
                    rec["evidence"]["challenge"] = {"alternative": alt, "gain_alt": round(ch["gain"], 4),
                                                    "context_change": changed, "dec_active": round(da, 4),
                                                    "dec_alt": round(dalt, 4), "rollback": ok,
                                                    "tokens": ch["tokens"]}
                    if ok:
                        a.active = alt
                        a.versions[alt].online.append([rnd, name, ch["gain"]])
                        a.versions[alt].contexts.append([ctx, ch["gain"]])
                        rec["op"] = "rollback" if alt == va.parent or a.versions[alt].created_round < va.created_round \
                            else "reactivate"
                        decided = True
        # ---- forward
        if not decided and child is not None:
            if pol == "P1":
                a.active, rec["op"] = child, "forward"
            elif cc.uses_decisions(pol):
                dact = self.phi_dec(active)
                # creator screening: measure the child on the two decision executors closest to E_r first;
                # it passes if it is worse on neither and better on at least one
                sims = {n: cc.cosine(ctx[:len(c)], c) for n, c in self._dec_ctx.items()}
                screen = sorted(sims, key=lambda n: (-sims[n], n))[:2]
                dsc = self.phi_dec(child, screen)
                diffs = {n: dsc[n]["gain"] - dact[n]["gain"] for n in screen}
                rec["evidence"]["screen"] = {"executors": screen, "diff": {n: round(d, 4) for n, d in diffs.items()}}
                if min(diffs.values()) < -1e-9 or max(diffs.values()) <= 1e-9:
                    dc = None
                    rec["evidence"]["contract"] = {"screened_out": True}
                else:
                    dc = self.phi_dec(child)
            if not decided and child is not None and cc.uses_decisions(pol) and dc is not None:
                pen = 0.0
                if pol == "P5" and cc.dec_tokens(dact) > 0:
                    pen = p.cost_lambda * max(0.0, cc.dec_tokens(dc) / cc.dec_tokens(dact) - 1.0)
                n_dec = len(self._dec_splits.test)
                ok, ev = cc.creator_contract(dc, dact, dec_w, n_dec, p, pen)
                rec["evidence"]["contract"] = ev
                if ok:
                    a.active, rec["op"] = child, "forward"
        a.versions[a.active].eligible = True
        rec["active_after"] = a.active
        rec["tokens"] = self._tokens() - t0
        rec["round_tokens"] = res["tokens"]
        # retention: share of all preservation cases recorded in the run (every branch) that the active
        # creator passes; case ids restart per suite, so cases are identified by their TA id
        c_act, _, _ = self._load_version(a.active)
        seen, tests = set(), []
        for v in a.versions.values():
            for t in self._load_version(v.id)[2].tests:
                if t.ta_id not in seen and t.active:
                    seen.add(t.ta_id)
                    tests.append(t)
        rec["retention"] = round(sum(passes(c_act, t) for t in tests) / len(tests), 4) if tests else None
        rec["cases"] = len(tests)
        a.decisions.append(rec)
        self.log(f"[{pol} s{self.seed}] r{rnd} {name}: gain={gain:+.3f} child={child} -> {rec['op']} "
                 f"active={a.active} retention={rec['retention']} tokens={rec['tokens']}")


def dec_mean(dec, weights=None) -> float:
    return cc.dec_mean(dec, weights)
