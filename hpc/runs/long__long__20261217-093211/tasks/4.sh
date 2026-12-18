#!/usr/bin/env bash
# run long__long__20261217-093211 task 4: {"config": "B7", "llm": "qwen3-coder:30b", "seed": 1, "steps": 30, "extra": "--plateau-k 1000"}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B7 --llm qwen3-coder:30b --seed 1 --steps 30 --batch 6 --workers 8 --plateau-k 1000 --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/B7
