#!/usr/bin/env bash
# md2pdf.sh — Markdown → PDF with a Typst (default) or Eisvogel/LaTeX engine.
# Portable: bash 3.2+ (macOS) and Linux. Run with --help for usage.
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ASSETS="$SKILL_DIR/assets"
FILTER="$ASSETS/filters/md2pdf.lua"
TYPST_TPL="$ASSETS/typst/report.typst"
TYPST_TPLS_DIR="$ASSETS/typst"
FANCY_PREPROCESS="$ASSETS/typst/fancy-letter-preprocess.py"
FORMAL_PREPROCESS="$ASSETS/typst/formal-letter-preprocess.py"
CREDITOR_PREPROCESS="$ASSETS/typst/creditor-letter-preprocess.py"
HUMANIZE_PREPROCESS="$ASSETS/typst/humanize-preprocess.py"
EIS_TPL="$ASSETS/eisvogel/eisvogel.latex"
FONTS="$ASSETS/fonts"

ENGINE="auto"; OUT=""; FROM="gfm+yaml_metadata_block+implicit_figures+raw_attribute+fenced_divs"; EMIT=0; USE_DOCKER=0; TPL="report"; HUMANIZE=0; DESIGN=""; NOFIT=0; LFONT=""
INPUTS=(); META=(); EXTRA=()

