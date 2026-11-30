# Harsh Zoom (Snap Zoom / Punch-In)

A 3-6 frame jump-cut style zoom that arrives almost instantly. Used to punctuate reactions, punchlines, or absurd moments. Modern YouTube-essay and comedy editing relies on this heavily.

## When to use

- A punchline lands and you want the joke to "snap"
- Someone says something funny, unexpected, or confused
- You want to draw the eye to a face mid-sentence
- Reaction shot, paired with a sfx like `whoosh.mp3` or `boom.mp3`

Do NOT use Ken Burns timing for this. Harsh zoom is fast and visible.

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `zoom_factor` | How much closer | 1.4 |
| `duration_frames` | Frames over which the zoom happens | 4 |
| `hold_after` | Seconds to stay at the zoomed position | 1.5 |
| `easing` | Curve | `ease-out` (fast then slows into the hold) |
| `center_x`, `center_y` | Target, usually the subject's face | varies |

## ffmpeg formula

Two-step approach: cut a sub-clip around the target moment, render the zoom-in, then concat.

```bash
# Assume target moment is at $T seconds, want zoom for $HOLD seconds after
START=$(echo "$T - 0.16" | bc)   # 4 frames pre-roll at 25fps
ffmpeg -ss $START -t 0.16 -i input.mp4 -vf \
  "zoompan=z='1.0+on*((1.4-1.0)/4)':d=1:s=1920x1080:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',fps=25" \
  -c:v libx264 -crf 18 zoom_in.mp4

ffmpeg -ss $T -t $HOLD -i input.mp4 -vf "scale=iw*1.4:ih*1.4,crop=1920:1080" \
  -c:v libx264 -crf 18 zoom_hold.mp4

# Concat zoom_in + zoom_hold back into the master timeline
```

For a single-pass version using `setpts` and `geq`, use the helper script.

## CapCut keyframes

```json
{
  "keyframes": {
    "scale": [
      { "time_offset_us": 0,        "value": {"x": 1.0, "y": 1.0} },
      { "time_offset_us": 160000,   "value": {"x": 1.4, "y": 1.4} }
    ]
  }
}
```

160,000us = 4 frames at 25fps = 160ms. For 30fps use 133,333us; for 60fps use 66,666us.

Ease-out curve in CapCut: set `curve_type` to `"easeOut"` on the second keyframe.

## Intensity

| Level | zoom_factor | duration_frames | Notes |
|-------|-------------|-----------------|-------|
| Light | 1.2 | 5 | Soft snap, barely noticeable |
| Medium | 1.4 | 4 | Default, clearly a "punch" |
| Hard | 1.7 | 3 | Aggressive, comedic, almost glitchy |

## Pairs well with

- Whoosh / boom / thud sfx (search `assets/sounds/` for any whoosh-like file)
- Camera shake right at the zoom-in point (combo with [shake.md](shake.md))
- A freeze frame right after the zoom for max emphasis ([freeze-frame.md](freeze-frame.md))
- Comedic moments, awkward pauses, "wait, what?" reactions
