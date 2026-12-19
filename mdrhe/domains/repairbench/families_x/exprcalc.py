"""exprcalc: an arithmetic expression language with a tokenizer, a precedence parser and an evaluator."""

NAME = "exprcalc"

FILES = {
"exprcalc/__init__.py": '''"""Arithmetic expressions with variables and functions."""
from .api import evaluate, evaluate_many, variables
''',

"exprcalc/lexer.py": '''"""Tokenizer."""
import re

TOKEN = re.compile(r"\\s*(?:(\\d+\\.\\d*|\\.\\d+|\\d+)|([A-Za-z_]\\w*)|(\\*\\*|[-+*/%(),^]))")


def tokenize(text):
    pos, out = 0, []
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m:
            raise SyntaxError(f"unexpected character {text[pos]!r} at {pos}")
        num, name, op = m.groups()
        if num is not None:
            out.append(("num", float(num) if "." in num else int(num)))
        elif name is not None:
            out.append(("name", name))
        else:
            out.append(("op", "**" if op == "^" else op))
        pos = m.end()
    return out
''',

"exprcalc/nodes.py": '''"""Expression tree nodes."""
from dataclasses import dataclass


@dataclass
class Num:
    value: float


@dataclass
class Var:
    name: str


@dataclass
class Unary:
    op: str
    operand: object


@dataclass
class Binary:
    op: str
    left: object
    right: object


@dataclass
class Call:
    name: str
    args: list
''',

"exprcalc/parser.py": '''"""Recursive-descent parser.  Precedence: + - < * / % < unary sign < ** (right-associative)."""
from .lexer import tokenize
from .nodes import Binary, Call, Num, Unary, Var


class Parser:
    def __init__(self, tokens):
        self.toks, self.i = tokens, 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else (None, None)

    def take(self, kind=None, value=None):
        tok = self.peek()
        if tok[0] is None or (kind and tok[0] != kind) or (value and tok[1] != value):
            raise SyntaxError(f"expected {value or kind}, got {tok[1]!r}")
        self.i += 1
        return tok

    def expr(self):
        node = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            node = Binary(op, node, self.term())
        return node

    def term(self):
        node = self.unary()
        while self.peek() in (("op", "*"), ("op", "/"), ("op", "%")):
            op = self.take()[1]
            node = Binary(op, node, self.unary())
        return node

    def unary(self):
        if self.peek() in (("op", "-"), ("op", "+")):
            op = self.take()[1]
            return Unary(op, self.unary())
        return self.power()

    def power(self):
        base = self.atom()
        if self.peek() == ("op", "**"):
            self.take()
            return Binary("**", base, self.unary())
        return base

    def atom(self):
        kind, value = self.peek()
        if kind == "num":
            self.take()
            return Num(value)
        if kind == "name":
            self.take()
            if self.peek() == ("op", "("):
                self.take()
                args = []
                if self.peek() != ("op", ")"):
                    args.append(self.expr())
                    while self.peek() == ("op", ","):
                        self.take()
                        args.append(self.expr())
                self.take("op", ")")
                return Call(value, args)
            return Var(value)
        if (kind, value) == ("op", "("):
            self.take()
            node = self.expr()
            self.take("op", ")")
            return node
        raise SyntaxError(f"unexpected token {value!r}")


def parse(text):
    p = Parser(tokenize(text))
    node = p.expr()
    if p.peek()[0] is not None:
        raise SyntaxError(f"unexpected token {p.peek()[1]!r}")
    return node
''',

"exprcalc/functions.py": '''"""Built-in functions and constants."""
import math


def _min(*a):
    if not a:
        raise ValueError("min() needs at least one argument")
    return min(a)


def _max(*a):
    if not a:
        raise ValueError("max() needs at least one argument")
    return max(a)


def _sqrt(x):
    if x < 0:
        raise ValueError("sqrt of a negative number")
    return math.sqrt(x)


FUNCTIONS = {"min": _min, "max": _max, "abs": abs, "sqrt": _sqrt, "round": lambda x, n=0: round(x, int(n))}
CONSTANTS = {"pi": math.pi, "e": math.e}
''',

"exprcalc/evaluator.py": '''"""Tree-walking evaluator.  Variables passed by the caller shadow constants."""
from .functions import CONSTANTS, FUNCTIONS
from .nodes import Binary, Call, Num, Unary, Var


def _div(a, b):
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return a / b


def _mod(a, b):
    if b == 0:
        raise ZeroDivisionError("modulo by zero")
    return a % b


OPS = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b,
       "/": _div, "%": _mod, "**": lambda a, b: a ** b}


def evaluate_node(node, env):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Var):
        if node.name in env:
            return env[node.name]
        if node.name in CONSTANTS:
            return CONSTANTS[node.name]
        raise NameError(f"undefined variable {node.name!r}")
    if isinstance(node, Unary):
        v = evaluate_node(node.operand, env)
        return -v if node.op == "-" else v
    if isinstance(node, Binary):
        return OPS[node.op](evaluate_node(node.left, env), evaluate_node(node.right, env))
    if isinstance(node, Call):
        if node.name not in FUNCTIONS:
            raise NameError(f"unknown function {node.name!r}")
        return FUNCTIONS[node.name](*[evaluate_node(a, env) for a in node.args])
    raise TypeError(f"unknown node {node!r}")
''',

"exprcalc/names.py": '''"""Free variables of an expression."""
from .functions import CONSTANTS
from .nodes import Binary, Call, Unary, Var


def free_vars(node, out=None):
    out = set() if out is None else out
    if isinstance(node, Var):
        if node.name not in CONSTANTS:
            out.add(node.name)
    elif isinstance(node, Unary):
        free_vars(node.operand, out)
    elif isinstance(node, Binary):
        free_vars(node.left, out)
        free_vars(node.right, out)
    elif isinstance(node, Call):
        for a in node.args:
            free_vars(a, out)
    return out
''',

"exprcalc/api.py": '''"""Public API."""
from .evaluator import evaluate_node
from .names import free_vars
from .parser import parse


def evaluate(text, **env):
    return evaluate_node(parse(text), env)


def variables(text):
    return sorted(free_vars(parse(text)))


def evaluate_many(text, rows):
    tree = parse(text)
    return [evaluate_node(tree, dict(r)) for r in rows]
''',
}

