#!/usr/bin/env bash
# run phismoke__phi__20261217-020251 task 0: {"llm": "qwen3-coder:30b", "seed": 0}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; cp -r hpc/phi_inputs/$(echo qwen3-coder:30b | tr : _)/seed0 $PO_OUT/run && bash hpc/bin/with_ollama.sh python -m mdrhe phi --run-dir $PO_OUT/run --versions first,last --steps 1 --batch 6 --workers 8 --llm qwen3-coder:30b --seed 0 --cache $PO_WORK/cache/llm/qwen3-coder:30b
