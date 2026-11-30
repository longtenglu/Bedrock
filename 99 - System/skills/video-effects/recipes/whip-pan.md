# Whip Pan

Fast horizontal motion to disguise a cut between two scenes. The eye can't keep up with the blur, so the cut feels seamless. Classic Wes Anderson and YouTube-essay move.

## When to use

- Transitioning between two scenes that share an energy or topic
- Going from "before" to "after" comparisons
- Cutting from one talking-head angle to another to feel kinetic
- Disguising an awkward jump cut

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `direction` | left, right, up, down | right |
| `duration` | Total transition seconds | 0.3 |
| `blur_strength` | Motion blur pixels | 60 |

## ffmpeg formula

Two clips (A → B), render the whip pan as a 0.3s transition:

```bash
# Take last 0.15s of A, pan and blur out
ffmpeg -sseof -0.15 -i clipA.mp4 -vf \
  "split[base][blur];[blur]boxblur=60:0[blur];[base][blur]overlay=W*t/0.15:0,fps=60" \
  -t 0.15 -c:v libx264 -crf 18 whip_out.mp4

# Take first 0.15s of B, pan and blur in
ffmpeg -ss 0 -t 0.15 -i clipB.mp4 -vf \
  "split[base][blur];[blur]boxblur=60:0[blur];[base][blur]overlay=-W+W*t/0.15:0,fps=60" \
  -c:v libx264 -crf 18 whip_in.mp4

# Concat clipA-trimmed + whip_out + whip_in + clipB-trimmed
```

Use ffmpeg's `xfade=transition=slideleft:duration=0.3` for a simpler approximation:

```bash
ffmpeg -i clipA.mp4 -i clipB.mp4 \
  -filter_complex "[0:v][1:v]xfade=transition=slideleft:duration=0.3:offset=$LEN_A" \
  -c:v libx264 -crf 18 output.mp4
```

## CapCut keyframes

Apply to the video segment ending at the cut:

```json
{
  "keyframes": {
    "position": [
      { "time_offset_us": -300000, "value": {"x": 0.0, "y": 0.0} },
      { "time_offset_us": 0,       "value": {"x": 1.5, "y": 0.0} }
    ]
  }
}
```

Add motion blur via CapCut's built-in "Motion Blur" filter on the segment. Pair with the next segment having the opposite incoming keyframe.

## Intensity

| Level | duration | blur_strength | Notes |
|-------|----------|---------------|-------|
| Light | 0.4s | 30 | Smoother, more pan-like |
| Medium | 0.3s | 60 | Default, feels fast |
| Hard | 0.2s | 90 | Extremely fast, near-invisible cut |

## Pairs well with

- A swoosh sfx synced to the pan
- Matching motion between the two clips (subject moves same direction)
- High-energy montages or "things I tried" sequences
- Comparison cuts (before/after, this/that)
