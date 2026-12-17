#!/usr/bin/env bash
# Run ONCE per cluster on a LOGIN node (it has internet):  bash hpc/bin/stage_ollama.sh qwen3-coder:30b ...
# Installs the Linux x86_64 Ollama build and pulls models into $WORK/data/ollama (on scratch).
set -euo pipefail
WORK=${WORK:-/scratch/$USER/mrhe}
ROOT=$WORK/data/ollama
mkdir -p "$ROOT/models"
if [[ ! -x "$ROOT/bin/ollama" ]]; then
  # recent releases ship .tar.zst; older ones .tgz
  if curl -fL --retry 5 -o "$ROOT/ollama.tar.zst" https://ollama.com/download/ollama-linux-amd64.tar.zst; then
    (command -v zstd >/dev/null || module load zstd 2>/dev/null || true)
    tar -C "$ROOT" --use-compress-program=unzstd -xf "$ROOT/ollama.tar.zst" && rm -f "$ROOT/ollama.tar.zst"
  else
    curl -fL --retry 5 -o "$ROOT/ollama.tgz" https://ollama.com/download/ollama-linux-amd64.tgz
    tar -C "$ROOT" -xzf "$ROOT/ollama.tgz" && rm -f "$ROOT/ollama.tgz"
  fi
fi
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
export OLLAMA_HOST="127.0.0.1:$port" OLLAMA_MODELS="$ROOT/models"
"$ROOT/bin/ollama" serve > "$ROOT/stage.log" 2>&1 &
pid=$!; trap 'kill $pid 2>/dev/null || true' EXIT
curl -sf --retry 60 --retry-delay 2 --retry-connrefused --retry-all-errors -m 5 "http://$OLLAMA_HOST/api/version" >/dev/null
for m in "${@:-qwen3-coder:30b}"; do "$ROOT/bin/ollama" pull "$m"; done
"$ROOT/bin/ollama" list
