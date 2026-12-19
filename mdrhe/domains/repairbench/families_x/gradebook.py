"""gradebook: weighted course grades with drop-lowest policies, half-up rounding and letter grades."""

NAME = "gradebook"

FILES = {
"gradebook/__init__.py": '''"""Course grades from recorded scores."""
from .api import class_average, final_grade, ranking
from .roster import Roster
''',

"gradebook/scores.py": '''"""Raw points to percentages."""


def percent(points, max_points):
    if max_points <= 0:
        raise ValueError("max_points must be positive")
    if points < 0 or points > max_points:
        raise ValueError("points out of range")
    return 100.0 * points / max_points


def mean(values):
    if not values:
        return None
    return sum(values) / len(values)
''',

"gradebook/weights.py": '''"""Category weights and drop-lowest policies."""
from .scores import mean


def drop_lowest(values, n):
    if n < 0:
        raise ValueError("n must be non-negative")
    ordered = sorted(values)
    kept = ordered[n:]
    if not kept and values:
        kept = ordered[-1:]
    return kept


def normalise(weights):
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("weights must sum to a positive value")
    return {k: w / total for k, w in weights.items()}


def weighted_average(category_scores, weights):
    """Categories without scores are skipped and the remaining weights are rescaled."""
    used = {k: w for k, w in weights.items() if category_scores.get(k)}
    if not used:
        return None
    norm = normalise(used)
    return sum(norm[k] * mean(category_scores[k]) for k in norm)
''',

"gradebook/letters.py": '''"""Letter grades."""
CUTOFFS = [(90, "A"), (80, "B"), (70, "C"), (60, "D")]


def letter(pct):
    if pct is None:
        return "I"
    for cut, grade in CUTOFFS:
        if pct >= cut:
            return grade
    return "F"
''',

"gradebook/rounding.py": '''"""Half-up rounding for reported grades (round() would round half to even)."""
from decimal import ROUND_HALF_UP, Decimal


def round_half_up(x, digits=1):
    q = Decimal(1).scaleb(-digits)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))
''',

"gradebook/roster.py": '''"""Students and their recorded scores."""
from .scores import percent


class Roster:
    def __init__(self):
        self.names = {}
        self.records = {}

    def add_student(self, sid, name):
        if sid in self.names:
            raise ValueError(f"duplicate student id {sid}")
        self.names[sid] = name
        self.records[sid] = {}

    def record(self, sid, category, points, max_points):
        if sid not in self.names:
            raise KeyError(sid)
        self.records[sid].setdefault(category, []).append(percent(points, max_points))

    def scores(self, sid):
        return {k: list(v) for k, v in self.records[sid].items()}

    def students(self):
        return sorted(self.names)
''',

"gradebook/api.py": '''"""Public API."""
from .letters import letter
from .rounding import round_half_up
from .weights import drop_lowest, weighted_average


def final_grade(roster, sid, weights, drop=0):
    scores = {k: drop_lowest(v, drop) for k, v in roster.scores(sid).items()}
    pct = weighted_average(scores, weights)
    if pct is None:
        return (None, letter(None))
    pct = round_half_up(pct, 1)
    return (pct, letter(pct))


def class_average(roster, weights, drop=0):
    vals = [final_grade(roster, s, weights, drop)[0] for s in roster.students()]
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return round_half_up(sum(vals) / len(vals), 1)


def ranking(roster, weights, drop=0):
    rows = []
    for s in roster.students():
        pct, _ = final_grade(roster, s, weights, drop)
        rows.append((s, roster.names[s], pct))
    graded = [r for r in rows if r[2] is not None]
    return [s for s, _, _ in sorted(graded, key=lambda r: (-r[2], r[1]))]
''',
}

_R = "from gradebook import Roster, final_grade, class_average, ranking\nr = Roster()\n"

