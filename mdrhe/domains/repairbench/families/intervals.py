"""intervals: half-open time intervals, merging, free-slot search and recurrence."""

NAME = "intervals"

FILES = {
"intervals/__init__.py": '''"""Scheduling with half-open intervals [start, end) in minutes."""
from .api import merge_busy, free_slots, book, conflicts, weekly_occurrences
''',

"intervals/interval.py": '''"""Half-open intervals [start, end)."""


class Interval:
    def __init__(self, start, end):
        if end < start:
            raise ValueError("interval ends before it starts")
        self.start, self.end = start, end

    def length(self):
        return self.end - self.start

    def overlaps(self, other):
        """Half-open: [0, 10) and [10, 20) do not overlap."""
        return self.start < other.end and other.start < self.end

    def as_tuple(self):
        return (self.start, self.end)

    def __repr__(self):
        return f"Interval({self.start}, {self.end})"
''',

"intervals/merge.py": '''"""Merging overlapping or adjacent intervals."""
from .interval import Interval


def merge(intervals):
    ordered = sorted(intervals, key=lambda iv: (iv.start, iv.end))
    out = []
    for iv in ordered:
        if out and iv.start <= out[-1].end:
            out[-1] = Interval(out[-1].start, max(out[-1].end, iv.end))
        else:
            out.append(Interval(iv.start, iv.end))
    return out
''',

"intervals/slots.py": '''"""Free-slot search inside a working window."""
from .interval import Interval
from .merge import merge


def gaps(busy, window_start, window_end):
    free, cursor = [], window_start
    for iv in merge(busy):
        if iv.end <= window_start or iv.start >= window_end:
            continue
        if iv.start > cursor:
            free.append(Interval(cursor, iv.start))
        cursor = max(cursor, iv.end)
    if cursor < window_end:
        free.append(Interval(cursor, window_end))
    return free


def first_fit(busy, window_start, window_end, duration):
    for gap in gaps(busy, window_start, window_end):
        if gap.length() >= duration:
            return Interval(gap.start, gap.start + duration)
    return None
''',

"intervals/calendar.py": '''"""A calendar of bookings."""
from .interval import Interval


class Calendar:
    def __init__(self):
        self.bookings = []

    def conflicts_with(self, iv):
        return [b for b in self.bookings if b.overlaps(iv)]

    def add(self, iv):
        if self.conflicts_with(iv):
            raise ValueError(f"{iv} conflicts with an existing booking")
        self.bookings.append(iv)
        self.bookings.sort(key=lambda b: b.start)
''',

"intervals/recurrence.py": '''"""Weekly recurrence."""
from .interval import Interval

WEEK = 7 * 24 * 60


def weekly(start, end, count):
    if count < 0:
        raise ValueError("count must be non-negative")
    return [Interval(start + i * WEEK, end + i * WEEK) for i in range(count)]
''',

"intervals/api.py": '''"""Public API using (start, end) tuples."""
from .calendar import Calendar
from .interval import Interval
from .merge import merge
from .recurrence import weekly
from .slots import first_fit, gaps


def _ivs(pairs):
    return [Interval(s, e) for s, e in pairs]


def merge_busy(pairs):
    return [iv.as_tuple() for iv in merge(_ivs(pairs))]


def free_slots(pairs, window_start, window_end):
    return [iv.as_tuple() for iv in gaps(_ivs(pairs), window_start, window_end)]


def book(calendar, start, end):
    calendar.add(Interval(start, end))
    return [b.as_tuple() for b in calendar.bookings]


def conflicts(pairs, start, end):
    cal = Calendar()
    cal.bookings = _ivs(pairs)
    return [b.as_tuple() for b in cal.conflicts_with(Interval(start, end))]


def earliest_slot(pairs, window_start, window_end, duration):
    iv = first_fit(_ivs(pairs), window_start, window_end, duration)
    return None if iv is None else iv.as_tuple()


def weekly_occurrences(start, end, count):
    return [iv.as_tuple() for iv in weekly(start, end, count)]
''',
}

