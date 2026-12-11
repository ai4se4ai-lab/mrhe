"""Procedurally generated fixed-corpus research-assistant benchmark (Sec. 4, 12).

Each split has its *own* fictional world (disjoint entity names), so creators cannot
memorise answers. Three task families reproduce the running example:

* ``single_fact``      - one document answers the question;
* ``multi_constraint`` - "Which institute launched Project P in Y1 and appointed Dr X as its
                         director in Y2?", with the distractors of Sec. 4.1 (another institute
                         launched a project with the same name; the director previously worked
                         at that other institute);
* ``enumeration``      - "List all institutes that launched Project P between Y1 and Y2", a
                         set-valued task requiring coverage (Sec. 12).
"""
from __future__ import annotations

import random
import re
import zlib
from dataclasses import dataclass, field
from typing import Any

from .search import BM25

PREFIXES = ["North", "West", "East", "South", "Lake", "River", "Stone", "Pine", "Silver", "Cedar", "Harbor",
            "Summit", "Maple", "Iron", "Crystal", "Falcon", "Granite", "Willow", "Aurora", "Beacon", "Copper",
            "Elm", "Frost", "Golden", "Hollow", "Ivory", "Juniper", "Kestrel", "Linden", "Marsh", "Nova",
            "Oak", "Pebble", "Quarry", "Raven", "Sable", "Thorn", "Umber", "Vale", "Wren"]
SUFFIXES = ["bridge", "lake", "field", "port", "haven", "ridge", "crest", "gate", "wood", "mont", "brook",
            "stead"]
KINDS = ["Institute", "Laboratory", "Research Center"]
CODENAMES = ["Orion", "Atlas", "Helix", "Nimbus", "Vega", "Lumen", "Cobalt", "Zephyr", "Quasar", "Tundra",
             "Ember", "Polaris", "Saffron", "Meridian", "Obsidian", "Halcyon", "Borealis", "Cascade", "Dynamo",
             "Equinox", "Fathom", "Glacier", "Horizon", "Ion", "Jade", "Kepler", "Lyra", "Monsoon", "Nebula",
             "Onyx", "Pulsar", "Quill", "Rhapsody", "Sierra", "Tempest", "Umbra"]
FIRST = ["Mira", "Tomas", "Aiko", "Ravi", "Lena", "Omar", "Ines", "Kofi", "Sana", "Pavel", "Yara", "Nils",
         "Leila", "Bruno", "Hana", "Diego", "Zofia", "Arjun", "Elif", "Mateo", "Noor", "Felix", "Ada", "Jonas"]
LAST = ["Chen", "Okafor", "Silva", "Novak", "Haddad", "Larsen", "Mendes", "Tanaka", "Rossi", "Kaur", "Weber",
        "Petrov", "Nakamura", "Duarte", "Fischer", "Moreau", "Ibrahim", "Kowalski", "Santos", "Lindqvist"]

LAUNCH_T = ["{inst} launched Project {p} in {y}.",
            "In {y}, {inst} announced the launch of Project {p}.",
            "Project {p} was launched by {inst} in {y}."]
DIRECTOR_T = ["Dr. {person} became director of {inst} in {y}.",
              "In {y}, {inst} appointed Dr. {person} as its director.",
              "{inst} named Dr. {person} director in {y}."]
PREV_T = ["Dr. {person} previously worked at {inst}.",
          "Before {y}, Dr. {person} was a senior researcher at {inst}."]
NOISE_T = ["A news article summarizes several unrelated {p} projects in astronomy and software.",
           "The {p} open-source library released version {n} with performance fixes.",
           "A conference panel discussed naming conventions for projects such as {p} and {q}.",
           "Annual report: {inst} expanded its campus and hired new staff."]

SPLIT_OFFSETS = {"evo": 0, "dev": 1, "test": 2, "probe": 3}


@dataclass
class Task:
    id: str
    split: str
    type: str
    question: str
    answer: Any                       # str or list[str]
    gold_docs: list[str]
    candidates: list[str] = field(default_factory=list)  # entities of the answer's kind (for scoring)


@dataclass
class World:
    split: str
    docs: dict[str, str]
    tasks: list[Task]
    institutes: list[str]
    people: list[str]

    _index: BM25 | None = None

    @property
    def index(self) -> BM25:
        if self._index is None:
            self._index = BM25(self.docs)
        return self._index


