# Ken Burns

Slow, smooth zoom into (or out of) a static or near-static frame. Named after the documentarian who used it to bring life to still photos. Adds gentle movement without drawing attention to itself.

## When to use

- B-roll stills, photos, screenshots that would otherwise feel dead
- Long single-camera takes where the shot lasts too long to feel dynamic
- Establishing shots at the open of a video
- Background of a talking-head while a guest is being introduced

Don't use it for punchlines or impact moments. Use [harsh-zoom](harsh-zoom.md) for those.

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `zoom_start` | Starting zoom factor (1.0 = full frame) | 1.0 |
| `zoom_end` | Ending zoom factor | 1.15 |
| `duration` | Seconds | matches clip length |
| `easing` | Curve | `linear` (Ken Burns is famously steady) |
| `center_x`, `center_y` | Zoom target as fraction (0.5, 0.5 = middle) | 0.5, 0.5 |

## ffmpeg formula

For a still image (the classic case):

```bash
ffmpeg -loop 1 -i input.jpg -t $DURATION -vf \
  "zoompan=z='min(zoom+0.0015,1.15)':d=$(echo "$DURATION*25" | bc):x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080,fps=25" \
  -c:v libx264 -pix_fmt yuv420p output.mp4
```

For a moving clip, do the same but feed the clip and adjust `d` (frames):

```bash
ffmpeg -i input.mp4 -vf \
  "scale=2400:1350,zoompan=z='1.0+on*0.00006':d=1:s=1920x1080" \
  -c:v libx264 -crf 20 -preset ultrafast output.mp4
```

The `0.00006` controls how aggressive the zoom is per frame. Tune this.

## CapCut keyframes

In `draft_info.json` under the video segment's `clip.scale`:

```json
{
  "keyframes": {
    "scale": [
      { "time_offset_us": 0,         "value": {"x": 1.0,  "y": 1.0 } },
      { "time_offset_us": <DUR_US>,  "value": {"x": 1.15, "y": 1.15} }
    ]
  }
}
```

Use linear interpolation (default in CapCut). `DUR_US` = duration in microseconds.

## Intensity

| Level | zoom_end | Notes |
|-------|----------|-------|
| Light | 1.05 | Almost imperceptible, just to keep the eye |
| Medium | 1.15 | Default, clearly visible but not aggressive |
| Hard | 1.30 | Use sparingly; verges on push-in territory |

## Pairs well with

- Gentle ambient music
- Voice-over narration
- Photo montages
- Title-card stillness right before a cut to motion
