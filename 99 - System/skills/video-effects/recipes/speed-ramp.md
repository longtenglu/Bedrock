# Speed Ramp

Smooth acceleration or deceleration of clip playback speed. Cinematic speed ramps go slow → fast → cut, or fast → slow → impact. Different from a hard speed change because the curve makes it feel intentional.

## When to use

- Building anticipation into an action moment (slow into the punch, then hold)
- Skipping over dead time stylistically (slow start, fast middle, slow end)
- Emphasising a reveal: speed into it, hard cut at the moment of reveal
- Sports / process footage

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `start_speed` | Multiplier at clip start | 1.0 |
| `peak_speed` | Multiplier at peak | 4.0 |
| `end_speed` | Multiplier at clip end | 1.0 |
| `curve` | linear / ease-in-out | ease-in-out |
| `audio_pitch` | preserve / let-fly | preserve |

## ffmpeg formula

ffmpeg's `setpts` filter takes a constant multiplier; for ramps we use a piecewise expression. Easier path: pre-compute frame timings with a small Python script and use `-r` + `setpts` per segment, then concat.

Simple constant-speed example (fast 4x clip):

```bash
ffmpeg -i input.mp4 -filter_complex "[0:v]setpts=PTS/4[v];[0:a]atempo=2.0,atempo=2.0[a]" -map "[v]" -map "[a]" output.mp4
```

For a true ramp, build three sub-clips at different speeds and concat:

```bash
# 0–2s at 1x
ffmpeg -ss 0 -t 2 -i input.mp4 -filter_complex "[0:v]setpts=PTS/1.0[v];[0:a]atempo=1.0[a]" -map "[v]" -map "[a]" p1.mp4
# 2–4s ramped (approximate with 2.5x)
ffmpeg -ss 2 -t 2 -i input.mp4 -filter_complex "[0:v]setpts=PTS/2.5[v];[0:a]atempo=2.0,atempo=1.25[a]" -map "[v]" -map "[a]" p2.mp4
# 4–5s at 4x
ffmpeg -ss 4 -t 1 -i input.mp4 -filter_complex "[0:v]setpts=PTS/4.0[v];[0:a]atempo=2.0,atempo=2.0[a]" -map "[v]" -map "[a]" p3.mp4

ffmpeg -i p1.mp4 -i p2.mp4 -i p3.mp4 -filter_complex \
  "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]" -map "[v]" -map "[a]" ramp.mp4
```

For a smoother curve, split into more sub-segments.

## CapCut keyframes

CapCut has a native "Speed" panel with curve presets (Hero, Bullet, Jump, Flash In, Flash Out, Custom). The cleanest path is to set the segment's `speed` to `curve` mode and provide an array of `(time, speed)` points:

```json
{
  "speed": {
    "mode": "curve",
    "curve_speed_id": "<generated_id>",
    "curve_points": [
      { "time": 0.0, "speed": 1.0 },
      { "time": 0.4, "speed": 1.0 },
      { "time": 0.7, "speed": 4.0 },
      { "time": 1.0, "speed": 4.0 }
    ]
  }
}
```

Time values are fractions of the original clip duration.

## Intensity

| Level | peak_speed | Notes |
|-------|------------|-------|
| Light | 2.0x | Subtle pace-up, still feels natural |
| Medium | 4.0x | Default, clear speed-up |
| Hard | 8.0x+ | Time-lapse / chaotic montage territory |

## Pairs well with

- A whoosh or riser sfx during the speed-up
- Hard cut at the peak (don't ramp back down, chop it)
- Process footage (cooking, building, editing)
- A slow zoom in tandem (push-in + speed-up = dramatic intensification)
