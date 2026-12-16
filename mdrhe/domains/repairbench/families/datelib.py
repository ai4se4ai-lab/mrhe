"""datelib: the study guide's running example (parse_date -> core/calendar.py)."""

NAME = "datelib"

FILES = {
"datelib/__init__.py": '''"""A tiny date library."""
from .api import parse_date, format_date, add_days, days_between, weekday_name
from .model import Date
''',

"datelib/api.py": '''"""Public API: string-based date operations."""
from .core.calendar import normalize_day, to_ordinal, from_ordinal
from .core.weeks import weekday
from .fmt import format_iso

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _split(text):
    parts = text.strip().split("-")
    if len(parts) != 3:
        raise ValueError(f"expected YYYY-MM-DD, got {text!r}")
    return tuple(int(p) for p in parts)


def parse_date(text):
    """Parse 'YYYY-MM-DD' into a (year, month, day) tuple, rejecting invalid dates."""
    year, month, day = _split(text)
    return normalize_day(year, month, day)


def format_date(parts):
    return format_iso(*parts)


def add_days(text, n):
    """Return the date n days after (or before, if n < 0) the given date."""
    ordinal = to_ordinal(*parse_date(text))
    return format_iso(*from_ordinal(ordinal + n))


def days_between(a, b):
    return to_ordinal(*parse_date(b)) - to_ordinal(*parse_date(a))


def weekday_name(text):
    return WEEKDAYS[weekday(*parse_date(text))]
''',

"datelib/core/__init__.py": "",

"datelib/core/calendar.py": '''"""Calendar arithmetic (proleptic Gregorian)."""

MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year, month):
    if month == 2 and is_leap(year):
        return 29
    return MONTH_DAYS[month - 1]


def normalize_day(year, month, day):
    """Validate a calendar date and return it as a tuple."""
    if not 1 <= month <= 12:
        raise ValueError(f"month out of range: {month}")
    if not 1 <= day <= days_in_month(year, month):
        raise ValueError(f"day out of range: {day}")
    return (year, month, day)


def day_of_year(year, month, day):
    return sum(days_in_month(year, m) for m in range(1, month)) + day


def to_ordinal(year, month, day):
    """Days since 0001-01-01 (which is ordinal 1)."""
    y = year - 1
    return y * 365 + y // 4 - y // 100 + y // 400 + day_of_year(year, month, day)


def from_ordinal(n):
    year = 1
    while True:
        size = 366 if is_leap(year) else 365
        if n <= size:
            break
        n -= size
        year += 1
    month = 1
    while n > days_in_month(year, month):
        n -= days_in_month(year, month)
        month += 1
    return (year, month, n)
''',

"datelib/core/weeks.py": '''"""Week computations."""
from .calendar import to_ordinal


def weekday(year, month, day):
    """Monday is 0 and Sunday is 6."""
    return (to_ordinal(year, month, day) + 6) % 7


def iso_week(year, month, day):
    """ISO-8601 week number."""
    wd = weekday(year, month, day)
    thursday = to_ordinal(year, month, day) - wd + 3
    first = to_ordinal(year, 1, 1)
    jan1_wd = weekday(year, 1, 1)
    week1_thursday = first + (3 - jan1_wd) % 7
    if thursday < week1_thursday:
        return iso_week(year - 1, 12, 28)
    return (thursday - week1_thursday) // 7 + 1
''',

"datelib/fmt.py": '''"""Formatting helpers."""


def pad(n, width):
    s = str(n)
    return "0" * (width - len(s)) + s


def format_iso(year, month, day):
    return f"{pad(year, 4)}-{pad(month, 2)}-{pad(day, 2)}"


def format_long(year, month, day):
    names = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]
    return f"{names[month - 1]} {day}, {year}"
''',

"datelib/model.py": '''"""Object-oriented date wrapper."""
from .core.calendar import normalize_day, to_ordinal
from .fmt import format_iso, format_long


class Date:
    def __init__(self, year, month, day):
        self.year, self.month, self.day = normalize_day(year, month, day)

    @staticmethod
    def from_parts(year, month, day):
        return Date(year, month, day)

    def key(self):
        return (self.year, self.month, self.day)

    def __lt__(self, other):
        return self.key() < other.key()

    def __eq__(self, other):
        return self.key() == other.key()

    def ordinal(self):
        return to_ordinal(self.year, self.month, self.day)

    def isoformat(self):
        return format_iso(self.year, self.month, self.day)

    def long(self):
        return format_long(self.year, self.month, self.day)
''',
}

