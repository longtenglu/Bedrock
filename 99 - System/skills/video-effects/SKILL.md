---
name: video-effects
description: Apply named cinematic effects (Ken Burns, harsh zoom, push-in, whip-pan, shake, freeze-frame, speed-ramp, etc.) to videos or CapCut projects. Also learns new effects from YouTube reference clips. Use when the user asks to "zoom in", "ken burns", "harsh zoom", "punch in", "add shake", "match this YouTube edit", or pastes a YouTube link with a timestamp and says "give me this effect".
---

# Skill: video-effects

A recipe book of cinematic effects, plus a workflow for learning new effects from YouTube reference clips. Works two ways depending on where the edit lives:

- **Raw render path (ffmpeg)**, when the user wants the effect baked into the output MP4.

Pick the path based on context: if the user mentions a CapCut project, use the CapCut path. If he hands a raw file or is inside an automated pipeline (the HyperFrames stack), use ffmpeg.

## When to use

Activate when the user:
- Names a recognised effect ("ken burns", "harsh zoom", "punch in", "speed ramp", "whip pan", "freeze frame", "shake")
- Says "zoom in on his face at 3:15" or "add a snap zoom whenever someone says something funny"
- Pastes a YouTube link + timestamp and says any of: "give me this effect", "match this transition", "I want the zoom they used here", "what is this effect called and apply it"
- Asks for emphasis on a moment without specifying the effect ("make this moment punchier"), pick a recipe from the library and explain why

Do NOT use it for:
- Pure cuts/silence removal (that's ffmpeg directly, or the HyperFrames stack)
- Long-form to short-form reframing (no dedicated skill since 2026-07-26; use ffmpeg crop or `hyperframes`)
- Generating B-roll motion graphics (that's the `hyperframes` stack)

## Effect library

Each recipe lives in `recipes/<name>.md` with parameters, ffmpeg formula, and CapCut keyframe values. Current set:

| Effect | Use case | File |
|--------|----------|------|
| Ken Burns | Slow zoom into a still or stationary shot, adds movement to static frames | [recipes/ken-burns.md](recipes/ken-burns.md) |
| Harsh zoom (snap zoom) | Punctuates a punchline or reaction, fast 3-6 frame zoom in | [recipes/harsh-zoom.md](recipes/harsh-zoom.md) |
| Push-in | Steady, slow zoom toward subject during emotional or important beats | [recipes/push-in.md](recipes/push-in.md) |
| Whip pan | Fast horizontal motion to transition between scenes | [recipes/whip-pan.md](recipes/whip-pan.md) |
| Camera shake | Adds energy or impact, often paired with sfx | [recipes/shake.md](recipes/shake.md) |
| Freeze frame | Holds a frame for emphasis, often with text overlay | [recipes/freeze-frame.md](recipes/freeze-frame.md) |
| Speed ramp | Smooth slow-mo to fast-cut or fast-to-slow | [recipes/speed-ramp.md](recipes/speed-ramp.md) |
| Glitch cut | Tiny chromatic-aberration + slice transition for chaotic energy | [recipes/glitch-cut.md](recipes/glitch-cut.md) |

When the user asks for an effect that isn't in this table, fall back to the **Learn from YouTube** workflow below, then add a new recipe file.

## Inputs

Ask for whatever isn't already provided:

- **Target**, path to the raw video file OR path to the CapCut draft folder
- **Where to apply**, timestamp(s) or a description ("whenever dad gets confused", "whole video"). If a description, use the transcript to locate moments.
- **Effect**, name from the table, a YouTube reference link + timestamp, or a freehand description
- **Intensity**, light / medium / hard (each recipe explains what each means; default to medium)

## Workflow, applying a known effect

1. **Read the recipe** for the named effect in `recipes/<name>.md`.
2. **Resolve targets**. If the user said "whenever X happens", transcribe the relevant section (use ElevenLabs Scribe via `~/Developer/video-use/helpers/transcribe.py`, or local Whisper) and produce a list of timestamps.
3. **Choose the path** (ffmpeg vs CapCut) based on the input type.
4. **Apply**.
   - ffmpeg: build the filter chain from the recipe and render to a new file. Don't overwrite the source.
5. **Show before/after**, pull a frame from the start and from the middle of the effect, display both, confirm with the user.

## Workflow, learn an effect from a YouTube reference

When the user pastes a YouTube link with a timestamp ("look at the zoom at 2:30 here, give me that"):

1. **Clip the reference**. Download the relevant 5-second window:

   ```bash
   yt-dlp -f "best[height<=720]" --download-sections "*<start>-<end>" -o "/tmp/video-effects/ref.%(ext)s" "<YouTube URL>"
   ```

2. **Sample frames**. Extract one frame every 100ms across the clip:

   ```bash
   mkdir -p /tmp/video-effects/frames
   ffmpeg -i /tmp/video-effects/ref.* -vf "fps=10" /tmp/video-effects/frames/f_%04d.jpg
   ```

3. **Analyse the motion**. Read 4–6 evenly spaced frames using Read (they come in as images). Describe:
   - What changed across the frames? (Camera move, zoom, shake, motion blur, colour shift, cut style?)
   - How long does the effect last? (Count frames, divide by 10 = seconds)
   - What's the easing? (Linear? Snap-in? Bounce?)

4. **Name and classify**. Match it to an existing recipe in the library, or coin a new name. If new:
   - Estimate parameters (zoom factor, duration, easing function)
   - Write a new recipe file in `recipes/<new-name>.md` using the existing files as a template
   - Add a row to the table above

5. **Apply** as in the normal workflow.

Helper script: `scripts/analyze_youtube_effect.py <url> <start_s> <end_s>`, runs steps 1–2 in one shot.

## Common idioms

- **"Zoom in on dad's face when X happens"** → ken-burns or push-in, light intensity, ~1.5s duration, eased ease-out
- **"Punch in on the punchline"** → harsh-zoom, hard intensity, 4-6 frames
- **"Make this awkward pause feel awkward"** → freeze-frame on the still moment + push-in slowly, often with shake
- **"Energy drop / chaotic moment"** → glitch-cut or shake + harsh-zoom combo
- **"Reveal the result"** → whip-pan into the next clip, ~250ms

## Files

- `SKILL.md`, this file
- `recipes/*.md`, one effect per file (parameters, ffmpeg formula, CapCut keyframes). These are the source of truth, read the recipe and construct the ffmpeg command inline.
- `scripts/analyze_youtube_effect.py`, download + sample frames from a YouTube reference clip

## Adding new recipes

When you write a new recipe (either from a YouTube reference or because the user described one verbally), the file should contain:

1. **Name + one-line description**
2. **When to use it**, what beats or moments call for this
3. **Parameters**, zoom factor, duration, easing, target ROI
4. **ffmpeg formula**, concrete command with placeholders
5. **CapCut keyframes**, JSON-ish parameter block matching `draft_info.json` schema
6. **Intensity table**, light / medium / hard variants
7. **Pairs well with**, sfx, other effects, or context where it shines

Then add a row to the table in this file and to the table in [recipes/README.md](recipes/README.md).
