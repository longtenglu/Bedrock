---
name: watch
description: >
  WATCH a video (YouTube, Loom, Zoom, or a local file) instead of just skimming its
  transcript — sample the actual frames so you see the motion graphics, edits, b-roll,
  on-screen code, and slides, not only the words. ALWAYS use this for any "watch this
  video", "what does this video show", "analyze this YouTube/Loom/Zoom video", "summarize
  this video", or any task where a video's VISUALS matter — never fall back to a
  transcript-only tool (youtube-transcript) when the user said "watch". Triggers on a
  pasted YouTube/Loom/Zoom URL plus an intent to understand the video, or "/watch <url>".
  Use youtube-transcript ONLY when the user explicitly wants words-only and no visuals.
---

# watch — actually watch a video, don't just read its transcript

A video is two things: **frames + transcript**. The transcript is the easy half. The
trap is the frames: the naive method grabs ~100 frames on a fixed timer, which on a long
video means one frame every several minutes, so you end up "watching" by reading the
transcript with a few random screenshots. This skill fixes the frames with **FFmpeg
scene-detection plus an adaptive time-floor**, so you capture every real cut AND keep a
steady sample through slow/animated stretches.

(Learned from Taoufik's "This Claude Skill Watches Videos So You Don't Have To",
building on a skill by Brad. Adapted to this AI OS + Knowledge Base.)

## When to use
- ANY request to watch / analyze / summarize / pull visuals or on-screen content from a
  video URL (YouTube, Loom, Zoom recording link) or a local video file.
- This is the DEFAULT for videos. Do **not** use the transcript-only `youtube-transcript`
  skill unless the user explicitly says they want words only and don't care about visuals.

## How to run

```bash
SKILL_DIR="$(dirname "$0")"  # or the dir holding this SKILL.md
bash "<skill-dir>/scripts/watch.sh" "<url-or-local-file>" [workdir]
```

The script (`scripts/watch.sh`) does the whole pipeline and leaves a self-contained
working dir:

1. **Download** the video (yt-dlp, capped at 720p — plenty to read on-screen text).
2. **Transcript** — pulls the site's captions first (free, instant). If there are none
   (typical for Loom/Zoom), it falls back to local `whisper`, then to Groq
   (`GROQ_API_KEY`). Cleaned + de-duplicated to `transcript.txt` with timestamps.
3. **Frames** — single FFmpeg pass selecting a frame when **a scene changes
   (`scene > 0.15`) OR a floor interval elapses**. The floor scales with duration
   (≈160-frame budget, clamped 6–90s) so a 4-min clip and a 3-hour course both stay
   readable without exploding. Written to `frames/f_###.jpg`.
4. **Manifest** — `manifest.txt` with counts and paths.

## Then watch it (this is the actual point)

After the script finishes:
1. Read `transcript.txt`.
2. **Read the frames** in `frames/` — Read the images, in order. This is what makes it
   "watching": you SEE the slides, code, diagrams, b-roll, and edits. Don't skip this and
   answer from the transcript alone — that defeats the skill.
3. Answer the user's question grounded in BOTH. Call out visual-only details the
   transcript can't carry (a diagram, a UI, code on screen, a chart).

## QA a freshly rendered short (the make→watch gate)

When you've just MADE a video (hyperframes / ta-motion), watching it is
the last build step, not an optional extra. But `watch.sh`'s scene-detection returns only
~6 frames on a smooth 30s render — too coarse to catch a caption flash, a node/arrow
ordering bug, or double-text. Use the dense QA mode instead:

```bash
bash "<this-skill-dir>/scripts/qa-render.sh" "<render.mp4>" [transcript.json] [workdir]
```

It samples one frame every ~1.5s, runs a **cadence check** (`scripts/cadence.py`, flags the
unnatural mid-phrase TTS pauses behind "the cadence is weird"), and prints a checklist of
the bugs we have actually shipped (caption style + gaps-only coverage, sync/no-flash,
node-before-arrow, beats-on-voice, continuous bed / no Flow-audio bleed, no Veo logo,
cadence). Then READ the frames in order and clear the checklist before the render ships.
The kashef-short PLAYBOOK wires this in as mandatory step 12.

## Then offer to ingest (02 - Knowledge)
When done, ask: **"Want me to save this into the 02 - Knowledge?"** If yes, ingest per
`02 - Knowledge/AGENTS.md` (drop the source summary in `raw/`, update the entity/concept
pages it touches, refresh `index.md`, append `log.md`). This is the equivalent of the
video's Obsidian step, wired to 02 - Knowledge.

## Notes / pitfalls
- **Smoothly-animated explainers have almost no hard cuts** — scene-detection alone
  returns 2–3 frames. That's exactly why the time-floor exists; don't lower the budget for
  these or you'll miss the content.
- For multi-hour sources the floor widens automatically and `HARD_CAP=400` bounds the
  frame count. If you need finer detail on one section, re-run on a trimmed local file.
- Needs `yt-dlp` and `ffmpeg` (both already installed). `whisper`/`GROQ_API_KEY` only
  matter for caption-less sources.
- Working dir defaults under `/tmp/watch/…`; pass an explicit second arg to keep
  artifacts somewhere durable.
