---
name: youtube-transcript
description: Fetch and clean a YouTube video's transcript (captions) from a URL, without downloading the video. Use when the user pastes a YouTube link and wants the transcript, wants to read / summarize / extract steps from a video, asks "what does this video say", or wants the captions from a YouTube video. Also lists a playlist's contents. Triggers on "get the transcript", "read this video", "what does this youtube video say", "transcribe this youtube link".
---

# YouTube Transcript

Pulls a video's captions from the URL and cleans them into readable text. No download.

> **Words only.** This misses everything on screen. The default for any video is the `watch`
> skill (frames + transcript); use this one only when the user explicitly wants words and does
> not care about visuals.

## Steps

```bash
# 1. Fetch captions only
mkdir -p /tmp/ytsub && cd /tmp/ytsub
yt-dlp --skip-download --write-auto-subs --write-subs --sub-langs "en.*" \
  --sub-format vtt -o "%(id)s.%(ext)s" "<VIDEO_URL>"

# 2. Clean the .vtt (strips timestamps, tags, and YouTube's rolling repeats)
python3 "<this-skill-folder>/clean_vtt.py" /tmp/ytsub/<VIDEO_ID>.en.vtt /tmp/ytsub/transcript.txt
```

Then read `transcript.txt`. It is one continuous block, so to jump to a topic rather than
read it whole, `grep -o -b -i -E "keyword1|keyword2"` for byte offsets and print that slice.

## Fallbacks

- **No `en.*` track:** `yt-dlp --list-subs --skip-download "<URL>"`, then pass the right `--sub-langs`.
- **No captions at all:** grab audio (`yt-dlp -x --audio-format mp3 -o "/tmp/ytsub/%(id)s.%(ext)s"`)
  and transcribe via `python3 ~/Developer/video-use/helpers/transcribe.py` (ElevenLabs Scribe) or whisper.
- **Playlist:** `yt-dlp --flat-playlist --print "%(playlist_index)s | %(id)s | %(title)s" "<URL>"`.
- The "no impersonate target is available" warning is harmless; captions still download.
- Keep large transcripts in `/tmp`, never the vault, unless asked to save one.

Needs `yt-dlp` (Homebrew) and `python3`.
