#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BOARD="$ROOT/04 - Tasks/Board.md"
RUNTIME="$ROOT/99 - System/runtime"

echo "=== AI OS Session Check ==="
echo "Vault: $ROOT"
echo ""

if [ -f "$BOARD" ]; then
  echo "--- Task Board ---"
  cat "$BOARD"
  echo ""
fi

echo "--- Live Runtime Records ---"
found=0
if [ -d "$RUNTIME" ]; then
  for f in "$RUNTIME"/*.meta "$RUNTIME"/*.status; do
    [ -e "$f" ] || continue
    found=1
    echo "* $(basename "$f")"
  done
fi
[ "$found" -eq 1 ] || echo "(none)"
