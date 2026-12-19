#!/usr/bin/env bash
# run smoke__ace_x0_pilot__20261219-111741 task 0: {"policy": "P5", "stream": "mixed", "llm": "qwen3-coder:30b", "seed": 0}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe lifelong --policy P5 --stream mixed --rounds 2 --checkpoints 0,2 --round-steps 2 --dec-steps 1 --llm qwen3-coder:30b --seed 0 --workers 8 --out $PO_OUT --dec-cache $PO_WORK/ace/dec --cache $PO_WORK/cache/llm_ace/qwen3-coder:30b
