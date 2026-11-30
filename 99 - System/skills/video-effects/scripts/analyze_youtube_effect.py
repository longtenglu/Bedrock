#!/usr/bin/env python3
"""
Download a window of a YouTube video, sample frames, write metadata.

Usage:
    python3 analyze_youtube_effect.py <youtube_url> <start_s> <end_s> [--out DIR]

Output:
    /tmp/video-effects/<slug>/
        clip.mp4         the downloaded window
        frames/f_*.jpg   one frame every 100ms (10fps)
        meta.json        url, start, end, duration, frame_count
"""

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path


def slugify(url: str, start: float, end: float) -> str:
    m = re.search(r"(?:v=|youtu\.be/|/shorts/)([A-Za-z0-9_-]{11})", url)
    vid = m.group(1) if m else "ref"
    return f"{vid}_{int(start*1000)}_{int(end*1000)}"


def run(cmd: list, **kw):
    print(f"+ {' '.join(shlex.quote(c) for c in cmd)}", file=sys.stderr)
    subprocess.run(cmd, check=True, **kw)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("url")
    p.add_argument("start", type=float, help="Start time in seconds")
    p.add_argument("end", type=float, help="End time in seconds")
    p.add_argument("--out", default="/tmp/video-effects",
                   help="Base output directory")
    p.add_argument("--fps", type=int, default=10,
                   help="Sampled frames per second")
    args = p.parse_args()

    if args.end <= args.start:
        print("end must be greater than start", file=sys.stderr)
        return 2

    workdir = Path(args.out) / slugify(args.url, args.start, args.end)
    frames = workdir / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    clip = workdir / "clip.mp4"

    section = f"*{args.start}-{args.end}"
    run([
        "yt-dlp",
        "-f", "best[height<=720]",
        "--download-sections", section,
        "-o", str(clip),
        "--force-overwrites",
        args.url,
    ])

    run([
        "ffmpeg", "-y",
        "-i", str(clip),
        "-vf", f"fps={args.fps}",
        "-qscale:v", "3",
        str(frames / "f_%04d.jpg"),
    ])

    sampled = sorted(frames.glob("f_*.jpg"))
    meta = {
        "url": args.url,
        "start_s": args.start,
        "end_s": args.end,
        "duration_s": args.end - args.start,
        "fps_sampled": args.fps,
        "frame_count": len(sampled),
        "frames_dir": str(frames),
        "clip_path": str(clip),
    }
    (workdir / "meta.json").write_text(json.dumps(meta, indent=2))

    print(json.dumps(meta, indent=2))
    print(f"\nNext step: read 4-6 sampled frames to analyse the effect.",
          file=sys.stderr)
    print(f"Frames: {frames}/", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
