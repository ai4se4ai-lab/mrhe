"""confkit: INI-style configuration files with typed getters, defaults and ${var} interpolation."""

NAME = "confkit"

FILES = {
"confkit/__init__.py": '''"""Configuration files: sections, typed values, defaults and interpolation."""
from .api import load, get_int, get_bool, get_list, get_duration, dump
''',

"confkit/lexer.py": '''"""Line-level lexing of configuration text."""


def strip_comment(line):
    """Remove a trailing comment that starts with '#' or ';' outside quotes."""
    quote = None
    for i, ch in enumerate(line):
        if ch in "\\"'":
            if quote is None:
                quote = ch
            elif quote == ch:
                quote = None
        elif ch in "#;" and quote is None:
            return line[:i]
    return line


def classify(line):
    """Return ('section', name), ('pair', key, value), ('blank',) for one line."""
    text = strip_comment(line).strip()
    if not text:
        return ("blank",)
    if text.startswith("[") and text.endswith("]"):
        return ("section", text[1:-1].strip().lower())
    if "=" not in text:
        raise ValueError(f"cannot parse line: {line!r}")
    key, value = text.split("=", 1)
    return ("pair", key.strip().lower(), unquote(value.strip()))


def unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\\"'":
        return value[1:-1]
    return value
''',

"confkit/model.py": '''"""In-memory configuration model."""


class Config:
    def __init__(self):
        self.sections = {"default": {}}

    def section(self, name):
        return self.sections.setdefault(name.lower(), {})

    def raw(self, section, key):
        """Look a key up in its section, then in the default section."""
        sec = self.sections.get(section.lower(), {})
        if key in sec:
            return sec[key]
        if key in self.sections["default"]:
            return self.sections["default"][key]
        raise KeyError(f"{section}.{key}")
''',

"confkit/interp.py": '''"""${name} and ${section.name} interpolation."""
import re

REF = re.compile(r"\\$\\{([a-z0-9_.]+)\\}")
MAX_DEPTH = 10


def expand(config, section, value, depth=0):
    if depth > MAX_DEPTH:
        raise ValueError("interpolation too deep (cycle?)")

    def repl(match):
        name = match.group(1)
        if "." in name:
            sec, key = name.split(".", 1)
        else:
            sec, key = section, name
        return expand(config, sec, config.raw(sec, key), depth + 1)

    return REF.sub(repl, value)
''',

"confkit/convert.py": '''"""Typed conversions of raw string values."""

TRUE = {"1", "yes", "true", "on"}
FALSE = {"0", "no", "false", "off"}
UNITS = {"ms": 0.001, "s": 1, "m": 60, "h": 3600}


def to_int(text):
    text = text.strip().replace("_", "")
    return int(text, 0)


def to_bool(text):
    t = text.strip().lower()
    if t in TRUE:
        return True
    if t in FALSE:
        return False
    raise ValueError(f"not a boolean: {text!r}")


def to_list(text):
    return [item.strip() for item in text.split(",") if item.strip()]


def to_seconds(text):
    t = text.strip().lower()
    for unit in sorted(UNITS, key=len, reverse=True):
        if t.endswith(unit):
            return float(t[: -len(unit)]) * UNITS[unit]
    return float(t)
''',

"confkit/api.py": '''"""Public API."""
from .convert import to_bool, to_int, to_list, to_seconds
from .interp import expand
from .lexer import classify
from .model import Config


def load(text):
    cfg = Config()
    current = cfg.section("default")
    for line in text.splitlines():
        kind = classify(line)
        if kind[0] == "section":
            current = cfg.section(kind[1])
        elif kind[0] == "pair":
            current[kind[1]] = kind[2]
    return cfg


def get(cfg, section, key, default=None):
    try:
        return expand(cfg, section, cfg.raw(section, key))
    except KeyError:
        if default is None:
            raise
        return default


def get_int(cfg, section, key, default=None):
    v = get(cfg, section, key, default)
    return v if isinstance(v, int) else to_int(v)


def get_bool(cfg, section, key, default=None):
    v = get(cfg, section, key, default)
    return v if isinstance(v, bool) else to_bool(v)


def get_list(cfg, section, key):
    return to_list(get(cfg, section, key))


def get_duration(cfg, section, key):
    return to_seconds(get(cfg, section, key))


def dump(cfg):
    lines = []
    for name in sorted(cfg.sections):
        values = cfg.sections[name]
        if not values:
            continue
        lines.append(f"[{name}]")
        for k in sorted(values):
            lines.append(f"{k} = {values[k]}")
    return "\\n".join(lines)
''',
}

