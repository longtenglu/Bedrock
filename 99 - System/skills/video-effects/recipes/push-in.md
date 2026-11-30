# Push-In

Steady, deliberate slow zoom toward the subject. Slower than Ken Burns is fine, the difference is intent: Ken Burns adds movement to dead frames, push-in escalates emotional weight on a person.

## When to use

- A guest gets emotional, vulnerable, or makes a key point
- Building tension during a long monologue
- A camera-locked shot of a single speaker
- "Trust me, this matters" beats

Don't use it for funny moments, that's harsh-zoom. Don't use it for stills, that's Ken Burns.

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `zoom_factor` | End zoom | 1.25 |
| `duration` | Seconds | 4-8 |
| `easing` | Curve | `ease-in` (starts imperceptibly, accelerates slightly) |
| `center_x`, `center_y` | Subject's eye-line | varies |

## ffmpeg formula

```bash
ffmpeg -i input.mp4 -vf \
  "scale=2400:1350,zoompan=z='1.0+pow(on/($DURATION*25),2)*0.25':d=1:s=1920x1080:x='iw/2-(iw/zoom/2)':y='ih*0.4-(ih/zoom/2)'" \
  -c:v libx264 -crf 20 output.mp4
```

The `pow(t, 2) * 0.25` gives ease-in. `ih*0.4` biases the centre upward so eyes stay in frame as we zoom.

## CapCut keyframes

```json
{
  "keyframes": {
    "scale": [
      { "time_offset_us": 0,            "value": {"x": 1.0,  "y": 1.0 }, "curve_type": "easeIn" },
      { "time_offset_us": <DUR_US>,     "value": {"x": 1.25, "y": 1.25} }
    ],
    "position": [
      { "time_offset_us": 0,            "value": {"x": 0.0,  "y": 0.0 } },
      { "time_offset_us": <DUR_US>,     "value": {"x": 0.0,  "y": 0.05} }
    ]
  }
}
```

Small upward `position` shift keeps eyes from drifting to the bottom of frame as we zoom.

## Intensity

| Level | zoom_factor | duration | Notes |
|-------|-------------|----------|-------|
| Light | 1.10 | 8s | Subtle escalation, viewer barely notices |
| Medium | 1.25 | 5s | Default, clearly intentional |
| Hard | 1.45 | 4s | Strong dramatic effect, use rarely |

## Pairs well with

- A long-form emotional beat
- Music swell underneath
- Light coloured-grade darkening on the periphery
- A cut to wide right after for relief
