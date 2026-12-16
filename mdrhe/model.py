"""Minimal reflective modelling core shared by all MDRHE metamodels.

Every model element is a dataclass. Models serialise to canonical JSON, are
content-addressed (sha256 of the canonical form) and can be deep-copied. This plays
the role of EMF/Ecore at runtime; :mod:`mdrhe.metamodels.ecore_export` emits the
equivalent ``.ecore`` metamodels with PyEcore for interoperability with MDE tools.
"""
from __future__ import annotations

import copy
import dataclasses
import enum
import hashlib
import json
import typing
from typing import Any, TypeVar

T = TypeVar("T")


def to_dict(obj: Any) -> Any:
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        out = {}
        for f in dataclasses.fields(obj):
            if f.metadata.get("transient"):
                continue
            out[f.name] = to_dict(getattr(obj, f.name))
        return out
    if isinstance(obj, enum.Enum):
        return obj.value
    if isinstance(obj, (list, tuple)):
        return [to_dict(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): to_dict(v) for k, v in obj.items()}
    return obj


def from_dict(cls: type[T], data: Any) -> T:
    """Reconstruct a dataclass instance (recursively) from ``to_dict`` output."""
    if data is None:
        return None  # type: ignore[return-value]
    origin = typing.get_origin(cls)
    if origin is typing.Union or (origin is not None and str(origin) == "types.UnionType"):
        args = [a for a in typing.get_args(cls) if a is not type(None)]
        return from_dict(args[0], data) if args else data
    if origin in (list, tuple):
        (arg,) = typing.get_args(cls)[:1] or (Any,)
        return [from_dict(arg, x) for x in data]  # type: ignore[return-value]
    if origin is dict:
        _, varg = typing.get_args(cls) or (Any, Any)
        return {k: from_dict(varg, v) for k, v in data.items()}  # type: ignore[return-value]
    if isinstance(cls, type) and issubclass(cls, enum.Enum):
        return cls(data)
    if dataclasses.is_dataclass(cls):
        import sys
        hints = typing.get_type_hints(cls, vars(sys.modules[cls.__module__]))
        kwargs = {}
        for f in dataclasses.fields(cls):
            if f.name in data:
                kwargs[f.name] = from_dict(hints[f.name], data[f.name])
        return cls(**kwargs)
    return data


def canonical_json(obj: Any) -> str:
    return json.dumps(to_dict(obj), sort_keys=True, separators=(",", ":"))


def content_hash(obj: Any, n: int = 12) -> str:
    return hashlib.sha256(canonical_json(obj).encode()).hexdigest()[:n]


def clone(obj: T) -> T:
    return copy.deepcopy(obj)


class ConformanceError(ValueError):
    """A model does not conform to its metamodel or violates an invariant."""

    def __init__(self, violations: list[str]):
        super().__init__("; ".join(violations))
        self.violations = violations
