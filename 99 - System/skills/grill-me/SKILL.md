---
name: grill-me
description: Relentlessly interview the user one question at a time to extract everything in their head about a topic, plan, process, or decision, and checkpoint it to a saved brainstorm doc so nothing is lost. Use when they say "grill me", "grill me about X", "interview me", "extract this from my head", "help me think this through", or when they are about to build a skill / context file / project and a 5-minute brain dump would not be deep enough. Re-run to update an existing brainstorm when something changes.
---

# Grill Me

The model is the same for everyone. What makes the user's outputs sound authentic is
**context** - his taste, voice, and decisions. The bottleneck is always extraction: getting
what is in his head into the system. A quick brain dump is never enough. This skill fixes
that by interviewing him relentlessly, one question at a time, and checkpointing every
answer to disk so a long session never loses earlier answers.

Original concept by Matt PCO. This version adds per-answer checkpointing and folds results
back into the AI OS context files and skills.

## Core behaviour

1. **Interview relentlessly until shared understanding.** Walk down each branch of the
   decision tree, resolving dependencies between decisions one at a time. Do not move on
   while a branch still has holes.

2. **One question at a time.** Never batch questions. Ask, wait for the answer, then ask
   the next. This keeps him thinking deeply instead of giving shallow list answers.

3. **Always offer a recommended answer.** For each question, give your own recommended
   answer (and a one-line why) so he can react, agree, or correct rather than starting
   from a blank page. This is faster and surfaces his real taste through disagreement.

4. **Explore before you ask.** If a question can be answered by reading the existing
   context files, decision logs, or notes in the vault, read them instead of asking. Only
   ask about what is genuinely in his head and not on disk.

5. **Checkpoint after every answer.** After each answer, write it back to the brainstorm
   doc immediately (see below). Do not wait until the end. As the session runs long the
   doc, not your memory, is the source of truth.

6. **Be blunt.** This is per his house rules. Challenge weak answers, call out hand-waving,
   push on "I'm not sure" instead of accepting it. The goal is no gaps, not a comfortable
   chat.

## The checkpoint doc

At the **start** of the session, create a `brainstorms/` folder at the root of the current
domain or project (e.g. `03 - Projects/<project>/brainstorms/`, or the project folder you are working
in). If it already exists, just add a file. Name the file `(C) <topic-kebab>.md` per the
AI OS file-handling rule (plain descriptive names; the `(C)` prefix was dropped 2026-07-26).

Structure the doc like this and update it live:

```markdown
# <Topic> - Grill Me session
Date: <today's date>   Domain: <Personal / Work / Project>

## Summary
<2-4 sentences, the shared understanding so far. Rewrite as it sharpens.>

## Key decisions
- <decision> - <one-line rationale>

## Q&A log
**Q:** <question>
**A:** <his answer, in his words>

## Key highlights
- <the non-obvious, quotable, taste-revealing things worth keeping>

## Open flags
- <things he could not answer well, or that another person owns. Who to ask, what to get,
  then come back and update this doc.>
```

The **Open flags** section matters: when he cannot explain something as well as the real
owner of that process can, do not paper over it. Flag it, name who to ask and what to
fetch, and note it as a gap to close later.

## Ending the session

Stop when you both agree there are no meaningful gaps left (could be 5 questions, could be
30+). Then:

1. Finalise the doc (clean Summary, Key decisions, Highlights, Open flags).
2. **Look for what this should improve.** Scan for existing context files, skills, or docs
   this new knowledge belongs in (e.g. `01 - Profile/*`, a relevant skill in
   `99 - System/skills/`, a project CLAUDE.md). List them and offer to update
   each one. Do not edit his existing notes without asking first (house rule).
3. Confirm before writing into anything beyond the brainstorm doc.

## Re-running

To update later: "grill me again about <topic>, here is what changed." Open the existing
brainstorm doc, grill only the deltas, update the doc, then re-offer to fold changes into
the downstream files and skills.

## Voice

No em dashes anywhere, including in the brainstorm doc (house rule). Use commas, colons,
parentheses, or periods. Match his voice: crisp and direct for business topics, reflective
and candid for personal ones.
