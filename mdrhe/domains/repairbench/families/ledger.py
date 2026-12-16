"""ledger: money arithmetic, currency conversion and double-entry bookkeeping."""

NAME = "ledger"

FILES = {
"ledger/__init__.py": '''"""Small double-entry bookkeeping library."""
from .api import transfer, balance_of, split_bill, convert_amount, with_tax
''',

"ledger/money.py": '''"""Money values stored as integer cents."""


def parse_amount(text):
    """Parse '12.34' (or '12.3', '12') into integer cents."""
    text = text.strip()
    negative = text.startswith("-")
    if negative:
        text = text[1:]
    whole, _, frac = text.partition(".")
    if len(frac) > 2 or not whole.isdigit() or (frac and not frac.isdigit()):
        raise ValueError(f"invalid amount {text!r}")
    cents = int(whole) * 100 + int(frac.ljust(2, "0") or 0)
    return -cents if negative else cents


def round_half_up(x):
    return int(x + 0.5) if x >= 0 else -int(-x + 0.5)


class Money:
    def __init__(self, cents, currency="USD"):
        self.cents = int(cents)
        self.currency = currency

    @classmethod
    def parse(cls, text, currency="USD"):
        return cls(parse_amount(text), currency)

    def _check(self, other):
        if self.currency != other.currency:
            raise ValueError(f"currency mismatch: {self.currency} vs {other.currency}")

    def __add__(self, other):
        self._check(other)
        return Money(self.cents + other.cents, self.currency)

    def __sub__(self, other):
        self._check(other)
        return Money(self.cents - other.cents, self.currency)

    def __neg__(self):
        return Money(-self.cents, self.currency)

    def __eq__(self, other):
        return self.cents == other.cents and self.currency == other.currency

    def mul(self, factor):
        return Money(round_half_up(self.cents * factor), self.currency)

    def split(self, n):
        """Split into n parts that differ by at most one cent and sum to the original."""
        if n <= 0:
            raise ValueError("cannot split into zero parts")
        base, rem = divmod(self.cents, n)
        return [Money(base + (1 if i < rem else 0), self.currency) for i in range(n)]

    def amount(self):
        sign = "-" if self.cents < 0 else ""
        c = abs(self.cents)
        return f"{sign}{c // 100}.{c % 100:02d}"

    def __str__(self):
        return f"{self.currency} {self.amount()}"

    __repr__ = __str__
''',

"ledger/fx.py": '''"""Currency conversion through USD."""
from .money import Money, round_half_up

# value of one unit of each currency in USD
USD_VALUE = {"USD": 1.0, "EUR": 1.10, "CAD": 0.75, "GBP": 1.25, "JPY": 0.0070}


def convert(money, target):
    if money.currency == target:
        return Money(money.cents, target)
    if target not in USD_VALUE or money.currency not in USD_VALUE:
        raise KeyError(f"unknown currency {target}")
    usd = money.cents * USD_VALUE[money.currency]
    return Money(round_half_up(usd / USD_VALUE[target]), target)
''',

"ledger/book.py": '''"""Double-entry ledger."""
from .money import Money


def _norm(account):
    return account.strip().lower()


class Ledger:
    def __init__(self, currency="USD"):
        self.currency = currency
        self.entries = []          # (account, Money) pairs; debits positive, credits negative

    def post(self, debit, credit, amount):
        if amount.cents <= 0:
            raise ValueError("posted amounts must be positive")
        self.entries.append((_norm(debit), amount))
        self.entries.append((_norm(credit), -amount))

    def balance(self, account):
        total = Money(0, self.currency)
        for acct, m in self.entries:
            if acct == _norm(account):
                total = total + m
        return total

    def accounts(self):
        return sorted({a for a, _ in self.entries})

    def trial_balance(self):
        return sum(m.cents for _, m in self.entries)
''',

"ledger/report.py": '''"""Reporting helpers."""


def _norm(account):
    return account.strip().lower()


def summarize(ledger):
    out = {}
    for acct, m in ledger.entries:
        out[_norm(acct)] = out.get(_norm(acct), 0) + m.cents
    return out


def top_accounts(ledger, n=3):
    """Accounts with the largest positive balances, largest first."""
    totals = summarize(ledger)
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    return [a for a, _ in ranked[:n]]
''',

"ledger/api.py": '''"""Public API working on decimal strings."""
from .book import Ledger
from .fx import convert
from .money import Money


def transfer(book, src, dst, text_amount):
    amount = Money.parse(text_amount, book.currency)
    if amount.cents <= 0:
        raise ValueError("transfer amount must be positive")
    book.post(dst, src, amount)
    return book


def balance_of(book, account):
    return str(book.balance(account))


def split_bill(text_amount, n, currency="USD"):
    return [m.amount() for m in Money.parse(text_amount, currency).split(n)]


def convert_amount(text_amount, source, target):
    return str(convert(Money.parse(text_amount, source), target))


def with_tax(text_amount, rate, currency="USD"):
    m = Money.parse(text_amount, currency)
    return (m + m.mul(rate)).amount()
''',
}

