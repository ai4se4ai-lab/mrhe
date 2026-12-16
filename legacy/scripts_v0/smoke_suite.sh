#!/usr/bin/env bash
# Smoke-test suite on local open-source models (Ollama). Usage: scripts/smoke_suite.sh [model] [creator_model]
set -uo pipefail
M="${1:-qwen2.5:7b}"; CM="${2:-qwen3-coder:30b}"
PY=.venv/bin/python
COMMON="--steps 10 --change 5 --dev 4 --candidates 3 --out runs/suite"
mkdir -p runs/logs
$PY -u -m mdrhe --model "$M" run --baseline B6 $COMMON > runs/logs/suite_B6.log 2>&1; echo "B6 done $?"
$PY -u -m mdrhe --model "$M" run --baseline B1 $COMMON > runs/logs/suite_B1.log 2>&1; echo "B1 done $?"
$PY -u -m mdrhe --model "$M" run --baseline B9 $COMMON --creator-model "$CM" > runs/logs/suite_B9_cm.log 2>&1; echo "B9+creator done $?"
