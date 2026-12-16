"""Guard language G (Step 4.13):  G ::= true | atom | not G | G and G | G or G | ( G ).

Guards are small and declarative so that they can be analysed statically (C2, C5) and
evaluated deterministically by the trusted interpreter.
"""
from __future__ import annotations

import re
from typing import Callable

from .metamodel import GUARD_ATOMS

_TOK = re.compile(r"\(|\)|[A-Za-z_][A-Za-z0-9_]*")


class GuardError(ValueError):
    pass


def tokenize(g: str) -> list[str]:
    toks = _TOK.findall(g or "true")
    if "".join(toks) != re.sub(r"\s+", "", g or "true"):
        raise GuardError(f"invalid characters in guard {g!r}")
    return toks


def parse(g: str):
    """Parse into a tiny AST: ('atom', a) | ('not', x) | ('and', x, y) | ('or', x, y)."""
    toks = tokenize(g)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def eat(t=None):
        nonlocal pos
        tok = peek()
        if tok is None or (t is not None and tok != t):
            raise GuardError(f"unexpected {tok!r} in guard {g!r}")
        pos += 1
        return tok

    def expr():
        left = term()
        while peek() == "or":
            eat()
            left = ("or", left, term())
        return left

    def term():
        left = factor()
        while peek() == "and":
            eat()
            left = ("and", left, factor())
        return left

    def factor():
        tok = peek()
        if tok == "not":
            eat()
            return ("not", factor())
        if tok == "(":
            eat("(")
            e = expr()
            eat(")")
            return e
        tok = eat()
        if tok not in GUARD_ATOMS:
            raise GuardError(f"unknown guard atom {tok!r}")
        return ("atom", tok)

    ast = expr()
    if pos != len(toks):
        raise GuardError(f"trailing tokens in guard {g!r}")
    return ast


def atoms(g: str) -> set[str]:
    out: set[str] = set()

    def walk(n):
        if n[0] == "atom":
            out.add(n[1])
        else:
            for c in n[1:]:
                walk(c)

    walk(parse(g))
    return out


def evaluate(g: str, atom_value: Callable[[str], bool]) -> bool:
    def ev(n):
        k = n[0]
        if k == "atom":
            return True if n[1] == "true" else bool(atom_value(n[1]))
        if k == "not":
            return not ev(n[1])
        if k == "and":
            return ev(n[1]) and ev(n[2])
        return ev(n[1]) or ev(n[2])

    return ev(parse(g))
