"""Provenance metamodel (Sec. 13.1): transformation applications, HOT applications and
controller decisions form a longitudinal, queryable record of evolution."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class TransformationApplication:
    id: str
    step: int
    creator_version: int
    rule_key: str
    rule_snapshot: dict[str, Any]         # the ground rule actually applied (replayable)
    binding: dict[str, str]               # pattern var -> state name
    source_executor: str                  # content hash
    target_executor: str
    source_version: int
    target_version: int | None
    motivation: list[str] = field(default_factory=list)       # failure types
    evidence: list[str] = field(default_factory=list)         # evidence ids
    validation: dict[str, Any] = field(default_factory=dict)
    dependencies: list[str] = field(default_factory=list)     # earlier TA ids whose elements were matched
    created_elements: list[str] = field(default_factory=list)
    status: str = "proposed"   # proposed | validated | rejected | invalid | rolled_back | suspect


@dataclass
class HOTApplication:
    id: str
    step: int
    hot: str
    inputs: list[str]
    outputs: list[str]
    creator_from: int
    creator_to: int | None
    rationale: str = ""
    status: str = "proposed"   # proposed | accepted | rejected


@dataclass
class ControllerDecision:
    step: int
    action: str
    reasons: list[str]
    state: dict[str, Any]
    creator_version: int
    executor_version: int
