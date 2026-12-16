#!/usr/bin/env bash
# SWE-bench Lite smoke comparison (MDRHE vs controlled baselines). Usage: scripts/swe_suite.sh [seeds] [baselines]
set -uo pipefail
cd "$(dirname "$0")/.."
SEEDS="${1:-0}"; BASELINES="${2:-B0 B6 B9 B1 B5}"; MODEL="${MODEL:-qwen2.5:7b}"; TAG="${MODEL//:/_}"
PY=.venv/bin/python
export MDRHE_PARALLEL=${MDRHE_PARALLEL:-4} MDRHE_SWE_WORKERS=${MDRHE_SWE_WORKERS:-8}
COMMON="--domain swe --swe-selection experiments/swe/selection.json --steps 8 --batch 4 --change 4 --candidates 3 --out runs/swe_suite"
mkdir -p runs/logs
for s in $SEEDS; do for b in $BASELINES; do
  $PY -u -m mdrhe --model "$MODEL" --num-ctx 16384 --seed $s run --baseline $b $COMMON > runs/logs/swe_${b}_${TAG}_s$s.log 2>&1
  echo "$b seed $s done $?"
done; done
