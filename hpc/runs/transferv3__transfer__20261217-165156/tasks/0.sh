#!/usr/bin/env bash
# run transferv3__transfer__20261217-165156 task 0: {"kind": "seed", "llm": "qwen3-coder:30b", "seed": 0, "src": "qwen3-coder_30b/seed5"}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; bash hpc/bin/with_ollama.sh python -m mdrhe run --config B9X --llm qwen3-coder:30b --seed 0 --steps 10 --batch 6 --workers 8 --init-creator hpc/phi_inputs_v3/B9/qwen3-coder_30b/seed5 --out $PO_OUT --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/B9X_seed
