#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
xelatex -interaction=nonstopmode -halt-on-error main.tex >build.log 2>&1 || {
  echo "BUILD FAILED — last errors:"; grep -E "^(!|l\.[0-9])" build.log | head -30; exit 1; }
xelatex -interaction=nonstopmode -halt-on-error main.tex >build.log 2>&1
echo "OK  $(pdfinfo main.pdf | awk '/^Pages/{print $2}') pages"
echo "missing glyphs : $(grep -c 'Missing character' build.log || true)   (must be 0)"
echo "overfull vbox  : $(grep -c 'Overfull .vbox' build.log || true)"
echo "shrunk / spilled pages:"
grep -hoE "page [0-9]+ set at [a-z]+|PAGE [0-9]+ OVERFLOWS" build.log | sort -u | sed 's/^/  /' || true
