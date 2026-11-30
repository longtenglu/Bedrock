#!/usr/bin/env bash
set -euo pipefail

# Lightweight isolated git-worktree worker launcher for projects in 03 - Projects/.
# Creates a scratch worktree + branch, records metadata in 99 - System/runtime/,
# and launches the selected AI CLI (agy, claude, pi, or codex) or prints the ready path.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RUNTIME="$ROOT/99 - System/runtime"

usage() {
  cat <<'EOF'
Usage:
  spawn-worker.sh <task-id> <project-dir> "<instructions>" [--harness agy|claude|pi|codex] [--model <id>]
EOF
  exit 1
}

[ "$#" -ge 3 ] || usage
TASK_ID="$1"
PROJ_DIR="$2"
PROMPT="$3"
shift 3

HARNESS="agy"
MODEL="gemini-4-hydrogen-high"
while [ "$#" -gt 0 ]; do
  case "$1" in
    --harness) HARNESS="${2:?}"; shift 2 ;;
    --model) MODEL="${2:?}"; shift 2 ;;
    *) echo "Unknown flag: $1" >&2; exit 2 ;;
  esac
done

[ -d "$PROJ_DIR/.git" ] || { echo "Error: $PROJ_DIR is not a git repository" >&2; exit 1; }
mkdir -p "$RUNTIME"

WT="$RUNTIME/worktrees/$TASK_ID"
BRANCH="task/$TASK_ID"
mkdir -p "$(dirname "$WT")"
git -C "$PROJ_DIR" worktree add -b "$BRANCH" "$WT" HEAD

STATUS_FILE="$RUNTIME/$TASK_ID.status"
META_FILE="$RUNTIME/$TASK_ID.meta"
cat > "$META_FILE" <<EOF
task_id=$TASK_ID
project=$PROJ_DIR
worktree=$WT
branch=$BRANCH
harness=$HARNESS
model=$MODEL
EOF
echo "working [at=$(date +%s)]: spawned in $WT" > "$STATUS_FILE"

echo "Worktree ready: $WT (branch $BRANCH)"
case "$HARNESS" in
  agy)
    (cd "$WT" && agy --prompt-interactive "$PROMPT" --model "$MODEL" --dangerously-skip-permissions)
    ;;
  claude)
    (cd "$WT" && claude --dangerously-skip-permissions "$PROMPT")
    ;;
  pi)
    (cd "$WT" && pi --model "$MODEL" "$PROMPT")
    ;;
  codex)
    (cd "$WT" && codex "$PROMPT")
    ;;
  *)
    echo "Unsupported harness: $HARNESS" >&2
    exit 2
    ;;
esac
