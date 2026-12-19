#!/usr/bin/env bash
# run calib__ace_calib__20261219-120454 task 0: {"execs": "A1,A2,A3,A4,A5,A6,A7", "llm": "qwen3-coder:30b", "seed": 0}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe phi-snap --snapshot hpc/phi_inputs_v3/B9/qwen3-coder_30b/seed0/creators/C0.json --split dec --portfolio A1,A2,A3,A4,A5,A6,A7 --steps 1 --budgets 1 --llm qwen3-coder:30b --seed 0 --workers 8 --cache $PO_WORK/cache/llm_ace/qwen3-coder:30b --out $PO_OUT/calib.json
