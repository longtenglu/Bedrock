#!/usr/bin/env python3
"""okf-cli.py - command line navigator for this Second Brain.

The vault follows Open Knowledge Format conventions: plain Markdown pages, a
small YAML frontmatter block on each one, and an index page for orientation.
That is all an agent needs, so this tool has no dependencies, no database, no
embeddings, and no network calls. It is standard library Python and it always
operates on the folder it lives in, so it can be run from anywhere.

    python3 okf-cli.py index [subpath]   # table of contents, or one subfolder
    python3 okf-cli.py read <path>       # print a single page
    python3 okf-cli.py find "<query>"    # ranked keyword search over the vault

Output is deliberately terse: it is meant to be read by an AI agent that is
paying attention cost for every line.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Folders that hold pages, plus vault level files worth searching.
PAGE_FOLDERS = ("wiki", "catalog", "mounts")
LOOSE_PAGES = ("Index.md", "Log.md")

# What one keyword hit is worth, per field.
WEIGHT_TITLE = 8
WEIGHT_DESCRIPTION = 5
WEIGHT_TAGS = 4
WEIGHT_TYPE = 2
WEIGHT_BODY = 1
BODY_HIT_CAP = 5  # a long page should not win on volume alone
ALL_TOKENS_IN_TITLE_BONUS = 6

WORD = re.compile(r"[a-z0-9][a-z0-9'-]*")


def words(text: str) -> list[str]:
    """Lowercase word tokens, for scoring."""
    return WORD.findall(text.lower())


@dataclass
class Page:
    """One Markdown page, its frontmatter, and its body."""

    path: Path
    title: str = ""
    ptype: str = ""
    description: str = ""
    tags: list[str] = field(default_factory=list)
    body: str = ""

    @property
    def handle(self) -> str:
        """Vault relative, extension free name that `read` accepts back."""
        rel = self.path.relative_to(ROOT).as_posix()
        return rel[:-3] if rel.endswith(".md") else rel

    @classmethod
    def load(cls, path: Path) -> "Page":
        page = cls(path=path, title=path.stem.replace("-", " ").replace("_", " "))
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        body_start = 0
        if lines and lines[0].strip() == "---":
            for n in range(1, len(lines)):
                if lines[n].strip() == "---":
                    body_start = n + 1
                    page.read_frontmatter(lines[1:n])
                    break
        page.body = "\n".join(lines[body_start:])
        return page

    def read_frontmatter(self, lines: list[str]) -> None:
        for line in lines:
            if ":" not in line or line[:1] in (" ", "\t", "#"):
                continue
            key, _, value = line.partition(":")
            key = key.strip().lower()
            value = value.strip().strip("\"'")
            if key == "title" and value:
                self.title = value
            elif key == "type":
                self.ptype = value
            elif key == "description":
                self.description = value
            elif key == "tags":
                self.tags = [
                    tag.strip().strip("\"'")
                    for tag in value.strip("[]").split(",")
                    if tag.strip("[] \"'")
                ]

    def rank(self, tokens: list[str]) -> int:
        title = words(self.title)
        description = words(self.description)
        tags = words(" ".join(self.tags))
        ptype = words(self.ptype)
        body = Counter(words(self.body))
        score = 0
        every_token_in_title = bool(tokens)
        for token in tokens:
            score += (
                title.count(token) * WEIGHT_TITLE
                + description.count(token) * WEIGHT_DESCRIPTION
                + tags.count(token) * WEIGHT_TAGS
                + ptype.count(token) * WEIGHT_TYPE
                + min(body.get(token, 0), BODY_HIT_CAP) * WEIGHT_BODY
            )
            if token not in title:
                every_token_in_title = False
        if len(tokens) > 1 and every_token_in_title:
            score += ALL_TOKENS_IN_TITLE_BONUS
        return score

    def preview(self, tokens: list[str], width: int = 170) -> str:
        """One line of context around the first keyword that appears in the body."""
        lowered = self.body.lower()
        at = next((lowered.find(token) for token in tokens if token in lowered), -1)
        if at < 0:
            return " ".join(self.body.split())[:width] or "(empty page)"
        start = max(0, at - width // 2)
        clip = " ".join(self.body[start : start + width].split())
        prefix = "..." if start > 0 else ""
        suffix = "..." if start + width < len(self.body) else ""
        return f"{prefix}{clip}{suffix}"


def vault_pages() -> list[Page]:
    """Every page in the vault, in a stable order."""
    paths: list[Path] = []
    for folder in PAGE_FOLDERS:
        paths.extend(sorted((ROOT / folder).rglob("*.md")))
    paths.extend(ROOT / name for name in LOOSE_PAGES if (ROOT / name).is_file())
    pages = []
    for path in paths:
        try:
            pages.append(Page.load(path))
        except OSError:
            continue
    return pages


def inside(target: Path) -> bool:
    """Reject anything that escapes the vault."""
    try:
        target.resolve().relative_to(ROOT)
    except ValueError:
        return False
    return True


def cmd_index(subpath: str | None) -> int:
    target = ROOT if subpath is None else ROOT / subpath
    if not inside(target) or not target.exists():
        available = ", ".join(sorted(p.name for p in ROOT.iterdir() if not p.name.startswith(".")))
        print(f"not found: {subpath}\nTop level: {available}")
        return 1
    if target.is_file():
        print(target.read_text(encoding="utf-8", errors="replace"))
        return 0

    for candidate in ("index.md", "Index.md"):
        listing = target / candidate
        if listing.is_file():
            print(listing.read_text(encoding="utf-8", errors="replace").rstrip())
            print()

    folders = sorted(d.name for d in target.iterdir() if d.is_dir() and not d.name.startswith("."))
    pages = [Page.load(p) for p in sorted(target.rglob("*.md"))]
    print(f"# Contents of {target.relative_to(ROOT).as_posix() or '.'}")
    if folders:
        print("folders: " + ", ".join(folders))
    if not pages:
        print("pages: (none yet)")
    for page in pages:
        kind = f"[{page.ptype}] " if page.ptype else ""
        summary = f" - {page.description}" if page.description else ""
        print(f"  {page.handle}  {kind}{page.title}{summary}")
    return 0


def cmd_read(given: str) -> int:
    clean = given.strip().lstrip("./").removesuffix(".md")
    for candidate in (ROOT / f"{clean}.md", ROOT / "wiki" / f"{clean}.md"):
        if inside(candidate) and candidate.is_file():
            print(candidate.read_text(encoding="utf-8", errors="replace"))
            return 0

    stem = Path(clean).stem.lower()
    for page in vault_pages():
        if page.path.stem.lower() == stem or page.title.lower() == given.strip().lower():
            print(page.path.read_text(encoding="utf-8", errors="replace"))
            return 0

    print(f"no page at: {given}\nTry: python3 okf-cli.py index")
    return 1


def cmd_find(query: str, limit: int) -> int:
    tokens = words(query)
    if not tokens:
        print('usage: python3 okf-cli.py find "<query>"')
        return 1
    scored = [(page.rank(tokens), page) for page in vault_pages()]
    hits = sorted(((s, p) for s, p in scored if s > 0), key=lambda pair: (-pair[0], pair[1].handle))
    if not hits:
        print(f"nothing matched: {query}\nThe vault may not have this topic yet. Try: python3 okf-cli.py index")
        return 1
    print(f"{len(hits)} page(s) matched, showing top {min(limit, len(hits))}\n")
    for position, (score, page) in enumerate(hits[:limit], start=1):
        kind = f"  [{page.ptype}]" if page.ptype else ""
        print(f"{position}. {score:>4}  {page.handle}{kind}")
        print(f"   {page.title}")
        print(f"   {page.preview(tokens)}\n")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="okf-cli.py",
        description="Navigate and search this Second Brain from the command line.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_index = sub.add_parser("index", help="print the table of contents, or one subfolder")
    p_index.add_argument("subpath", nargs="?", help="for example: wiki or catalog")

    p_read = sub.add_parser("read", help="print one page")
    p_read.add_argument("path", help="for example: wiki/concepts/context-engineering")

    p_find = sub.add_parser("find", help="ranked keyword search")
    p_find.add_argument("query")
    p_find.add_argument("--limit", type=int, default=8, help="hits to show (default 8)")

    args = parser.parse_args(argv)
    if args.command == "index":
        return cmd_index(args.subpath)
    if args.command == "read":
        return cmd_read(args.path)
    return cmd_find(args.query, args.limit)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
