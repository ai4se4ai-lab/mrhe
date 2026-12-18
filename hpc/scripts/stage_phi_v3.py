"""Stage creator histories of finished B9 / A_no_phigate runs into hpc/phi_inputs_v3 for the
phi_v3 and transfer specs: hpc/phi_inputs_v3/<config>/<llm with : -> _>/seed<s>/creators."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DST = ROOT / "hpc/phi_inputs_v3"
CONFIGS = set(sys.argv[1:]) or {"B9", "A_no_phigate"}

n = 0
for summ in ROOT.glob("hpc/fetched/*/runs/*/tasks/*/out/*/seed*/summary.json"):
    run_dir = summ.parent
    cfg, run_id = run_dir.parent.name, summ.parents[5].name
    if cfg not in CONFIGS or not (run_id.startswith("mainv3__") or run_id.startswith("ablv3__")):
        continue
    task = int(summ.parents[3].name)
    run = json.loads((summ.parents[5] / "run.json").read_text())
    llm = next(t["vars"]["llm"] for t in run["tasks"] if t["id"] == task)
    out = DST / cfg / llm.replace(":", "_") / run_dir.name / "creators"
    if out.exists():
        continue
    shutil.copytree(run_dir / "creators", out)
    n += 1
    print(f"staged {cfg} {llm} {run_dir.name} <- {run_id}")
print(f"{n} new creator histories staged under {DST.relative_to(ROOT)}")
