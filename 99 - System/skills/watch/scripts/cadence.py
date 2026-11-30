#!/usr/bin/env python3
"""Cadence check on a hyperframes transcript.json (word-level start/end times).

Flags the failure mode behind "the speaker cadence is a little weird": a TTS voice
inserting unnatural micro-pauses mid-phrase. Prints words/sec, the mid-phrase gaps,
and a verdict. Used by qa-render.sh as part of the make->watch gate.

Usage: cadence.py <transcript.json>
"""
import json, sys, re

w = json.load(open(sys.argv[1]))
dur = w[-1]["end"] - w[0]["start"]
wps = len(w) / dur
gaps = [(w[i]["start"] - w[i-1]["end"], w[i-1]["text"], w[i]["text"]) for i in range(1, len(w))]
# a gap is "weird" when it sits mid-phrase: the preceding word is NOT sentence/clause-final
def midphrase(prev):
    return not re.search(r"[.?!,;:]$", prev)
weird = [(g, a, b) for g, a, b in gaps if g > 0.30 and midphrase(a)]
natural = [(g, a, b) for g, a, b in gaps if g > 0.30 and not midphrase(a)]

print(f"{len(w)} words, {dur:.1f}s, {wps:.2f} words/sec")
print(f"weird mid-phrase pauses (>0.30s): {len(weird)}")
for g, a, b in weird:
    print(f'   {g:.2f}s after "{a}" before "{b}"')
print(f"natural clause pauses (>0.30s): {len(natural)}")

if len(weird) == 0:
    print("VERDICT: cadence OK")
elif len(weird) <= 1:
    print("VERDICT: acceptable")
else:
    print("VERDICT: WEIRD — too many mid-phrase pauses; try a smoother voice "
          "(am_adam ~0.9 speed) or rephrase, then re-time.")
if wps > 3.9:
    print(f"NOTE: {wps:.2f} wps is brisk for SPP's calm tone; consider --speed 0.9.")