def _pools(split: str, rng: random.Random):
    """Disjoint entity pools per split (names never shared between evo/dev/test)."""
    off = SPLIT_OFFSETS.get(split, 0)
    insts = [f"{p}{s} {k}" for i, p in enumerate(PREFIXES) for j, s in enumerate(SUFFIXES)
             for k in KINDS[:1] if (i + j) % 4 == off]
    # second word kind varies deterministically to diversify
    insts = [n.replace("Institute", KINDS[zlib.crc32(n.encode()) % 3]) for n in insts]
    codes = [c for i, c in enumerate(CODENAMES) if i % 4 == off]
    people = [f"{f} {l}" for i, f in enumerate(FIRST) for j, l in enumerate(LAST) if (i * 3 + j) % 4 == off]
    rng.shuffle(insts)
    rng.shuffle(codes)
    rng.shuffle(people)
    return insts, codes, people


def build_world(split: str, seed: int = 0, n_projects: int = 8, n_tasks: dict[str, int] | None = None) -> World:
    rng = random.Random(f"{split}-{seed}")
    insts, codes, people = _pools(split, rng)
    n_tasks = n_tasks or {"single_fact": 6, "multi_constraint": 6, "enumeration": 6}
    docs: dict[str, str] = {}
    did = [0]

    def add(text: str) -> str:
        did[0] += 1
        k = f"D{did[0]:03d}"
        docs[k] = text
        return k

    inst_iter = iter(insts)
    person_iter = iter(people)
    launches: list[dict] = []       # {inst, project, year, doc}
    directors: dict[str, dict] = {}  # inst -> {person, year, doc}
    prev_docs: list[dict] = []
    projects = codes[:n_projects]
    for p in projects:
        n_launch = rng.choice([2, 3, 3, 4, 4, 5])
        years = rng.sample(range(2016, 2026), n_launch)
        for y in years:
            inst = next(inst_iter)
            d = add(rng.choice(LAUNCH_T).format(inst=inst, p=p, y=y))
            launches.append({"inst": inst, "project": p, "year": y, "doc": d})
    all_insts = sorted({l["inst"] for l in launches})
    for inst in all_insts:
        person = next(person_iter)
        y = rng.randint(2018, 2025)
        d = add(rng.choice(DIRECTOR_T).format(inst=inst, person=person, y=y))
        directors[inst] = {"person": person, "year": y, "doc": d}
    for inst in all_insts:   # previous affiliation distractors
        other = rng.choice([x for x in all_insts if x != inst])
        person = directors[inst]["person"]
        d = add(rng.choice(PREV_T).format(person=person, inst=other, y=directors[inst]["year"]))
        prev_docs.append({"person": person, "inst": other, "doc": d})
    for _ in range(max(6, n_projects)):
        p, q = rng.sample(codes[:n_projects + 4], 2)
        add(rng.choice(NOISE_T).format(p=p, q=q, n=rng.randint(2, 9), inst=rng.choice(all_insts)))
    # shuffle doc ids so that position carries no signal
    texts = list(docs.values())
    rng.shuffle(texts)
    docs = {f"D{i + 1:03d}": t for i, t in enumerate(texts)}
    for l in launches:
        l["doc"] = next(k for k, t in docs.items() if l["inst"] in t and f"Project {l['project']}" in t
                        and str(l["year"]) in t)
    for inst, d in directors.items():
        d["doc"] = next(k for k, t in docs.items() if inst in t and d["person"] in t and "director" in t
                        and str(d["year"]) in t)

    tasks: list[Task] = []
    tid = [0]

    def new_task(typ, q, a, gold, cands):
        tid[0] += 1
        tasks.append(Task(f"{split}-{typ[:3]}-{tid[0]:03d}", split, typ, q, a, gold, cands))

    by_project: dict[str, list[dict]] = {}
    for l in launches:
        by_project.setdefault(l["project"], []).append(l)
    # single fact
    pool = launches[:]
    rng.shuffle(pool)
    for i in range(n_tasks.get("single_fact", 0)):
        l = pool[i % len(pool)]
        if i % 2 == 0:
            new_task("single_fact", f"In which year did {l['inst']} launch Project {l['project']}?",
                     str(l["year"]), [l["doc"]], [str(y) for y in range(2010, 2030)])
        else:
            d = directors[l["inst"]]
            new_task("single_fact", f"Who was appointed director of {l['inst']} in {d['year']}?",
                     f"Dr. {d['person']}", [d["doc"]], [f"Dr. {x['person']}" for x in directors.values()])
    # multi constraint (with the Orion-style trap)
    multi = [p for p, ls in by_project.items() if len(ls) >= 2]
    rng.shuffle(multi)
    for i in range(n_tasks.get("multi_constraint", 0)):
        p = multi[i % len(multi)]
        ls = by_project[p][:]
        rng.shuffle(ls)
        target, distractor = ls[0], ls[1]
        d = directors[target["inst"]]
        # make the director's previous-affiliation doc point at the distractor (Sec. 4.1 D4)
        add_prev = f"Dr. {d['person']} previously worked at {distractor['inst']}."
        visit = (f"In {target['year']}, Dr. {d['person']} visited the Project {p} team at "
                 f"{distractor['inst']} to discuss a collaboration.")
        for extra in (add_prev, visit):
            if extra not in docs.values():
                docs[f"D{len(docs) + 1:03d}"] = extra
        q = (f"Which institute launched Project {p} in {target['year']} and appointed Dr. {d['person']} "
             f"as its director in {d['year']}?")
        new_task("multi_constraint", q, target["inst"], [target["doc"], d["doc"]], all_insts)
    # enumeration
    enum_projects = [p for p, ls in by_project.items() if len(ls) >= 3]
    rng.shuffle(enum_projects)
    for i in range(n_tasks.get("enumeration", 0)):
        p = enum_projects[i % len(enum_projects)]
        ls = sorted(by_project[p], key=lambda x: x["year"])
        # range that excludes at least one launch when possible
        if len(ls) >= 4 and i % 2 == 0:
            lo, hi = ls[1]["year"], ls[-1]["year"]
        else:
            lo, hi = ls[0]["year"], ls[-1]["year"]
        inside = [x for x in ls if lo <= x["year"] <= hi]
        q = f"List all institutes that launched a project named Project {p} between {lo} and {hi}."
        new_task("enumeration", q, [x["inst"] for x in inside], [x["doc"] for x in inside], all_insts)
    world = World(split, docs, tasks, all_insts, [d["person"] for d in directors.values()])
    return world


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def _norm_text(s: str) -> str:
    s = str(s).lower()
    s = re.sub(r"\bdr\.?\s+", "", s)
    return " ".join(re.findall(r"[a-z0-9]+", s))


