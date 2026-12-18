#!/usr/bin/env bash
# run smokev3__ablations_v3__20261217-085019 task 1: {"config": "A_adaptive", "llm": "qwen3.8:27b", "seed": 0, "steps": 10, "extra": ""}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config A_adaptive --llm qwen3.8:27b --seed 0 --steps 10 --batch 6 --workers 8  --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen3.8:27b/A_adaptive
