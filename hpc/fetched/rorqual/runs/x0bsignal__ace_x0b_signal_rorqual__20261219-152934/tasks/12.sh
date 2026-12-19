#!/usr/bin/env bash
# run x0bsignal__ace_x0b_signal_rorqual__20261219-152934 task 12: {"src": "B10", "version": "last", "llm": "qwen3-coder:30b", "seed": 2, "pick": "tail"}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; D=hpc/phi_inputs_v3/B10/$(echo qwen3-coder:30b | tr : _)/seed2/creators; V=$(ls $D | sort -V | tail -n 1); bash hpc/bin/with_ollama.sh python -m mdrhe phi-snap --snapshot $D/$V --split dec --portfolio dec --steps 3 --budgets 3 --legacy-diagnostics --llm qwen3-coder:30b --seed 2 --workers 8 --cache $PO_WORK/cache/llm_ace/qwen3-coder:30b --out $PO_OUT/dec_B10_last.json
