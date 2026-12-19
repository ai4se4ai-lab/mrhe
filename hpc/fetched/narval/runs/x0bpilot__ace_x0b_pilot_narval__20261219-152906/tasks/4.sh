#!/usr/bin/env bash
# run x0bpilot__ace_x0b_pilot_narval__20261219-152906 task 4: {"policy": "P5", "stream": "mixed", "llm": "qwen3-coder:30b", "seed": 1}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe lifelong --policy P5 --stream mixed --rounds 15 --checkpoints 0,5,10,15 --llm qwen3-coder:30b --seed 1 --workers 8 --out $PO_OUT --dec-cache $PO_WORK/ace/dec --cache $PO_WORK/cache/llm_ace/qwen3-coder:30b
