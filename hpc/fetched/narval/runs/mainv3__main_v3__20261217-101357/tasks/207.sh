#!/usr/bin/env bash
# run mainv3__main_v3__20261217-101357 task 207: {"config": "B3", "llm": "qwen2.5-coder:7b", "seed": 2, "steps": 10, "extra": ""}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B3 --llm qwen2.5-coder:7b --seed 2 --steps 10 --batch 6 --workers 8  --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen2.5-coder:7b/B3
