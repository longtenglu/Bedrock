---
name: learn
description: Capture a correction as a durable rule on the skill that made the mistake, so it self-improves. Use when the user corrects a skill's output ("no, never do X", "you always get Y wrong", "remember for next time the carousel should..."), or at session wrap-up when a skill clearly drifted. Appends a dated one-line rule to that skill's `## Learned rules` section, which the skill reads on its next run. Triggers on "/learn", "remember that for the <skill> skill", "add a rule to <skill>".
---

# learn, the skill self-learning loop

Skills are only as good as the corrections you feed back. When a skill's output is wrong and
the user tells you the fix, write that fix onto the skill itself as a dated rule. Next run, the
skill reads its own `## Learned rules` and avoids repeating the mistake. This is how a skill
compounds instead of making the same error forever.

## Capture a rule
```bash
python3 ".claude/skills/learn/learn.py" <skill-name> "phrase the correction as an instruction"
```
- Phrase it as a forward instruction, not a story: "Lead carousels with the pain, not the brand."
  not "the user didn't like that slide 1 had the wrong company title."
- Keep it to one line. The date is added automatically.
- The named skill must exist (a folder under `.claude/skills/`). The section is created if absent.

## Seed / list
```bash
python3 ".claude/skills/learn/learn.py" --init <skill-name>   # add an empty section
python3 ".claude/skills/learn/learn.py" --list                # which skills have one
```

## When to reach for it (judgment)
- Only durable, repeatable corrections, house style, a recurring factual/format error, a
  positioning line. Not one-off task details.
- A skill should READ its `## Learned rules` near the top of every run and obey them. When you
  invoke any skill that has the section, treat those bullets as hard constraints.
- In the `self-maintain` pass, if a skill was corrected this session, capture it
  here rather than letting the lesson evaporate.

## Learned rules
<!-- Append dated one-line corrections here via /learn. Read this section before each run. -->
