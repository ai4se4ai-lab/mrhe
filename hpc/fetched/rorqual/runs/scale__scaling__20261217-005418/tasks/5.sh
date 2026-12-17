#!/usr/bin/env bash
# run scale__scaling__20261217-005418 task 5: {"families": "datelib,ledger,inventory,textkit,geometry,units", "llm": "qwen3-coder:30b", "seed": 2}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B9 --llm qwen3-coder:30b --seed 2 --steps 10 --batch 6 --workers 8 --families datelib,ledger,inventory,textkit,geometry,units --out $PO_OUT --cache $PO_WORK/cache/llm/qwen3-coder:30b