TESTS = [
    ("test_merge", "from intervals.api import merge_busy\nassert merge_busy([(0, 10), (5, 20), (30, 40)]) == [(0, 20), (30, 40)]"),
    ("test_merge_adjacent", "from intervals.api import merge_busy\nassert merge_busy([(0, 10), (10, 20)]) == [(0, 20)]"),
    ("test_merge_unsorted", "from intervals.api import merge_busy\nassert merge_busy([(30, 40), (0, 10), (5, 8)]) == [(0, 10), (30, 40)]"),
    ("test_merge_contained", "from intervals.api import merge_busy\nassert merge_busy([(0, 50), (10, 20)]) == [(0, 50)]"),
    ("test_free", "from intervals.api import free_slots\nassert free_slots([(60, 120), (180, 240)], 0, 300) == [(0, 60), (120, 180), (240, 300)]"),
    ("test_free_overlapping_busy", "from intervals.api import free_slots\nassert free_slots([(60, 120), (100, 200)], 0, 300) == [(0, 60), (200, 300)]"),
    ("test_free_outside", "from intervals.api import free_slots\nassert free_slots([(400, 500)], 0, 300) == [(0, 300)]"),
    ("test_free_full", "from intervals.api import free_slots\nassert free_slots([(0, 300)], 0, 300) == []"),
    ("test_earliest", "from intervals.api import earliest_slot\nassert earliest_slot([(0, 30), (60, 120)], 0, 200, 30) == (30, 60)"),
    ("test_earliest_none", "from intervals.api import earliest_slot\nassert earliest_slot([(0, 190)], 0, 200, 30) is None"),
    ("test_book", "from intervals.api import book\nfrom intervals.calendar import Calendar\nc = Calendar()\nbook(c, 60, 120)\nassert book(c, 0, 60) == [(0, 60), (60, 120)]"),
    ("test_book_conflict", "from intervals.api import book\nfrom intervals.calendar import Calendar\nc = Calendar()\nbook(c, 60, 120)\ntry:\n    book(c, 90, 150)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('double booking accepted')"),
    ("test_conflicts_touching", "from intervals.api import conflicts\nassert conflicts([(0, 10), (20, 30)], 10, 20) == []"),
    ("test_conflicts", "from intervals.api import conflicts\nassert conflicts([(0, 10), (20, 30)], 5, 25) == [(0, 10), (20, 30)]"),
    ("test_weekly", "from intervals.api import weekly_occurrences\nassert weekly_occurrences(60, 90, 3) == [(60, 90), (10140, 10170), (20220, 20250)]"),
    ("test_weekly_zero", "from intervals.api import weekly_occurrences\nassert weekly_occurrences(60, 90, 0) == []"),
    ("test_bad_interval", "from intervals.interval import Interval\ntry:\n    Interval(10, 5)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('reversed interval accepted')"),
    ("test_length", "from intervals.interval import Interval\nassert Interval(5, 20).length() == 15"),
    ("test_free_window", "from intervals.api import free_slots\nassert free_slots([(60, 120)], 100, 300) == [(120, 300)]"),
    ("test_weekly_negative", "from intervals.api import weekly_occurrences\ntry:\n    weekly_occurrences(60, 90, -1)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative count accepted')"),
    ("test_earliest_after_busy", "from intervals.api import earliest_slot\nassert earliest_slot([(0, 30)], 0, 200, 30) == (30, 60)"),
]

PUBLIC = ["test_merge", "test_free", "test_length", "test_weekly_zero"]

