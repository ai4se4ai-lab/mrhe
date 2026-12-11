"""Human-readable summary of a run directory (timeline, provenance, rule library)."""
from __future__ import annotations

import json
from pathlib import Path


def render(run_dir: str | Path) -> str:
    d = Path(run_dir)
    s = json.loads((d / "summary.json").read_text()) if (d / "summary.json").exists() else {}
    tl = json.loads((d / "timeline.json").read_text())
    prov = json.loads((d / "provenance.json").read_text())
    lines = [f"# Run {d.name}", ""]
    if s.get("test"):
        t = s["test"]
        lines += [f"Held-out test: E0={t['E0']['score']:.3f} -> final={t['final']['score']:.3f} (gain {t['gain']:+.3f})",
                  f"  by type E0={t['E0']['by_type']}", f"  by type final={t['final']['by_type']}",
                  f"  search calls {t['E0']['search_calls']} -> {t['final']['search_calls']}, "
                  f"tokens/task {t['E0']['tokens']} -> {t['final']['tokens']}", ""]
    lines.append("## Evolution timeline")
    lines.append("| t | action | C | E | window | dev score | outcome |")
    lines.append("|---|---|---|---|---|---|---|")
    for e in tl:
        out = e.get("outcome") or {}
        o = []
        if isinstance(out.get("executor"), dict):
            x = out["executor"]
            o.append(f"exec: {'+' + x.get('rule', '') if x.get('accepted') else 'no accept'}")
        if isinstance(out.get("creator"), dict):
            x = out["creator"]
            o.append(f"creator: {','.join(x.get('hots', [])) if x.get('accepted') else x.get('status', 'no change')}")
        if out.get("rollback"):
            o.append(f"rollback: {out['rollback'].get('status')} {out['rollback'].get('excluded', '')}")
        dev = e.get("dev") or {}
        lines.append(f"| {e['step']} | {e['action']} | C{e['creator_version']}{'*' if e['creator_frozen'] else ''} | "
                     f"E{e['executor_version']} | {e['window_score']:.2f} | {dev.get('score', '-')} | {'; '.join(o)} |")
    lines += ["", "## Transformation provenance"]
    for ta in prov["transformation_applications"]:
        lines.append(f"- {ta['id']} [{ta['status']}] {ta['rule_key']} E{ta['source_version']}->E{ta['target_version']} "
                     f"motivation={ta['motivation']} gain={ta['validation'].get('gain')} deps={ta['dependencies']}")
    lines += ["", "## Higher-order transformations"]
    for h in prov["hot_applications"]:
        lines.append(f"- {h['id']} {h['hot']} [{h['status']}] C{h['creator_from']}->C{h['creator_to']}: {h['rationale'][:160]}")
    cdir = d / "models" / "creators"
    if cdir.exists():
        last = sorted(cdir.glob("C*.json"), key=lambda p: int(p.stem[1:]))[-1]
        C = json.loads(last.read_text())
        lines += ["", f"## Final creator {last.stem}: rule library"]
        for r in C["rules"]:
            if r["kind"] == "specific":
                g = " AND ".join(f"{x['feature']} {x['op']} {x['value']}" for x in r["guards"]) or "-"
                lines.append(f"- {r['id']}@v{r['version']} {r['name']} [{r['status']}] addresses={r['addresses']} "
                             f"guards={g} accepted={r['stats']['accepted']} rejected={r['stats']['rejected']}")
        lines.append("Diagnostics: " + ", ".join(f"{x['name']}->{x['failure_type']}" for x in C["diagnostics"]))
    return "\n".join(lines)


def _final_executor_summary(d: Path) -> str:
    edir = d / "models" / "executors"
    if not edir.exists():
        return "-"
    last = sorted(edir.glob("E*.json"), key=lambda p: int(p.stem[1:]))[-1]
    E = json.loads(last.read_text())
    states = " -> ".join(f"{s['name']}[{s['capability']}]" + (f"{s['params']}" if s.get("params") else "")
                         for s in E["workflow"]["states"])
    loops = [f"{t['source']}->{t['target']} if {t['guard']}" for t in E["workflow"]["transitions"] if t["guard"] != "always"]
    return states + (f"; loops: {', '.join(loops)}" if loops else "")


def compare(run_dirs: list[str | Path]) -> str:
    """Side-by-side comparison of runs (held-out test of E0 vs final executor)."""
    rows = []
    for rd in run_dirs:
        d = Path(rd)
        if not (d / "summary.json").exists():
            continue
        s = json.loads((d / "summary.json").read_text())
        t = s.get("test") or {}
        if not t:
            continue
        evo = {k: v for k, v in s["budget"]["by_purpose"].items() if k != "final_test"}
        rows.append((d, s, t, evo))
    if not rows:
        return "(no completed runs)"
    swe = "resolved" in rows[0][2]["final"]
    out = ["| run | test resolved E0 -> final | shaped score E0 -> final | gain | "
           + ("localization hit | empty patch | F2P frac | " if swe else "")
           + "tokens/task E0 -> final | evolution tokens | exec cand. (acc.) | HOTs acc./rej. | wall s |",
           "|---|---|---|---|" + ("---|---|---|" if swe else "") + "---|---|---|---|---|"]
    for d, s, t, evo in rows:
        e0, f = t["E0"], t["final"]
        res = f"{e0.get('resolved_n', '-')}/{e0['n']} -> {f.get('resolved_n', '-')}/{f['n']}" if swe else "-"
        extra = (f"{e0['localization_hit']:.2f} -> {f['localization_hit']:.2f} | {e0['empty_patch']:.2f} -> "
                 f"{f['empty_patch']:.2f} | {e0['f2p_frac']:.3f} -> {f['f2p_frac']:.3f} | ") if swe else ""
        hot = s.get("hot_applications", {})
        out.append(f"| {d.name} | {res} | {e0['score']:.3f} -> {f['score']:.3f} | {t['gain']:+.3f} | {extra}"
                   f"{e0['tokens']:.0f} -> {f['tokens']:.0f} | {sum(v['tokens'] for v in evo.values()) / 1000:.0f}k | "
                   f"{s.get('executor_candidates', 0)} ({s.get('accepted_executor_candidates', 0)}) | "
                   f"{hot.get('accepted', 0)}/{hot.get('rejected', 0)} | {s.get('seconds', 0):.0f} |")
    out += ["", "Per task type (final shaped score; resolved rate):", ""]
    for d, s, t, _ in rows:
        f = t["final"]
        out.append(f"- {d.name}: score {f['by_type']}" + (f"; resolved {f['resolved_by_type']}; ids {f['resolved_ids']}"
                                                         if swe else ""))
    out += ["", "Final executor models:", ""]
    for d, *_ in rows:
        out.append(f"- {d.name}: {_final_executor_summary(d)}")
    return "\n".join(out)
