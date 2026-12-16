"""Export the MDRHE metamodels as Ecore (``.ecore``) files using PyEcore.

The Python dataclasses are the runtime representation; this reflective exporter derives
EClasses, EAttributes, containment EReferences and EEnums from them so that the
metamodels can be inspected and reused with EMF tools (Sec. 21.1).
"""
from __future__ import annotations

import dataclasses
import enum
import sys
import typing
from pathlib import Path


def _export(pkg_name: str, roots: list[type], out: Path) -> Path:
    from pyecore.ecore import EAttribute, EClass, EEnum, EPackage, EReference, EString, EInt, EBoolean, EDouble
    from pyecore.resources import ResourceSet, URI

    pkg = EPackage(pkg_name, nsURI=f"http://mdrhe.org/{pkg_name}", nsPrefix=pkg_name)
    classes: dict[type, EClass] = {}
    enums: dict[type, EEnum] = {}
    prim = {str: EString, int: EInt, bool: EBoolean, float: EDouble}

    def eenum(tp):
        if tp not in enums:
            e = EEnum(tp.__name__, literals=[m.name for m in tp])
            pkg.eClassifiers.append(e)
            enums[tp] = e
        return enums[tp]

    def eclass(tp):
        if tp in classes:
            return classes[tp]
        c = EClass(tp.__name__)
        classes[tp] = c
        pkg.eClassifiers.append(c)
        hints = typing.get_type_hints(tp, vars(sys.modules[tp.__module__]))
        for f in dataclasses.fields(tp):
            t = hints[f.name]
            many = False
            origin = typing.get_origin(t)
            if origin in (typing.Union,) or str(origin) == "<class 'types.UnionType'>":
                args = [a for a in typing.get_args(t) if a is not type(None)]
                t = args[0] if args else str
                origin = typing.get_origin(t)
            if origin in (list, tuple):
                many = True
                t = (typing.get_args(t) or (str,))[0]
            if origin is dict or typing.get_origin(t) is dict:
                c.eStructuralFeatures.append(EAttribute(f.name, EString))  # serialised map
                continue
            if dataclasses.is_dataclass(t):
                c.eStructuralFeatures.append(EReference(f.name, eclass(t), containment=True, upper=-1 if many else 1))
            elif isinstance(t, type) and issubclass(t, enum.Enum):
                c.eStructuralFeatures.append(EAttribute(f.name, eenum(t), upper=-1 if many else 1))
            else:
                c.eStructuralFeatures.append(EAttribute(f.name, prim.get(t, EString), upper=-1 if many else 1))
        return c

    for r in roots:
        eclass(r)
    out.parent.mkdir(parents=True, exist_ok=True)
    rset = ResourceSet()
    res = rset.create_resource(URI(str(out)))
    res.append(pkg)
    res.save()
    return out


def export_all(out_dir: str | Path = "metamodels") -> list[Path]:
    from .creator import CreatorHarness
    from .executor import ExecutorHarness
    from .provenance import ControllerDecision, HOTApplication, TransformationApplication
    from .runtime import EvolutionState, ExecutionEvidence, FailureModel
    from .transformation import HigherOrderTransformation, TransformationRule
    d = Path(out_dir)
    return [
        _export("executor", [ExecutorHarness], d / "executor.ecore"),
        _export("creator", [CreatorHarness], d / "creator.ecore"),
        _export("transformation", [TransformationRule, HigherOrderTransformation], d / "transformation.ecore"),
        _export("runtime", [ExecutionEvidence, FailureModel, EvolutionState], d / "runtime.ecore"),
        _export("provenance", [TransformationApplication, HOTApplication, ControllerDecision], d / "provenance.ecore"),
    ]
