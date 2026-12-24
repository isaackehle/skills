---
name: md-to-pdf
description: Convert Markdown files to polished, styled PDFs (reports, runbooks, specs, notes) using pandoc with a bundled Typst template or the Eisvogel LaTeX template. Use when asked to convert, export, render, print or "make a PDF" from .md content, or to produce a document deliverable as PDF. Supports cover pages, table of contents, GitHub-style callouts, headers/footers, page breaks, landscape and A4.
license: MIT (skill); BSD-3-Clause (Eisvogel); OFL-1.1 (bundled fonts)
compatibility: Requires pandoc >= 3.2 plus either typst >= 0.12 (default engine) or xelatex/TeX Live (Eisvogel), or Docker for the pandoc/extra image. Works on macOS and Linux; bash 3.2+. poppler-utils optional for verification.
metadata:
  version: "2.0.0"
  engines: "typst, eisvogel"
---

# Markdown → PDF

Turn Markdown into a consistently styled PDF. Two engines share one
front-matter schema, one filter and the same fonts (Inter + JetBrains Mono),
so output looks alike whichever engine is available.

| Engine | When to choose | Needs |
|--|--|--|
| `typst` (default) | Almost always: fast (<1 s), single binary, modern layout | pandoc + typst |
| `eisvogel` | User asks for LaTeX/Eisvogel, needs LaTeX math typesetting, or Typst is unavailable | pandoc + xelatex, or Docker |

## Quick reference

All paths are relative to this skill's directory.

```bash
scripts/md2pdf.sh --check                                  # which engines are ready
scripts/md2pdf.sh doc.md                                   # → doc.pdf (auto engine)
scripts/md2pdf.sh doc.md -o out/report.pdf --toc --titlepage
scripts/md2pdf.sh -e eisvogel doc.md                       # LaTeX look
scripts/md2pdf.sh --docker doc.md                          # Eisvogel via pandoc/extra image
scripts/md2pdf.sh ch1.md ch2.md ch3.md -o book.pdf         # merge files in order
scripts/md2pdf.sh doc.md --landscape --paper a4 --accent 0b7285 --number-sections
scripts/md2pdf.sh doc.md -M status=Final -M version=2.1    # set any front-matter key
scripts/md2pdf.sh doc.md --template formal                 # 2-page formal letter (A4)
scripts/md2pdf.sh doc.md --template compact                # 1-page compact letter
scripts/md2pdf.sh doc.md --template fancy                  # fancy design (accent color)
scripts/md2pdf.sh doc.md --template creditor               # letter; --design letterloom (default) | plain
scripts/md2pdf.sh doc.md --humanize                        # strip AI writing tells
scripts/verify-pdf.sh doc.pdf /tmp/previews                # check + render page PNGs
```

## Procedure

1. **Check engines.** Run `scripts/md2pdf.sh --check`. If nothing is ready,
   install per the printed hints (see `references/engines.md`) or ask the user
   which engine they want installed. Don't attempt to install system packages
   without the user's permission.
2. **Prepare the Markdown.** Read the source. If it lacks front matter and the
   user wants a formal document, add a YAML block (keys in
   `references/front-matter.md`). Apply `references/style-guide.md`
   when you are authoring or editing the content: one title, heading depth ≤ 3,
   tables ≤ 6 columns (else `--landscape`), images relative to the `.md` file.
   Never change the user's prose without being asked; only adjust structure
   needed for a clean render.
3. **Choose options** from the user's request:
   cover page → `--titlepage`; contents → `--toc`; wide tables → `--landscape`;
   non-US → `--paper a4`; brand color → `--accent HEX`; numbered sections →
   `--number-sections`. Default output = input path with `.pdf`.
4. **Convert** with `scripts/md2pdf.sh`. On failure, read the error and
   consult `references/engines.md#troubleshooting`; the usual causes are a
   missing image path, an unknown front-matter type, or a missing LaTeX package.
5. **Verify.** Run `scripts/verify-pdf.sh out.pdf <preview-dir>`. It must exit 0.
   If you can view images, open the rendered page PNGs and check for clipped
   or overflowing text, broken tables, orphaned headings at page bottoms and
   images that are too large. Fix the source or options and re-render.
6. **Deliver** the PDF path to the user (attach it if your client supports
   files) and mention the engine and options used.

## Features available to authors

- **Letters (`--template creditor`):** pluggable designs in `assets/typst/letters/<name>.py`, chosen with
  `--design NAME` or front-matter `design:`. Default `letterloom` (Typst Universe `@preview/letterloom:3.0.2`, vendored
  under `assets/typst/packages/`, so it compiles offline); `plain` is the self-contained fallback. Find more designs
  with `scripts/typst-packages.py search letter`, vendor one with `scripts/typst-packages.py fetch <name> <version>`,
  then add `letters/<name>.py` with a `render(fields, parts, to_typst)` function (copy `letterloom.py`). Fonts: `--font`
  or front-matter `font:` = `classic` (Libertinus Serif, default) | `inter` | `plex` (IBM Plex Sans) | `source` (Source
  Sans 3) | `public` (Public Sans) | `atkinson` (Atkinson Hyperlegible) | `geist` (Geist) | `georgia` (Georgia on macOS,
  else bundled Gelasio) | `sourceserif` (Source Serif 4); all bundled in `assets/fonts` (OFL). Front matter: `sender`,
  `sender_address`, `sender_phone`, `sender_email`, `recipient` (`\n` for lines), `date`, `delivery`, `subject` (the Re:
  line), `reference`, `case_number`. The body's `Dear ...,` line and closing/signature lines become the design's
  salutation and signature. Needs pandoc >= 3.2; uses the `typst` binary, or `pip install typst` as fallback.
