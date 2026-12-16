"""inventory: catalogue, stock levels, pricing rules and orders."""

NAME = "inventory"

FILES = {
"inventory/__init__.py": '''"""Order processing for a small shop."""
from .api import place_order, order_total, restock, available, low_stock_report
''',

"inventory/catalog.py": '''"""Product catalogue."""

PRODUCTS = {
    "pen": {"price": 150, "category": "office"},
    "notebook": {"price": 400, "category": "office"},
    "mug": {"price": 900, "category": "kitchen"},
    "kettle": {"price": 3500, "category": "kitchen"},
    "lamp": {"price": 2500, "category": "home"},
}


def lookup(sku):
    key = sku.strip().lower()
    if key not in PRODUCTS:
        raise KeyError(f"unknown product {sku!r}")
    return PRODUCTS[key]


def unit_price(sku):
    return lookup(sku)["price"]


def category(sku):
    return lookup(sku)["category"]
''',

"inventory/stock.py": '''"""Stock levels with reservations."""


class Stock:
    def __init__(self, levels=None):
        self.levels = dict(levels or {})

    def available(self, sku):
        return self.levels.get(sku, 0)

    def reserve(self, sku, qty):
        if qty <= 0:
            raise ValueError("quantity must be positive")
        if self.available(sku) < qty:
            raise ValueError(f"insufficient stock for {sku}")
        self.levels[sku] = self.available(sku) - qty

    def add(self, sku, qty):
        if qty <= 0:
            raise ValueError("quantity must be positive")
        self.levels[sku] = self.available(sku) + qty

    def low(self, threshold):
        return sorted(s for s, q in self.levels.items() if q <= threshold)
''',

"inventory/pricing.py": '''"""Discounts and tax (all amounts in cents)."""

TAX_RATE = {"office": 0.05, "kitchen": 0.10, "home": 0.10}
BULK_THRESHOLD = 10        # units of one product
BULK_DISCOUNT = 0.10


def line_price(unit, qty):
    total = unit * qty
    if qty >= BULK_THRESHOLD:
        total = total - round(total * BULK_DISCOUNT)
    return total


def tax(amount, category):
    return round(amount * TAX_RATE[category])


def coupon(amount, code):
    """SAVE5 takes 5.00 off orders of at least 20.00; never below zero."""
    if code == "SAVE5" and amount >= 2000:
        return max(0, amount - 500)
    return amount
''',

"inventory/orders.py": '''"""Order lines and totals."""
from .catalog import category, unit_price
from .pricing import coupon, line_price, tax


class Order:
    def __init__(self):
        self.lines = []

    def add(self, sku, qty):
        for i, (s, q) in enumerate(self.lines):
            if s == sku:
                self.lines[i] = (s, q + qty)
                return
        self.lines.append((sku, qty))

    def subtotal(self):
        return sum(line_price(unit_price(s), q) for s, q in self.lines)

    def tax(self):
        return sum(tax(line_price(unit_price(s), q), category(s)) for s, q in self.lines)

    def total(self, code=None):
        return coupon(self.subtotal(), code) + self.tax()
''',

"inventory/api.py": '''"""Public API."""
from .orders import Order
from .stock import Stock


def place_order(stock, items):
    """Reserve every item or none of them; returns the order."""
    order = Order()
    reserved = []
    try:
        for sku, qty in items:
            stock.reserve(sku, qty)
            reserved.append((sku, qty))
            order.add(sku, qty)
    except ValueError:
        for sku, qty in reserved:
            stock.add(sku, qty)
        raise
    return order


def order_total(items, code=None):
    order = Order()
    for sku, qty in items:
        order.add(sku, qty)
    return order.total(code)


def restock(stock, sku, qty):
    stock.add(sku, qty)
    return stock.available(sku)


def available(stock, sku):
    return stock.available(sku)


def low_stock_report(stock, threshold=2):
    return stock.low(threshold)
''',
}

