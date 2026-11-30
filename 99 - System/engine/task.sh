#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BOARD="$ROOT/04 - Tasks/Board.md"

usage() {
  cat <<'EOF'
Usage:
  task.sh list
  task.sh add "<task line>"
EOF
  exit 1
}

cmd="${1:-list}"
case "$cmd" in
  list)
    cat "$BOARD"
    ;;
  add)
    shift
    [ "$#" -ge 1 ] || usage
    text="$*"
    python3 - "$BOARD" "$text" <<'PY'
import pathlib, sys
board = pathlib.Path(sys.argv[1])
item = f"- [ ] {sys.argv[2]}"
lines = board.read_text(encoding="utf-8").splitlines()
out = []
inserted = False
for line in lines:
    out.append(line)
    if not inserted and line.strip() == "## To Do":
        out.append(item)
        inserted = True
if not inserted:
    out.extend(["", "## To Do", item])
board.write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"Added to To Do: {item}")
PY
    ;;
  *)
    usage
    ;;
esac
