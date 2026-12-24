#!/usr/bin/env bash
# verify-pdf.sh — sanity-check a generated PDF and render page previews.
# Usage: verify-pdf.sh out.pdf [preview-dir]
# Exit 0 = passed, 1 = problems found. Needs poppler-utils (pdfinfo, pdffonts,
# pdftotext, pdftoppm); missing tools are skipped with a warning.
set -uo pipefail

PDF="${1:?usage: verify-pdf.sh out.pdf [preview-dir]}"
PREV="${2:-}"
fail=0
have() { command -v "$1" >/dev/null 2>&1; }
bad()  { echo "FAIL  $*"; fail=1; }
ok()   { echo "ok    $*"; }
warn() { echo "warn  $*"; }

[ -s "$PDF" ] || { bad "missing or empty: $PDF"; exit 1; }
head -c 5 "$PDF" | grep -q '%PDF-' && ok "PDF header" || bad "not a PDF file"

if have pdfinfo; then
  pages="$(pdfinfo "$PDF" 2>/dev/null | awk '/^Pages:/ {print $2}')"
  size="$(pdfinfo "$PDF" 2>/dev/null | awk -F': *' '/^Page size:/ {print $2}')"
  [ -n "$pages" ] && [ "$pages" -gt 0 ] && ok "$pages page(s), $size" || bad "could not read page count"
else warn "pdfinfo not installed (poppler) — skipping page checks"; fi

if have pdffonts; then
  # Column 'emb' is the 5th-from-last field; any 'no' means a non-embedded font.
  nonemb="$(pdffonts "$PDF" 2>/dev/null | awk 'NR>2 && $(NF-4)=="no" {print $1}')"
  [ -z "$nonemb" ] && ok "all fonts embedded" || bad "fonts not embedded: $nonemb"
fi

if have pdftotext; then
  txt="$(pdftotext -layout "$PDF" - 2>/dev/null)"
  # Markup that leaked through unrendered.
  leaks="$(printf '%s' "$txt" | grep -nE '\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]|#callout|\\(small|newpage|begin|end)\b|<!--|-->|^\s*:::|```' | head -5)"
  [ -z "$leaks" ] && ok "no leaked markup" || bad "unrendered markup found:"$'\n'"$leaks"
  words="$(printf '%s' "$txt" | wc -w | tr -d ' ')"
  [ "$words" -gt 0 ] && ok "$words words of extractable text" || warn "no extractable text (scanned/empty?)"
fi

if [ -n "$PREV" ]; then
  if have pdftoppm; then
    mkdir -p "$PREV" && pdftoppm -r 80 -png "$PDF" "$PREV/page" && ok "previews: $PREV/page-*.png — inspect them visually"
  else warn "pdftoppm not installed — cannot render previews"; fi
fi

exit $fail
