#!/usr/bin/env python3
"""Move the site to a different base URL in one edit.

The pages are hand-written, so the base URL is repeated in every head: canonical,
og:url, og:image, twitter:image and the JSON-LD breadcrumbs, plus sitemap.xml,
robots.txt and README.md. This script is the one place that base lives. Set the
two constants below, run it from the repo root, and every reference is rewritten
in one pass.

    python3 tools/set-site-base.py --check   # report only, change nothing
    python3 tools/set-site-base.py           # rewrite, then report what is left

Three kinds of reference are handled:

1. absolute URLs that start with the old base, with or without a trailing slash
2. the same host and path written without a scheme, as it appears in prose and
   link text
3. root-relative links that start with the old path, "/cyberseeker/...", which
   break on a move to the root site just as absolute ones do

resume.pdf is binary and carries link annotations to the old base. It is
reported, never rewritten: regenerate the PDF from its source instead.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

OLD_BASE = "https://svfear.github.io/cyberseeker/"
NEW_BASE = "https://svfear.github.io/cyberseeker/"

TEXT_SUFFIXES = {".html", ".xml", ".txt", ".md", ".json", ".css", ".js"}
SKIP_DIRS = {".git", "node_modules"}
SKIP_FILES = {"tools/set-site-base.py"}
BINARY_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".ico", ".woff2"}


def split_base(base: str) -> tuple[str, str, str]:
    scheme, rest = base.split("://", 1)
    host, path = rest.split("/", 1)
    return scheme, host, "/" + path


def passes() -> list[tuple[str, str]]:
    """Longest form first, so each occurrence is rewritten exactly once."""
    out = []
    if OLD_BASE != NEW_BASE:
        out.append((OLD_BASE, NEW_BASE))
        out.append((OLD_BASE.rstrip("/"), NEW_BASE.rstrip("/")))
        old_scheme, old_host, old_path = split_base(OLD_BASE)
        new_scheme, new_host, new_path = split_base(NEW_BASE)
        out.append((old_host + old_path.rstrip("/"), new_host + new_path.rstrip("/")))
        if old_path != new_path:
            out.append((f'"{old_path}', f'"{new_path}'))
    return out


def rewrite(text: str, pairs: list[tuple[str, str]]) -> tuple[str, int]:
    hits = 0
    for old, new in pairs:
        n = text.count(old)
        if n:
            hits += n
            text = text.replace(old, new)
    return text, hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only, write nothing")
    args = ap.parse_args()

    root = pathlib.Path(__file__).resolve().parent.parent
    pairs = passes()
    if not pairs:
        print(f"OLD_BASE and NEW_BASE are the same ({OLD_BASE}); nothing to do.")
        print("Edit the two constants at the top of this file first.")
        return 0

    _, old_host, old_path = split_base(OLD_BASE)
    binary_needle = (old_host + old_path.rstrip("/")).encode()

    files_changed = 0
    total_hits = 0
    binaries = []

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in path.parts) or rel in SKIP_FILES:
            continue
        suffix = path.suffix.lower()
        if suffix in BINARY_SUFFIXES:
            if suffix == ".pdf":
                hits = path.read_bytes().count(binary_needle)
                if hits:
                    binaries.append((rel, hits))
            continue
        if suffix not in TEXT_SUFFIXES:
            continue

        text = path.read_text(encoding="utf-8")
        new_text, hits = rewrite(text, pairs)
        if not hits:
            continue
        total_hits += hits
        files_changed += 1
        if not args.check:
            path.write_text(new_text, encoding="utf-8")
        print(f"{'would change' if args.check else 'changed'} {rel}: {hits}")

    verb = "would be rewritten" if args.check else "rewritten"
    print(f"\n{total_hits} references {verb} across {files_changed} files")
    for rel, hits in binaries:
        print(f"not touched: {rel} ({hits} link annotations to the old base; regenerate it)")

    if args.check:
        return 0

    stale = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in path.parts) or rel in SKIP_FILES:
            continue
        stale += rewrite(path.read_text(encoding="utf-8"), pairs)[1]
    print(f"leftovers after the run: {stale}")
    print("Next: set OLD_BASE to the same value as NEW_BASE so the constants match the site.")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
