#!/usr/bin/env bash
# Run a command next to a private Ollama server on the job's GPU (compute nodes have no internet).
#   bash hpc/bin/with_ollama.sh python -m mdrhe run ...
# Needs the staged install from hpc/bin/stage_ollama.sh:  $PO_DATA/ollama/bin/ollama and $PO_DATA/ollama/models.
set -euo pipefail
OLLAMA_ROOT=${OLLAMA_ROOT:-$PO_DATA/ollama}
MODELS="$OLLAMA_ROOT/models"
# GPU discovery has a 30 s watchdog; loading the CUDA libraries from Lustre is slower than that, so Ollama
# silently falls back to CPU. Run the binaries from node-local disk instead.
if [[ -n "${PO_TMP:-}" && -d "$PO_TMP" ]]; then
  mkdir -p "$PO_TMP/ollama" && cp -r "$OLLAMA_ROOT/bin" "$OLLAMA_ROOT/lib" "$PO_TMP/ollama/"
  # mmap of an 18 GB model from Lustre takes > 5 min (random reads); one sequential copy is far faster
  # copy only the manifests and blobs of the models the command names (--llm NAME)
  t0=$SECONDS; dst="$PO_TMP/ollama/models"; mkdir -p "$dst/blobs"
  for m in $(printf '%s\n' "$@" | grep -A1 -x -- '--llm' | grep -v -x -- '--llm' || true); do
    name=${m%%:*}; tag=${m#*:}; [[ "$tag" == "$m" ]] && tag=latest
    man="manifests/registry.ollama.ai/library/$name/$tag"
    mkdir -p "$dst/$(dirname "$man")" && cp "$MODELS/$man" "$dst/$man"
    for dg in $(grep -o 'sha256:[0-9a-f]*' "$MODELS/$man" | sort -u); do
      b="${dg/:/-}"; [[ -e "$dst/blobs/$b" ]] || cp "$MODELS/blobs/$b" "$dst/blobs/"
    done
  done
  MODELS="$dst"
  echo "staged ollama + models on node-local disk in $((SECONDS - t0)) s"
  OLLAMA_ROOT="$PO_TMP/ollama"
fi
export OLLAMA_VULKAN=0 OLLAMA_NO_CLOUD=1 OLLAMA_LOAD_TIMEOUT=30m
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
export OLLAMA_HOST="127.0.0.1:$port" OLLAMA_MODELS="$MODELS" OLLAMA_KEEP_ALIVE=24h
export OLLAMA_FLASH_ATTENTION=1 OLLAMA_NUM_PARALLEL="${OLLAMA_NUM_PARALLEL:-8}" OLLAMA_MAX_LOADED_MODELS=1
export LD_LIBRARY_PATH="$OLLAMA_ROOT/lib/ollama:${LD_LIBRARY_PATH:-}"
log="${PO_OUT:-.}/ollama.log"
"$OLLAMA_ROOT/bin/ollama" serve > "$log" 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null || true' EXIT
curl -sf --retry 90 --retry-delay 2 --retry-connrefused --retry-all-errors -m 5 "http://$OLLAMA_HOST/api/version" >/dev/null \
  || { echo "ollama did not become ready" >&2; tail -20 "$log" >&2; exit 3; }
echo "ollama ready at $OLLAMA_HOST (parallel=$OLLAMA_NUM_PARALLEL)"
# refuse to run on CPU: a CPU fallback is 20-50x slower and would silently skew cost measurements
for _ in $(seq 120); do grep -q 'inference compute' "$log" && break; sleep 1; done
grep 'inference compute' "$log" | tail -2
if grep -q 'inference compute.*library=cpu' "$log" && ! grep -q 'inference compute.*library=[cC][uU][dD][aA]' "$log"; then
  echo "ollama found no GPU" >&2; grep -iE 'discovery|inference compute' "$log" | tail -10 >&2; exit 4
fi
# load every model the command names before it starts, so its first request does not time out
for m in $(printf '%s\n' "$@" | grep -A1 -x -- '--llm' | grep -v -x -- '--llm' || true); do
  t0=$SECONDS
  curl -sf -m 1800 "http://$OLLAMA_HOST/api/generate" -d "{\"model\":\"$m\",\"prompt\":\"\",\"keep_alive\":\"24h\"}" >/dev/null \
    || { echo "could not load $m" >&2; tail -20 "$log" >&2; exit 5; }
  echo "loaded $m in $((SECONDS - t0)) s"
done
"$@"
