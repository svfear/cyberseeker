#!/usr/bin/env python3
"""Put a content hash on local asset links so a cached file never pairs with new HTML.

GitHub Pages serves every file with a long cache lifetime and the pages link
their stylesheets and scripts by bare filename. When a stylesheet changes, a
returning visitor can get the new markup with the old CSS. This script appends
?v=<sha256 prefix> to each versioned reference, the same way the social cards
already carry one, and is safe to run again: it replaces an existing ?v= rather
than stacking a second one.

    python3 tools/version-assets.py --check   # report what would change
    python3 tools/version-assets.py           # rewrite in place

What gets a version: stylesheets, scripts, the icons and web manifest in the
head, the PDFs the site offers for download, and the rendered report pages
(assets/report-pages/...), because those are regenerated from the PDF under the
same filenames.

What does not, and why: the screenshots and figures inside write-ups
(assets/, assets2/, figures/, ahmed-hero.jpg). They are added once and never
edited in place, so their filename is already their identity; versioning a few
hundred of them would add noise to every page and buy nothing. If one is ever
replaced, rename the file.

Not handled here: the files referenced from inside fonts.css and manifest.json,
which would need those files rewritten and re-hashed. Rerun this script after
any such change and the hashes of the referencing files update with it.
"""

from __future__ import annotations

import argparse
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# extensions that always carry a version
VERSIONED_SUFFIXES = {".css", ".js"}

# individual files that carry a version even though their extension is shared
# with unversioned images
VERSIONED_FILES = {
    "favicon.ico",
    "favicon.svg",
    "favicon-32.png",
    "favicon-48.png",
    "favicon-96.png",
    "favicon-192.png",
    "apple-touch-icon.png",
    "manifest.json",
    "resume.pdf",
    "unauthenticated-rce-to-root-report.pdf",
}

# whole directories that carry a version
VERSIONED_DIRS = ("assets/report-pages/",)

ATTR = re.compile(r'\b(href|src|srcset)="([^"]*)"')
VQ = re.compile(r"\?v=[^&#\"']*")

hashes: dict[str, str] = {}


def digest(rel: str) -> str:
    if rel not in hashes:
        hashes[rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()[:10]
    return hashes[rel]


def versionable(url: str) -> bool:
    if not url or url.startswith(("http://", "https://", "//", "mailto:", "data:", "#", "/")):
        return False
    path = url.split("?", 1)[0].split("#", 1)[0]
    if not path:
        return False
    if not (ROOT / path).is_file():
        return False
    if path.startswith(VERSIONED_DIRS):
        return True
    if path in VERSIONED_FILES:
        return True
    return pathlib.PurePosixPath(path).suffix in VERSIONED_SUFFIXES


def stamp(url: str) -> str:
    path = url.split("?", 1)[0]
    frag = ""
    if "#" in url:
        frag = "#" + url.split("#", 1)[1]
    path = VQ.sub("", path)
    return f"{path}?v={digest(path)}{frag}"


def rewrite_attr(attr: str, value: str) -> str:
    if attr == "srcset":
        parts = []
        for item in value.split(","):
            bits = item.strip().split(None, 1)
            if not bits:
                continue
            url = bits[0]
            desc = (" " + bits[1]) if len(bits) > 1 else ""
            parts.append((stamp(url) if versionable(url) else url) + desc)
        return ", ".join(parts)
    return stamp(value) if versionable(value) else value


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="report only, change nothing")
    args = ap.parse_args()

    changed_files = 0
    changed_refs = 0
    for page in sorted(ROOT.glob("*.html")):
        text = page.read_text(encoding="utf-8")
        count = 0

        def sub(m: re.Match[str]) -> str:
            nonlocal count
            new = rewrite_attr(m.group(1), m.group(2))
            if new != m.group(2):
                count += 1
            return f'{m.group(1)}="{new}"'

        out = ATTR.sub(sub, text)
        if count:
            changed_files += 1
            changed_refs += count
            verb = "would update" if args.check else "updated"
            print(f"{page.name}: {verb} {count} reference(s)")
            if not args.check:
                page.write_text(out, encoding="utf-8")

    print(f"\n{changed_files} file(s), {changed_refs} reference(s)"
          + (" would change" if args.check else " changed"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
