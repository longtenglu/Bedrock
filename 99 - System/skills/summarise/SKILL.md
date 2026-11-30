---
name: summarise
description: >
  Turn a video, article, or any source into a full-fidelity LEARNING DIGEST so the user
  can skip watching/reading it and still learn everything it teaches. NOT a 3-bullet TL;DR:
  it captures every idea, framework, step, example, number, and on-screen-only detail in the
  order it's taught, plus takeaways tailored to the user's goals. Use when they paste a YouTube/Loom/Zoom
  URL, an article link, or a local file and says "summarise this", "summarize", "/summarise",
  "I don't want to watch this but need everything in it", "give me the learnings", "TL;DW",
  "break this down so I don't have to watch it", or "what do I need to know from this".
  For a video it ALWAYS watches the frames (via the watch skill) so nothing visual is lost —
  never transcript-only unless the user says words-only.
---

# summarise — learn everything, skip the source

The promise: the user hands over a video or article, and gets back a digest so complete he
never has to open the original. A shallow TL;DR fails this. The bar is: **if he studies the
digest, he knows what he'd know from watching, minus the wasted hour.**

This skill is an orchestrator. It picks the right extractor, then does the real work: a
faithful, structured distillation, not a compression.

## Step 1 — get the source in (route by type)

- **Video** (YouTube / Loom / Zoom / local file) → use the **`watch`** skill. Non-negotiable
  for video: it reads the FRAMES + transcript, so on-screen code, slides, diagrams, charts,
  and b-roll survive. A transcript-only summary of a video silently drops half the teaching.
  Only skip frames if the user explicitly says "words only".
- **Article / web page** → use the **`web-scrape`** skill.
- **YouTube where the user explicitly wants words-only, no visuals** → `youtube-transcript`.
- **PDF / doc already on disk** → Read it directly.

If the source type is ambiguous, ask once; otherwise route and proceed (bias to action).

## Step 2 — write the digest (this is the point)

Read EVERYTHING the extractor produced (transcript + every frame, in order) before writing.
Then produce this structure. Keep a crisp, direct voice: no em dashes, no hype.

1. **One-line what-it-is** — source, creator, length, and the single sentence of what it teaches.
2. **TL;DR (3-5 sentences)** — the core thesis and payoff. Someone who reads only this should
   already be oriented.
3. **The core ideas, in teaching order** — the spine of the digest. Walk through every distinct
   point the source makes, in sequence, with enough of the reasoning that the user understands WHY,
   not just what. Don't collapse three ideas into one bullet to look tidy. Fidelity over brevity.
4. **Frameworks / steps / how-to** — if it teaches a process, method, or numbered system,
   reproduce it in full so it's actionable without the video. This is usually the highest-value block.
5. **Examples, data, names, quotes** — concrete specifics: numbers, tools named, people cited,
   a sharp verbatim line. These are what make a summary trustworthy and what shallow ones drop.
6. **On-screen only** — anything the frames showed that the words didn't carry: a diagram, a UI,
   code, a chart, a demo result. Label it so the user knows it came from watching, not the transcript.
7. **Actionable Takeaways** — the honest operator layer. What actually applies to the AI OS
   the user's active projects and priorities (`01 - Profile/Focus Now.md`). Blunt and practical.
   If nothing applies, say so.

Scale the depth to the source: a 5-minute clip gets a tight digest; a 90-minute talk or course
gets a long one. Never pad, never truncate to hit a length. Cite timestamps or frame moments for
anything a reader might want to jump back to.

## Step 3 — save + offer to ingest

- Write the digest to a durable file (default: the working dir the extractor used, or the
  scratchpad if the user wants it disposable), with a plain descriptive name.
- Then ask: **"Want me to save this into 02 - Knowledge?"** If yes, ingest per
  `02 - Knowledge/AGENTS.md` (source summary → `raw/`, update the entity/concept pages it touches,
  refresh `index.md`, append `log.md`).

## Pitfalls
- Do NOT summarise a video from the transcript alone. Route through `watch` and READ the frames.
- Do NOT flatten distinct ideas to look concise. The user's whole reason for this skill is to
  NOT lose anything by skipping the source. Completeness is the feature.
- Do NOT invent structure the source doesn't have. If it's a rambling talk, the digest imposes
  order but never fabricates points it didn't make.
- Keep it crisp and direct. No em dashes anywhere.