TESTS = [
    ("test_parse", "from ledger.money import parse_amount\nassert parse_amount('12.34') == 1234 and parse_amount('12.5') == 1250 and parse_amount('7') == 700"),
    ("test_parse_negative", "from ledger.money import parse_amount\nassert parse_amount('-0.05') == -5"),
    ("test_split_even", "from ledger.api import split_bill\nassert split_bill('9.00', 3) == ['3.00', '3.00', '3.00']"),
    ("test_split_rem", "from ledger.api import split_bill\nparts = split_bill('10.00', 3)\nassert parts == ['3.34', '3.33', '3.33'], parts"),
    ("test_split_zero", "from ledger.api import split_bill\ntry:\n    split_bill('10.00', 0)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('split into 0 parts accepted')"),
    ("test_split_half", "from ledger.api import split_bill\nassert split_bill('0.5', 2) == ['0.25', '0.25']"),
    ("test_tax", "from ledger.api import with_tax\nassert with_tax('10.00', 0.075) == '10.75'"),
    ("test_tax_round", "from ledger.api import with_tax\nassert with_tax('0.10', 0.05) == '0.11'"),
    ("test_convert", "from ledger.api import convert_amount\nassert convert_amount('10.00', 'EUR', 'USD') == 'USD 11.00'"),
    ("test_convert_back", "from ledger.api import convert_amount\nassert convert_amount('11.00', 'USD', 'EUR') == 'EUR 10.00'"),
    ("test_convert_same", "from ledger.api import convert_amount\nassert convert_amount('3.21', 'CAD', 'CAD') == 'CAD 3.21'"),
    ("test_transfer", "from ledger.api import transfer, balance_of\nfrom ledger.book import Ledger\nb = Ledger()\ntransfer(b, 'cash', 'rent', '100.00')\nassert balance_of(b, 'rent') == 'USD 100.00' and balance_of(b, 'cash') == 'USD -100.00'"),
    ("test_trial_balance", "from ledger.api import transfer\nfrom ledger.book import Ledger\nb = Ledger()\ntransfer(b, 'cash', 'rent', '10.00')\ntransfer(b, 'bank', 'cash', '2.50')\nassert b.trial_balance() == 0"),
    ("test_negative_str", "from ledger.money import Money\nassert str(Money(-150)) == 'USD -1.50' and str(Money(-5)) == 'USD -0.05'"),
    ("test_mismatch_add", "from ledger.money import Money\ntry:\n    Money(1, 'USD') + Money(1, 'EUR')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('mixed currencies added')"),
    ("test_mismatch_sub", "from ledger.money import Money\ntry:\n    Money(1, 'USD') - Money(1, 'EUR')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('mixed currencies subtracted')"),
    ("test_account_names", "from ledger.api import transfer, balance_of\nfrom ledger.book import Ledger\nb = Ledger()\ntransfer(b, 'Cash ', 'Rent', '5.00')\nassert balance_of(b, ' cash') == 'USD -5.00'"),
    ("test_summary_names", "from ledger.api import transfer\nfrom ledger.book import Ledger\nfrom ledger.report import summarize\nb = Ledger()\nb.entries.append(('Rent ', __import__('ledger.money', fromlist=['Money']).Money(500)))\nassert summarize(b) == {'rent': 500}"),
    ("test_top", "from ledger.api import transfer\nfrom ledger.book import Ledger\nfrom ledger.report import top_accounts\nb = Ledger()\ntransfer(b, 'cash', 'rent', '50.00')\ntransfer(b, 'cash', 'food', '20.00')\ntransfer(b, 'cash', 'fun', '30.00')\nassert top_accounts(b, 2) == ['rent', 'fun']"),
    ("test_transfer_negative", "from ledger.api import transfer\nfrom ledger.book import Ledger\ntry:\n    transfer(Ledger(), 'a', 'b', '-5.00')\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative transfer accepted')"),
    ("test_post_negative", "from ledger.book import Ledger\nfrom ledger.money import Money\ntry:\n    Ledger().post('a', 'b', Money(-1))\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative posting accepted')"),
    ("test_accounts", "from ledger.api import transfer\nfrom ledger.book import Ledger\nb = Ledger()\ntransfer(b, 'x', 'y', '1.00')\nassert b.accounts() == ['x', 'y']"),
]