_SRC = "from confkit.api import load, get, get_int, get_bool, get_list, get_duration, dump\n"
TEXT = "[server]\nPort = 8080\nhost = 'example.org'  # main host\nurl = http://${host}:${port}\ndebug = yes\n"


def _t(name, body):
    return (name, _SRC + body.strip("\n"))


TESTS = [
    _t("test_int", r"""
assert get_int(load('[a]\nn = 42'), 'a', 'n') == 42
"""),
    _t("test_int_underscore", r"""
assert get_int(load('[a]\nn = 1_000'), 'a', 'n') == 1000
"""),
    _t("test_int_hex", r"""
assert get_int(load('[a]\nn = 0x10'), 'a', 'n') == 16
"""),
    _t("test_bool", r"""
c = load('[a]\nx = Yes\ny = off')
assert get_bool(c, 'a', 'x') is True and get_bool(c, 'a', 'y') is False
"""),
    _t("test_bool_bad", r"""
c = load('[a]\nx = maybe')
try:
    get_bool(c, 'a', 'x')
except ValueError:
    pass
else:
    raise AssertionError('accepted maybe')
"""),
    _t("test_list", r"""
assert get_list(load('[a]\nxs = a, b,, c '), 'a', 'xs') == ['a', 'b', 'c']
"""),
    _t("test_duration", r"""
c = load('[a]\nt = 250ms\nu = 2m\nv = 3')
assert get_duration(c, 'a', 't') == 0.25 and get_duration(c, 'a', 'u') == 120 and get_duration(c, 'a', 'v') == 3
"""),
    _t("test_comment", r"""
assert get(load('[a]\nx = 1 # one'), 'a', 'x') == '1'
"""),
    _t("test_comment_in_quotes", r"""
assert get(load('[a]\nx = "a#b"'), 'a', 'x') == 'a#b'
"""),
    _t("test_case_keys", r"""
assert get_int(load('[Server]\nPORT = 1'), 'server', 'port') == 1
"""),
    _t("test_default_section", r"""
assert get(load('retries = 3\n[a]\nx = 1'), 'a', 'retries') == '3'
"""),
    _t("test_default_value", r"""
assert get_int(load('[a]\nx = 1'), 'a', 'missing', 7) == 7
"""),
    _t("test_missing", r"""
try:
    get(load('[a]\nx = 1'), 'a', 'y')
except KeyError:
    pass
else:
    raise AssertionError('missing key returned')
"""),
    _t("test_interp", "assert get(load(" + repr(TEXT) + "), 'server', 'url') == 'http://example.org:8080'"),
    _t("test_interp_cross", r"""
c = load('[db]\nhost = h\n[app]\ndsn = pg://${db.host}/x')
assert get(c, 'app', 'dsn') == 'pg://h/x'
"""),
    _t("test_interp_cycle", r"""
c = load('[a]\nx = ${y}\ny = ${x}')
try:
    get(c, 'a', 'x')
except ValueError:
    pass
else:
    raise AssertionError('cycle not detected')
"""),
    _t("test_quotes", r"""
assert get(load("[a]\nx = 'hi there'"), 'a', 'x') == 'hi there'
"""),
    _t("test_dump", r"""
assert dump(load('[b]\ny = 2\n[a]\nx = 1')) == '[a]\nx = 1\n[b]\ny = 2'
"""),
]

