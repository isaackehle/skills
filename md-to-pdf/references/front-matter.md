# Front-matter reference

Put a YAML block at the very top of the first input file. Every key is
optional. The same keys work for both engines. `assets/filters/md2pdf.lua`
maps them to engine-specific settings. Any key can also be set from the
command line with `-M key=value`, which overrides the file.

```yaml
---
title: Data Backup Runbook
subtitle: Encrypted snapshots to offsite object storage
author:
  - Your Name
organization: Example Corp
version: "1.3"            # quote it so YAML keeps it as text
status: Draft             # shown upper-case in the footer centre
date: 2026-01-01
abstract: >-
  One-paragraph summary shown under the title (or on the cover page).
footer-text: Internal — operations documentation
titlepage: false          # true → full cover page
toc: false                # true → table of contents (same as --toc)
toc-depth: 3
accent: "#1f4e79"         # headings, rules, links, cover colour
papersize: letter         # letter | a4
landscape: false
section-numbering: "1.1.1"   # Typst; or use --number-sections for both
lang: en
logo: logo.png            # cover page (titlepage: true), relative to the .md
---
```

## Keys

| Key | Type | Default | Typst | Eisvogel | Notes |
|--|--|--|--|--|--|
| `title` | text | first lone `# H1` | header block / cover | compact block / cover | Also the running header |
| `subtitle` | text | — | ✓ | ✓ | |
| `author` | text or list | — | metadata grid | metadata grid / cover | |
| `organization` | text | — | metadata grid; footer if no `footer-text` | same | |
| `version` | text | — | header right `v1.3 · date` | same | Quote numbers: `"1.3"` |
| `status` | text | — | footer centre (accent, caps) | footer centre | e.g. Draft, Final, Confidential |
| `date` | text | — | ✓ | ✓ | Any string, e.g. `2026-10-14` |
| `abstract` | text | — | under title / on cover | same | |
| `footer-text` | text | organization | footer left | footer left | |
| `titlepage` | bool | `false` | accent bar cover | Eisvogel colour cover | `--titlepage` |
| `toc` | bool | `false` | ✓ | ✓ | `--toc` |
| `toc-depth` | int | 3 | ✓ | ✓ | |
| `accent` | hex | `#1f4e79` | everything accented | headings, links, cover | `--accent` |
| `papersize` | `letter`/`a4` | `letter` | ✓ | ✓ | `--paper` |
| `landscape` | bool | `false` | ✓ | ✓ | `--landscape` |
| `section-numbering` | pattern | none | ✓ | use `--number-sections` | `--number-sections` sets both |
| `fontsize` | length | `10.5pt` (Typst) | ✓ | `11pt` etc. | |
| `mainfont`, `monofont` | font name | Inter / JetBrains Mono | system or bundled font | system font | Overrides bundled fonts |
| `lang` | BCP-47 | `en` | hyphenation and quotes | babel/polyglossia | |
| `logo` | path | — | cover only | cover only (`logo-width` too) | |
| `bibliography` | path | — | ✓ with `--citeproc` | ✓ | pass `-- --citeproc` |

## Engine-specific extras

Eisvogel accepts all of its own variables in front matter, for example
`titlepage-background`, `titlepage-logo`, `header-left`, `header-center`,
`footer-right`, `page-background`, `disable-header-and-footer`, `book`,
`table-use-row-colors`, `listings-disable-line-numbers`. Values you set win
over the filter's defaults. The full list is in the
[Eisvogel README](https://github.com/Wandmalfarbe/pandoc-latex-template).

For Typst, anything beyond these keys belongs in `assets/typst/report.typst`.
You can also inject raw Typst with `header-includes`:

```yaml
header-includes: |
  ```{=typst}
  #set par(justify: true)
```

```text
```
