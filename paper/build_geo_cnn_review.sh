#!/usr/bin/env bash
# Build the Word version of the bounded literature review (target: ten A4 pages).
#   paper/build_geo_cnn_review.sh
# Needs pandoc; uses LibreOffice (soffice) and pdfinfo, when present, to check the page count.
set -euo pipefail
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH=1796688000
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
python geo_cnn_short_reference.py "$work/reference.docx"
pandoc geo_cnn_literature_review.md --from=markdown-implicit_figures --standalone --citeproc --fail-if-warnings \
  --lua-filter=geo_cnn_short_docx.lua --bibliography=geo_cnn_references.bib --metadata=link-citations:true \
  --reference-doc="$work/reference.docx" --output=geo_cnn_literature_review.docx
if command -v soffice >/dev/null && command -v pdfinfo >/dev/null; then
  soffice --headless --convert-to pdf --outdir "$work" geo_cnn_literature_review.docx >/dev/null 2>&1
  pages="$(pdfinfo "$work/geo_cnn_literature_review.pdf" | awk '/^Pages:/ {print $2}')"
  echo "geo_cnn_literature_review.docx: $pages pages (LibreOffice rendering)"
  [ -z "${KEEP_PDF:-}" ] || cp "$work/geo_cnn_literature_review.pdf" "$KEEP_PDF"
  [ "$pages" -le 10 ] || { echo "the review exceeds ten pages" >&2; exit 1; }
fi
