#!/usr/bin/env python3
"""
scrape.py: Smart web scraper with engine selection.

Usage:
    python scrape.py URL [URL2 ...] [options]

Options:
    --engine {auto|crawl4ai|trafilatura|simple_http}
                          Force a specific engine. Default: auto.
    --output FILE         Write markdown to FILE (one file per URL, .md extension
                          added if missing).
    --json                Output structured JSON with engine, status, length, content.
    --quiet               Just print the markdown, no headers.
    --max-chars N         Truncate output to N characters (default 20000).
    --timeout SECONDS     Per-URL timeout (default 60).

Auto engine selection:
    1. If URL looks like an article (wikipedia.org, /blog/, /article/, /news/, /post/, medium.com, substack.com)
       or the domain is in ARTICLE_DOMAINS -> trafilatura first.
    2. Otherwise -> crawl4ai first.
    3. If primary returns < 200 chars or fails -> try the other.
    4. If both fail -> fall back to simple_http.
    5. Last resort -> error message with manual fallback hint.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse
from urllib.request import Request, urlopen


# Heuristic: domains/paths that look like articles, where trafilatura tends to win
ARTICLE_DOMAINS = {
    "wikipedia.org", "en.wikipedia.org", "medium.com", "substack.com",
    "nytimes.com", "wsj.com", "bbc.com", "bbc.co.uk", "theguardian.com",
    "reuters.com", "bloomberg.com", "cnbc.com", "techcrunch.com",
    "theverge.com", "arstechnica.com", "wired.com", "vice.com",
    "hbr.org", "aeon.co", "psyche.co", "noemamag.com", "quantamagazine.org",
}

ARTICLE_PATH_HINTS = re.compile(
    r"(/blog/|/article/|/articles/|/news/|/post/|/posts/|/story/|/stories/)",
    re.IGNORECASE,
)

RAW_HINTS = re.compile(r"\.(md|txt|json|csv|xml)(\?|$)", re.IGNORECASE)


@dataclass
class ScrapeResult:
    url: str
    engine: str
    status: str  # "ok" | "fallback" | "failed"
    length: int = 0
    content: str = ""
    error: Optional[str] = None
    elapsed_ms: int = 0


def looks_like_article(url: str) -> bool:
    p = urlparse(url)
    if p.netloc.lower() in ARTICLE_DOMAINS:
        return True
    if ARTICLE_PATH_HINTS.search(p.path):
        return True
    return False


def is_simple_endpoint(url: str) -> bool:
    return bool(RAW_HINTS.search(url))


# --- Engine 1: trafilatura ------------------------------------------------

def scrape_trafilatura(url: str, timeout: int = 60) -> ScrapeResult:
    """Best for articles, blogs, news, Wikipedia. No browser needed."""
    t0 = time.time()
    try:
        from trafilatura import extract, fetch_url
        downloaded = fetch_url(url)
        if not downloaded:
            return ScrapeResult(url=url, engine="trafilatura", status="failed",
                                 error="fetch_url returned None", elapsed_ms=int((time.time()-t0)*1000))
        result = extract(downloaded,
                         include_comments=False,
                         include_tables=False,
                         output_format="markdown",
                         with_metadata=False)
        if not result or len(result.strip()) < 50:
            return ScrapeResult(url=url, engine="trafilatura", status="failed",
                                 content=result or "",
                                 error=f"Extraction yielded {len(result or '')} chars (likely JS-rendered SPA)",
                                 elapsed_ms=int((time.time()-t0)*1000))
        return ScrapeResult(url=url, engine="trafilatura", status="ok",
                             content=result, length=len(result),
                             elapsed_ms=int((time.time()-t0)*1000))
    except Exception as e:
        return ScrapeResult(url=url, engine="trafilatura", status="failed",
                             error=f"{type(e).__name__}: {e}",
                             elapsed_ms=int((time.time()-t0)*1000))


# --- Engine 2: crawl4ai ----------------------------------------------------

async def _crawl4ai_async(url: str, timeout: int) -> ScrapeResult:
    from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, CacheMode
    t0 = time.time()
    try:
        config = CrawlerRunConfig(
            verbose=False,
            cache_mode=CacheMode.BYPASS,
            page_timeout=timeout * 1000,
        )
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url, config=config)
            if not result.success:
                return ScrapeResult(url=url, engine="crawl4ai", status="failed",
                                     error=result.error_message or "unknown",
                                     elapsed_ms=int((time.time()-t0)*1000))
            md = result.markdown or ""
            # crawl4ai with default extraction returns nav cruft. Light cleanup:
            md = _strip_crawl4ai_cruft(md)
            if len(md.strip()) < 100:
                return ScrapeResult(url=url, engine="crawl4ai", status="failed",
                                     content=md, error="Empty after cruft-strip",
                                     elapsed_ms=int((time.time()-t0)*1000))
            return ScrapeResult(url=url, engine="crawl4ai", status="ok",
                                 content=md, length=len(md),
                                 elapsed_ms=int((time.time()-t0)*1000))
    except Exception as e:
        return ScrapeResult(url=url, engine="crawl4ai", status="failed",
                             error=f"{type(e).__name__}: {e}",
                             elapsed_ms=int((time.time()-t0)*1000))


def scrape_crawl4ai(url: str, timeout: int = 60) -> ScrapeResult:
    """Best for JS-rendered pages, SPAs, e-commerce. Needs Chromium."""
    return asyncio.run(_crawl4ai_async(url, timeout))


_NAV_RE = re.compile(
    r"^(\s*[\*\-] \[[^\]]+\]\([^)]+\)\s*$\n)+",
    re.MULTILINE,
)
_JUMP_TO_CONTENT_RE = re.compile(r"\[Jump to content\]\([^\)]+\)\n?", re.IGNORECASE)


def _strip_crawl4ai_cruft(md: str) -> str:
    """Light cleanup: jump-to-content, nav bullet lists. Not aggressive."""
    md = _JUMP_TO_CONTENT_RE.sub("", md)
    # Drop leading nav-like list blocks (rough heuristic: lines that are all
    # bullets with markdown links, > 5 in a row at the top)
    lines = md.split("\n")
    out = []
    skipped_block = False
    nav_count = 0
    for line in lines:
        if not skipped_block and re.match(r"^\s*[\*\-] \[[^\]]+\]\(", line):
            nav_count += 1
            if nav_count >= 4:
                skipped_block = True
            continue
        if skipped_block and re.match(r"^\s*[\*\-] \[[^\]]+\]\(", line):
            continue
        if skipped_block and line.strip() == "":
            continue
        skipped_block = False
        nav_count = 0
        out.append(line)
    return "\n".join(out)


# --- Engine 3: simple HTTP ------------------------------------------------

def scrape_simple_http(url: str, timeout: int = 60) -> ScrapeResult:
    """Portable stdlib fallback for raw text and simple HTML pages."""
    t0 = time.time()
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 AI-OS-Web-Scrape/1.0"})
        with urlopen(req, timeout=timeout) as response:
            content_type = response.headers.get_content_type()
            raw = response.read(2_000_000)
            charset = response.headers.get_content_charset() or "utf-8"
        if content_type == "application/pdf":
            return ScrapeResult(
                url=url,
                engine="simple_http",
                status="failed",
                error="PDF detected; use the pdf skill",
                elapsed_ms=int((time.time()-t0)*1000),
            )
        text = raw.decode(charset, errors="replace")
        if content_type == "text/html":
            try:
                from trafilatura import extract
                text = extract(
                    text,
                    include_comments=False,
                    include_tables=False,
                    output_format="markdown",
                    with_metadata=False,
                ) or ""
            except Exception:
                text = re.sub(r"<[^>]+>", " ", text)
                text = re.sub(r"\s+", " ", text).strip()
        if len(text.strip()) < 50:
            return ScrapeResult(
                url=url,
                engine="simple_http",
                status="failed",
                content=text,
                error=f"HTTP fallback yielded {len(text)} chars",
                elapsed_ms=int((time.time()-t0)*1000),
            )
        return ScrapeResult(
            url=url,
            engine="simple_http",
            status="ok",
            content=text,
            length=len(text),
            elapsed_ms=int((time.time()-t0)*1000),
        )
    except Exception as e:
        return ScrapeResult(url=url, engine="simple_http", status="failed",
                             error=f"{type(e).__name__}: {e}",
                             elapsed_ms=int((time.time()-t0)*1000))


# --- Orchestrator ----------------------------------------------------------

def scrape(url: str, *, engine: str = "auto", timeout: int = 60, max_chars: int = 20000) -> ScrapeResult:
    """Try engines in priority order, fall back as needed."""
    if engine == "auto":
        engines = _auto_engines(url)
    else:
        engines = [engine]

    last: Optional[ScrapeResult] = None
    for i, e in enumerate(engines):
        if e == "trafilatura":
            r = scrape_trafilatura(url, timeout=timeout)
        elif e == "crawl4ai":
            r = scrape_crawl4ai(url, timeout=timeout)
        elif e == "simple_http":
            r = scrape_simple_http(url, timeout=timeout)
        else:
            continue
        if r.status == "ok":
            if i > 0:
                r.status = "fallback"
            r.content = r.content[:max_chars]
            r.length = len(r.content)
            return r
        last = r
    if last:
        last.content = ""
        last.length = 0
    return last or ScrapeResult(url=url, engine="none", status="failed", error="No engines tried")


def _auto_engines(url: str) -> list[str]:
    if is_simple_endpoint(url):
        return ["simple_http", "trafilatura", "crawl4ai"]
    if looks_like_article(url):
        return ["trafilatura", "crawl4ai", "simple_http"]
    return ["crawl4ai", "trafilatura", "simple_http"]


# --- CLI -------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="Smart web scraper with engine selection.")
    p.add_argument("urls", nargs="+", help="One or more URLs to scrape")
    p.add_argument("--engine", choices=["auto", "crawl4ai", "trafilatura", "simple_http"],
                   default="auto", help="Force an engine (default: auto)")
    p.add_argument("--output", "-o", help="Write output to file (one .md per URL)")
    p.add_argument("--json", action="store_true", help="Output structured JSON")
    p.add_argument("--quiet", "-q", action="store_true", help="Suppress headers, print only markdown")
    p.add_argument("--max-chars", type=int, default=20000, help="Truncate output to N chars (default 20000)")
    p.add_argument("--timeout", type=int, default=60, help="Per-URL timeout in seconds (default 60)")
    args = p.parse_args()

    results: list[ScrapeResult] = []
    for url in args.urls:
        if not args.quiet and not args.json:
            print(f"\n=== {url} ===\n", file=sys.stderr)
        r = scrape(url, engine=args.engine, timeout=args.timeout, max_chars=args.max_chars)
        results.append(r)

    if args.json:
        print(json.dumps([r.__dict__ for r in results], indent=2, ensure_ascii=False))
        return

    if args.output:
        # Single file -> first URL; multiple URLs -> write each to <slug>.md
        if len(args.urls) == 1:
            out_path = Path(args.output)
            if out_path.suffix == "":
                out_path = out_path.with_suffix(".md")
            out_path.write_text(results[0].content or f"(scrape failed: {results[0].error})")
            print(f"Wrote {results[0].length} chars to {out_path}", file=sys.stderr)
        else:
            for url, r in zip(args.urls, results):
                slug = re.sub(r"[^a-z0-9]+", "-", url.lower())[:60].strip("-")
                out_path = Path(args.output) / f"{slug}.md"
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(r.content or f"(scrape failed: {r.error})")
                print(f"Wrote {r.length} chars to {out_path}", file=sys.stderr)
        return

    # Default: print content, with brief engine/status header per URL
    for url, r in zip(args.urls, results):
        if not args.quiet:
            tag = "ok" if r.status == "ok" else f"{r.status}: {r.error}"
            print(f"# {url}", file=sys.stderr)
            print(f"# engine={r.engine} status={tag} chars={r.length} elapsed={r.elapsed_ms}ms", file=sys.stderr)
            print(file=sys.stderr)
        print(r.content or f"(no content; error: {r.error})")
        if url is not args.urls[-1]:
            print(file=sys.stdout)


if __name__ == "__main__":
    main()
