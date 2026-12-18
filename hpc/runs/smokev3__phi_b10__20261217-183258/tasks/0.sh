#!/usr/bin/env bash
# run smokev3__phi_b10__20261217-183258 task 0: {"src": "B10", "version": "last", "llm": "qwen3-coder:30b", "seed": 0}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; mkdir -p $PO_OUT/run && cp -r hpc/phi_inputs_v3/B10/$(echo qwen3-coder:30b | tr : _)/seed0/creators $PO_OUT/run/ && bash hpc/bin/with_ollama.sh python -m mdrhe phi --run-dir $PO_OUT/run --versions last --steps 6 --batch 6 --workers 8 --llm qwen3-coder:30b --seed 0 --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/phi --out $PO_OUT/phi_B10_last.json
