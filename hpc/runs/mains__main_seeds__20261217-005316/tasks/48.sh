#!/usr/bin/env bash
# run mains__main_seeds__20261217-005316 task 48: {"config": "B8", "llm": "qwen3-coder:30b", "seed": 3}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B8 --llm qwen3-coder:30b --seed 3 --steps 10 --batch 6 --workers 8 --out $PO_OUT --cache $PO_WORK/cache/llm/qwen3-coder:30b