TESTS = [
    ("test_parse_ok", "from datelib.api import parse_date\nassert parse_date('2024-02-29') == (2024, 2, 29)"),
    ("test_parse_invalid_feb", "from datelib.api import parse_date\ntry:\n    parse_date('2024-02-30')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('2024-02-30 accepted')"),
    ("test_parts_invalid_feb", "from datelib.model import Date\ntry:\n    Date.from_parts(2023, 2, 29)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('2023-02-29 accepted')"),
    ("test_parse_invalid_month", "from datelib.api import parse_date\ntry:\n    parse_date('2024-13-01')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('month 13 accepted')"),
    ("test_april_31", "from datelib.api import parse_date\ntry:\n    parse_date('2023-04-31')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('April 31 accepted')"),
    ("test_dec_31", "from datelib.api import parse_date\nassert parse_date('2023-12-31') == (2023, 12, 31)"),
    ("test_leap_1900", "from datelib.core.calendar import is_leap\nassert not is_leap(1900) and is_leap(2000) and is_leap(2024) and not is_leap(2023)"),
    ("test_between_century", "from datelib.api import days_between\nassert days_between('1900-02-28', '1900-03-01') == 1"),
    ("test_between_leap", "from datelib.api import days_between\nassert days_between('2024-02-28', '2024-03-01') == 2"),
    ("test_between_year", "from datelib.api import days_between\nassert days_between('2023-01-01', '2024-01-01') == 365"),
    ("test_add_days", "from datelib.api import add_days\nassert add_days('2024-02-28', 2) == '2024-03-01'"),
    ("test_add_days_negative", "from datelib.api import add_days\nassert add_days('2024-03-01', -1) == '2024-02-29'"),
    ("test_add_days_year", "from datelib.api import add_days\nassert add_days('2023-12-31', 1) == '2024-01-01'"),
    ("test_format", "from datelib.api import format_date\nassert format_date((2024, 2, 5)) == '2024-02-05'"),
    ("test_format_year", "from datelib.api import format_date\nassert format_date((987, 11, 15)) == '0987-11-15'"),
    ("test_iso_model", "from datelib.model import Date\nassert Date(2024, 7, 4).isoformat() == '2024-07-04'"),
    ("test_long", "from datelib.model import Date\nassert Date(2024, 3, 9).long() == 'March 9, 2024'"),
    ("test_weekday", "from datelib.api import weekday_name\nassert weekday_name('2024-01-01') == 'Monday'"),
    ("test_weekday2", "from datelib.api import weekday_name\nassert weekday_name('2023-12-31') == 'Sunday'"),
    ("test_iso_week", "from datelib.core.weeks import iso_week\nassert iso_week(2024, 1, 1) == 1 and iso_week(2021, 1, 3) == 53 and iso_week(2024, 6, 3) == 23"),
    ("test_doy", "from datelib.core.calendar import day_of_year\nassert day_of_year(2024, 3, 1) == 61 and day_of_year(2023, 3, 1) == 60"),
    ("test_ordinal_roundtrip", "from datelib.core.calendar import to_ordinal, from_ordinal\nfor d in [(2024, 2, 29), (2000, 12, 31), (1999, 1, 1)]:\n    assert from_ordinal(to_ordinal(*d)) == d, d"),
    ("test_sort", "from datelib.model import Date\nds = sorted([Date(2024, 1, 2), Date(2023, 12, 31), Date(2024, 1, 1)])\nassert [d.isoformat() for d in ds] == ['2023-12-31', '2024-01-01', '2024-01-02']"),
    ("test_sort_month_day", "from datelib.model import Date\nassert Date(2024, 2, 1) < Date(2024, 3, 1) and Date(2024, 1, 30) < Date(2024, 2, 1)"),
    ("test_parse_spaces", "from datelib.api import parse_date\nassert parse_date(' 2024-05-06 ') == (2024, 5, 6)"),
]

