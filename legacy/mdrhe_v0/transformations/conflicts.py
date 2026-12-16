"""Static conflict detection between transformation rules (Sec. 13.4).

An approximation of critical-pair analysis over our restricted action language:

* delete-use      - A removes a capability that B's positive pattern requires;
* produce-forbid  - A creates a capability that appears in B's negative pattern (A disables B);
* write-write     - A and B set the same parameter of the same capability to different values;
* cost-objective  - A increases search/LLM effort while B's validation demands lower cost.
Behavioural conflicts involving LLM reasoning still require empirical validation.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..metamodels.transformation import TransformationRule


@dataclass
class Conflict:
    a: str
    b: str
    kind: str
    detail: str


def _pattern_caps(r: TransformationRule, negative: bool) -> dict[str, str]:
    return {p.var: p.capability for p in r.pattern if p.negative == negative and p.capability}


def _removed_caps(r: TransformationRule) -> set[str]:
    pos = _pattern_caps(r, False)
    return {pos[a.target] for a in r.actions if a.op == "remove_state" and a.target in pos}


def _created_caps(r: TransformationRule) -> set[str]:
    return {str(a.args.get("capability")) for a in r.actions if a.op in ("insert_before", "insert_after")}


def _param_writes(r: TransformationRule) -> dict[tuple[str, str], object]:
    pos = _pattern_caps(r, False)
    out = {}
    for a in r.actions:
        if a.op == "set_param" and a.target in pos:
            out[(pos[a.target], a.args.get("key"))] = a.args.get("value")
    return out


def _cost_increasing(r: TransformationRule) -> bool:
    if _created_caps(r) & {"QueryExpansion", "EvidenceVerification", "CoverageEstimation", "Decompose", "Plan"}:
        return True
    return any(a.op in ("scale_param",) or (a.op == "set_param" and a.args.get("key") in ("top_k", "n_queries", "k"))
               for a in r.actions) or any(a.op == "add_transition" for a in r.actions)


def detect_conflicts(rules: list[TransformationRule]) -> list[Conflict]:
    rs = [r for r in rules if r.usable and r.kind == "specific"]
    out: list[Conflict] = []
    for a in rs:
        for b in rs:
            if a is b:
                continue
            needs_b = set(_pattern_caps(b, False).values())
            gone = _removed_caps(a) & needs_b
            if gone:
                out.append(Conflict(a.key, b.key, "delete-use", f"{a.name} removes {sorted(gone)} required by {b.name}"))
            forb = _created_caps(a) & set(_pattern_caps(b, True).values())
            if forb and a.key < b.key:
                out.append(Conflict(a.key, b.key, "produce-forbid", f"{a.name} creates {sorted(forb)}, disabling {b.name}"))
            if a.key < b.key:
                wa, wb = _param_writes(a), _param_writes(b)
                for k in set(wa) & set(wb):
                    if wa[k] != wb[k]:
                        out.append(Conflict(a.key, b.key, "write-write", f"both set {k[0]}.{k[1]} ({wa[k]} vs {wb[k]})"))
            if _cost_increasing(a) and any(v.metric in ("cost", "search_calls") and v.direction in ("decrease", "max_increase")
                                           for v in b.validation) and a.key < b.key:
                out.append(Conflict(a.key, b.key, "cost-objective", f"{a.name} increases cost; {b.name} constrains cost"))
    return out
