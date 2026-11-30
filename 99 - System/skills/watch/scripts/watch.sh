#!/usr/bin/env bash
# watch.sh: download a video, pull its transcript, and extract frames the SMART way
# (FFmpeg scene-detection + an adaptive time-floor) so Claude can actually WATCH it,
# not just read the captions. Outputs a self-contained working dir Claude then reads.
#
# Usage:  watch.sh <url-or-local-file> [workdir]
# Output: <workdir>/{video.mp4, transcript.txt, frames/f_###.jpg, manifest.txt}
set -euo pipefail

# Resolve this script's own dir BEFORE we cd into the workdir, so helper scripts
# (clean_vtt.py) are found whether invoked by absolute or relative path.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

SRC="${1:?usage: watch.sh <url-or-local-file> [workdir]}"
WORK="${2:-/tmp/watch/$(echo "$SRC" | tr -cd '[:alnum:]' | tail -c 12)}"
mkdir -p "$WORK/frames"
cd "$WORK"

# Tunables ------------------------------------------------------------------
SCENE_THRESHOLD=0.15   # lower = more sensitive to cuts; 0.15 catches soft animated cuts too
TARGET_FRAMES=160      # rough budget; the floor interval scales to hit this on long videos
MIN_FLOOR=6            # never sample slower than 1 frame / MIN_FLOOR sec on short videos
MAX_FLOOR=90           # never sample faster than 1 frame / MAX_FLOOR sec on very long ones
HARD_CAP=400           # absolute max frames written (safety on multi-hour sources)
# ---------------------------------------------------------------------------

echo "==> workdir: $WORK"

# 1. Acquire the video --------------------------------------------------------
if [[ -f "$SRC" ]]; then
  echo "==> local file, copying"
  cp "$SRC" video.mp4
else
  echo "==> downloading (<=720p) via yt-dlp"
  yt-dlp -f 'bestvideo[height<=720]+bestaudio/best[height<=720]/best' \
    --merge-output-format mp4 --no-playlist -o 'video.%(ext)s' "$SRC" >/dev/null 2>&1 || {
      echo "!! yt-dlp video download failed"; exit 1; }
  # yt-dlp may name it video.mkv etc; normalize
  [[ -f video.mp4 ]] || mv video.* video.mp4 2>/dev/null || true
fi

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4 | cut -d. -f1)
DUR=${DUR:-0}
echo "==> duration: ${DUR}s"

# 2. Transcript ---------------------------------------------------------------
# Try YouTube/site captions first (free, instant). Fall back to Whisper if absent.
echo "==> fetching captions"
if [[ ! -f "$SRC" ]]; then
  yt-dlp --skip-download --write-auto-subs --write-subs --sub-lang 'en.*' \
    --sub-format vtt --no-playlist -o 'subs.%(ext)s' "$SRC" >/dev/null 2>&1 || true
fi

VTT=$(ls subs*.vtt 2>/dev/null | head -1 || true)
if [[ -n "${VTT:-}" ]]; then
  python3 "$SCRIPT_DIR/clean_vtt.py" "$VTT" > transcript.txt
  echo "==> transcript from captions: $(wc -l < transcript.txt) lines"
else
  echo "==> no captions; falling back to local transcription"
  ffmpeg -y -i video.mp4 -vn -ac 1 -ar 16000 audio.wav -hide_banner -loglevel error
  if command -v whisper >/dev/null 2>&1; then
    whisper audio.wav --model base --output_format txt --output_dir . >/dev/null 2>&1
    mv audio.txt transcript.txt 2>/dev/null || true
  elif [[ -n "${GROQ_API_KEY:-}" ]]; then
    curl -s https://api.groq.com/openai/v1/audio/transcriptions \
      -H "Authorization: Bearer $GROQ_API_KEY" \
      -F model=whisper-large-v3-turbo -F file=@audio.wav -F response_format=text \
      > transcript.txt
  else
    echo "(no captions, no whisper, no GROQ_API_KEY, transcript unavailable)" > transcript.txt
    echo "!! no transcription path available; frames only"
  fi
fi

# 3. Frames: scene cuts + adaptive time-floor (single pass) -------------------
# Floor interval scales with duration so long videos don't explode in frame count.
FLOOR=$(python3 -c "d=$DUR; t=$TARGET_FRAMES; lo=$MIN_FLOOR; hi=$MAX_FLOOR; \
import math; v=max(lo,min(hi, round((d/t) if t else lo))); print(int(v) if d else lo)")
echo "==> extracting frames (scene>$SCENE_THRESHOLD OR every ${FLOOR}s)"
ffmpeg -y -i video.mp4 \
  -vf "select='eq(n\,0)+gt(scene\,$SCENE_THRESHOLD)+gte(t-prev_selected_t\,$FLOOR)',scale=854:-1" \
  -fps_mode vfr -frames:v "$HARD_CAP" frames/f_%03d.jpg -hide_banner -loglevel error
NF=$(ls frames | wc -l | tr -d ' ')
echo "==> wrote $NF frames"

# 4. Manifest -----------------------------------------------------------------
{
  echo "SOURCE: $SRC"
  echo "DURATION_SEC: $DUR"
  echo "FRAMES: $NF (scene-threshold $SCENE_THRESHOLD, floor ${FLOOR}s)"
  echo "FRAMES_DIR: $WORK/frames"
  echo "TRANSCRIPT: $WORK/transcript.txt"
} > manifest.txt
cat manifest.txt
echo "==> DONE. Read transcript.txt, then Read the frames in $WORK/frames to watch it."