PUBLIC = ["test_split_even", "test_convert_same", "test_accounts", "test_parse_negative", "test_tax"]

FAULTS = [
    {"id": "frac-pad", "kind": "parsing",
     "issue": "split_bill('0.5', 2) returns ['0.03', '0.02']; amounts with a single decimal digit are parsed as cents instead of tenths.",
     "edits": [("ledger/money.py", 'int(frac.ljust(2, "0") or 0)', 'int(frac or 0)')]},
    {"id": "split-rem", "kind": "arithmetic",
     "issue": "split_bill('10.00', 3) returns ['3.33', '3.33', '3.33'] and loses a cent; the parts should add up to 10.00.",
     "edits": [("ledger/money.py", "Money(base + (1 if i < rem else 0), self.currency)", "Money(base, self.currency)")]},
    {"id": "tax-round", "kind": "rounding",
     "issue": "with_tax('0.10', 0.05) returns '0.10'; tax of half a cent should round up to '0.11'.",
     "edits": [("ledger/money.py", "        return Money(round_half_up(self.cents * factor), self.currency)", "        return Money(int(self.cents * factor), self.currency)")]},
    {"id": "fx-direction", "kind": "wrong-operator",
     "issue": "convert_amount('10.00', 'EUR', 'USD') returns 'USD 9.09'; ten euros should be 'USD 11.00'.",
     "edits": [("ledger/fx.py", "    usd = money.cents * USD_VALUE[money.currency]", "    usd = money.cents / USD_VALUE[money.currency]")]},
    {"id": "post-sign", "kind": "wrong-operator",
     "issue": "After transfer(book, 'cash', 'rent', '100.00'), balance_of(book, 'cash') reports 'USD 100.00' instead of 'USD -100.00' and the books no longer balance.",
     "edits": [("ledger/book.py", "        self.entries.append((_norm(credit), -amount))", "        self.entries.append((_norm(credit), amount))")]},
    {"id": "top-order", "kind": "wrong-order",
     "issue": "top_accounts(ledger, 2) returns the two smallest accounts instead of the largest ones.",
     "edits": [("ledger/report.py", "key=lambda kv: (-kv[1], kv[0])", "key=lambda kv: (kv[1], kv[0])")]},
    {"id": "negative-format", "kind": "formatting",
     "issue": "balance_of(book, 'cash') prints a balance of -1.50 as 'USD --2.50'; negative amounts are formatted incorrectly.",
     "edits": [("ledger/money.py", "        c = abs(self.cents)\n", "        c = self.cents\n")]},
    {"id": "zero-split", "kind": "missing-validation",
     "issue": "split_bill('10.00', 0) crashes with ZeroDivisionError; it should raise a ValueError explaining that zero parts is invalid.",
     "edits": [("ledger/money.py", '        if n <= 0:\n            raise ValueError("cannot split into zero parts")\n', "")]},
    {"id": "names-ml", "kind": "copy-paste",
     "issue": "Account names are case sensitive and whitespace sensitive: after transfer(book, 'Cash ', 'Rent', '5.00'), balance_of(book, ' cash') returns 'USD 0.00'. Reports show the same problem.",
     "edits": [("ledger/book.py", "    return account.strip().lower()", "    return account"),
               ("ledger/report.py", "    return account.strip().lower()", "    return account.lower()")]},
    {"id": "negative-transfer-ml", "kind": "missing-validation",
     "issue": "transfer(book, 'a', 'b', '-5.00') is accepted and silently reverses the transfer; negative amounts should be rejected with ValueError everywhere amounts are posted.",
     "edits": [("ledger/api.py", '    if amount.cents <= 0:\n        raise ValueError("transfer amount must be positive")\n', ""),
               ("ledger/book.py", '        if amount.cents <= 0:\n            raise ValueError("posted amounts must be positive")\n', "")]},
    {"id": "currency-check", "kind": "missing-validation",
     "issue": "Adding Money(1, 'USD') + Money(1, 'EUR') returns 'USD 0.02' instead of raising a currency mismatch error.",
     "edits": [("ledger/money.py", "    def __add__(self, other):\n        self._check(other)\n", "    def __add__(self, other):\n")]},
]
