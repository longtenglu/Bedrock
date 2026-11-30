---
name: eli5
description: Explain anything like the user is 5 years old. Use when they say "/eli5", "eli5 X", "explain like I'm 5", "explain this simply", "dumb this down", or "what does this actually mean" about a concept, file, folder, system, or piece of the AI OS. Takes the topic as the argument; if it lives in the OS, ground the explanation in the real files first, then explain with one everyday analogy, tiny words, and zero jargon.
---

# eli5, explain it like I'm 5

Turn any topic into an explanation a smart 5-year-old would follow. The point is not
babying, it is COMPRESSION: if it can't be said with an everyday analogy and small words,
it isn't understood yet. This is also rehearsal for the AI OS content venture, whose whole
promise is "broken-down, easy-to-implement knowledge."

## Step 1: know what you're explaining

- If the target is part of the OS (a folder, skill, system, decision), READ the real thing
  first: the relevant CLAUDE.md, SKILL.md, or decision file. For 02 - Knowledge topics run
  `python3 "02 - Knowledge/okf-cli.py" find "<topic>"` and read the top hits. Never ELI5 from
  a guess; a wrong simple explanation is worse than a complex one.
- If the target is a general concept, explain from knowledge, but say so if it is fuzzy.

## Step 2: the explanation, hard rules

1. **One core analogy**, drawn from everyday physical life (toys, kitchens, libraries,
   playgrounds, LEGO). Pick it to match the topic's real structure, then STAY inside it.
   Do not stack three different metaphors.
2. **Small words, short sentences.** If a technical word is unavoidable, translate it in
   the same breath: "a schema (the rulebook)".
3. **Story shape**: what it is, what happens when it works, what would go wrong without it.
   A 5-year-old follows sequences, not architecture diagrams.
4. **Length cap**: ~250 words for the child version. Compression is the product.
5. **Then one bridge**: end with a short "**In grown-up words:**" paragraph (2-4 sentences)
   that maps each analogy piece back to the real term, so the simple version attaches to
   the real vocabulary instead of replacing it.
6. House rules apply: no em dashes, crisp voice, no fake precision.

## Step 3: offer the ladder

Close by offering one step up ("want the 15-year-old version?"), which adds the real
terminology and one level of mechanism, still no jargon dumps.

## Optional: content mode

If the user says "make it postable" / "carousel this", hand the finished ELI5 to the
`ta-carousel-design` or `ta-carousel` flow as source copy instead of
re-explaining. ELI5 output is deliberately carousel-shaped: hook analogy, 3-5 beats, bridge.
