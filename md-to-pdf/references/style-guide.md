# Style guide for PDF-bound Markdown

Follow these rules whenever you write or restructure Markdown that will become
a PDF. They keep both engines' output clean and consistent. Don't rewrite the
user's wording; apply only the structural fixes.

## Document structure

- **One title.** Use `title:` in front matter, or a single leading `# Title`.
  Never use both. Use more than one `#` only when there is a `title:` key.
- **Heading depth ≤ 3** (`#`, `##`, `###`). Deeper levels look the same as body
  bold text in print. Use a bold lead-in sentence instead.
- **No empty sections.** Each heading needs at least one paragraph, list or
  table before the next heading.
- **Short headings.** Up to about 8 words, with no trailing punctuation and no links.
- Put the **abstract** or summary in front matter, not as the first paragraph,
  so it is styled consistently.

## Text

- Use paragraphs of 2–5 sentences. Hard-wrapped source lines are fine, because
  Markdown re-flows them.
- Use **bold** for UI labels and key terms. Avoid underline, ALL CAPS and
  colored text.
- Use `inline code` for commands, paths, env vars and identifiers.
- Write links as `[descriptive text](url)`, never bare URLs mid-sentence, since
  printed readers can't click them. For must-have URLs in print, add them as
  footnotes.

## Callouts

Use GitHub alert syntax. Keep callouts short (1–3 sentences) and use no more
than about one per page.

| Alert | Use for |
|--|--|
| `> [!NOTE]` | Background or context the reader should know |
| `> [!TIP]` | Optional best practice or shortcut |
| `> [!IMPORTANT]` | Something required for success |
| `> [!WARNING]` | Risk of failure or of breaking something |
| `> [!CAUTION]` | Risk of data loss, security issues or irreversible effects |

## Code blocks

- Always add a language tag (` ```bash `, ` ```yaml `, ` ```python `) so the
  code gets syntax highlighting.
- Keep lines ≤ 100 characters. Longer lines wrap with a marker, which is
  harder to copy and paste.
- Keep blocks ≤ about 40 lines. Split longer ones or move them to an appendix.
- Don't put prompts (`$ `) in front of commands that readers will copy.

## Tables

- Use ≤ 6 columns for portrait pages and ≤ 9 for `--landscape`.
- Keep cells short (≤ about 8 words). Long explanations belong in prose
  below the table.
- Right-align numeric columns (`|---:|`). Leave text columns at the default.
- Every table needs a header row. Introduce the table with a sentence.

## Images and diagrams

- Put the image alone in a paragraph, `![Caption text](images/file.png)`,
  so it becomes a numbered figure with a caption.
- Use relative paths from the `.md` file. Download remote images first.
- Use PNG at about 2× display size (≥ 1600 px wide for full width), or SVG
  for the Typst engine. Crop surrounding whitespace.
- Pre-render Mermaid/PlantUML to PNG/SVG before converting.

## Page flow

- Use `<!-- pagebreak -->` sparingly: before appendices, or before a major
  section that would otherwise start in the last few lines of a page.
- Use `--titlepage` for formal deliverables (reports, proposals, handbooks)
  and the compact title block for notes, runbooks and memos.
- Use `--toc` when the document has more than about 4 top-level sections or
  more than 5 pages.

## Design system (what the templates implement)

| Element | Rule |
|--|--|
| Page | US Letter, 0.85 in side margins (Typst) / 2.5 cm (Eisvogel) |
| Body | Inter 10.5 pt, line height ~1.45, ragged right |
| Headings | Accent color, bold; H1 17 pt with a rule, H2 13.5 pt, H3 11.5 pt; kept with the next paragraph |
| Code | JetBrains Mono ~9 pt, light grey panel, wraps long lines |
| Tables | Accent top rule, tinted header row, zebra rows, header repeats across pages |
| Callouts | 3 pt left bar in the alert color, 6–7% tint background |
| Running header | Title left, `v<version> · <date>` right (from page 2) |
| Footer | Footer text / organization left, status center, page `n / N` right |
| Colors | Accent `#1f4e79`; text `#1f2328`; muted `#57606a`; alerts use GitHub's palette |
