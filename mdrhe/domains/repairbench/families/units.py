"""units: unit registry, conversions, temperature and quantity parsing."""

NAME = "units"

FILES = {
"units/__init__.py": '''"""Unit conversion."""
from .api import convert, parse_quantity, to_celsius, normalize_quantity
''',

"units/registry.py": '''"""Linear units expressed as factors of an SI base unit."""

LENGTH = {"m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001, "in": 0.0254, "ft": 0.3048, "mi": 1609.344}
MASS = {"kg": 1.0, "g": 0.001, "lb": 0.45359237, "oz": 0.028349523125}
TIME = {"s": 1.0, "min": 60.0, "h": 3600.0, "day": 86400.0}

ALIASES = {"meter": "m", "meters": "m", "kilometer": "km", "kilometers": "km", "inch": "in",
           "inches": "in", "foot": "ft", "feet": "ft", "mile": "mi", "miles": "mi", "gram": "g",
           "grams": "g", "pound": "lb", "pounds": "lb", "hour": "h", "hours": "h", "minute": "min",
           "minutes": "min", "second": "s", "seconds": "s"}

DIMENSIONS = {"length": LENGTH, "mass": MASS, "time": TIME}


def canonical(unit):
    u = unit.strip()
    return ALIASES.get(u.lower(), u)


def dimension_of(unit):
    u = canonical(unit)
    for name, table in DIMENSIONS.items():
        if u in table:
            return name
    raise KeyError(f"unknown unit {unit!r}")


def factor(unit):
    u = canonical(unit)
    return DIMENSIONS[dimension_of(u)][u]
''',

"units/convert.py": '''"""Linear conversion."""
from .registry import dimension_of, factor


def convert_value(value, source, target):
    if dimension_of(source) != dimension_of(target):
        raise ValueError(f"cannot convert {source} to {target}")
    return value * factor(source) / factor(target)
''',

"units/temperature.py": '''"""Affine temperature scales."""

SCALES = ("C", "F", "K")


def to_kelvin(value, scale):
    if scale == "C":
        k = value + 273.15
    elif scale == "F":
        k = (value - 32) * 5 / 9 + 273.15
    elif scale == "K":
        k = value
    else:
        raise KeyError(scale)
    if k < 0:
        raise ValueError("below absolute zero")
    return k


def from_kelvin(k, scale):
    if scale == "C":
        return k - 273.15
    if scale == "F":
        return (k - 273.15) * 9 / 5 + 32
    if scale == "K":
        return k
    raise KeyError(scale)
''',

"units/parse.py": '''"""Parsing quantities such as '3.5 km' or '10kg'."""
import re

QUANTITY = re.compile(r"^\\s*(-?\\d+(?:\\.\\d+)?)\\s*([A-Za-z]+)\\s*$")


def parse(text):
    m = QUANTITY.match(text)
    if not m:
        raise ValueError(f"cannot parse quantity {text!r}")
    return float(m.group(1)), m.group(2)
''',

"units/api.py": '''"""Public API."""
from .convert import convert_value
from .parse import parse
from .registry import canonical
from .temperature import from_kelvin, to_kelvin


def convert(value, source, target, digits=6):
    return round(convert_value(value, source, target), digits)


def parse_quantity(text):
    value, unit = parse(text)
    return value, canonical(unit)


def to_celsius(value, scale):
    return round(from_kelvin(to_kelvin(value, scale), "C"), 6)


def normalize_quantity(text, target):
    value, unit = parse_quantity(text)
    return convert(value, unit, target)
''',
}

TESTS = [
    ("test_km_m", "from units.api import convert\nassert convert(3, 'km', 'm') == 3000"),
    ("test_m_km", "from units.api import convert\nassert convert(500, 'm', 'km') == 0.5"),
    ("test_mile", "from units.api import convert\nassert convert(1, 'mi', 'km') == 1.609344"),
    ("test_feet_alias", "from units.api import convert\nassert convert(3, 'feet', 'in') == 36"),
    ("test_alias_case", "from units.api import convert\nassert convert(2, 'Hours', 'min') == 120"),
    ("test_mass", "from units.api import convert\nassert convert(1, 'lb', 'g') == 453.59237"),
    ("test_oz", "from units.api import convert\nassert convert(16, 'oz', 'lb') == 1.0"),
    ("test_dim_mismatch", "from units.api import convert\ntry:\n    convert(1, 'kg', 'm')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('mass converted to length')"),
    ("test_unknown", "from units.api import convert\ntry:\n    convert(1, 'parsec', 'm')\nexcept KeyError:\n    pass\nelse:\n    raise AssertionError('unknown unit accepted')"),
    ("test_c_f", "from units.api import to_celsius\nassert to_celsius(212, 'F') == 100"),
    ("test_c_k", "from units.api import to_celsius\nassert to_celsius(0, 'K') == -273.15"),
    ("test_f_neg40", "from units.api import to_celsius\nassert to_celsius(-40, 'F') == -40"),
    ("test_abs_zero", "from units.api import to_celsius\ntry:\n    to_celsius(-300, 'C')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('below absolute zero accepted')"),
    ("test_parse", "from units.api import parse_quantity\nassert parse_quantity('3.5 km') == (3.5, 'km')"),
    ("test_parse_nospace", "from units.api import parse_quantity\nassert parse_quantity('10kg') == (10.0, 'kg')"),
    ("test_parse_negative", "from units.api import parse_quantity\nassert parse_quantity('-2 m') == (-2.0, 'm')"),
    ("test_parse_alias", "from units.api import parse_quantity\nassert parse_quantity('12 inches') == (12.0, 'in')"),
    ("test_normalize", "from units.api import normalize_quantity\nassert normalize_quantity('90 minutes', 'h') == 1.5"),
    ("test_seconds", "from units.api import convert\nassert convert(1, 'day', 's') == 86400"),
]

