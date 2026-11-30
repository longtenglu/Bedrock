# Freeze Frame

Pause a single frame for emphasis. Often paired with a text overlay, sfx, or transition into the next beat.

## When to use

- "Wait, let me explain", pause on a confused face before cutting to exposition
- The punchline lands; freeze on the reaction
- Marking a moment for a label ("Day 1", "The mistake", a name card)
- Closing a sequence before a hard cut to silence

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `freeze_at` | Timestamp in source | required |
| `hold_seconds` | How long to hold | 1.0 |
| `audio` | continue / silence / sfx | silence |
| `vignette` | Darken edges during hold | false |

## ffmpeg formula

Extract the frame, hold it, then concat with the post-freeze clip:

```bash
# Extract one frame
ffmpeg -ss $FREEZE_AT -i input.mp4 -frames:v 1 -q:v 2 frame.jpg

# Make $HOLD-second video from the still
ffmpeg -loop 1 -i frame.jpg -t $HOLD -r 25 -c:v libx264 -pix_fmt yuv420p frozen.mp4

# (Optional) layer silent audio of the same length
ffmpeg -f lavfi -i anullsrc=channel_layout=stereo:sample_rate=48000 -t $HOLD silence.aac

# Concat
ffmpeg -i pre.mp4 -i frozen.mp4 -i post.mp4 -filter_complex \
  "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]" -map "[v]" -c:v libx264 output.mp4
```

For an in-place freeze using `tpad`:

```bash
ffmpeg -i input.mp4 -vf "tpad=stop_mode=clone:stop_duration=$HOLD" -c:v libx264 output.mp4
```

`tpad` clones the last frame, so trim the source to end at the freeze point first.

## CapCut keyframes

CapCut supports freeze frame natively via right-click → "Freeze frame" on a clip at the playhead, which inserts a 3-second still. To do this via JSON, duplicate the segment, set its `source_timerange` to start_frame:start_frame (zero duration in source), and set its `target_timerange` to the freeze duration. The `material_id` points to a duplicate of the video material entry but with `is_freeze_frame: true` flag.

Simpler: rendering the freeze as an MP4 via ffmpeg and importing it as a video clip on a new track is more reliable than the JSON dance.

## Intensity

| Level | hold_seconds | Notes |
|-------|--------------|-------|
| Light | 0.5s | Quick beat, eye registers and we move on |
| Medium | 1.0s | Default, gives time for a one-word overlay |
| Hard | 2.5s+ | Long pause, often with title card or sfx |

## Pairs well with

- A text overlay appearing on the frozen frame
- Record-scratch or air-horn sfx
- A push-in toward the subject during the freeze (zoom on the still)
- Cut to b-roll explaining what just happened
