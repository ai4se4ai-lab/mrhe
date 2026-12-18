#!/usr/bin/env bash
# run engineered__engineered__20261217-193458 task 9: {"llm": "qwen3-coder:30b", "seed": 9, "steps": 10, "extra": ""}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B0 --executor engineered --llm qwen3-coder:30b --seed 9 --steps 10 --batch 6 --workers 8  --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/B0E
