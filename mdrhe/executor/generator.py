"""Executor generator for the lifelong study: five weakness families and frozen portfolios.

Every generated executor starts from a modest workflow at the level of the original initial executor
E0, may receive one unrelated strength, and then receives the injected weakness of its family, so the
executor leaves room for improvement and the repair a creator must find differs between families:

  A  limited fault localisation   few search hits, one selected file, no outlines
  B  insufficient patch validation no reproduction test, no validation, no repair loop
  C  weak issue analysis          no IssueAnalysis; localisation sees only the issue and search hits
  D  excessive context            very wide search, five files and call following squeezed into a small
                                  context budget, so the relevant code is truncated
  E  multiple weaknesses          two or three of A-D combined

Within a family the variants differ in state names, parameter values and optional components, so a
rule must match capabilities, not names, to transfer.  Variants never use ElementLocalization and never
place ReproductionTest before CodeSearch; those structures are reserved for the original portfolio
(``PHI_EXECUTORS``) that serves as the unseen-architecture test.

The portfolio is a pure function of ``PORTFOLIO_SEED`` and therefore identical in every experiment seed.
Each family has seven variants with fixed roles: three for the evolution stream, two for creator
decisions and two for the final evaluation. Family D starts near the ceiling and its creator gains
were close to zero in the X0 signal check, so its two decision variants are spares that no portfolio uses.
"""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass

from .conformance import check as conformance_check
from .metamodel import PORTFOLIO, Executor, State, Transition

PORTFOLIO_SEED = 2027
FAMILIES = ("A", "B", "C", "D", "E")
FAMILY_NAMES = {"A": "limited fault localisation", "B": "insufficient patch validation",
                "C": "weak issue analysis", "D": "excessive context truncated to a small budget",
                "E": "multiple interacting weaknesses"}
ROLES = ("evo", "evo", "evo", "dec", "dec", "eval", "eval")
NO_DECISION = ("D",)          # families whose decision variants are spares
E_COMBOS = (("A", "B"), ("A", "C"), ("B", "C"), ("C", "D"), ("A", "B", "C"), ("B", "D"), ("A", "C", "D"))

NAME_STYLES = [
    {"Intake": "Intake", "CodeSearch": "Search", "IssueAnalysis": "Analyse", "FileLocalization": "PickFiles",
     "ContextRetrieval": "Read", "ReproductionTest": "Reproduce", "PatchGeneration": "Write",
     "PatchValidation": "Check", "Deliver": "Deliver"},
    {"Intake": "ReadIssue", "CodeSearch": "Lookup", "IssueAnalysis": "Diagnose", "FileLocalization": "Locate",
     "ContextRetrieval": "Gather", "ReproductionTest": "Repro", "PatchGeneration": "Fix",
     "PatchValidation": "Verify", "Deliver": "Submit"},
    {"Intake": "Start", "CodeSearch": "Grep", "IssueAnalysis": "Reason", "FileLocalization": "Select",
     "ContextRetrieval": "Load", "ReproductionTest": "Probe", "PatchGeneration": "Edit",
     "PatchValidation": "Test", "Deliver": "Ship"},
    {"Intake": "In", "CodeSearch": "Find", "IssueAnalysis": "Think", "FileLocalization": "Choose",
     "ContextRetrieval": "Fetch", "ReproductionTest": "Replay", "PatchGeneration": "Patch",
     "PatchValidation": "Validate", "Deliver": "Out"},
]


@dataclass(frozen=True)
class Spec:
    """Abstract description of a variant; ``build`` turns it into an executor model."""
    name: str
    family: str
    role: str
    weaknesses: tuple[str, ...]
    style: int
    top_k: int
    outlines: bool
    analysis: bool
    n_files: int
    max_chars: int
    follow_calls: bool
    repro: bool
    validation: str | None          # None | apply | compile | tests
    retries: int
    max_edits: int


STRENGTHS = ("L", "N", "V", "X")      # localisation, issue analysis, validation, call-following context


