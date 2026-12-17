#!/usr/bin/env bash
# run main27__main_27b__20261216-223510 task 17: {"config": "B5", "llm": "qwen3.8:27b", "seed": 2}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B5 --llm qwen3.8:27b --seed 2 --steps 10 --batch 6 --workers 8 --out $PO_OUT --cache $PO_WORK/cache/llm/qwen3.8:27b
