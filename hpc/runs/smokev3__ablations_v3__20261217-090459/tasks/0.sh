#!/usr/bin/env bash
# run smokev3__ablations_v3__20261217-090459 task 0: {"config": "B9", "llm": "qwen3-coder:30b", "seed": 0, "steps": 2, "extra": ""}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B9 --llm qwen3-coder:30b --seed 0 --steps 2 --batch 6 --workers 8  --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/B9
