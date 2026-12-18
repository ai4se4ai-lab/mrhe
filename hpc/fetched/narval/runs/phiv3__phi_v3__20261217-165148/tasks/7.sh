#!/usr/bin/env bash
# run phiv3__phi_v3__20261217-165148 task 7: {"src": "B9", "version": "first", "llm": "qwen3-coder:30b", "seed": 7}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; mkdir -p $PO_OUT/run && cp -r hpc/phi_inputs_v3/B9/$(echo qwen3-coder:30b | tr : _)/seed7/creators $PO_OUT/run/ && bash hpc/bin/with_ollama.sh python -m mdrhe phi --run-dir $PO_OUT/run --versions first --steps 6 --batch 6 --workers 8 --llm qwen3-coder:30b --seed 7 --cache $PO_WORK/cache/llm_v3/qwen3-coder:30b/phi --out $PO_OUT/phi_B9_first.json
