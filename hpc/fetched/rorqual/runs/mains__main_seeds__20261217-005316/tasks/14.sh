#!/usr/bin/env bash
# run mains__main_seeds__20261217-005316 task 14: {"config": "B2", "llm": "qwen2.5-coder:7b", "seed": 3}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B2 --llm qwen2.5-coder:7b --seed 3 --steps 10 --batch 6 --workers 8 --out $PO_OUT --cache $PO_WORK/cache/llm/qwen2.5-coder:7b
