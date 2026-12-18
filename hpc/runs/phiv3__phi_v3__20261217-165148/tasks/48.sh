#!/usr/bin/env bash
# run phiv3__phi_v3__20261217-165148 task 48: {"src": "A_no_phigate", "version": "last", "llm": "qwen3.8:27b", "seed": 3}
set -euo pipefail
export PYTHONHASHSEED=0

export MDRHE_CACHE=$PO_TMP/repairbench; mkdir -p $PO_OUT/run && cp -r hpc/phi_inputs_v3/A_no_phigate/$(echo qwen3.8:27b | tr : _)/seed3/creators $PO_OUT/run/ && bash hpc/bin/with_ollama.sh python -m mdrhe phi --run-dir $PO_OUT/run --versions last --steps 6 --batch 6 --workers 8 --llm qwen3.8:27b --seed 3 --cache $PO_WORK/cache/llm_v3/qwen3.8:27b/phi --out $PO_OUT/phi_A_no_phigate_last.json
