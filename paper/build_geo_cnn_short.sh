#!/usr/bin/env bash
# Build the condensed (at most eight A4 pages) Word version of the comparative-methods paper.
#   paper/build_geo_cnn_short.sh
# Needs pandoc; uses LibreOffice (soffice) and pdfinfo, when present, to check the page count.
set -euo pipefail
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH=1796688000
python assemble_geo_cnn.py --check
python assemble_geo_cnn.py --source geo_cnn_short.src.md --out geo_cnn_short.md
python check_geo_cnn_short.py
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
python geo_cnn_short_reference.py "$work/reference.docx"
pandoc geo_cnn_short.md --from=markdown-implicit_figures --standalone --citeproc --fail-if-warnings \
  --lua-filter=geo_cnn_short_docx.lua --bibliography=geo_cnn_references.bib --metadata=link-citations:true \
  --reference-doc="$work/reference.docx" --output=geo_cnn_short.docx
if command -v soffice >/dev/null && command -v pdfinfo >/dev/null; then
  soffice --headless --convert-to pdf --outdir "$work" geo_cnn_short.docx >/dev/null 2>&1
  pages="$(pdfinfo "$work/geo_cnn_short.pdf" | awk '/^Pages:/ {print $2}')"
  echo "geo_cnn_short.docx: $pages pages (LibreOffice rendering)"
  [ -z "${KEEP_PDF:-}" ] || cp "$work/geo_cnn_short.pdf" "$KEEP_PDF"
  [ "$pages" -le 8 ] || { echo "the condensed version exceeds eight pages" >&2; exit 1; }
fi
