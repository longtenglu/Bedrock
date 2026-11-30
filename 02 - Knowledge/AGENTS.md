# Second Brain: the LLM Wiki Schema

This folder uses the **LLM Wiki** pattern: instead of re-reading raw documents from scratch every time, AI compiles raw inputs once into interlinked Markdown pages in `wiki/` and keeps them updated as new sources arrive.

## Three Layers

1. **`raw/`**: Immutable source documents (`captures/`, `reports/`, `assets/`). Never edit original raw sources once saved.
2. **`wiki/`**: AI-maintained, interlinked Obsidian Markdown pages (`sources/`, `entities/`, `concepts/`, `syntheses/`).
3. **Catalog & Logs**: `Index.md`, `catalog/*.md`, and chronological `Log.md`.

## Page Conventions

Every `wiki/` page begins with YAML frontmatter:

```markdown
---
title: Topic Name
type: concept            # source | entity | concept | synthesis
description: One-line summary for fast search ranking
tags: [topic]
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: ["[[source-slug]]"]
---
```

- Link generously with `[[wiki-links]]` (filename without `.md`).
- Use lowercase-kebab-case filenames for `wiki/` pages.
- Mark AI synthesis or reasoning clearly as `(inference)` rather than presenting it as a direct source quote.
- Keep `raw/` untouched; update `wiki/`, `catalog/*.md`, and append to `Log.md` when ingesting.

## Operations

- **Ingest:** Save source in `raw/` -> summarize in `wiki/sources/<slug>.md` -> create/update affected `entities/` and `concepts/` -> add 1-line summary in `catalog/*.md` -> append entry to `Log.md`.
- **Query:** Run `python3 "02 - Knowledge/okf-cli.py" find "<query>"` first, read top hits, follow `[[wiki-links]]`, and cite the pages used.
- **Lint:** Periodically check for broken links, contradictions, orphan pages, or stale claims.