PUBLIC = ["test_int", "test_list", "test_quotes", "test_dump"]

FAULTS = [
    {"id": "list-empty", "kind": "missing-condition",
     "issue": "get_list() returns ['a', 'b', '', 'c'] for 'a, b,, c '; empty items between consecutive commas should be dropped.",
     "edits": [("confkit/convert.py", '    return [item.strip() for item in text.split(",") if item.strip()]', '    return [item.strip() for item in text.split(",")]')]},
    {"id": "hex", "kind": "wrong-argument",
     "issue": "get_int() rejects hexadecimal values such as 0x10 with ValueError; they should be accepted (0x10 == 16).",
     "edits": [("confkit/convert.py", "    return int(text, 0)", "    return int(text)")]},
    {"id": "bool-case", "kind": "missing-normalisation",
     "issue": "get_bool() raises ValueError for 'Yes' and 'ON'; boolean values should be case-insensitive.",
     "edits": [("confkit/convert.py", "    t = text.strip().lower()\n    if t in TRUE:", "    t = text.strip()\n    if t in TRUE:")]},
    {"id": "duration-ms", "kind": "wrong-order",
     "issue": "get_duration() returns 15000 for '250ms' instead of 0.25 seconds.",
     "edits": [("confkit/convert.py", "    for unit in sorted(UNITS, key=len, reverse=True):", "    for unit in sorted(UNITS, key=len):")]},
    {"id": "comment-quote", "kind": "missing-condition",
     "issue": "get() truncates the value 'a#b' written in double quotes to '\"a'; a '#' inside quotes is not a comment.",
     "edits": [("confkit/lexer.py", '        elif ch in "#;" and quote is None:', '        elif ch in "#;":')]},
    {"id": "key-case", "kind": "missing-normalisation",
     "issue": "get_int(cfg, 'server', 'port') raises KeyError when the file writes 'PORT = 1'; keys are documented as case-insensitive.",
     "edits": [("confkit/lexer.py", '    return ("pair", key.strip().lower(), unquote(value.strip()))', '    return ("pair", key.strip(), unquote(value.strip()))')]},
    {"id": "default-fallback", "kind": "missing-step",
     "issue": "get(cfg, 'a', 'retries') raises KeyError although retries is defined before the first section, in the default section.",
     "edits": [("confkit/model.py", '        if key in self.sections["default"]:\n            return self.sections["default"][key]\n', "")]},
    {"id": "cross-ref", "kind": "wrong-variable",
     "issue": "get(cfg, 'app', 'dsn') raises KeyError for dsn = pg://${db.host}/x; references to other sections are not resolved.",
     "edits": [("confkit/interp.py", "        return expand(config, sec, config.raw(sec, key), depth + 1)", "        return expand(config, section, config.raw(section, key), depth + 1)")]},
    {"id": "cycle", "kind": "missing-validation",
     "issue": "A configuration where x = ${y} and y = ${x} makes get() crash with RecursionError instead of raising ValueError.",
     "edits": [("confkit/interp.py", '    if depth > MAX_DEPTH:\n        raise ValueError("interpolation too deep (cycle?)")\n', "")]},
    {"id": "lookup-ml", "kind": "missing-step",
     "issue": "Two lookups fail with KeyError: get(cfg, 'a', 'retries') for a key defined before the first section, and get(cfg, 'app', 'dsn') for dsn = pg://${db.host}/x, which refers to another section.",
     "edits": [("confkit/model.py", '        if key in self.sections["default"]:\n            return self.sections["default"][key]\n', ""),
               ("confkit/interp.py", "        return expand(config, sec, config.raw(sec, key), depth + 1)", "        return expand(config, section, config.raw(section, key), depth + 1)")]},
]
