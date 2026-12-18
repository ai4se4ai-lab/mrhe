"""Mechanism-level descriptive statistics from fetched run summaries (means over seeds).

    python hpc/scripts/mechanisms.py --runs mainv3,ablv3,long [--configs B6,B9]
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def rows(tags):
    seen = {}
    for summ in sorted(ROOT.glob("hpc/fetched/*/runs/*/tasks/*/out/*/seed*/summary.json")):
        run_dir = summ.parents[5]
        if run_dir.name.split("__")[0] not in tags:
            continue
        task = int(summ.parents[3].name)
        run = json.loads((run_dir / "run.json").read_text())
        v = next(t["vars"] for t in run["tasks"] if t["id"] == task)
        s = json.loads(summ.read_text())
        if s.get("status") not in ("completed", "suspended"):
            continue
        key = (run_dir.name.split("__")[0], v["llm"], s["config"]["name"], v["seed"], v.get("families", ""))
        seen[key] = s  # later fetches (retries) overwrite earlier ones
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--configs", default="")
    a = ap.parse_args()
    want = set(a.configs.split(",")) - {""}
    groups = defaultdict(list)
    for (tag, llm, cfg, seed, fam), s in rows(set(a.runs.split(","))).items():
        if want and cfg not in want:
            continue
        groups[(tag, llm, cfg, fam)].append(s)
    hdr = ("run", "llm", "config", "n", "steps", "susp", "acc", "repair", "contr_rej", "hot_acc", "hot_phi_rej",
           "hot_pres_rej", "rollb", "phi0", "phiN", "probe_tok%", "evo_tok_k")
    print(" ".join(f"{h:>11}" for h in hdr))
    for (tag, llm, cfg, fam), ss in sorted(groups.items()):
        c = lambda k: mean(s["counters"].get(k, 0) for s in ss)
        phi0 = mean((s["phi_trace"][0]["phi_hat"] if s.get("phi_trace") else 0) for s in ss)
        phin = mean((s["phi_trace"][-1]["phi_hat"] if s.get("phi_trace") else 0) for s in ss)
        probe = mean(s["budget"]["by_purpose"].get("probe", {}).get("tokens", 0) / max(1, s["evolution_tokens"]) for s in ss)
        vals = (tag, llm.split(":")[-1], cfg + (f"/{fam}" if fam else ""), len(ss),
                mean(s["steps_done"] for s in ss), mean(s["status"] == "suspended" for s in ss),
                c("accepted"), c("repaired"), c("contract_reject"), c("hot_accepted"), c("hot_rejected_phi"),
                c("hot_rejected_preservation"), c("rollbacks"), phi0, phin, 100 * probe,
                mean(s["evolution_tokens"] for s in ss) / 1000)
        print(" ".join(f"{v:>11.2f}" if isinstance(v, float) else f"{v!s:>11}" for v in vals))


if __name__ == "__main__":
    main()
