# Glitch Cut

A 2-6 frame transition that mimics a corrupted-signal moment: chromatic aberration, horizontal slice shifts, brief desync. Gives chaotic energy to a cut.

## When to use

- Cutting from one chaotic clip to another in a high-energy montage
- "Anger reveal" or "things went wrong" beat
- Comedy: punctuates a totally absurd moment
- Cutting into a flashback or memory

Don't use it on calm or professional content.

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `duration_frames` | Total transition length | 4 |
| `chroma_offset_px` | RGB channel shift | 8 |
| `slice_count` | Number of horizontal slices | 6 |
| `slice_offset_px` | Max slice horizontal shift | 30 |

## ffmpeg formula

Chromatic aberration alone is a half-glitch; the full effect adds horizontal slices.

Chromatic aberration on a clip:

```bash
ffmpeg -i input.mp4 -vf \
  "split=3[r][g][b];[r]lutrgb=g=0:b=0[r];[g]lutrgb=r=0:b=0[g];[b]lutrgb=r=0:g=0[b];[r][g]blend=all_mode=lighten[rg];[rg][b]blend=all_mode=lighten,split[v1][v2];[v1]crop=iw-16:ih:0:0[a];[v2]crop=iw-16:ih:16:0[b];[a][b]blend=all_mode=lighten" \
  -t 0.2 -c:v libx264 output.mp4
```

For the slice-shift effect, the helper script `scripts/apply_ffmpeg_effect.py glitch-cut` builds a more complex filter graph automatically.

Approximate glitch transition between two clips:

```bash
ffmpeg -i clipA.mp4 -i clipB.mp4 -filter_complex \
  "[0:v]trim=end=$LEN_A,setpts=PTS-STARTPTS[a];\
   [1:v]trim=start=0,setpts=PTS-STARTPTS[b];\
   [a][b]xfade=transition=pixelize:duration=0.15:offset=$LEN_A_MINUS_15" \
  -c:v libx264 output.mp4
```

`xfade=pixelize` is the closest built-in approximation; the full glitch needs the script.

## CapCut keyframes

CapCut has built-in "Glitch" effects under Effects → Distortion ("Glitch I", "Glitch II", "Bad Signal"). Apply one to a 0.2s segment at the cut point. To do this via JSON:

```json
{
  "effects": [
    {
      "type": "VideoEffect",
      "name": "Glitch I",
      "effect_id": "<resource_id>",
      "target_timerange": { "start": 0, "duration": 200000 }
    }
  ]
}
```

The `effect_id` comes from CapCut's effect resource catalog, easiest to apply manually once in CapCut and copy the ID from the resulting `draft_info.json`.

## Intensity

| Level | duration_frames | chroma_offset | slice_count | Notes |
|-------|-----------------|---------------|-------------|-------|
| Light | 3 | 4 | 3 | Subtle flicker |
| Medium | 4 | 8 | 6 | Default |
| Hard | 6 | 14 | 12 | Aggressive, almost broken |

## Pairs well with

- Bit-crushed or static sfx
- Cut into a chaotic or memory scene
- Quick succession of harsh zooms before settling
- Dark, neon, or vaporwave aesthetics
