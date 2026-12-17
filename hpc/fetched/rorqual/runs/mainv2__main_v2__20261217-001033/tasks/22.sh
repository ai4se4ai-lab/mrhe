#!/usr/bin/env bash
# run mainv2__main_v2__20261217-001033 task 22: {"config": "B5", "llm": "qwen2.5-coder:7b", "seed": 1}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B5 --llm qwen2.5-coder:7b --seed 1 --steps 10 --batch 6 --workers 8 --out $PO_OUT --cache $PO_WORK/cache/llm/qwen2.5-coder:7b
