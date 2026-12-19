"""shipcalc: parcel shipping quotes with dimensional weight, zones, surcharges and cent rounding."""

NAME = "shipcalc"

FILES = {
"shipcalc/__init__.py": '''"""Shipping quotes for parcels."""
from .api import breakdown, quote, total_for
''',

"shipcalc/units.py": '''"""Unit conversion to kilograms and centimetres."""
KG = {"kg": 1.0, "g": 0.001, "lb": 0.45359237}
CM = {"cm": 1.0, "m": 100.0, "in": 2.54}


def to_kg(value, unit):
    if unit not in KG:
        raise ValueError(f"unknown weight unit {unit!r}")
    return value * KG[unit]


def to_cm(value, unit):
    if unit not in CM:
        raise ValueError(f"unknown length unit {unit!r}")
    return value * CM[unit]
''',

"shipcalc/parcel.py": '''"""A parcel with its actual and dimensional weight."""
import math

DIM_DIVISOR = 5000


class Parcel:
    def __init__(self, weight_kg, length, width, height):
        if weight_kg <= 0:
            raise ValueError("weight must be positive")
        if min(length, width, height) <= 0:
            raise ValueError("dimensions must be positive")
        self.weight_kg = weight_kg
        self.dims = (length, width, height)

    def volume(self):
        l, w, h = self.dims
        return l * w * h

    def dim_weight(self):
        return self.volume() / DIM_DIVISOR

    def billable_weight(self):
        """The larger of actual and dimensional weight, rounded up to the next half kilogram."""
        w = max(self.weight_kg, self.dim_weight())
        return math.ceil(w * 2) / 2
''',

"shipcalc/zones.py": '''"""Shipping zones from five-digit postal codes."""


def check_code(code):
    if len(code) != 5 or not code.isdigit():
        raise ValueError(f"invalid postal code {code!r}")
    return code


def zone(origin, dest):
    a, b = int(check_code(origin)[0]), int(check_code(dest)[0])
    diff = abs(a - b)
    if diff == 0:
        return 1
    if diff == 1:
        return 2
    return 3


def is_remote(code):
    return check_code(code).startswith("9")
''',

"shipcalc/rates.py": '''"""Base rates per zone."""
RATES = {1: (4.00, 1.20), 2: (6.00, 1.80), 3: (9.00, 2.50)}   # base fee, price per kg
MINIMUM = 5.00


def base_charge(zone, billable_kg):
    base, per_kg = RATES[zone]
    return max(MINIMUM, base + per_kg * billable_kg)
''',

"shipcalc/surcharges.py": '''"""Oversize, fuel and remote-area surcharges.  Fuel applies to base and oversize, not to the remote fee."""
OVERSIZE_SIDE = 120
OVERSIZE_FEE = 15.00
FUEL_RATE = 0.08
REMOTE_FEE = 5.00


def oversize(dims):
    return OVERSIZE_FEE if max(dims) > OVERSIZE_SIDE else 0.0


def apply(base, dims, remote):
    subtotal = base + oversize(dims)
    fuel = subtotal * FUEL_RATE
    total = subtotal + fuel
    if remote:
        total += REMOTE_FEE
    return {"base": base, "oversize": oversize(dims), "fuel": fuel, "remote": REMOTE_FEE if remote else 0.0,
            "total": total}
''',

"shipcalc/money.py": '''"""Rounding to cents."""
from decimal import ROUND_HALF_UP, Decimal


def cents(x):
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
''',

"shipcalc/api.py": '''"""Public API."""
from .money import cents
from .parcel import Parcel
from .rates import base_charge
from .surcharges import apply
from .units import to_cm, to_kg
from .zones import is_remote, zone


def _parcel(weight, weight_unit, dims, dim_unit):
    return Parcel(to_kg(weight, weight_unit), *(to_cm(d, dim_unit) for d in dims))


def breakdown(weight, weight_unit, dims, dim_unit, origin, dest):
    p = _parcel(weight, weight_unit, dims, dim_unit)
    z = zone(origin, dest)
    parts = apply(base_charge(z, p.billable_weight()), p.dims, is_remote(dest))
    out = {k: cents(v) for k, v in parts.items()}
    out["zone"], out["billable_kg"] = z, p.billable_weight()
    return out


def quote(weight, weight_unit, dims, dim_unit, origin, dest):
    return breakdown(weight, weight_unit, dims, dim_unit, origin, dest)["total"]


def total_for(shipments):
    return cents(sum(quote(*s) for s in shipments))
''',
}

_Q = "from shipcalc import quote, breakdown, total_for\n"


def _raises(call, exc="ValueError"):
    return _Q + f"try:\n    {call}\nexcept {exc}:\n    pass\nelse:\n    raise AssertionError({call!r})"