usage() {
  cat <<'EOF'
Usage: md2pdf.sh [options] input.md [more.md ...] [-- extra pandoc args]

Engines:
  -e, --engine NAME     typst | eisvogel | auto (default: auto → typst, then eisvogel, then docker)
      --docker          Run Eisvogel inside the pandoc/extra Docker image (no local TeX needed)

Output & layout:
  -o, --output FILE     Output PDF (default: first input with .pdf extension)
      --toc             Add a table of contents
      --titlepage       Full cover page (title, authors, version, status, date)
      --landscape       Landscape pages (wide tables)
      --paper SIZE      letter | a4 (default: letter)
      --accent HEX      Accent color, e.g. 1f4e79 or "#0b7285"
      --title TEXT      Override the document title
      --number-sections Number headings (1, 1.1, 1.1.1)
  -M KEY=VALUE          Set any front-matter key (repeatable)
      --from FORMAT     Pandoc input format (default: gfm+yaml_metadata_block+implicit_figures+raw_attribute+fenced_divs)
      --emit-source     Also write the intermediate .typ / .tex next to the PDF

Templates (typst engine only):
  --template NAME       report | letter | minimal | formal | compact | fancy | creditor (default: report)

Other:
      --check           Report which engines are available and exit
      --humanize        Run text through humanize-preprocess (strips AI tells)
      --font NAME       Letter font (letterloom): classic | inter | plex | source | public | atkinson | geist | georgia | sourceserif
      --design NAME     Letter design for --template creditor: letterloom (default) | plain
                        (designs: assets/typst/letters/*.py; find more: scripts/typst-packages.py search letter)
  -h, --help            Show this help
EOF
}

have() { command -v "$1" >/dev/null 2>&1; }
die()  { echo "md2pdf: error: $*" >&2; exit 1; }
note() { echo "md2pdf: $*" >&2; }

install_hint() {
  case "$1" in
    pandoc)  echo "  macOS: brew install pandoc | Debian/Ubuntu: apt install pandoc (need ≥ 3.2; else https://pandoc.org/installing.html)";;
    typst)   echo "  macOS: brew install typst | Linux: cargo install typst-cli, or download from https://github.com/typst/typst/releases";;
    xelatex) echo "  macOS: brew install --cask mactex-no-gui | Debian/Ubuntu: apt install texlive-xetex texlive-latex-extra texlive-fonts-extra";;
    docker)  echo "  Install Docker Desktop / docker engine, then: docker pull pandoc/extra";;
  esac
}

# typst binary, or the `typst` Python package (pip install typst) as a fallback
typst_compile() {  # usage: typst_compile in.typ out.pdf
  # vendored Typst Universe packages (assets/typst/packages/preview/...) resolve offline
  local pkgs="$ASSETS/typst/packages"
  if have typst; then typst compile --root / --font-path "$FONTS" --package-cache-path "$pkgs" "$1" "$2"
  else python3 -c "import sys,typst; typst.compile(sys.argv[1], output=sys.argv[2], root='/', font_paths=[sys.argv[3]], package_cache_path=sys.argv[4])" "$1" "$2" "$FONTS" "$pkgs"; fi
}
typst_ok()    { have pandoc && { have typst || python3 -c "import typst" 2>/dev/null; }; }
eisvogel_ok() { have pandoc && have xelatex; }
docker_ok()   { have docker && docker info >/dev/null 2>&1; }

check() {
  local ok=0
  printf '%-22s %s\n' "pandoc"   "$(have pandoc && pandoc --version | head -1 || echo MISSING)"
  printf '%-22s %s\n' "typst"    "$(have typst && typst --version || echo MISSING)"
  printf '%-22s %s\n' "xelatex"  "$(have xelatex && xelatex --version | head -1 || echo MISSING)"
  printf '%-22s %s\n' "docker"   "$(docker_ok && echo available || echo 'not available')"
  if have kpsewhich; then
    local missing=""
    for p in tcolorbox.sty mdframed.sty footnotebackref.sty needspace.sty titling.sty pagecolor.sty fvextra.sty; do
      kpsewhich "$p" >/dev/null 2>&1 || missing="$missing $p"
    done
    printf '%-22s %s\n' "LaTeX packages" "${missing:+missing:$missing}${missing:-ok}"
  fi
  echo
  typst_ok    && { echo "engine typst:     READY"; ok=1; } || { echo "engine typst:     unavailable"; have pandoc || install_hint pandoc; have typst || install_hint typst; }
  eisvogel_ok && { echo "engine eisvogel:  READY"; ok=1; } || { echo "engine eisvogel:  unavailable (local)"; have xelatex || install_hint xelatex; }
  docker_ok   && { echo "engine eisvogel via --docker: READY"; ok=1; } || true
  [ "$ok" = 1 ]
}

# ---------- parse args ----------
while [ $# -gt 0 ]; do
  case "$1" in
    -e|--engine)      ENGINE="${2:?}"; shift 2;;
    -o|--output)      OUT="${2:?}"; shift 2;;
    --toc)            META+=(--toc -M toc=true); shift;;
    --titlepage)      META+=(-M titlepage=true); shift;;
    --landscape)      META+=(-M landscape=true); shift;;
    --paper)          META+=(-M "papersize=${2:?}"); shift 2;;
    --accent)         META+=(-M "accent=${2:?}"); shift 2;;
    --title)          META+=(-M "title=${2:?}"); shift 2;;
    --number-sections) META+=(-M "section-numbering=1.1.1" --number-sections); shift;;
    -M)               META+=(-M "${2:?}"); shift 2;;
    --from)           FROM="${2:?}"; shift 2;;
    --template)       TPL="${2:?}"; shift 2;;
    --emit-source)    EMIT=1; shift;;
    --docker)         USE_DOCKER=1; ENGINE="eisvogel"; shift;;
    --check)          check; exit $?;;
    --humanize)       HUMANIZE=1; shift;;
    --design)         DESIGN="${2:?}"; shift 2;;
    --no-fit)         NOFIT=1; shift;;
    --font)           LFONT="${2:?}"; shift 2;;
    -h|--help)        usage; exit 0;;
    --)               shift; EXTRA=("$@"); break;;
    -*)               die "unknown option: $1 (see --help)";;
    *)                INPUTS+=("$1"); shift;;
  esac
done

[ ${#INPUTS[@]} -gt 0 ] || { usage; exit 2; }
for f in "${INPUTS[@]}"; do [ -f "$f" ] || die "input not found: $f"; done

FIRST="${INPUTS[0]}"
SRC_DIR="$(cd "$(dirname "$FIRST")" && pwd)"
[ -n "$OUT" ] || OUT="${FIRST%.*}.pdf"
OUT_DIR="$(mkdir -p "$(dirname "$OUT")" && cd "$(dirname "$OUT")" && pwd)"
OUT="$OUT_DIR/$(basename "$OUT")"

# ---------- humanize preprocessing ----------
if [ "$HUMANIZE" = 1 ]; then
  NOTE="Humanized"
  HUMANIZED_TMP="$(mktemp)"
  for f in "${INPUTS[@]}"; do
    python3 "$HUMANIZE_PREPROCESS" "$f" "$HUMANIZED_TMP" 2>/dev/null
    INPUTS=("$HUMANIZED_TMP")  # replace with humanized version
  done
  note "$NOTE: ran humanize-preprocess on ${#INPUTS[@]} file(s)"
  trap "rm -f '$HUMANIZED_TMP'" EXIT
fi

# ---------- pick engine ----------
if [ "$ENGINE" = "auto" ] && [ "$TPL" != "report" ] && ! typst_ok; then
  die "--template $TPL needs the typst engine (pandoc >= 3.2 plus typst or 'pip install typst'); not falling back to eisvogel"
fi
if [ "$ENGINE" = "auto" ]; then
  if typst_ok; then ENGINE=typst
  elif eisvogel_ok; then ENGINE=eisvogel
  elif docker_ok; then ENGINE=eisvogel; USE_DOCKER=1
  else check || true; die "no PDF engine available — install one of the above"; fi
fi

COMMON=(--from="$FROM" --standalone --lua-filter="$FILTER"
        --resource-path="$SRC_DIR:." -M "md2pdf-srcdir=$SRC_DIR" -M "md2pdf-fontdir=$FONTS")
# Safe expansion of possibly-empty arrays under `set -u` on bash 3.2.
META_ARGS=(${META[@]+"${META[@]}"}); EXTRA_ARGS=(${EXTRA[@]+"${EXTRA[@]}"})

case "$ENGINE" in
  typst)
    typst_ok || { have pandoc || install_hint pandoc; have typst || install_hint typst; die "typst engine needs pandoc + typst"; }
    TMP="$(mktemp -d 2>/dev/null || mktemp -d -t md2pdf)"; trap 'rm -rf "$TMP"' EXIT
    case "$TPL" in
      report|letter|minimal)
        TYP="$TMP/document.typ"
        pandoc "${INPUTS[@]}" "${COMMON[@]}" ${META_ARGS[@]+"${META_ARGS[@]}"} \
          --to=typst --template="$ASSETS/typst/${TPL}.typst" ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} -o "$TYP"
        typst_compile "$TYP" "$OUT"
        [ "$EMIT" = 1 ] && cp "$TYP" "${OUT%.pdf}.typ"
        ;;
      formal)
        TYP="$TMP/formal.typ"
        python3 "$FORMAL_PREPROCESS" "${INPUTS[@]}" "$TYP" 2>&1
        typst_compile "$TYP" "$OUT"
        [ "$EMIT" = 1 ] && cp "$TYP" "${OUT%.pdf}.typ"
        ;;
      compact)
        TYP="$TMP/compact.typ"
        python3 "$FORMAL_PREPROCESS" --compact "${INPUTS[@]}" "$TYP" 2>&1
        typst_compile "$TYP" "$OUT"
        [ "$EMIT" = 1 ] && cp "$TYP" "${OUT%.pdf}.typ"
        ;;
      creditor)
        TYP="$TMP/creditor.typ"
        python3 "$CREDITOR_PREPROCESS" "${INPUTS[0]}" "$TYP" ${DESIGN:+--design="$DESIGN"} ${LFONT:+--font="$LFONT"} $( [ "$NOFIT" = 1 ] && echo --no-fit )
        typst_compile "$TYP" "$OUT"
        [ "$EMIT" = 1 ] && cp "$TYP" "${OUT%.pdf}.typ"
        ;;
      fancy)
        TYP="$TMP/fancy.typ"
        python3 "$FANCY_PREPROCESS" "${INPUTS[@]}" "$TYP" 2>&1
        typst_compile "$TYP" "$OUT"
        [ "$EMIT" = 1 ] && cp "$TYP" "${OUT%.pdf}.typ"
        ;;
      *) die "unknown template: $TPL (report | letter | minimal | formal | compact | fancy | creditor)";;
    esac
    ;;
  eisvogel)
    if [ "$USE_DOCKER" = 1 ]; then
      docker_ok || { install_hint docker; die "--docker requested but Docker is not available"; }
      # Mount the source dir, skill dir and output dir; paths are rewritten accordingly.
      DOCKER_IN=()
      for f in "${INPUTS[@]}"; do
        ab="$(cd "$(dirname "$f")" && pwd)/$(basename "$f")"
        case "$ab" in "$SRC_DIR"/*) DOCKER_IN+=("/data/${ab#"$SRC_DIR"/}");; *) die "with --docker all inputs must live under $SRC_DIR";; esac
      done
      docker run --rm -u "$(id -u):$(id -g)" \
        -v "$SRC_DIR:/data" -v "$SKILL_DIR:/skill:ro" -v "$OUT_DIR:/out" -w /data \
        pandoc/extra "${DOCKER_IN[@]}" --from="$FROM" --standalone \
        --lua-filter=/skill/assets/filters/md2pdf.lua --resource-path=/data \
        -M md2pdf-srcdir=/data -M md2pdf-fontdir=/skill/assets/fonts \
        ${META_ARGS[@]+"${META_ARGS[@]}"} --template=/skill/assets/eisvogel/eisvogel.latex \
        --pdf-engine=xelatex ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} -o "/out/$(basename "$OUT")"
    else
      eisvogel_ok || { have pandoc || install_hint pandoc; install_hint xelatex; note "or retry with --docker"; die "eisvogel engine needs pandoc + xelatex"; }
      pandoc "${INPUTS[@]}" "${COMMON[@]}" ${META_ARGS[@]+"${META_ARGS[@]}"} \
        --template="$EIS_TPL" --pdf-engine=xelatex ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} -o "$OUT"
      if [ "$EMIT" = 1 ]; then
        pandoc "${INPUTS[@]}" "${COMMON[@]}" ${META_ARGS[@]+"${META_ARGS[@]}"} \
          --template="$EIS_TPL" ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} -o "${OUT%.pdf}.tex"
      fi
    fi
    ;;
  *) die "unknown engine: $ENGINE (typst | eisvogel | auto)";;
esac

[ -s "$OUT" ] || die "no output produced"
echo "$OUT"
