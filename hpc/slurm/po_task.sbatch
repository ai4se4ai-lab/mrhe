#!/usr/bin/env bash
# paper-orchestra-hpc generic array task. Submitted by hpc/scripts/fleet.py, never by hand.
# Exported by sbatch: PO_RUN (remote run dir) and PO_SITE. Everything else comes from
# $PO_RUN/env/$PO_SITE.env (work dir, code snapshot, venv, modules, tag).
#
# Contract for the experiment command (tasks/<i>.sh):
#   - run from the code snapshot ($PO_CODE), read data from $PO_DATA
#   - write results to $PO_OUT (fetched back to the local repo)
#   - write bulky scratch files to $PO_TMP (node-local, deleted at job end)
set -uo pipefail
source "$PO_RUN/env/$PO_SITE.env"

TASK=${SLURM_ARRAY_TASK_ID:-0}
TDIR="$PO_RUN/tasks/$TASK"
export PO_TASK_ID=$TASK
export PO_OUT="$TDIR/out"
export PO_TMP="${SLURM_TMPDIR:-/tmp/$USER/po-$SLURM_JOB_ID}"
mkdir -p "$PO_OUT" "$PO_TMP"

# Keep the logs of a previous attempt (retry) instead of overwriting them.
if [[ -f "$TDIR/meta.json" ]]; then
  prev="$TDIR/attempts/$(date +%s)"
  mkdir -p "$prev"
  mv "$TDIR/meta.json" "$TDIR/stdout.log" "$TDIR/stderr.log" "$prev/" 2>/dev/null || true
fi

if [[ -n "${PO_MODULES:-}" ]]; then
  # shellcheck disable=SC2086
  module load $PO_MODULES || echo "po: warning: module load $PO_MODULES failed" >&2
fi
if [[ -n "${PO_VENV:-}" && -f "$PO_VENV/bin/activate" ]]; then
  source "$PO_VENV/bin/activate"
fi
export PYTHONUNBUFFERED=1
cd "$PO_CODE"

host=$(hostname)
gpu=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | sort | uniq -c | sed 's/^ *//' | paste -sd'|' - || true)
start=$(date -u +%FT%TZ); t0=$(date +%s)
echo "po: run=$PO_RUN_ID task=$TASK job=${SLURM_ARRAY_JOB_ID:-$SLURM_JOB_ID}_$TASK host=$host gpu=${gpu:-none} code=$PO_CODE"

bash "$PO_RUN/tasks/$TASK.sh" > "$TDIR/stdout.log" 2> "$TDIR/stderr.log"
rc=$?

end=$(date -u +%FT%TZ); t1=$(date +%s)
printf '{"task": %s, "rc": %s, "start": "%s", "end": "%s", "elapsed_s": %s, "host": "%s", "gpu": "%s", "job": "%s", "site": "%s", "code": "%s", "cpus": "%s", "mem_mb": "%s"}\n' \
  "$TASK" "$rc" "$start" "$end" "$((t1 - t0))" "$host" "${gpu:-none}" \
  "${SLURM_ARRAY_JOB_ID:-$SLURM_JOB_ID}_$TASK" "$PO_SITE" "$PO_CODE" "${SLURM_CPUS_PER_TASK:-}" "${SLURM_MEM_PER_NODE:-}" \
  > "$TDIR/meta.json"
echo "po: task $TASK finished rc=$rc in $((t1 - t0))s"
exit $rc