TESTS = [
    ("test_zone1", _Q + "assert quote(2, 'kg', (30, 20, 10), 'cm', '10001', '10002') == 6.91"),
    ("test_zone2", _Q + "assert quote(2, 'kg', (30, 20, 10), 'cm', '10001', '20001') == 10.37"),
    ("test_zone2_reverse", _Q + "assert quote(2, 'kg', (30, 20, 10), 'cm', '20001', '10001') == 10.37"),
    ("test_zone3", _Q + "assert quote(2, 'kg', (30, 20, 10), 'cm', '10001', '50001') == 15.12"),
    ("test_dim_weight", _Q + "assert quote(1, 'kg', (50, 40, 30), 'cm', '10001', '10002') == 19.87"),
    ("test_half_kg_steps", _Q + "assert quote(2.1, 'kg', (10, 10, 10), 'cm', '10001', '10002') == 7.56"),
    ("test_minimum", _Q + "assert quote(0.1, 'kg', (10, 10, 10), 'cm', '10001', '10002') == 5.4"),
    ("test_oversize", _Q + "assert quote(2, 'kg', (130, 10, 10), 'cm', '10001', '10002') == 24.41"),
    ("test_oversize_boundary", _Q + "assert quote(2, 'kg', (120, 10, 10), 'cm', '10001', '10002') == 7.56"),
    ("test_remote", _Q + "assert quote(2, 'kg', (30, 20, 10), 'cm', '10001', '90001') == 20.12"),
    ("test_breakdown", _Q + "assert breakdown(2, 'kg', (30, 20, 10), 'cm', '10001', '90001') == {'base': 14.0, 'oversize': 0.0, 'fuel': 1.12, 'remote': 5.0, 'total': 20.12, 'zone': 3, 'billable_kg': 2.0}"),
    ("test_units", "from shipcalc.units import to_kg, to_cm\nassert to_kg(500, 'g') == 0.5 and to_cm(2, 'm') == 200"),
    ("test_pounds_inches", "from shipcalc.units import to_kg, to_cm\nassert abs(to_kg(10, 'lb') - 4.5359237) < 1e-9\nassert abs(to_cm(10, 'in') - 25.4) < 1e-9"),
    ("test_quote_inches", _Q + "assert quote(2, 'kg', (20, 16, 12), 'in', '10001', '10002') == 21.17"),
    ("test_invalid_postal", _raises("quote(2, 'kg', (30, 20, 10), 'cm', '1000A', '10001')")),
    ("test_short_postal", _raises("quote(2, 'kg', (30, 20, 10), 'cm', '123', '10001')")),
    ("test_zero_weight", _raises("quote(0, 'kg', (30, 20, 10), 'cm', '10001', '10002')")),
    ("test_negative_dims", _raises("quote(2, 'kg', (30, -20, 10), 'cm', '10001', '10002')")),
    ("test_unknown_unit", "from shipcalc.units import to_kg\ntry:\n    to_kg(1, 'oz')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('unknown unit accepted')"),
    ("test_total_for", _Q + "assert total_for([(2, 'kg', (30, 20, 10), 'cm', '10001', '10002'), (2, 'kg', (30, 20, 10), 'cm', '10001', '20001')]) == 17.28"),
    ("test_cents", "from shipcalc.money import cents\nassert cents(2.675) == 2.68 and cents(1.004) == 1.0"),
    ("test_zones", "from shipcalc.zones import zone, is_remote\nassert zone('20001', '10001') == 2 and zone('10001', '30001') == 3\nassert is_remote('90210') and not is_remote('19000')"),
]

PUBLIC = ["test_zone1", "test_units", "test_cents", "test_unknown_unit"]

