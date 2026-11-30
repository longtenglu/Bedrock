#!/usr/bin/env python3
"""learn.py, append a dated, self-learned rule to a skill's `## Learned rules` section.

The skill self-learning loop: when a skill's output gets corrected, capture the one-line
rule so the skill reads it on its next run instead of repeating the same mistake.

Usage:
  learn.py <skill-name> "the rule, phrased as a correction"   # append a dated bullet
  learn.py --init <skill-name> [<skill-name> ...]             # just seed the empty section
  learn.py --list                                             # skills that already have one
"""
import sys, os, datetime

SKILLS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .claude/skills
SECTION = "## Learned rules"
PLACEHOLDER = "<!-- Append dated one-line corrections here via /learn. Read this section before each run. -->"


def skill_md(name):
    return os.path.join(SKILLS_DIR, name.strip().strip("/"), "SKILL.md")


def ensure_section(text):
    if any(ln.strip() == SECTION for ln in text.splitlines()):
        return text, False
    if text and not text.endswith("\n"):
        text += "\n"
    text += f"\n{SECTION}\n{PLACEHOLDER}\n"
    return text, True


def add_rule(name, rule=None):
    path = skill_md(name)
    if not os.path.exists(path):
        sys.exit(f"learn: no skill '{name}' at {path}")
    text = open(path, encoding="utf-8").read()
    text, created = ensure_section(text)
    if rule:
        bullet = f"- {datetime.date.today().isoformat()}: {' '.join(rule.split())}"
        lines = text.splitlines()
        idx = next(i for i, ln in enumerate(lines) if ln.strip() == SECTION)
        end = len(lines)
        for j in range(idx + 1, len(lines)):
            if lines[j].startswith("## "):
                end = j
                break
        insert_at = end
        while insert_at - 1 > idx and lines[insert_at - 1].strip() == "":
            insert_at -= 1
        lines.insert(insert_at, bullet)
        text = "\n".join(lines) + "\n"
    open(path, "w", encoding="utf-8").write(text)
    parts = []
    if created:
        parts.append(f"created '{SECTION}'")
    if rule:
        parts.append("appended rule")
    print(f"learn[{name}]: " + (", ".join(parts) if parts else "section present, no rule given"))


def list_skills():
    out = []
    for d in sorted(os.listdir(SKILLS_DIR)):
        p = os.path.join(SKILLS_DIR, d, "SKILL.md")
        if os.path.isfile(p) and SECTION in open(p, encoding="utf-8", errors="ignore").read():
            out.append(d)
    print("\n".join(out) if out else "(no skills with a Learned rules section yet)")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if argv[0] == "--list":
        list_skills()
    elif argv[0] == "--init":
        if len(argv) < 2:
            sys.exit("learn: usage: learn.py --init <skill-name> [...]")
        for s in argv[1:]:
            add_rule(s, None)
    else:
        add_rule(argv[0], " ".join(argv[1:]) if len(argv) > 1 else None)


if __name__ == "__main__":
    main(sys.argv[1:])
