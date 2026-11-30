---
name: web-scrape
description: Reliable open-source web scraper with smart engine selection. Use this skill for fetching and cleaning web content (articles, docs, JS-rendered pages, anything URL-shaped). Triggers on requests like "scrape this URL", "extract the article", "get the content of this page", "fetch this link", "pull text from". Free, no API key. Fallback chain: crawl4ai (when installed) -> trafilatura -> simple HTTP -> browser.
---

# web-scrape

Reliable, free, no-API-key web content extraction. Wraps a smart engine-selection pipeline so you don't have to think about which tool fits the URL.

The portable script lives at `.claude/skills/web-scrape/scripts/scrape.py`. It has no external
dependency and runs from Claude, Codex, cron, or a plain shell.

## Engine selection (in order)

1. **crawl4ai** (default for unknown / JS-rendered pages), headless browser, handles SPAs and lazy-loaded content. Best general-purpose choice.
2. **trafilatura** (default for article-style URLs, blogs, news, Wikipedia, Medium), no browser, fast, returns clean markdown with no nav/footer noise.
3. **simple_http** (stdlib fallback), for raw text and simple static pages.
4. **browser control** (last resort), interactive pages that need JavaScript, clicks, or login.

## When to use which engine (cheat sheet)

- **News article, blog post, Wikipedia** -> trafilatura (fastest, cleanest)
- **JS-rendered SPA, e-commerce, dashboards** -> crawl4ai
- **GitHub raw, plain JSON APIs, text files** -> simple_http
- **PDFs** -> the `pdf` skill
- **Login walls, paginated content needing clicks** -> the active harness's browser tool

## Optional crawl4ai install

```bash
pip install crawl4ai trafilatura
crawl4ai-setup  # downloads Chromium headless shell
```

## How to invoke

```bash
python ".claude/skills/web-scrape/scripts/scrape.py" URL [--engine ...] [--output file.md] [--json] [--quiet]
```

## Pitfalls

- crawl4ai returns a lot of nav/footer cruft by default; trafilatura strips it. If crawl4ai output is messy, fall back to trafilatura for article-style URLs.
- trafilatura returns empty for SPA pages that need JS to render. If you get < 100 chars, switch to crawl4ai.
- Some sites block headless browsers; the script surfaces the failure and you fall back to
  the active harness's browser tool.
- For PDFs use the `pdf` skill. The scraper deliberately refuses binary PDF content.
- Rate-limit: don't hammer one site. For bulk jobs add a 1-2s sleep between calls.

## Learned rules
<!-- Append dated one-line corrections here via /learn. Read this section before each run. -->
- 2026-07-30: Hermes was retired. The script moved into this skill. Local trafilatura and
  simple HTTP are the portable default; use the active harness's browser tool for JS and login.