FAULTS = [
    {"id": "dim-divisor", "kind": "wrong-constant",
     "issue": "quote(1, 'kg', (50, 40, 30), 'cm', '10001', '10002') returns 17.28, but the carrier bills this box at its dimensional weight of 12 kg, which costs 19.87.",
     "edits": [("shipcalc/parcel.py", "DIM_DIVISOR = 5000", "DIM_DIVISOR = 6000")]},
    {"id": "billable-min", "kind": "wrong-call",
     "issue": "quote bills small heavy parcels by their volume: 2 kg in a 30x20x10 cm box costs 6.26 instead of 6.91.",
     "edits": [("shipcalc/parcel.py", "        w = max(self.weight_kg, self.dim_weight())", "        w = min(self.weight_kg, self.dim_weight())")]},
    {"id": "half-kg-round", "kind": "wrong-call",
     "issue": "quote(2.1, 'kg', (10, 10, 10), 'cm', '10001', '10002') returns 6.91; weight is billed in steps of half a kilogram rounded up, so 2.1 kg is billed as 2.5 kg and costs 7.56.",
     "edits": [("shipcalc/parcel.py", "        return math.ceil(w * 2) / 2", "        return round(w * 2) / 2")]},
    {"id": "oversize-boundary", "kind": "boundary",
     "issue": "quote charges the oversize fee for a parcel whose longest side is exactly 120 cm; only sides longer than 120 cm are oversize.",
     "edits": [("shipcalc/surcharges.py", "max(dims) > OVERSIZE_SIDE", "max(dims) >= OVERSIZE_SIDE")]},
    {"id": "fuel-on-remote", "kind": "wrong-order",
     "issue": "quote applies the fuel surcharge to the remote-area fee: 2 kg from '10001' to '90001' costs 20.52 instead of 20.12.",
     "edits": [("shipcalc/surcharges.py", "    fuel = subtotal * FUEL_RATE\n    total = subtotal + fuel\n    if remote:\n        total += REMOTE_FEE\n",
                "    if remote:\n        subtotal += REMOTE_FEE\n    fuel = subtotal * FUEL_RATE\n    total = subtotal + fuel\n")]},
    {"id": "minimum-charge", "kind": "missing-check",
     "issue": "Very light parcels are quoted below the minimum charge: quote(0.1, 'kg', (10, 10, 10), 'cm', '10001', '10002') returns 4.97 instead of 5.40.",
     "edits": [("shipcalc/rates.py", "    return max(MINIMUM, base + per_kg * billable_kg)", "    return base + per_kg * billable_kg")]},
    {"id": "zone-direction", "kind": "wrong-condition",
     "issue": "quote from '10001' to '20001' uses the zone-3 price 15.12 instead of the zone-2 price 10.37, while the opposite direction is priced correctly; the zone must not depend on the direction.",
     "edits": [("shipcalc/zones.py", "    if diff == 1:", "    if a - b == 1:")]},
    {"id": "postal-digits", "kind": "missing-validation",
     "issue": "quote accepts the postal code '1000A' instead of raising ValueError.",
     "edits": [("shipcalc/zones.py", "    if len(code) != 5 or not code.isdigit():", "    if len(code) != 5:")]},
    {"id": "remote-prefix", "kind": "wrong-constant",
     "issue": "Shipments to '90001' are not charged the remote-area fee by quote; postal codes starting with 9 are remote.",
     "edits": [("shipcalc/zones.py", "    return check_code(code).startswith(\"9\")", "    return check_code(code).startswith(\"0\")")]},
    {"id": "pound-factor", "kind": "wrong-constant",
     "issue": "Pounds are converted with a rounded factor: to_kg(10, 'lb') gives 4.536 instead of 4.5359237.",
     "edits": [("shipcalc/units.py", "\"lb\": 0.45359237", "\"lb\": 0.4536")]},
    {"id": "inch-factor", "kind": "wrong-constant",
     "issue": "quote(2, 'kg', (20, 16, 12), 'in', '10001', '10002') returns 19.87 instead of 21.17; dimensions in inches are converted with the wrong factor.",
     "edits": [("shipcalc/units.py", "\"in\": 2.54", "\"in\": 2.5")]},
    {"id": "cents-float", "kind": "wrong-call",
     "issue": "cents(2.675) returns 2.67; amounts are rounded half up to the cent.",
     "edits": [("shipcalc/money.py", "Decimal(str(x)).quantize", "Decimal(x).quantize")]},
    {"id": "total-skips-first", "kind": "off-by-one",
     "issue": "total_for ignores the first shipment of the list.",
     "edits": [("shipcalc/api.py", "sum(quote(*s) for s in shipments)", "sum(quote(*s) for s in shipments[1:])")]},
    {"id": "negative-dims", "kind": "missing-validation",
     "issue": "quote(2, 'kg', (30, -20, 10), 'cm', '10001', '10002') returns a price; negative dimensions should raise ValueError.",
     "edits": [("shipcalc/parcel.py", "        if min(length, width, height) <= 0:\n            raise ValueError(\"dimensions must be positive\")\n", "")]},
    {"id": "zero-weight", "kind": "boundary",
     "issue": "quote(0, 'kg', (30, 20, 10), 'cm', '10001', '10002') returns the minimum charge instead of rejecting a parcel without weight.",
     "edits": [("shipcalc/parcel.py", "        if weight_kg <= 0:", "        if weight_kg < 0:")]},
    {"id": "neighbour-zone-ml", "kind": "wrong-constant",
     "issue": "Two pricing errors between neighbouring zones: quote from '10001' to '20001' uses the zone-3 price, and quote from '20001' to '10001' charges 1.08 per kilogram instead of 1.80 (8.69 instead of 10.37 for 2 kg).",
     "edits": [("shipcalc/zones.py", "    if diff == 1:", "    if a - b == 1:"),
               ("shipcalc/rates.py", "2: (6.00, 1.80)", "2: (6.00, 1.08)")]},
]