- **Letter signatures (`letterloom`):** if `$MD2PDF_SIGNATURE_DIR` is set (or front matter
  `signature_images: {Name: path}` relative to the letter), a PNG named after each signer's slug (`jane-doe.png` for
  "Jane Doe") is placed above that name at 40pt high. Keep signature PNGs on one shared canvas size (transparent
  background, ink only, trimmed and scaled to the same box) so every signer prints at the same size. Signature block
  layout, front matter `signature_layout:` = `single` (default for one signer) | `joint` (default for two or more;
  header "Joint Account Holders", roles Primary / Co-holder) | `poa` (header "Power of Attorney"; list the principal
  first, then the agent: roles Account Holder (Principal) / Attorney-in-Fact (Agent)). Override with `signature_title:`
  and `signer_roles: [..]`. Each signer: role label (multi-signer only), signature image or blank space, printed name,
  rule, then email from `$MD2PDF_CONTACTS` (JSON `{"people": {key: {name, email, phone}}}`) or front matter
  `signer_contacts: {Name: {email, phone}}`; phone shown unless `signature_phone: false`. Multi-signer layouts use two
  equal columns, so signatures never overlap. `sign: false` in front matter renders the letter unsigned for a wet
  signature. Signature images are private: keep them in the user's working folder, never in a skill repo.
- **Letter templates:** `--template formal` (2-page A4), `--template compact` (1-page A4), `--template fancy` (accent
  color, colored header band). All support front-matter `sender`, `recipient`, `date`, `subject`.
- **Humanize mode:** `--humanize` runs the source through `assets/typst/humanize-preprocess.py` before conversion.
  Strips 26+ AI vocabulary words (delve→look into, robust→strong, leverage→use, seamless→smooth, etc.) and structural
  tells (staged openers, chatbot residue, forced triads, "not X but Y" constructions, "the real question is", "at its
  core"). Clean human letters are barely changed; AI-generated text gets cleaned up.
- Front matter: `title`, `subtitle`, `author` (list), `date`, `version`,
  `status`, `organization`, `abstract`, `footer-text`, `logo`, `accent`,
  `titlepage`, `toc`, `papersize`, `landscape`, `lang` — see `references/front-matter.md`.
- No front matter but a single leading `# Heading`? It becomes the title and
  other headings move up one level automatically.
- GitHub alerts render as colored callouts:
  `> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`.
- `<!-- pagebreak -->` on its own line forces a new page.
- An image alone in a paragraph becomes a numbered figure; its alt text is the caption.
- Footnotes, task lists, syntax-highlighted code, pipe tables, `$math$`.

## Pitfalls

- **Bullet character `•` vs list syntax `-`**: Never use the literal character
  `•` (U+2022) as a list marker in Markdown destined for Typst. Typst's
  pandoc writer treats `•` as plain text, so all bullets collapse onto one line.
  Always use `-` (dash) for unordered lists so pandoc emits proper Typst
  `list()` blocks. This is the #1 cause of unreadable PDF lists.
- **Mermaid/PlantUML** blocks are not rendered; they print as code. Pre-render:
  `mmdc -i diagram.mmd -o diagram.png` and reference the PNG.
- **SVG images** work with Typst; Eisvogel needs `rsvg-convert` (librsvg) — or use PNG.
- **Remote images** (`https://…`) are not fetched by the Typst engine. Download them next to the `.md` first.
- **Raw HTML** (`<div>`, `<br>`, `<details>`) is dropped. Use Markdown equivalents.
- **Two `$` amounts in one paragraph** become Typst math (the text between them loses its spaces). Escape them as
  `\$1,250.00` in running text. Dollar signs in table cells also need escaping (`\$`) because Typst interprets them as
  math mode, which eats the rendered value. When a Balance renders blank, check that the `$` is escaped as `\$`. Check
  rendered text for run-together words after editing a letter.
- **Very long code lines** wrap in both engines; keep ≤ 100 chars for readability.
- **Wide tables** (> 6 columns or long cells): use `--landscape`, or split the table.
- **Typst warnings** about fonts are harmless; errors print a line number in the
  intermediate `.typ` — rerun with `--emit-source` to inspect it.
- **Eisvogel is slow on first run** (font cache build, 10–60 s). Not a hang.
- **Docker mode** needs every input under the first input's directory.

## Customizing

- Typst look: edit `assets/typst/report.typst` (design tokens at the top).
- Eisvogel look: set Eisvogel variables in front matter (e.g. `titlepage-background`,
  `header-left`, `footer-right`, `table-use-row-colors`); see `references/engines.md`.
- Callout colors, page-break marker and engine mapping: `assets/filters/md2pdf.lua`.
- Example input exercising every feature: `assets/examples/sample-runbook.md`.

## Verification

`scripts/verify-pdf.sh out.pdf` exits 0 and reports: valid PDF header, page
count and size, all fonts embedded, no leaked markup (`[!NOTE]`, `#callout`,
`\newpage`, `<!--`), and extractable text.
