#!/usr/bin/env bash
# Run a command next to a private Ollama server on the job's GPU (compute nodes have no internet).
#   bash hpc/bin/with_ollama.sh python -m mdrhe run ...
# Needs the staged install from hpc/bin/stage_ollama.sh:  $PO_DATA/ollama/bin/ollama and $PO_DATA/ollama/models.
set -euo pipefail
OLLAMA_ROOT=${OLLAMA_ROOT:-$PO_DATA/ollama}
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
export OLLAMA_HOST="127.0.0.1:$port" OLLAMA_MODELS="$OLLAMA_ROOT/models" OLLAMA_KEEP_ALIVE=24h
export OLLAMA_FLASH_ATTENTION=1 OLLAMA_NUM_PARALLEL="${OLLAMA_NUM_PARALLEL:-8}" OLLAMA_MAX_LOADED_MODELS=1
export LD_LIBRARY_PATH="$OLLAMA_ROOT/lib/ollama:${LD_LIBRARY_PATH:-}"
log="${PO_OUT:-.}/ollama.log"
"$OLLAMA_ROOT/bin/ollama" serve > "$log" 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null || true' EXIT
curl -sf --retry 90 --retry-delay 2 --retry-connrefused --retry-all-errors -m 5 "http://$OLLAMA_HOST/api/version" >/dev/null \
  || { echo "ollama did not become ready" >&2; tail -20 "$log" >&2; exit 3; }
echo "ollama ready at $OLLAMA_HOST (parallel=$OLLAMA_NUM_PARALLEL)"
"$@"
