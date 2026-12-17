"""csvtools: CSV reading with quoting, type inference, filtering, grouping and aggregation."""

NAME = "csvtools"

FILES = {
"csvtools/__init__.py": '''"""Small CSV toolkit without the csv module."""
from .api import read_table, column, where, group_sum, describe, to_csv
''',

"csvtools/tokenize.py": '''"""Splitting one CSV record into fields."""


def split_record(line, sep=","):
    fields, buf, quoted, i = [], [], False, 0
    while i < len(line):
        ch = line[i]
        if quoted:
            if ch == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    buf.append('"')
                    i += 1
                else:
                    quoted = False
            else:
                buf.append(ch)
        elif ch == '"':
            quoted = True
        elif ch == sep:
            fields.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
        i += 1
    if quoted:
        raise ValueError("unterminated quoted field")
    fields.append("".join(buf))
    return fields
''',

"csvtools/infer.py": '''"""Type inference for column values."""

MISSING = {"", "na", "n/a", "null"}


def parse_value(text):
    t = text.strip()
    if t.lower() in MISSING:
        return None
    try:
        return int(t)
    except ValueError:
        pass
    try:
        return float(t)
    except ValueError:
        return t


def column_type(values):
    kinds = {type(v) for v in values if v is not None}
    if not kinds:
        return "empty"
    if kinds <= {int}:
        return "int"
    if kinds <= {int, float}:
        return "float"
    return "str"
''',

"csvtools/table.py": '''"""Tables as a header plus rows of parsed values."""
from .infer import parse_value
from .tokenize import split_record


class Table:
    def __init__(self, header, rows):
        self.header = header
        self.rows = rows

    def index(self, name):
        try:
            return self.header.index(name)
        except ValueError:
            raise KeyError(f"no column {name!r}") from None


def parse(text, sep=","):
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        raise ValueError("no header")
    header = [h.strip() for h in split_record(lines[0], sep)]
    rows = []
    for n, line in enumerate(lines[1:], start=2):
        fields = split_record(line, sep)
        if len(fields) != len(header):
            raise ValueError(f"line {n}: expected {len(header)} fields, got {len(fields)}")
        rows.append([parse_value(f) for f in fields])
    return Table(header, rows)
''',

"csvtools/aggregate.py": '''"""Grouping and summary statistics."""


def group_sum(table, key, value):
    k, v = table.index(key), table.index(value)
    out = {}
    for row in table.rows:
        if row[v] is None:
            continue
        out[row[k]] = out.get(row[k], 0) + row[v]
    return dict(sorted(out.items(), key=lambda kv: str(kv[0])))


def describe(values):
    xs = sorted(x for x in values if x is not None)
    if not xs:
        return {"count": 0}
    n = len(xs)
    mid = n // 2
    median = xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2
    return {"count": n, "min": xs[0], "max": xs[-1], "mean": sum(xs) / n, "median": median}
''',

"csvtools/api.py": '''"""Public API."""
from . import aggregate
from .infer import column_type
from .table import parse

OPS = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b, "<": lambda a, b: a < b,
       ">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}


def read_table(text, sep=","):
    return parse(text, sep)


def column(table, name):
    i = table.index(name)
    return [row[i] for row in table.rows]


def where(table, name, op, value):
    i = table.index(name)
    test = OPS[op]
    rows = [r for r in table.rows if r[i] is not None and test(r[i], value)]
    return [dict(zip(table.header, r)) for r in rows]


def group_sum(table, key, value):
    return aggregate.group_sum(table, key, value)


def describe(table, name):
    values = column(table, name)
    out = aggregate.describe(values)
    out["type"] = column_type(values)
    return out


def _cell(v):
    if v is None:
        return ""
    s = str(v)
    if any(c in s for c in ',"\\n'):
        s = '"' + s.replace('"', '""') + '"'
    return s


def to_csv(table):
    lines = [",".join(table.header)]
    lines += [",".join(_cell(v) for v in row) for row in table.rows]
    return "\\n".join(lines)
''',
}

_SRC = "from csvtools.api import read_table, column, where, group_sum, describe, to_csv\n"
DATA = 'city,product,qty,price\nOslo,"tea, green",3,2.5\nRome,coffee,5,NA\nOslo,coffee,2,3\nLima,"say ""hi""",1,1\n'


def _t(name, body):
    return (name, _SRC + "T = read_table(" + repr(DATA) + ")\n" + body.strip("\n"))


