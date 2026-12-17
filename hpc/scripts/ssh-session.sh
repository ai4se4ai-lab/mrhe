#!/usr/bin/env bash
# Open, check or close persistent SSH sessions (ControlMaster) to Alliance clusters.
# Run this YOURSELF in a terminal: each `connect` asks for your password/key and MFA (Duo) once,
# then the session stays open for 12h and the AI agent reuses it. No credentials are stored.
#
#   bash hpc/scripts/ssh-session.sh connect all          # nibi, fir, narval, rorqual (enabled ones)
#   bash hpc/scripts/ssh-session.sh connect narval rorqual
#   bash hpc/scripts/ssh-session.sh status all
#   bash hpc/scripts/ssh-session.sh close all
#
# Sockets live in ${PO_SSH_SOCKET_DIR:-~/.ssh/cm}, so one login serves all your projects.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cfg="$root/hpc/config/clusters.json"
if [[ $# -eq 0 ]]; then sed -n 2,11p "$0"; exit 0; fi
action=$1; shift
targets=("$@"); [[ ${#targets[@]} -eq 0 ]] && targets=(all)

# "site host user" for every requested & enabled cluster, read from the project config.
mapfile -t rows < <(python3 - "$cfg" "${targets[@]}" <<'EOF'
import json, os, sys
cfg = json.load(open(sys.argv[1]))
user = os.environ.get("ALLIANCE_USER") or cfg.get("username", "")
if not user or "CHANGE_ME" in user:
    sys.exit("set 'username' in hpc/config/clusters.json or export ALLIANCE_USER")
want = sys.argv[2:]
for site, c in cfg["clusters"].items():
    if ("all" in want and c.get("enabled", True)) or site in want:
        print(site, c.get("host", f"{site}.alliancecan.ca"), user)
EOF
)
[[ ${#rows[@]} -eq 0 ]] && { echo "no matching clusters in $cfg" >&2; exit 2; }

sockdir=${PO_SSH_SOCKET_DIR:-$HOME/.ssh/cm}
mkdir -p "$sockdir"; chmod 700 "$sockdir"
failed=0
for row in "${rows[@]}"; do
  read -r site host user <<<"$row"
  socket="$sockdir/$user@$host"
  if (( ${#socket} > 100 )); then
    echo "socket path too long (${#socket} > 100 chars): $socket - set PO_SSH_SOCKET_DIR to a short dir" >&2; exit 2
  fi
  opts=(-o StrictHostKeyChecking=accept-new -o ConnectTimeout=30 -o ServerAliveInterval=60
        -o ServerAliveCountMax=3 -o ControlPath="$socket")
  case "$action" in
    connect)
      if ssh "${opts[@]}" -O check "$user@$host" 2>/dev/null; then echo "$site: already connected"; continue; fi
      echo "== $site ($user@$host): complete the login / MFA prompt"
      ssh "${opts[@]}" -o ControlMaster=auto -o ControlPersist=12h -MNf "$user@$host" || { echo "$site: FAILED"; failed=1; } ;;
    status)
      printf '%-8s ' "$site:"; ssh "${opts[@]}" -O check "$user@$host" 2>&1 || failed=1 ;;
    close)
      ssh "${opts[@]}" -O exit "$user@$host" 2>&1 || true ;;
    *) echo 'usage: ssh-session.sh connect|status|close [all|nibi|fir|narval|rorqual ...]' >&2; exit 2 ;;
  esac
done
exit "$failed"
