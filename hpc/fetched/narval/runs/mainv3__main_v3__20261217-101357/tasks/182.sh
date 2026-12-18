#!/usr/bin/env bash
# run mainv3__main_v3__20261217-101357 task 182: {"config": "B10", "llm": "qwen3-coder:30b", "seed": 2, "steps": 10, "extra": ""}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B10 --llm qwen3-coder:30b --seed 2 --steps 10 --batch 6 --workers 8  --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/B10
