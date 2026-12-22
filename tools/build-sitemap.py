#!/usr/bin/env python3
"""Generate sitemap.xml from the pages in this repo.

The sitemap is generated, not hand written, so it cannot drift from the site.
Run it from anywhere:

    python3 tools/build-sitemap.py --check   # report only, write nothing
    python3 tools/build-sitemap.py           # rewrite sitemap.xml

Rules
-----
* Every root-level .html file is a candidate.
* A page is left out when it is in EXCLUDED below, or when it carries
  <meta name="robots" content="noindex">. Excluded pages that are HTML must
  actually carry that meta; the script stops if one does not, so a page cannot
  quietly become indexable.
* lastmod is the author date of the last commit that touched the file, in
  W3C date form. It is not today's date.
* No changefreq and no priority: Google ignores both.
* The canonical of every included page must equal the URL written here. A
  mismatch is reported and the run fails rather than one side winning silently.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys

BASE = "https://svfear.github.io/"

# never in the sitemap
EXCLUDED = {
    "404.html",                      # error page
    "index-classic.html",            # superseded home page, nothing links to it
    "googlef2ba1d353c991d65.html",   # Search Console verification file, plain text
}

# excluded files that are not HTML and cannot carry a robots meta
NON_HTML = {"googlef2ba1d353c991d65.html"}

CANONICAL = re.compile(r'<link rel="canonical" href="([^"]*)"')
NOINDEX = re.compile(r'<meta name="robots" content="[^"]*noindex[^"]*"')


def url_for(name: str) -> str:
    return BASE if name == "index.html" else BASE + name


def last_commit_date(path: pathlib.Path, root: pathlib.Path) -> str:
    out = subprocess.run(
        ["git", "log", "-1", "--format=%ad", "--date=short", "--", path.name],
        cwd=root, capture_output=True, text=True, check=True,
    ).stdout.strip()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="report only, write nothing")
    args = ap.parse_args()

    root = pathlib.Path(__file__).resolve().parent.parent
    included: list[tuple[str, str, str]] = []
    excluded: list[tuple[str, str]] = []
    problems: list[str] = []

    for path in sorted(root.glob("*.html")):
        name = path.name
        text = path.read_text(encoding="utf-8")
        has_noindex = bool(NOINDEX.search(text))
        if name in EXCLUDED or has_noindex:
            if name not in NON_HTML and not has_noindex:
                problems.append(f"{name} is excluded but has no noindex meta")
            why = "excluded by rule" if name in EXCLUDED else "carries noindex"
            excluded.append((name, why))
            continue
        canon = CANONICAL.search(text)
        if not canon:
            problems.append(f"{name} has no canonical")
            continue
        if canon.group(1) != url_for(name):
            problems.append(f"{name}: canonical {canon.group(1)} != sitemap {url_for(name)}")
            continue
        included.append((name, url_for(name), last_commit_date(path, root)))

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for name, url, lastmod in included:
        lines += ["  <url>", f"    <loc>{url}</loc>", f"    <lastmod>{lastmod}</lastmod>", "  </url>"]
    lines.append("</urlset>")
    body = "\n".join(lines) + "\n"

    for name, why in excluded:
        print(f"excluded  {name}: {why}")
    print(f"included  {len(included)} page(s)")
    for name, url, lastmod in included:
        print(f"          {url}  lastmod {lastmod}")
    for p in problems:
        print(f"PROBLEM   {p}")

    target = root / "sitemap.xml"
    old = target.read_text(encoding="utf-8") if target.exists() else ""
    if body == old:
        print("\nsitemap.xml already current")
    elif args.check:
        print("\nsitemap.xml would be rewritten")
    else:
        target.write_text(body, encoding="utf-8")
        print("\nsitemap.xml rewritten")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
