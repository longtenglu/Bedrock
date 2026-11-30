#!/usr/bin/env bash
# qa-render.sh — QA a freshly RENDERED short video. The make→watch gate.
#
# watch.sh is tuned for long sources (scene-detection + a ~6s floor), which on a smooth
# 30s render returns only ~6 frames — too coarse to catch a caption flash, a node/arrow
# ordering bug, or double-text. This mode samples DENSELY (every QA_FLOOR sec) and, if a
# transcript.json sits beside the video (the hyperframes render dir has one), runs a
# cadence check too. After it finishes, READ the frames in order — that is the QA.
#
# Usage:  qa-render.sh <video.mp4> [transcript.json] [workdir]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VIDEO="${1:?usage: qa-render.sh <video.mp4> [transcript.json] [workdir]}"
TRANSCRIPT="${2:-}"
WORK="${3:-/tmp/watch-qa/$(echo "$VIDEO" | tr -cd '[:alnum:]' | tail -c 16)}"
QA_FLOOR="${QA_FLOOR:-1.5}"   # one frame every 1.5s — dense enough to see every beat

mkdir -p "$WORK/frames"
DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VIDEO")
echo "==> QA workdir: $WORK"
echo "==> duration: ${DUR}s  | sampling every ${QA_FLOOR}s"

# dense frame strip
ffmpeg -y -i "$VIDEO" -vf "fps=1/${QA_FLOOR},scale=304:-1" "$WORK/frames/f_%03d.jpg" -loglevel error
N=$(ls "$WORK/frames" | wc -l | tr -d ' ')
echo "==> wrote $N frames -> $WORK/frames"

# cadence check (if a transcript.json is available)
[[ -z "$TRANSCRIPT" && -f "$(dirname "$VIDEO")/transcript.json" ]] && TRANSCRIPT="$(dirname "$VIDEO")/transcript.json"
[[ -z "$TRANSCRIPT" && -f "$(dirname "$VIDEO")/../transcript.json" ]] && TRANSCRIPT="$(dirname "$VIDEO")/../transcript.json"
if [[ -n "$TRANSCRIPT" && -f "$TRANSCRIPT" ]]; then
  echo "==> cadence ($TRANSCRIPT):"
  python3 "$SCRIPT_DIR/cadence.py" "$TRANSCRIPT" | sed 's/^/    /'
else
  echo "==> no transcript.json found; skipping cadence check"
fi

cat <<'CHECKLIST'

==> NOW READ THE FRAMES IN ORDER and check (the bugs we have actually shipped):
    [ ] captions: right STYLE (big Archivo, teal accents), and no double-text where a
        headline already says the same words (gaps-only)
    [ ] caption sync: each group lands on its VO words; no <0.3s flashes
    [ ] diagram: each NODE appears BEFORE its outgoing arrow (never arrow-then-box)
    [ ] beats land on the voice (nodes/headline reveals on their words)
    [ ] audio: narration only over a CONTINUOUS bed — no Flow/b-roll audio bleed, no cuts
    [ ] no Veo/Gemini logo visible; endcard is brand-only
    [ ] cadence: 0-1 mid-phrase pauses (see report above); else try am_adam / adjust speed
CHECKLIST