TESTS = [
    ("test_basic", _R + "r.add_student(1, 'Ana')\nr.record(1, 'hw', 9, 10)\nr.record(1, 'hw', 7, 10)\nr.record(1, 'exam', 85, 100)\nassert final_grade(r, 1, {'hw': 0.4, 'exam': 0.6}) == (83.0, 'B')"),
    ("test_letter_boundary", _R + "r.add_student(1, 'Ana')\nr.record(1, 'exam', 90, 100)\nassert final_grade(r, 1, {'exam': 1}) == (90.0, 'A')"),
    ("test_letter_cutoffs", "from gradebook.letters import letter\nassert [letter(x) for x in (95, 85, 75, 65, 55)] == ['A', 'B', 'C', 'D', 'F']\nassert letter(60) == 'D' and letter(62) == 'D'\nassert letter(None) == 'I'"),
    ("test_rounding_half_up", "from gradebook.rounding import round_half_up\nassert round_half_up(2.5, 0) == 3.0\nassert round_half_up(0.125, 2) == 0.13\nassert round_half_up(84.44, 1) == 84.4"),
    ("test_rounding_reported", _R + "r.add_student(1, 'Ana')\nr.record(1, 'exam', 1799, 2000)\nassert final_grade(r, 1, {'exam': 1}) == (90.0, 'A')"),
    ("test_drop_lowest", _R + "r.add_student(1, 'Ana')\nfor p in (5, 9, 10):\n    r.record(1, 'hw', p, 10)\nassert final_grade(r, 1, {'hw': 1}, drop=1) == (95.0, 'A')"),
    ("test_drop_keeps_one", _R + "r.add_student(1, 'Ana')\nr.record(1, 'hw', 6, 10)\nassert final_grade(r, 1, {'hw': 1}, drop=2) == (60.0, 'D')"),
    ("test_drop_negative", "from gradebook.weights import drop_lowest\ntry:\n    drop_lowest([1.0], -1)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative drop accepted')"),
    ("test_empty_category_rescaled", _R + "r.add_student(1, 'Ana')\nr.record(1, 'hw', 8, 10)\nassert final_grade(r, 1, {'hw': 0.5, 'exam': 0.5}) == (80.0, 'B')"),
    ("test_no_scores", _R + "r.add_student(1, 'Ana')\nassert final_grade(r, 1, {'hw': 1}) == (None, 'I')"),
    ("test_percent_validation", "from gradebook.scores import percent\nfor args in ((11, 10), (1, 0), (0, 0)):\n    try:\n        percent(*args)\n    except ValueError:\n        pass\n    else:\n        raise AssertionError(f'accepted {args}')"),
    ("test_negative_points", "from gradebook.scores import percent\ntry:\n    percent(-1, 10)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative points accepted')"),
    ("test_duplicate_student", _R + "r.add_student(1, 'Ana')\ntry:\n    r.add_student(1, 'Bob')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('duplicate id accepted')"),
    ("test_record_unknown", _R + "try:\n    r.record(99, 'hw', 1, 10)\nexcept KeyError:\n    pass\nelse:\n    raise AssertionError('unknown student accepted')"),
    ("test_class_average", _R + "r.add_student(1, 'Ana')\nr.add_student(2, 'Ben')\nr.record(1, 'exam', 80, 100)\nr.record(2, 'exam', 91, 100)\nassert class_average(r, {'exam': 1}) == 85.5"),
    ("test_class_average_skips_empty", _R + "r.add_student(1, 'Ana')\nr.add_student(2, 'Ben')\nr.record(1, 'exam', 80, 100)\nassert class_average(r, {'exam': 1}) == 80.0"),
    ("test_ranking", _R + "for sid, name, p in ((1, 'Zoe', 80), (2, 'Ben', 80), (3, 'Amy', 90)):\n    r.add_student(sid, name)\n    r.record(sid, 'exam', p, 100)\nassert ranking(r, {'exam': 1}) == [3, 2, 1]"),
    ("test_ranking_excludes_ungraded", _R + "r.add_student(1, 'Ana')\nr.add_student(4, 'Dan')\nr.record(1, 'exam', 70, 100)\nassert ranking(r, {'exam': 1}) == [1]"),
    ("test_weights_normalised", _R + "r.add_student(1, 'Ana')\nr.record(1, 'hw', 9, 10)\nr.record(1, 'hw', 7, 10)\nr.record(1, 'exam', 85, 100)\nassert final_grade(r, 1, {'hw': 2, 'exam': 3}) == (83.0, 'B')"),
    ("test_zero_weights", "from gradebook.weights import weighted_average\ntry:\n    weighted_average({'hw': [50.0]}, {'hw': 0})\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('zero weights accepted')"),
    ("test_mean_empty", "from gradebook.scores import mean\nassert mean([]) is None and mean([1.0, 2.0]) == 1.5"),
]

PUBLIC = ["test_basic", "test_letter_cutoffs", "test_duplicate_student", "test_mean_empty"]