TESTS = [
    ("test_total_simple", "from inventory.api import order_total\nassert order_total([('pen', 2)]) == 300 + 15"),
    ("test_total_two_lines", "from inventory.api import order_total\nassert order_total([('pen', 1), ('mug', 1)]) == 150 + 900 + 8 + 90"),
    ("test_total_bulk", "from inventory.api import order_total\nassert order_total([('pen', 10)]) == 1350 + 68"),
    ("test_total_bulk_edge", "from inventory.api import order_total\nassert order_total([('pen', 9)]) == 1350 + 68"),
    ("test_merge_lines", "from inventory.orders import Order\no = Order()\no.add('pen', 4)\no.add('pen', 6)\nassert o.lines == [('pen', 10)]"),
    ("test_coupon", "from inventory.api import order_total\nassert order_total([('notebook', 5)], 'SAVE5') == 1500 + 100"),
    ("test_coupon_small", "from inventory.api import order_total\nassert order_total([('pen', 1)], 'SAVE5') == 150 + 8"),
    ("test_coupon_edge", "from inventory.pricing import coupon\nassert coupon(2000, 'SAVE5') == 1500 and coupon(1999, 'SAVE5') == 1999"),
    ("test_sku_case", "from inventory.api import order_total\nassert order_total([(' Mug', 1)]) == 990"),
    ("test_unknown_sku", "from inventory.api import order_total\ntry:\n    order_total([('chair', 1)])\nexcept KeyError:\n    pass\nelse:\n    raise AssertionError('unknown product accepted')"),
    ("test_reserve", "from inventory.api import place_order, available\nfrom inventory.stock import Stock\ns = Stock({'pen': 5})\nplace_order(s, [('pen', 3)])\nassert available(s, 'pen') == 2"),
    ("test_reserve_all_or_nothing", "from inventory.api import place_order, available\nfrom inventory.stock import Stock\ns = Stock({'pen': 5, 'mug': 1})\ntry:\n    place_order(s, [('pen', 3), ('mug', 2)])\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('oversold')\nassert available(s, 'pen') == 5 and available(s, 'mug') == 1"),
    ("test_reserve_exact", "from inventory.api import place_order, available\nfrom inventory.stock import Stock\ns = Stock({'lamp': 2})\nplace_order(s, [('lamp', 2)])\nassert available(s, 'lamp') == 0"),
    ("test_reserve_zero", "from inventory.stock import Stock\ntry:\n    Stock({'pen': 1}).reserve('pen', 0)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('zero reservation accepted')"),
    ("test_restock", "from inventory.api import restock\nfrom inventory.stock import Stock\nassert restock(Stock({'pen': 1}), 'pen', 4) == 5"),
    ("test_restock_negative", "from inventory.api import restock\nfrom inventory.stock import Stock\ntry:\n    restock(Stock(), 'pen', -3)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative restock accepted')"),
    ("test_low", "from inventory.api import low_stock_report\nfrom inventory.stock import Stock\nassert low_stock_report(Stock({'pen': 2, 'mug': 3, 'lamp': 0})) == ['lamp', 'pen']"),
    ("test_tax_kitchen", "from inventory.pricing import tax\nassert tax(1000, 'kitchen') == 100 and tax(1000, 'office') == 50"),
    ("test_category", "from inventory.catalog import category\nassert category('kettle') == 'kitchen'"),
]

PUBLIC = ["test_total_simple", "test_merge_lines", "test_restock", "test_category", "test_unknown_sku"]

FAULTS = [
    {"id": "bulk-edge", "kind": "off-by-one",
     "issue": "order_total([('pen', 10)]) does not apply the bulk discount; ordering exactly ten units should already be discounted.",
     "edits": [("inventory/pricing.py", "    if qty >= BULK_THRESHOLD:", "    if qty > BULK_THRESHOLD:")]},
    {"id": "merge", "kind": "state-update",
     "issue": "order_total([('pen', 4), ('pen', 6)]) is not discounted although it is ten pens in total; repeated products are not merged into one order line.",
     "edits": [("inventory/orders.py", "                self.lines[i] = (s, q + qty)\n                return\n", "                pass\n")]},
    {"id": "coupon-floor", "kind": "boundary",
     "issue": "order_total([('notebook', 5)], 'SAVE5') ignores the SAVE5 coupon even though the order is exactly 20.00 before tax.",
     "edits": [("inventory/pricing.py", "    if code == \"SAVE5\" and amount >= 2000:", "    if code == \"SAVE5\" and amount > 2000:")]},
    {"id": "sku-case", "kind": "input-handling",
     "issue": "order_total([(' Mug', 1)]) raises KeyError 'unknown product'; product codes should be case-insensitive and ignore surrounding spaces.",
     "edits": [("inventory/catalog.py", "    key = sku.strip().lower()", "    key = sku")]},
    {"id": "rollback", "kind": "error-handling",
     "issue": "When place_order fails because one item is out of stock, the stock of the other items in the order stays reserved; the whole order should be rolled back.",
     "edits": [("inventory/api.py", "        for sku, qty in reserved:\n            stock.add(sku, qty)\n", "")]},
    {"id": "exact-stock", "kind": "off-by-one",
     "issue": "place_order(stock, [('lamp', 2)]) fails with 'insufficient stock' when exactly two lamps are available.",
     "edits": [("inventory/stock.py", "        if self.available(sku) < qty:", "        if self.available(sku) <= qty:")]},
    {"id": "tax-category", "kind": "wrong-constant",
     "issue": "order_total([('pen', 1), ('mug', 1)]) charges 10% tax on the pen; office supplies are taxed at 5%.",
     "edits": [("inventory/pricing.py", 'TAX_RATE = {"office": 0.05,', 'TAX_RATE = {"office": 0.10,')]},
    {"id": "low-threshold", "kind": "off-by-one",
     "issue": "low_stock_report(stock) omits products that have exactly two units left; items at the threshold should be reported.",
     "edits": [("inventory/stock.py", "        return sorted(s for s, q in self.levels.items() if q <= threshold)", "        return sorted(s for s, q in self.levels.items() if q < threshold)")]},
    {"id": "qty-check-ml", "kind": "missing-validation",
     "issue": "restock(stock, 'pen', -3) silently lowers the stock level; non-positive quantities must be rejected with ValueError, for reservations as well as restocking.",
     "edits": [("inventory/stock.py", '        if qty <= 0:\n            raise ValueError("quantity must be positive")\n        if self.available(sku) < qty:', '        if self.available(sku) < qty:'),
               ("inventory/stock.py", '        if qty <= 0:\n            raise ValueError("quantity must be positive")\n        self.levels[sku] = self.available(sku) + qty', '        self.levels[sku] = self.available(sku) + qty')]},
    {"id": "tax-line-ml", "kind": "consistency",
     "issue": "For bulk orders the tax is computed on the undiscounted price: order_total([('pen', 10)]) charges tax on 15.00 instead of the discounted 13.50.",
     "edits": [("inventory/orders.py", "        return sum(tax(line_price(unit_price(s), q), category(s)) for s, q in self.lines)",
                "        return sum(tax(unit_price(s) * q, category(s)) for s, q in self.lines)")]},
]
