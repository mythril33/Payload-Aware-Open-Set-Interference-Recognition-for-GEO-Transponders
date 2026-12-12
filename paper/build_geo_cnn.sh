#!/bin/sh
# Assemble the manuscript from its text source and the generated tables, audit
# it against the frozen results, and render the same Markdown to an editable
# document and a PDF.
set -eu
cd "$(dirname "$0")"
python ../research/cpu_delivery/audit.py
python assemble_geo_cnn.py
(cd .. && python -m research.geo_pub.audit --results docs/results/geo_pub_1 \
  --paper paper/geo_cnn_paper.md)
(cd .. && python -m research.geo_pub.audit --results docs/results/geo_pub_2 \
  --config configs/geo_pub2.json --paper paper/geo_cnn_paper.md)

build_dir=$(mktemp -d "${TMPDIR:-/tmp}/geo-cnn-paper.XXXXXX")
trap 'rm -rf "$build_dir"' EXIT HUP INT TERM
export SOURCE_DATE_EPOCH=1796688000
export FORCE_SOURCE_DATE=1

common="--from=markdown-implicit_figures --standalone --citeproc --fail-if-warnings
  --lua-filter=keep_captions.lua
  --bibliography=geo_cnn_references.bib --metadata=link-citations:true"
# shellcheck disable=SC2086
pandoc geo_cnn_paper.md $common --output="$build_dir/geo_cnn_paper.docx"
# shellcheck disable=SC2086
pandoc geo_cnn_paper.md $common \
  --include-in-header=preamble.tex --include-in-header=geo_cnn_preamble.tex \
  --variable=geometry:margin=22mm \
  --variable=fontsize:10pt --variable=papersize:a4 --variable=colorlinks:true \
  --output="$build_dir/geo_cnn_paper.tex"

for pass in 1 2; do
  pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error \
    -file-line-error -output-directory="$build_dir" "$build_dir/geo_cnn_paper.tex" \
    > "$build_dir/console.log" 2>&1 || {
      cat "$build_dir/console.log"
      exit 1
    }
done
if grep -E 'Overfull|undefined references|Citation.*undefined' "$build_dir/geo_cnn_paper.log"; then
  exit 1
fi

cp "$build_dir/geo_cnn_paper.docx" "$build_dir/geo_cnn_paper.pdf" .
echo "Built geo_cnn_paper.docx and geo_cnn_paper.pdf"