FAULTS = [
    {"id": "letter-boundary", "kind": "boundary",
     "issue": "final_grade returns (90.0, 'B') for a student whose weighted percentage is exactly 90; a grade of 90 is an A.",
     "edits": [("gradebook/letters.py", "        if pct >= cut:", "        if pct > cut:")]},
    {"id": "bankers-rounding", "kind": "wrong-call",
     "issue": "round_half_up(2.5, 0) returns 2.0 and round_half_up(0.125, 2) returns 0.12; reported grades must round halves up.",
     "edits": [("gradebook/rounding.py", "    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))", "    return round(x, digits)")]},
    {"id": "drop-best", "kind": "wrong-expression",
     "issue": "final_grade(r, 1, {'hw': 1}, drop=1) with homework scores 5/10, 9/10 and 10/10 returns (70.0, 'C') instead of (95.0, 'A'); dropping should remove the lowest homework, not the best one.",
     "edits": [("gradebook/weights.py", "    kept = ordered[n:]", "    kept = ordered[:len(ordered) - n]")]},
    {"id": "drop-one-too-many", "kind": "off-by-one",
     "issue": "With drop=1, final_grade removes the two lowest homework scores: 5/10, 9/10 and 10/10 give 100.0 instead of 95.0. Even with drop=0 one homework score is ignored.",
     "edits": [("gradebook/weights.py", "    kept = ordered[n:]", "    kept = ordered[n + 1:]")]},
    {"id": "drop-keeps-none", "kind": "missing-step",
     "issue": "final_grade returns (None, 'I') when drop=2 and the student has a single homework score of 6/10; the best score of a category must always be kept, giving (60.0, 'D').",
     "edits": [("gradebook/weights.py", "    if not kept and values:\n        kept = ordered[-1:]\n", "")]},
    {"id": "no-rescale", "kind": "missing-step",
     "issue": "final_grade gives (40.0, 'F') for a student who scored 8/10 on homework and has no exam yet, with weights {'hw': 0.5, 'exam': 0.5}; missing categories should not count and the remaining weights should be rescaled.",
     "edits": [("gradebook/weights.py", "    norm = normalise(used)", "    norm = dict(used)")]},
    {"id": "zero-weights", "kind": "missing-validation",
     "issue": "weighted_average with weights that sum to zero raises ZeroDivisionError instead of a ValueError explaining that the weights must sum to a positive value.",
     "edits": [("gradebook/weights.py", "    if total <= 0:\n        raise ValueError(\"weights must sum to a positive value\")\n", "")]},
    {"id": "points-above-max", "kind": "missing-validation",
     "issue": "Roster.record(1, 'hw', 11, 10) is accepted and stores 110%; more points than the maximum should raise ValueError.",
     "edits": [("gradebook/scores.py", "    if points < 0 or points > max_points:", "    if points < 0:")]},
    {"id": "zero-max", "kind": "missing-validation",
     "issue": "Roster.record(1, 'hw', 0, 0) crashes with ZeroDivisionError instead of raising ValueError for a non-positive maximum.",
     "edits": [("gradebook/scores.py", "    if max_points <= 0:\n        raise ValueError(\"max_points must be positive\")\n", "")]},
    {"id": "floor-percent", "kind": "wrong-operator",
     "issue": "final_grade truncates fractional percentages: a single exam of 1799/2000 gives (89.0, 'B') instead of (90.0, 'A') after rounding 89.95.",
     "edits": [("gradebook/scores.py", "    return 100.0 * points / max_points", "    return 100.0 * points // max_points")]},
    {"id": "duplicate-student", "kind": "missing-validation",
     "issue": "Roster.add_student accepts the same student id twice and silently replaces the earlier student's name and scores.",
     "edits": [("gradebook/roster.py", "        if sid in self.names:\n            raise ValueError(f\"duplicate student id {sid}\")\n", "")]},
    {"id": "empty-is-zero", "kind": "wrong-constant",
     "issue": "A student without any recorded scores gets (0.0, 'F') from final_grade and drags down class_average; such a student is incomplete, (None, 'I'), and must be left out of averages and rankings.",
     "edits": [("gradebook/weights.py", "    if not used:\n        return None", "    if not used:\n        return 0.0")]},
    {"id": "ranking-ascending", "kind": "wrong-expression",
     "issue": "ranking() lists the student with the lowest grade first; the best student should come first.",
     "edits": [("gradebook/api.py", "key=lambda r: (-r[2], r[1])", "key=lambda r: (r[2], r[1])")]},
    {"id": "ranking-tie", "kind": "wrong-variable",
     "issue": "ranking() breaks ties between equal grades by student id; students with the same grade should be listed alphabetically by name.",
     "edits": [("gradebook/api.py", "key=lambda r: (-r[2], r[1])", "key=lambda r: (-r[2], r[0])")]},
    {"id": "rounding-tens", "kind": "wrong-expression",
     "issue": "final_grade reports 80.0 for a weighted percentage of 83.0; grades should be rounded to one decimal, not to tens.",
     "edits": [("gradebook/rounding.py", "    q = Decimal(1).scaleb(-digits)", "    q = Decimal(1).scaleb(digits)")]},
    {"id": "letters-empty-ml", "kind": "wrong-constant",
     "issue": "Two grading problems: a student with exactly 62% receives an F from final_grade, although 60 and above is a D, and a student without any scores receives (0.0, 'F') instead of (None, 'I').",
     "edits": [("gradebook/letters.py", "(60, \"D\")", "(65, \"D\")"),
               ("gradebook/weights.py", "    if not used:\n        return None", "    if not used:\n        return 0.0")]},
]