_E = "from exprcalc import evaluate, evaluate_many, variables\n"


def _raises(expr, exc):
    return _E + f"try:\n    evaluate({expr!r})\nexcept {exc}:\n    pass\nelse:\n    raise AssertionError({expr!r})"


TESTS = [
    ("test_add", _E + "assert evaluate('1 + 2') == 3"),
    ("test_precedence", _E + "assert evaluate('2 + 3 * 4') == 14"),
    ("test_left_assoc_sub", _E + "assert evaluate('10 - 4 - 3') == 3"),
    ("test_left_assoc_div", _E + "assert evaluate('100 / 10 / 5') == 2.0"),
    ("test_true_division", _E + "assert evaluate('7 / 2') == 3.5"),
    ("test_parens", _E + "assert evaluate('(2 + 3) * 4') == 20"),
    ("test_power_right_assoc", _E + "assert evaluate('2 ** 3 ** 2') == 512"),
    ("test_caret", _E + "assert evaluate('2 ^ 10') == 1024"),
    ("test_unary_minus_power", _E + "assert evaluate('-2 ** 2') == -4"),
    ("test_negative_exponent", _E + "assert evaluate('2 ** -1') == 0.5"),
    ("test_unary_chain", _E + "assert evaluate('--3') == 3 and evaluate('-+3') == -3"),
    ("test_floats", _E + "assert evaluate('.5 + 1.25') == 1.75 and evaluate('3.') == 3.0"),
    ("test_variables", _E + "assert evaluate('x * y + 1', x=3, y=4) == 13"),
    ("test_constants", _E + "assert abs(evaluate('2 * pi') - 6.283185307179586) < 1e-12"),
    ("test_env_shadows_constant", _E + "assert evaluate('e + 1', e=1) == 2"),
    ("test_functions", _E + "assert evaluate('max(1, 7, 3) + min(4, 2)') == 9 and evaluate('abs(-5)') == 5"),
    ("test_round", _E + "assert evaluate('round(2.567, 2)') == 2.57"),
    ("test_div_zero", _raises("1 / 0", "ZeroDivisionError")),
    ("test_mod", _E + "assert evaluate('17 % 5') == 2"),
    ("test_undefined", _raises("a + 1", "NameError")),
    ("test_unknown_function", _raises("foo(1)", "NameError")),
    ("test_syntax_errors", _E + "for s in ['1 +', '(1 + 2', '1 2', '3 $ 4']:\n    try:\n        evaluate(s)\n    except SyntaxError:\n        pass\n    else:\n        raise AssertionError(s)"),
    ("test_variables_list", _E + "assert variables('a * b + pi - max(c, a)') == ['a', 'b', 'c']"),
    ("test_evaluate_many", _E + "assert evaluate_many('x + 1', [{'x': 1}, {'x': 2}]) == [2, 3]"),
    ("test_whitespace", _E + "assert evaluate('  1+2  ') == 3"),
]

PUBLIC = ["test_add", "test_parens", "test_variables", "test_div_zero"]

