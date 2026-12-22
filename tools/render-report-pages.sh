#!/usr/bin/env bash
# Render a report PDF into the page images used by the report page and the
# reports index. Run from the repo root.
#
#   tools/render-report-pages.sh unauthenticated-rce-to-root-report.pdf unauthenticated-rce-to-root
#
# Writes, for the slug given:
#   assets/report-pages/<slug>/page-NN.webp         one image per PDF page, 216 DPI, lossless
#   assets/report-pages/<slug>/page-01-thumb.webp     page 1 at 320 px wide, the index card at 1440
#   assets/report-pages/<slug>/page-01-thumb-2x.webp  page 1 at 640 px wide, the stacked narrow card
#
# 216 DPI is A4 at 1786x2526, about 2x the report page reading column and
# about 5x a phone column, so the images stay sharp when zoomed. Lossless
# WebP keeps the text crisp and is roughly a fifth the size of the PNGs.
# Needs poppler (pdftoppm) and ImageMagick 7 (magick).

set -euo pipefail

pdf=${1:?usage: render-report-pages.sh <report.pdf> <slug> [dpi]}
slug=${2:?usage: render-report-pages.sh <report.pdf> <slug> [dpi]}
dpi=${3:-216}
out="assets/report-pages/$slug"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

pdftoppm -png -r "$dpi" "$pdf" "$tmp/p"
mkdir -p "$out"

for f in "$tmp"/p-*.png; do
  base=$(basename "$f" .png)
  n=$((10#${base#p-}))
  printf -v num '%02d' "$n"
  magick "$f" -strip -quality 100 -define webp:lossless=true -define webp:method=6 "$out/page-$num.webp"
done

# Two thumbnail widths for the index card: 320 for the desktop card, 640 for
# the stacked narrow layout, where the cover spans the full content column.
for w in 320 640; do
  name="page-01-thumb.webp"
  [ "$w" = 640 ] && name="page-01-thumb-2x.webp"
  magick "$tmp/p-1.png" -strip -filter Lanczos -resize "${w}x" \
    -quality 100 -define webp:lossless=true -define webp:method=6 "$out/$name"
done

echo "$out: $(find "$out" -name '*.webp' | wc -l) images, $(du -sh "$out" | cut -f1)"