PUBLIC = ["test_parse_ok", "test_dec_31", "test_between_year", "test_add_days_year", "test_iso_model", "test_long"]

FAULTS = [
    {"id": "rollover", "kind": "missing-validation",
     "issue": "parse_date('2024-02-30') silently returns a date instead of raising ValueError. February 2024 only has 29 days, so this input should be rejected.",
     "edits": [("datelib/core/calendar.py", "    if not 1 <= day <= days_in_month(year, month):\n        raise ValueError(f\"day out of range: {day}\")\n",
                "    if not 1 <= day <= 31:\n        raise ValueError(f\"day out of range: {day}\")\n")]},
    {"id": "century-leap", "kind": "wrong-condition",
     "issue": "days_between('1900-02-28', '1900-03-01') returns 2, but 1900 was not a leap year, so the answer should be 1.",
     "edits": [("datelib/core/calendar.py", "    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)", "    return year % 4 == 0")]},
    {"id": "april", "kind": "wrong-constant",
     "issue": "parse_date accepts '2023-04-31' even though April has only 30 days.",
     "edits": [("datelib/core/calendar.py", "MONTH_DAYS = [31, 28, 31, 30, 31,", "MONTH_DAYS = [31, 28, 31, 31, 31,")]},
    {"id": "pad", "kind": "off-by-one",
     "issue": "format_date((2024, 2, 5)) returns '2024-2-05' instead of '2024-02-05'; the month is not zero padded.",
     "edits": [("datelib/fmt.py", '    return "0" * (width - len(s)) + s', '    return "0" * (width - len(s) - 1) + s')]},
    {"id": "negative-days", "kind": "wrong-operator",
     "issue": "add_days('2024-03-01', -1) moves forward in time and returns '2024-03-02'; negative offsets should go back to '2024-02-29'.",
     "edits": [("datelib/api.py", "    return format_iso(*from_ordinal(ordinal + n))", "    return format_iso(*from_ordinal(ordinal + abs(n)))")]},
    {"id": "weekday", "kind": "off-by-one",
     "issue": "weekday_name('2024-01-01') returns 'Tuesday' but January 1st 2024 was a Monday.",
     "edits": [("datelib/core/weeks.py", "    return (to_ordinal(year, month, day) + 6) % 7", "    return (to_ordinal(year, month, day) + 7) % 7")]},
    {"id": "doy", "kind": "off-by-one",
     "issue": "days_between('2024-02-28', '2024-03-01') returns 1 instead of 2 in a leap year; it looks like February 29 is skipped.",
     "edits": [("datelib/core/calendar.py", "    return sum(days_in_month(year, m) for m in range(1, month)) + day",
                "    return sum(MONTH_DAYS[m - 1] for m in range(1, month)) + day")]},
    {"id": "sort", "kind": "wrong-comparison",
     "issue": "Sorting Date objects gives the wrong order: Date(2024, 1, 30) is considered later than Date(2024, 2, 1).",
     "edits": [("datelib/model.py", "        return (self.year, self.month, self.day)", "        return (self.year, self.day, self.month)")]},
    {"id": "long-month", "kind": "off-by-one",
     "issue": "Date(2024, 3, 9).long() returns 'April 9, 2024' instead of 'March 9, 2024'.",
     "edits": [("datelib/fmt.py", '    return f"{names[month - 1]} {day}, {year}"', '    return f"{names[month]} {day}, {year}"')]},
    {"id": "month-check-ml", "kind": "missing-validation",
     "issue": "parse_date('2024-13-01') does not raise ValueError; month 13 should be rejected. Constructing dates directly also seems to accept impossible days.",
     "edits": [("datelib/core/calendar.py", "    if not 1 <= month <= 12:\n", "    if not 1 <= month <= 13:\n"),
               ("datelib/core/calendar.py", "    if month == 2 and is_leap(year):\n        return 29\n    return MONTH_DAYS[month - 1]",
                "    if month == 2 and is_leap(year):\n        return 29\n    return MONTH_DAYS[(month - 1) % 12]"),
               ("datelib/model.py", "        self.year, self.month, self.day = normalize_day(year, month, day)",
                "        self.year, self.month, self.day = year, month, day")]},
]