TESTS = [
    _t("test_quoted_comma", "assert column(T, 'product')[0] == 'tea, green'"),
    _t("test_escaped_quote", "assert column(T, 'product')[3] == 'say \"hi\"'"),
    _t("test_types", "assert column(T, 'qty') == [3, 5, 2, 1] and column(T, 'price')[0] == 2.5"),
    _t("test_missing", "assert column(T, 'price')[1] is None"),
    _t("test_where", "assert [r['product'] for r in where(T, 'qty', '>=', 3)] == ['tea, green', 'coffee']"),
    _t("test_where_missing", "assert where(T, 'price', '<', 3) == [where(T, 'city', '==', 'Oslo')[0], where(T, 'city', '==', 'Lima')[0]]"),
    _t("test_group_sum", "assert group_sum(T, 'city', 'qty') == {'Lima': 1, 'Oslo': 5, 'Rome': 5}"),
    _t("test_group_sum_missing", "assert group_sum(T, 'city', 'price') == {'Lima': 1, 'Oslo': 5.5}"),
    _t("test_describe", r"""
d = describe(T, 'qty')
assert d['count'] == 4 and d['min'] == 1 and d['max'] == 5 and d['mean'] == 2.75 and d['median'] == 2.5 and d['type'] == 'int'
"""),
    _t("test_describe_odd", "assert describe(read_table('x\\n5\\n1\\n3'), 'x')['median'] == 3"),
    _t("test_describe_float", "assert describe(T, 'price')['type'] == 'float' and describe(T, 'price')['count'] == 3"),
    _t("test_bad_column", r"""
try:
    column(T, 'nope')
except KeyError:
    pass
else:
    raise AssertionError('unknown column accepted')
"""),
    _t("test_ragged", r"""
try:
    read_table('a,b\n1,2,3')
except ValueError:
    pass
else:
    raise AssertionError('ragged row accepted')
"""),
    _t("test_unterminated", r"""
try:
    read_table('a\n"open')
except ValueError:
    pass
else:
    raise AssertionError('unterminated quote accepted')
"""),
    _t("test_roundtrip", "assert read_table(to_csv(T)).rows == T.rows"),
    _t("test_header_strip", "assert read_table('a , b\\n1,2').header == ['a', 'b']"),
    _t("test_semicolon", "assert column(read_table('a;b\\n1;2', sep=';'), 'b') == [2]"),
]

PUBLIC = ["test_types", "test_bad_column", "test_header_strip", "test_semicolon"]

FAULTS = [
    {"id": "quoted-sep", "kind": "missing-condition",
     "issue": "read_table() raises ValueError 'expected 4 fields, got 5' for a row with \"tea, green\"; commas inside quotes must not split fields.",
     "edits": [("csvtools/tokenize.py", "        elif ch == '\"':\n            quoted = True\n", "")]},
    {"id": "doubled-quote", "kind": "missing-step",
     "issue": "column(T, 'product') returns 'say hi' instead of 'say \"hi\"' for the field \"say \"\"hi\"\"\"; doubled quotes are an escaped quote.",
     "edits": [("csvtools/tokenize.py", "                if i + 1 < len(line) and line[i + 1] == '\"':\n                    buf.append('\"')\n                    i += 1\n                else:\n                    quoted = False", "                quoted = False")]},
    {"id": "missing-values", "kind": "missing-normalisation",
     "issue": "Missing prices written as NA are read as the string 'NA', so describe(T, 'price') reports type 'str' instead of 'float'.",
     "edits": [("csvtools/infer.py", "    if t.lower() in MISSING:", "    if t in MISSING:")]},
    {"id": "float-type", "kind": "wrong-condition",
     "issue": "describe() reports type 'str' for a price column holding 2.5, 3 and 1.",
     "edits": [("csvtools/infer.py", "    if kinds <= {int, float}:", "    if kinds == {float}:")]},
    {"id": "median-even", "kind": "off-by-one",
     "issue": "describe(T, 'qty')['median'] returns 3.5 for quantities 3, 5, 2, 1; the median of an even count is the mean of the two middle values (2.5).",
     "edits": [("csvtools/aggregate.py", "    median = xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2", "    median = xs[mid] if n % 2 else (xs[mid] + xs[mid + 1]) / 2")]},
    {"id": "sum-missing", "kind": "missing-condition",
     "issue": "group_sum(T, 'city', 'price') raises TypeError when a price is missing; missing values should be skipped.",
     "edits": [("csvtools/aggregate.py", "        if row[v] is None:\n            continue\n", "")]},
    {"id": "where-missing", "kind": "missing-condition",
     "issue": "where(T, 'price', '<', 3) raises TypeError because one price is missing; rows with a missing value should not match.",
     "edits": [("csvtools/api.py", "    rows = [r for r in table.rows if r[i] is not None and test(r[i], value)]", "    rows = [r for r in table.rows if test(r[i], value)]")]},
    {"id": "ragged-check", "kind": "missing-validation",
     "issue": "read_table('a,b\\n1,2,3') silently accepts a row with too many fields instead of raising ValueError.",
     "edits": [("csvtools/table.py", "        if len(fields) != len(header):\n            raise ValueError(f\"line {n}: expected {len(header)} fields, got {len(fields)}\")\n", "")]},
    {"id": "header-strip", "kind": "missing-normalisation",
     "issue": "column(read_table('a , b\\n1,2'), 'b') raises KeyError because header names keep surrounding spaces.",
     "edits": [("csvtools/table.py", "    header = [h.strip() for h in split_record(lines[0], sep)]", "    header = split_record(lines[0], sep)")]},
    {"id": "roundtrip-ml", "kind": "missing-step",
     "issue": "Writing and re-reading a table changes it: to_csv(T) does not quote 'tea, green', and an unterminated quote in the input is accepted instead of raising ValueError.",
     "edits": [("csvtools/api.py", "    if any(c in s for c in ',\"\\n'):\n        s = '\"' + s.replace('\"', '\"\"') + '\"'\n", ""),
               ("csvtools/tokenize.py", "    if quoted:\n        raise ValueError(\"unterminated quoted field\")\n", "")]},
]