FAULTS = [
    {"id": "adjacent", "kind": "boundary",
     "issue": "merge_busy([(0, 10), (10, 20)]) returns two intervals; back-to-back meetings should be merged into (0, 20).",
     "edits": [("intervals/merge.py", "        if out and iv.start <= out[-1].end:", "        if out and iv.start < out[-1].end:")]},
    {"id": "unsorted", "kind": "missing-step",
     "issue": "merge_busy([(30, 40), (0, 10), (5, 8)]) returns [(30, 40), (0, 10)]; input that is not sorted by start time is merged incorrectly.",
     "edits": [("intervals/merge.py", "    ordered = sorted(intervals, key=lambda iv: (iv.start, iv.end))", "    ordered = list(intervals)")]},
    {"id": "contained", "kind": "wrong-update",
     "issue": "merge_busy([(0, 50), (10, 20)]) returns [(0, 20)] and loses part of the busy time.",
     "edits": [("intervals/merge.py", "            out[-1] = Interval(out[-1].start, max(out[-1].end, iv.end))", "            out[-1] = Interval(out[-1].start, iv.end)")]},
    {"id": "zero-gap", "kind": "boundary",
     "issue": "free_slots([(0, 300)], 0, 300) returns [(0, 0)] instead of an empty list; zero-length slots should never be reported.",
     "edits": [("intervals/slots.py", "        if iv.start > cursor:", "        if iv.start >= cursor:")]},
    {"id": "trailing-gap", "kind": "missing-step",
     "issue": "free_slots([(60, 120), (180, 240)], 0, 300) misses the last free slot (240, 300).",
     "edits": [("intervals/slots.py", "    if cursor < window_end:\n        free.append(Interval(cursor, window_end))\n", "")]},
    {"id": "fit-boundary", "kind": "off-by-one",
     "issue": "earliest_slot([(0, 30), (60, 120)], 0, 200, 30) skips the 30-minute gap at (30, 60) that fits exactly.",
     "edits": [("intervals/slots.py", "        if gap.length() >= duration:", "        if gap.length() > duration:")]},
    {"id": "weekly-offset", "kind": "wrong-constant",
     "issue": "weekly_occurrences(60, 90, 3) returns occurrences one day apart instead of one week apart.",
     "edits": [("intervals/recurrence.py", "WEEK = 7 * 24 * 60", "WEEK = 24 * 60")]},
    {"id": "reversed", "kind": "missing-validation",
     "issue": "book(calendar, 120, 60) is accepted; an interval that ends before it starts must raise ValueError.",
     "edits": [("intervals/interval.py", '        if end < start:\n            raise ValueError("interval ends before it starts")\n', "")]},
    {"id": "halfopen-ml", "kind": "boundary",
     "issue": "conflicts([(0, 10), (20, 30)], 10, 20) reports both neighbours as conflicts, and booking a meeting that starts exactly when another ends fails. Intervals are half-open, so touching intervals do not conflict.",
     "edits": [("intervals/interval.py", "        return self.start < other.end and other.start < self.end", "        return self.start <= other.end and other.start <= self.end"),
               ("intervals/calendar.py", "        if self.conflicts_with(iv):", "        if self.conflicts_with(iv) or any(b.end == iv.start or b.start == iv.end for b in self.bookings):")]},
    {"id": "sorted-bookings-ml", "kind": "missing-step",
     "issue": "book() returns bookings in insertion order: after booking (60, 120) and then (0, 60) the result is [(60, 120), (0, 60)]. Merged busy lists are also returned unsorted.",
     "edits": [("intervals/calendar.py", "        self.bookings.sort(key=lambda b: b.start)\n", ""),
               ("intervals/merge.py", "    ordered = sorted(intervals, key=lambda iv: (iv.start, iv.end))", "    ordered = list(intervals)")]},
    {"id": "touching", "kind": "boundary",
     "issue": "conflicts([(0, 10), (20, 30)], 10, 20) reports both neighbours as conflicts; a meeting that starts when another ends does not overlap it.",
     "edits": [("intervals/interval.py", "        return self.start < other.end and other.start < self.end", "        return self.start <= other.end and other.start <= self.end")]},
    {"id": "length", "kind": "off-by-one",
     "issue": "Interval(5, 20).length() returns 16 instead of 15 for a half-open interval.",
     "edits": [("intervals/interval.py", "        return self.end - self.start", "        return self.end - self.start + 1")]},
    {"id": "window-start", "kind": "wrong-variable",
     "issue": "free_slots([(60, 120)], 100, 300) returns [(0, 60), (120, 300)]; slots before the start of the working window must not be reported.",
     "edits": [("intervals/slots.py", "    free, cursor = [], window_start", "    free, cursor = [], 0")]},
    {"id": "window-clip", "kind": "missing-check",
     "issue": "free_slots([(400, 500)], 0, 300) returns [(0, 400)], a slot that extends beyond the end of the working window.",
     "edits": [("intervals/slots.py", "        if iv.end <= window_start or iv.start >= window_end:\n            continue\n", "")]},
    {"id": "negative-count", "kind": "missing-validation",
     "issue": "weekly_occurrences(60, 90, -1) returns [] instead of raising ValueError for a negative count.",
     "edits": [("intervals/recurrence.py", '    if count < 0:\n        raise ValueError("count must be non-negative")\n', "")]},
    {"id": "recurrence-end", "kind": "wrong-expression",
     "issue": "weekly_occurrences(60, 90, 3) raises 'interval ends before it starts' instead of returning three weekly meetings.",
     "edits": [("intervals/recurrence.py", "    return [Interval(start + i * WEEK, end + i * WEEK) for i in range(count)]", "    return [Interval(start + i * WEEK, end) for i in range(count)]")]},
    {"id": "tuple-shape", "kind": "wrong-type",
     "issue": "merge_busy([(0, 10), (5, 20)]) returns [[0, 20]] instead of [(0, 20)]; results should be tuples like the input.",
     "edits": [("intervals/interval.py", "        return (self.start, self.end)", "        return [self.start, self.end]")]},
    {"id": "fit-placement", "kind": "wrong-expression",
     "issue": "earliest_slot([(0, 30)], 0, 200, 30) returns (170, 200); the earliest slot should start as soon as the busy time ends.",
     "edits": [("intervals/slots.py", "            return Interval(gap.start, gap.start + duration)", "            return Interval(gap.end - duration, gap.end)")]},
    {"id": "single-booking", "kind": "wrong-condition",
     "issue": "book() accepts a double booking when the calendar holds exactly one meeting: booking (60, 120) and then (90, 150) succeeds.",
     "edits": [("intervals/calendar.py", "        if self.conflicts_with(iv):", "        if self.conflicts_with(iv) and len(self.bookings) > 1:")]},
    {"id": "contained-fit-ml", "kind": "wrong-update",
     "issue": "Two scheduling problems: merge_busy([(0, 50), (10, 20)]) loses busy time, and earliest_slot skips a free gap whose length equals the requested duration.",
     "edits": [("intervals/merge.py", "            out[-1] = Interval(out[-1].start, max(out[-1].end, iv.end))", "            out[-1] = Interval(out[-1].start, iv.end)"),
               ("intervals/slots.py", "        if gap.length() >= duration:", "        if gap.length() > duration:")]},
]
