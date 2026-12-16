#!/usr/bin/env bash
# Clone the external research baselines listed in docs/idea/baselines.md (Sec. 10) into a separate
# workspace and record the exact commit of each repository for reproducibility.
# Review each repository's licence before reusing code (e.g. HyperAgents is CC BY-NC-SA 4.0).
set -euo pipefail
DEST="${1:-../mdrhe-baselines}"
mkdir -p "$DEST"
cd "$DEST"
REPOS=(
  TailinZhou/hsi facebookresearch/HyperAgents jennyzzt/dgm
  microsoft/HarnessMinusMinus google-research/rrsi stanford-iris-lab/meta-harness
  junnie00/TTHE sethkarten/continual-harness Tencent/SkillHone gepa-ai/gepa
  langchain-ai/deepagents texttron/BrowseComp-Plus ByteDance-Seed/WideSearch
)
: > COMMITS.txt
for r in "${REPOS[@]}"; do
  name="${r#*/}"
  if [ ! -d "$name" ]; then
    git clone --depth 1 "https://github.com/$r.git" "$name" || { echo "FAILED $r" >> COMMITS.txt; continue; }
  fi
  echo "$r $(git -C "$name" rev-parse HEAD)" >> COMMITS.txt
done
cat COMMITS.txt