def _modest(rng: random.Random) -> dict:
    """A workflow at the level of the original initial executor E0: narrow localisation, no analysis,
    no validation and a small context, with small random variation."""
    return {"top_k": rng.choice([5, 6, 8]), "outlines": rng.random() < 0.5, "analysis": False,
            "n_files": 1, "max_chars": rng.choice([8000, 10000, 12000]), "follow_calls": False,
            "repro": False, "validation": None, "retries": 0, "max_edits": rng.choice([2, 3, 4])}


def _strengthen(p: dict, s: str, rng: random.Random) -> None:
    if s == "L":
        p.update(top_k=rng.choice([8, 10, 12]), n_files=rng.choice([2, 3]), outlines=True)
    elif s == "N":
        p.update(analysis=True)
    elif s == "V":
        p.update(repro=rng.random() < 0.5, validation=rng.choice(["compile", "tests"]), retries=rng.choice([1, 2]))
    elif s == "X":
        p.update(follow_calls=True, max_chars=rng.choice([14000, 16000]))


def _weaken(p: dict, w: str, rng: random.Random) -> None:
    if w == "A":
        p.update(top_k=rng.choice([2, 3]), n_files=1, outlines=False)
    elif w == "B":
        p.update(repro=False, validation=None, retries=0, max_edits=rng.choice([1, 2]))
    elif w == "C":
        p.update(analysis=False, outlines=False)
    elif w == "D":
        # reads many files into a small context budget, so the relevant code is often cut off
        p.update(top_k=rng.choice([20, 25, 30]), n_files=5, follow_calls=True,
                 max_chars=rng.choice([3000, 4000, 5000]))


WEAKNESS_BLOCKS = {"A": "L", "B": "V", "C": "N", "D": "X"}   # the strength a family may never receive


def build(spec: Spec) -> Executor:
    names = NAME_STYLES[spec.style]
    chain: list[tuple[str, str, dict]] = [(names["Intake"], "Intake", {}),
                                         (names["CodeSearch"], "CodeSearch", {"top_k": spec.top_k})]
    if spec.analysis:
        chain.append((names["IssueAnalysis"], "IssueAnalysis", {}))
    chain.append((names["FileLocalization"], "FileLocalization",
                  {"n_files": spec.n_files, "show_outlines": spec.outlines}))
    chain.append((names["ContextRetrieval"], "ContextRetrieval",
                  {"max_chars": spec.max_chars, "follow_calls": spec.follow_calls}))
    if spec.repro:
        chain.append((names["ReproductionTest"], "ReproductionTest", {}))
    chain.append((names["PatchGeneration"], "PatchGeneration", {"max_edits": spec.max_edits}))
    if spec.validation:
        chain.append((names["PatchValidation"], "PatchValidation", {"level": spec.validation}))
    chain.append((names["Deliver"], "Deliver", {}))
    states = [State(n, c, params=dict(p)) for n, c, p in chain]
    trans = [Transition(chain[i][0], chain[i + 1][0]) for i in range(len(chain) - 1)]
    e = Executor(id=spec.name, version=0, architecture=f"family-{spec.family}", initial=chain[0][0],
                 states=states, transitions=trans,
                 metadata={"family": spec.family, "role": spec.role, "weaknesses": list(spec.weaknesses)})
    if spec.validation and spec.retries > 0:
        e.counters["repair"] = spec.retries
        e.transitions.append(Transition(names["PatchValidation"], names["PatchGeneration"],
                                        "patch_invalid and retries_left", priority=0, is_default=False,
                                        consumes="repair"))
    return e