PUBLIC = ["test_km_m", "test_mass", "test_parse", "test_seconds"]

FAULTS = [
    {"id": "inverse", "kind": "wrong-operator",
     "issue": "convert(500, 'm', 'km') returns 500000.0 instead of 0.5.",
     "edits": [("units/convert.py", "    return value * factor(source) / factor(target)", "    return value * factor(target) / factor(source)")]},
    {"id": "mile", "kind": "wrong-constant",
     "issue": "convert(1, 'mi', 'km') returns 1.609 but a statute mile is exactly 1.609344 km.",
     "edits": [("units/registry.py", '"mi": 1609.344}', '"mi": 1609.0}')]},
    {"id": "alias-case", "kind": "input-handling",
     "issue": "convert(2, 'Hours', 'min') raises KeyError: unknown unit 'Hours'. Unit names should be case-insensitive.",
     "edits": [("units/registry.py", "    return ALIASES.get(u.lower(), u)", "    return ALIASES.get(u, u)")]},
    {"id": "dimension", "kind": "missing-validation",
     "issue": "convert(1, 'kg', 'm') returns 1.0 instead of raising ValueError; mass cannot be converted to length.",
     "edits": [("units/convert.py", '    if dimension_of(source) != dimension_of(target):\n        raise ValueError(f"cannot convert {source} to {target}")\n', "")]},
    {"id": "fahrenheit", "kind": "wrong-formula",
     "issue": "to_celsius(212, 'F') returns 117.77 instead of 100.",
     "edits": [("units/temperature.py", "        k = (value - 32) * 5 / 9 + 273.15", "        k = value * 5 / 9 + 273.15")]},
    {"id": "abs-zero", "kind": "missing-validation",
     "issue": "to_celsius(-300, 'C') returns -300.0; temperatures below absolute zero should raise ValueError.",
     "edits": [("units/temperature.py", '    if k < 0:\n        raise ValueError("below absolute zero")\n', "")]},
    {"id": "parse-nospace", "kind": "regex",
     "issue": "parse_quantity('10kg') raises 'cannot parse quantity'; the space between number and unit should be optional.",
     "edits": [("units/parse.py", 'QUANTITY = re.compile(r"^\\s*(-?\\d+(?:\\.\\d+)?)\\s*([A-Za-z]+)\\s*$")', 'QUANTITY = re.compile(r"^\\s*(-?\\d+(?:\\.\\d+)?)\\s+([A-Za-z]+)\\s*$")')]},
    {"id": "parse-negative", "kind": "regex",
     "issue": "parse_quantity('-2 m') raises ValueError; negative quantities are valid.",
     "edits": [("units/parse.py", 'QUANTITY = re.compile(r"^\\s*(-?\\d+(?:\\.\\d+)?)', 'QUANTITY = re.compile(r"^\\s*(\\d+(?:\\.\\d+)?)')]},
    {"id": "kelvin-c", "kind": "wrong-constant",
     "issue": "to_celsius(0, 'K') returns -273.0 instead of -273.15.",
     "edits": [("units/temperature.py", "    if scale == \"C\":\n        return k - 273.15", "    if scale == \"C\":\n        return k - 273")]},
    {"id": "alias-ml", "kind": "copy-paste",
     "issue": "parse_quantity('12 inches') returns (12.0, 'inches') and normalize_quantity('90 minutes', 'h') raises KeyError; unit aliases are not resolved and some are missing.",
     "edits": [("units/api.py", "    return value, canonical(unit)", "    return value, unit"),
               ("units/registry.py", ' "minute": "min",\n           "minutes": "min",', ' "minute": "min",\n          ')]},
]
