#!/usr/bin/env bash
# run devstral__devstral__20261217-093245 task 13: {"config": "B9", "llm": "devstral:24b", "seed": 3, "steps": 10, "extra": ""}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B9 --llm devstral:24b --seed 3 --steps 10 --batch 6 --workers 8  --out $PO_OUT --cache $PO_WORK/cache/llm_v3/devstral:24b/B9
