# Engines: install, choose, customize, troubleshoot

## How a conversion runs

```text
input.md ─▶ pandoc (gfm + yaml + implicit_figures)
             └─ assets/filters/md2pdf.lua   title promotion, callouts, page breaks,
                                            image paths, metadata → engine variables
           ├─ typst:    --to typst --template assets/typst/report.typst
           │             └─ typst compile --font-path assets/fonts  ─▶ PDF
           └─ eisvogel: --template assets/eisvogel/eisvogel.latex --pdf-engine xelatex
                         (fonts loaded from assets/fonts via fontspec Path=)  ─▶ PDF
```

`--engine auto` (the default) tries typst first, then a local xelatex, then
Docker.

## Install

| Tool | macOS | Debian/Ubuntu | Other |
|--|--|--|--|
| pandoc ≥ 3.2 | `brew install pandoc` | distro version is often old: use the `.deb` from pandoc.org/installing | `conda install -c conda-forge pandoc` |
| typst ≥ 0.12 | `brew install typst` | `cargo install --locked typst-cli`, or the release tarball from github.com/typst/typst/releases | `winget install Typst.Typst` |
| xelatex + packages | `brew install --cask mactex-no-gui` (or BasicTeX + `tlmgr install` below) | `apt install texlive-xetex texlive-latex-extra texlive-fonts-extra` | |
| Docker image | `docker pull pandoc/extra` | same | includes pandoc, TeX Live and Eisvogel |
| poppler (verify) | `brew install poppler` | `apt install poppler-utils` | |

For a minimal TeX setup (BasicTeX or TinyTeX), install the packages from the Eisvogel README plus tcolorbox for
callouts:

```bash
tlmgr install soul adjustbox babel-german background bidi collectbox csquotes everypage \
  filehook footmisc footnotebackref framed fvextra letltxmacro ly1 mdframed mweights \
  needspace pagecolor sourcecodepro sourcesans titling ucharcat unicode-math upquote \
  xecjk xurl zref draftwatermark \
  tcolorbox environ trimspaces pdfcol tikzfill   # tcolorbox: used for callouts
```

`scripts/md2pdf.sh --check` reports which engines are ready and lists any
missing key LaTeX packages.

## Choosing

- **Typst** is the default. It renders in under a second, needs no TeX, gives
  identical output on every OS thanks to the bundled fonts, and handles SVG
  natively.
- **Eisvogel** is for an established LaTeX look, heavy math, or when a user
  asks for it by name. It shares the fonts, colors, callouts and metadata
  layout with Typst, so switching engines changes little. Its cover page is
  Eisvogel's full-bleed color page.

## Customizing the Typst template (`assets/typst/report.typst`)

- **Design tokens** are at the top: `accent`, `ink`, `muted`, `rule-col`,
  `code-bg`, `body-font`, `mono-font`.
- **Page setup** is in the `set page(...)` block. Change margins, header and
  footer content there.
- **Element styling** uses `show` rules for headings, links, raw/code, quotes,
  tables and footnotes.
- **The cover page** is the `if use-titlepage { page(...)[...] }` block.
- It is a pandoc template: `$var$`, `$if(var)$…$endif$` and
  `$for(var)$…$endfor$` are pandoc syntax. To write a literal `$`, type `$$`.
- To add a second look (for example `memo.typst`), copy the file and pass it
  through: `scripts/md2pdf.sh doc.md -- --template=/abs/path/memo.typst`.
  Extra args after `--` reach pandoc, and the last `--template` wins.
- Typst Universe templates (`@preview/...`) can be imported in a custom
  template, but they need network access on first use. The bundled template
  has no network dependencies.

## Customizing Eisvogel

You can set any Eisvogel variable in front matter. Useful ones:

| Variable | Effect |
|--|--|
| `titlepage-background: bg.pdf` | Full-page background image on the cover |
| `titlepage-logo: logo.pdf` | Logo on the cover |
| `page-background: draft.pdf` | Background (e.g. a watermark) on every page |
| `header-left`, `header-center`, `header-right` | Running header (the filter sets right = `v<version> · <date>`) |
| `footer-left`, `footer-center`, `footer-right` | Running footer (the filter sets left = footer-text, center = STATUS) |
| `disable-header-and-footer: true` | Plain pages |
| `book: true` + `classoption: [oneside]` | Chapters for long documents |
| `listings-disable-line-numbers: true` | When using `-- --listings` |

The template comes from Eisvogel v3.5.1 (BSD-3-Clause, `assets/eisvogel/LICENSE`).
To upgrade, replace `eisvogel.latex` with a newer release from
github.com/Wandmalfarbe/pandoc-latex-template/releases.

## Troubleshooting

| Symptom | Cause | Fix |
|--|--|--|
| `no PDF engine available` | Missing tools | `--check`, then install from the table above |
| Typst `error: file not found` for an image | Path not relative to the `.md`, or a remote URL | Fix the path, or download the image |
| Typst error at `document.typ:LINE` | A template or front-matter value broke Typst syntax | Rerun with `--emit-source` and read `out.typ` near LINE |
| `color string contains non-hexadecimal letters` | Bad `accent` value | Use 6 hex digits, e.g. `0b7285` |
| LaTeX `File 'xyz.sty' not found` | Missing TeX package | `tlmgr install xyz`, or use `--docker` |
| LaTeX `Missing character` / tofu boxes | Glyph not in Inter (e.g. CJK) | `-M mainfont="Noto Sans CJK SC"` |
| Eisvogel cover missing | `titlepage` not true | `--titlepage` |
| Front matter printed as text | YAML not at the very top, or invalid YAML | Put `---` on line 1 and validate the YAML |
| Callout shows as plain quote | Typo in `[!NOTE]` or a blank line after it | Use exactly `> [!NOTE]` with content lines also starting `>` |
| Page breaks ignored | Marker not on its own line | Put `<!-- pagebreak -->` alone, with blank lines around it |
| `--docker` fails with a path error | Input outside the first file's directory | Move the inputs or run once per directory |
