#!/usr/bin/env bash
# run smoke__main__20261216-211446 task 0: {"config": "B0", "llm": "qwen3-coder:30b", "seed": 0}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B0 --llm qwen3-coder:30b --seed 0 --steps 2 --batch 6 --workers 8 --out $PO_OUT --cache $PO_WORK/cache/llm/qwen3-coder:30b
