#!/usr/bin/env bash
# run scalev3__scaling_v3__20261217-093221 task 5: {"config": "B9", "llm": "qwen3-coder:30b", "seed": 2, "steps": 10, "extra": "--families datelib,ledger,inventory,textkit,geometry,units"}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B9 --llm qwen3-coder:30b --seed 2 --steps 10 --batch 6 --workers 8 --families datelib,ledger,inventory,textkit,geometry,units --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/B9
