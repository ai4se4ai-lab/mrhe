#!/usr/bin/env bash
# run ablv2__ablations_v2__20261217-001044 task 18: {"config": "A_evidence_roots", "llm": "qwen3-coder:30b", "seed": 0}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config A_evidence_roots --llm qwen3-coder:30b --seed 0 --steps 10 --batch 6 --workers 8 --out $PO_OUT --cache $PO_WORK/cache/llm/qwen3-coder:30b
