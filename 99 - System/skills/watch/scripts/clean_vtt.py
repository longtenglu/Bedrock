#!/usr/bin/env python3
"""Collapse a YouTube auto-caption VTT into a clean, de-duplicated, timestamped transcript."""
import re, sys

lines = open(sys.argv[1], encoding="utf-8", errors="ignore").read().splitlines()
out, last, ts = [], "", None
for l in lines:
    m = re.match(r"(\d\d:\d\d:\d\d)\.\d+ -->", l)
    if m:
        ts = m.group(1)
        continue
    if "-->" in l or not l.strip() or l.startswith(("WEBVTT", "Kind", "Language")):
        continue
    t = re.sub(r"<[^>]+>", "", l).strip()      # strip inline word-timing tags
    if not t or t == last:
        continue
    last = t
    if out and out[-1][1] == t:                # drop rolling-caption duplicates
        continue
    out.append((ts, t))
for ts, t in out:
    print(f"[{ts}] {t}")
