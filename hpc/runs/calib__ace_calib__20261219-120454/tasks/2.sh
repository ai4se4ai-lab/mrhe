#!/usr/bin/env bash
# run calib__ace_calib__20261219-120454 task 2: {"execs": "C1,C2,C3,C4,C5,C6,C7", "llm": "qwen3-coder:30b", "seed": 0}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe phi-snap --snapshot hpc/phi_inputs_v3/B9/qwen3-coder_30b/seed0/creators/C0.json --split dec --portfolio C1,C2,C3,C4,C5,C6,C7 --steps 1 --budgets 1 --llm qwen3-coder:30b --seed 0 --workers 8 --cache $PO_WORK/cache/llm_ace/qwen3-coder:30b --out $PO_OUT/calib.json
