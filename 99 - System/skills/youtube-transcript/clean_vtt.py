#!/usr/bin/env python3
"""Turn a YouTube auto-caption .vtt into clean, de-duplicated plain text."""
import re, sys

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None

lines = []
with open(src, encoding="utf-8") as f:
    for raw in f:
        s = raw.rstrip("\n")
        if s.strip() in ("", "WEBVTT"):
            continue
        if s.startswith(("Kind:", "Language:", "NOTE")):
            continue
        if "-->" in s:
            continue
        # strip inline timestamp tags <00:00:00.000> and <c> ... </c>
        s = re.sub(r"<[^>]+>", "", s)
        s = s.replace("&nbsp;", " ").strip()
        if not s:
            continue
        # drop exact consecutive duplicates (YouTube repeats every cue)
        if lines and lines[-1] == s:
            continue
        lines.append(s)

# second pass: drop a line if it is fully contained at the start of the next
# (handles rolling-caption growth)
clean = []
for i, s in enumerate(lines):
    if i + 1 < len(lines) and lines[i + 1].startswith(s):
        continue
    clean.append(s)

text = " ".join(clean)
text = re.sub(r"\s+", " ", text).strip()

if out:
    with open(out, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(f"wrote {len(text)} chars, {len(text.split())} words -> {out}")
else:
    print(text)