def _specs() -> list[Spec]:
    out: list[Spec] = []
    seen: set[str] = set()
    for fam in FAMILIES:
        rng = random.Random(f"{PORTFOLIO_SEED}:{fam}")
        i = 0
        while sum(1 for s in out if s.family == fam) < len(ROLES):
            p = _modest(rng)
            ws = E_COMBOS[i % len(E_COMBOS)] if fam == "E" else (fam,)
            blocked = {WEAKNESS_BLOCKS[w] for w in ws}
            options = [x for x in STRENGTHS if x not in blocked]
            if fam != "E" and rng.random() < 0.6:          # at most one unrelated strength
                _strengthen(p, rng.choice(options), rng)
            for w in ws:
                _weaken(p, w, rng)
            k = sum(1 for s in out if s.family == fam)
            role = "spare" if ROLES[k] == "dec" and fam in NO_DECISION else ROLES[k]
            spec = Spec(name=f"{fam}{k + 1}", family=fam, role=role, weaknesses=tuple(ws),
                        style=(k + FAMILIES.index(fam)) % len(NAME_STYLES), **p)
            i += 1
            e = build(spec)
            sig = e.signature()
            if sig in seen or not conformance_check(e).ok:
                continue
            seen.add(sig)
            out.append(spec)
    return out


SPECS: dict[str, Spec] = {s.name: s for s in _specs()}


def generated(name: str) -> Executor:
    return build(SPECS[name])


def get_executor(name: str) -> Executor:
    """Executor by name from the generated families or the original portfolio."""
    if name in SPECS:
        return generated(name)
    return PORTFOLIO[name]()


def portfolio(role: str | None = None, families: tuple[str, ...] = FAMILIES) -> list[str]:
    return [s.name for s in SPECS.values() if s.family in families and (role is None or s.role == role)]


def family_of(name: str) -> str | None:
    s = SPECS.get(name)
    return s.family if s else None


def structural_features(e: Executor) -> dict[str, float]:
    """Observable structure of an executor, scaled to [0, 1] (used as context by policy P5)."""
    def param(cap, key, default):
        st = e.with_cap(cap)
        return st[0].param(key) if st else default
    return {"analysis": float(e.has_cap("IssueAnalysis")), "repro": float(e.has_cap("ReproductionTest")),
            "validation": float(e.has_cap("PatchValidation")), "loop": float(bool(e.counters)),
            "top_k": min(1.0, (param("CodeSearch", "top_k", 8) or 0) / 30.0),
            "n_files": (param("FileLocalization", "n_files", 1) or 1) / 5.0,
            "outlines": float(bool(param("FileLocalization", "show_outlines", True))),
            "context": min(1.0, (param("ContextRetrieval", "max_chars", 12000) or 0) / 40000.0),
            "follow": float(bool(param("ContextRetrieval", "follow_calls", False)))}


def stream(kind: str, seed: int, rounds: int) -> list[str]:
    """Order in which the evolution executors are presented.

    mixed      a seeded random order of all evolution executors (reshuffled when exhausted)
    shift      blocks of three rounds per family A, B, C, D, E
    recurring  blocks of two rounds A, B, C, A, D, B; a recurring family uses its unused variants
    """
    evo = portfolio("evo")
    if kind == "mixed":
        out: list[str] = []
        k = 0
        while len(out) < rounds:
            order = sorted(evo, key=lambda n: hashlib.sha256(f"{seed}:{k}:{n}".encode()).hexdigest())
            out += order
            k += 1
        return out[:rounds]
    blocks = {"shift": [("A", 3), ("B", 3), ("C", 3), ("D", 3), ("E", 3)],
              "recurring": [("A", 2), ("B", 2), ("C", 2), ("A", 2), ("D", 2), ("B", 2)]}[kind]
    used: dict[str, int] = {}
    out = []
    for fam, n in blocks:
        names = sorted(portfolio("evo", (fam,)), key=lambda x: hashlib.sha256(f"{seed}:{x}".encode()).hexdigest())
        for _ in range(n):
            j = used.get(fam, 0)
            out.append(names[j % len(names)])
            used[fam] = j + 1
    while len(out) < rounds:
        out.append(out[len(out) % len(blocks)])
    return out[:rounds]
