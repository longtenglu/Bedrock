# Camera Shake

Tiny random offsets in x/y/rotation to simulate handheld energy or impact. Used in moderation, it adds liveliness; overdone, it nauseates.

## When to use

- An impact moment (paired with a thud or boom sfx)
- A "this is intense" energy injection
- Right at a harsh-zoom hit for extra punch
- Action montages, "I tried 10 things and it was chaos" sequences

Don't use it for talking heads or anything calm.

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `amplitude_px` | Max pixel offset | 12 |
| `frequency_hz` | Oscillations per second | 18 |
| `duration` | Seconds | 0.4 |
| `decay` | Whether shake tapers off | true |
| `rotation_deg` | Max rotation | 1.5 |

## ffmpeg formula

Using `crop` + an expression-driven offset for shake. ffmpeg doesn't have a native shake filter but `crop` with sine/random expressions works:

```bash
ffmpeg -i input.mp4 -vf \
  "scale=iw*1.05:ih*1.05,crop=iw/1.05:ih/1.05:'(iw-out_w)/2 + 12*sin(t*18*2*PI)*exp(-t*3)':'(ih-out_h)/2 + 12*cos(t*22*2*PI)*exp(-t*3)'" \
  -c:v libx264 -crf 18 output.mp4
```

The `*1.05` upscale gives crop headroom so shake doesn't expose edges. `exp(-t*3)` makes the shake decay.

For a hard impact (no decay, very brief):

```bash
ffmpeg -i input.mp4 -vf \
  "scale=iw*1.05:ih*1.05,crop=iw/1.05:ih/1.05:'(iw-out_w)/2 + if(lt(t,0.3), 18*sin(t*30*2*PI), 0)':'(ih-out_h)/2 + if(lt(t,0.3), 18*cos(t*35*2*PI), 0)'" \
  -c:v libx264 -crf 18 output.mp4
```

## CapCut keyframes

CapCut has a built-in "Shake" effect under Filters → Distortion. Apply that and tune the intensity. To do it via `draft_info.json`, the cleaner path is to add a `material_animation` entry referencing the built-in shake animation rather than authoring keyframes manually.

For programmatic shake via keyframes (less ideal but works):

```json
{
  "keyframes": {
    "position": [
      { "time_offset_us": 0,      "value": {"x": 0,      "y": 0     } },
      { "time_offset_us": 50000,  "value": {"x": 0.012,  "y": -0.008} },
      { "time_offset_us": 100000, "value": {"x": -0.010, "y": 0.014 } },
      { "time_offset_us": 150000, "value": {"x": 0.008,  "y": 0.011 } },
      { "time_offset_us": 200000, "value": {"x": -0.006, "y": -0.004} },
      { "time_offset_us": 400000, "value": {"x": 0,      "y": 0     } }
    ]
  }
}
```

## Intensity

| Level | amplitude_px | frequency_hz | Notes |
|-------|--------------|--------------|-------|
| Light | 6 | 14 | Subtle handheld feel |
| Medium | 12 | 18 | Default, clear impact |
| Hard | 22 | 25 | Earthquake / explosion territory |

## Pairs well with

- A thud, boom, or whoosh sfx synced to the start
- Harsh zoom hit at the same moment
- Quick cut to next scene immediately after
- Red flash / chromatic flicker for max chaos