FAULTS = [
    {"id": "sub-right-assoc", "kind": "wrong-structure",
     "issue": "evaluate('10 - 4 - 3') returns 9 instead of 3; subtraction must be evaluated from left to right.",
     "edits": [("exprcalc/parser.py", "            node = Binary(op, node, self.term())", "            node = Binary(op, node, self.expr())")]},
    {"id": "div-right-assoc", "kind": "wrong-structure",
     "issue": "evaluate('100 / 10 / 5') returns 50.0 instead of 2.0; division must be evaluated from left to right.",
     "edits": [("exprcalc/parser.py", "            node = Binary(op, node, self.unary())", "            node = Binary(op, node, self.term())")]},
    {"id": "power-left-assoc", "kind": "wrong-structure",
     "issue": "evaluate('2 ** 3 ** 2') returns 64 instead of 512, and evaluate('2 ** -1') raises SyntaxError. Powers are right-associative and an exponent may carry a sign.",
     "edits": [("exprcalc/parser.py", "        if self.peek() == (\"op\", \"**\"):\n            self.take()\n            return Binary(\"**\", base, self.unary())\n",
                "        while self.peek() == (\"op\", \"**\"):\n            self.take()\n            base = Binary(\"**\", base, self.atom())\n")]},
    {"id": "sign-operand", "kind": "wrong-call",
     "issue": "evaluate('-2 ** 2') raises SyntaxError instead of returning -4, and evaluate('--3') fails as well; a sign may be followed by any operand, including another sign or a power.",
     "edits": [("exprcalc/parser.py", "            return Unary(op, self.unary())", "            return Unary(op, self.atom())")]},
    {"id": "caret-alias", "kind": "missing-mapping",
     "issue": "evaluate('2 ^ 10') raises SyntaxError; '^' is accepted as an alias of '**'.",
     "edits": [("exprcalc/lexer.py", "            out.append((\"op\", \"**\" if op == \"^\" else op))", "            out.append((\"op\", op))")]},
    {"id": "leading-dot", "kind": "wrong-pattern",
     "issue": "evaluate('.5 + 1.25') raises SyntaxError; a number may start with its decimal point.",
     "edits": [("exprcalc/lexer.py", r"(\d+\.\d*|\.\d+|\d+)", r"(\d+\.\d*|\d+)")]},
    {"id": "truncated-decimals", "kind": "wrong-type",
     "issue": "evaluate('round(2.567, 2)') returns 2 instead of 2.57; decimal numbers in an expression lose their fractional part.",
     "edits": [("exprcalc/lexer.py", "float(num) if \".\" in num else int(num)", "int(float(num))")]},
    {"id": "trailing-tokens", "kind": "missing-check",
     "issue": "evaluate('1 2') returns 1 instead of raising SyntaxError; input left over after a complete expression must be rejected.",
     "edits": [("exprcalc/parser.py", "    if p.peek()[0] is not None:\n        raise SyntaxError(f\"unexpected token {p.peek()[1]!r}\")\n", "")]},
    {"id": "constant-shadows-env", "kind": "wrong-order",
     "issue": "evaluate('e + 1', e=1) returns 3.718281828459045; a variable passed by the caller takes precedence over a constant of the same name.",
     "edits": [("exprcalc/evaluator.py", "        if node.name in env:\n            return env[node.name]\n        if node.name in CONSTANTS:\n            return CONSTANTS[node.name]\n",
                "        if node.name in CONSTANTS:\n            return CONSTANTS[node.name]\n        if node.name in env:\n            return env[node.name]\n")]},
    {"id": "integer-division", "kind": "wrong-operator",
     "issue": "evaluate('7 / 2') returns 3 instead of 3.5; division of two integers must not truncate.",
     "edits": [("exprcalc/evaluator.py", "    return a / b\n", "    return a // b if isinstance(a, int) and isinstance(b, int) else a / b\n")]},
    {"id": "min-is-max", "kind": "wrong-function",
     "issue": "evaluate('min(4, 2)') returns 4, so evaluate('max(1, 7, 3) + min(4, 2)') gives 11 instead of 9.",
     "edits": [("exprcalc/functions.py", "{\"min\": _min, \"max\": _max,", "{\"min\": _max, \"max\": _max,")]},
    {"id": "abs-identity", "kind": "wrong-function",
     "issue": "evaluate('abs(-5)') returns -5 instead of 5.",
     "edits": [("exprcalc/functions.py", "\"abs\": abs,", "\"abs\": lambda x: x,")]},
    {"id": "vars-in-calls", "kind": "missing-step",
     "issue": "variables('a * b + pi - max(c, a)') returns ['a', 'b']; variables used inside function arguments are missing.",
     "edits": [("exprcalc/names.py", "    elif isinstance(node, Call):\n        for a in node.args:\n            free_vars(a, out)\n", "")]},
    {"id": "vars-constants", "kind": "missing-check",
     "issue": "variables('a * b + pi - max(c, a)') lists 'pi', which is a built-in constant and not a variable.",
     "edits": [("exprcalc/names.py", "        if node.name not in CONSTANTS:\n            out.add(node.name)", "        out.add(node.name)")]},
    {"id": "many-first-row", "kind": "wrong-variable",
     "issue": "evaluate_many('x + 1', [{'x': 1}, {'x': 2}]) returns [2, 2] instead of [2, 3].",
     "edits": [("exprcalc/api.py", "evaluate_node(tree, dict(r)) for r in rows", "evaluate_node(tree, dict(rows[0])) for r in rows")]},
    {"id": "call-args-ml", "kind": "wrong-structure",
     "issue": "Two function problems: evaluate('max(1, 7, 3)') raises SyntaxError for three arguments, and evaluate('min(4, 2)') returns 4.",
     "edits": [("exprcalc/parser.py", "                    while self.peek() == (\"op\", \",\"):", "                    if self.peek() == (\"op\", \",\"):"),
               ("exprcalc/functions.py", "{\"min\": _min, \"max\": _max,", "{\"min\": _max, \"max\": _max,")]},
]
