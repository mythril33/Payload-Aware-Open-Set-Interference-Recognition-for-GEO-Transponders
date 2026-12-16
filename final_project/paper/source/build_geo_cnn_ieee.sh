#!/usr/bin/env bash
# Build the IEEE-style two-column Word versions: the ten-page paper and the
# twelve-page literature review.
#   paper/build_geo_cnn_ieee.sh
# Needs pandoc; uses LibreOffice (soffice) and pdfinfo, when present, to check page counts.
set -euo pipefail
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH=1796688000
python assemble_geo_cnn.py --check
python assemble_geo_cnn.py --source geo_cnn_ieee.src.md --out geo_cnn_ieee.md
python check_geo_cnn_short.py geo_cnn_ieee.md
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
python geo_cnn_ieee_reference.py "$work/reference.docx"
build() {  # source.md target.docx max-pages
  pandoc "$1" --from=markdown-implicit_figures --standalone --citeproc --fail-if-warnings \
    --lua-filter=geo_cnn_ieee_docx.lua --bibliography=geo_cnn_references.bib --csl=ieee.csl --metadata=link-citations:true \
    --reference-doc="$work/reference.docx" --output="$2"
  python geo_cnn_ieee_tables.py "$2"
  if command -v soffice >/dev/null && command -v pdfinfo >/dev/null; then
    soffice --headless --convert-to pdf --outdir "$work" "$2" >/dev/null 2>&1
    pdf="$work/$(basename "${2%.docx}").pdf"
    pages="$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')"
    echo "$2: $pages pages (LibreOffice rendering; limit $3)"
    [ -z "${KEEP_PDF_DIR:-}" ] || cp "$pdf" "$KEEP_PDF_DIR/"
    [ "$pages" -le "$3" ] || { echo "$2 exceeds $3 pages" >&2; exit 1; }
  fi
}
build geo_cnn_ieee.md geo_cnn_ieee.docx 10
build geo_cnn_literature_review.md geo_cnn_literature_review.docx 12