def _contains(hay: str, needle: str) -> bool:
    return f" {_norm_text(needle)} " in f" {_norm_text(hay)} "


def split_items(answer: Any) -> list[str]:
    if isinstance(answer, list):
        items = [str(x) for x in answer]
    else:
        items = re.split(r"[;\n]|,(?![^()]*\))|\band\b", str(answer or ""))
    return [i.strip() for i in items if i and i.strip()]


def score(task: Task, answer: Any) -> dict[str, float]:
    if task.type == "enumeration":
        gold = list(task.answer)
        items = split_items(answer)
        matched_gold = {g for g in gold if any(_contains(it, g) for it in items)}
        pred_ok = sum(1 for it in items if any(_contains(it, g) for g in gold))
        p = pred_ok / len(items) if items else 0.0
        r = len(matched_gold) / len(gold) if gold else 0.0
        f1 = 2 * p * r / (p + r) if p + r else 0.0
        return {"score": round(f1, 4), "precision": round(p, 4), "recall": round(r, 4),
                "exact": float(f1 == 1.0)}
    text = " ; ".join(split_items(answer)) if isinstance(answer, list) else str(answer or "")
    ok = _contains(text, task.answer)
    if ok:
        others = [c for c in task.candidates if _norm_text(c) != _norm_text(task.answer) and _contains(text, c)]
        ok = not others
    return {"score": float(ok), "exact": float(ok)}


# ---------------------------------------------------------------------------
# Task features (computed from the question only: no oracle)
# ---------------------------------------------------------------------------

def task_features(question: str) -> dict[str, Any]:
    years = re.findall(r"\b(19|20)\d{2}\b", question)
    q = question.lower()
    enumeration = bool(re.search(r"\b(list|all|every|enumerate|identify all)\b", q))
    entities = re.findall(r"(?:[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)", question)
    clauses = len(re.findall(r"\band\b", q))
    multi = not enumeration and clauses >= 1 and (len(years) >= 2 or len(entities) >= 2)
    inferred = "enumeration" if enumeration else ("multi_constraint" if multi else "single_fact")
    return {"multi_constraint": multi, "enumeration": enumeration, "n_years": len(years),
            "n_entities": len(entities), "n_constraints": (len(years) + len(entities)) if multi else 1,
            "length": len(question.split()), "inferred_type": inferred}
