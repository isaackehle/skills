# md-to-pdf: an Agent Skill

This skill turns Markdown into polished PDFs. Agents use it through
`SKILL.md`; this README is for the people who install it. It follows the
open [Agent Skills specification](https://agentskills.io/specification), so
the same folder works in any compatible agent.

## Install

Copy or link the `md-to-pdf/` folder into your agent's skills directory.
The folder name must stay `md-to-pdf`.

| Agent | Location |
|--|--|
| Any spec-compliant agent (VS Code / Copilot, OpenHands, …) | `<project>/.agents/skills/md-to-pdf/` |
| Hermes Agent | `~/.hermes/skills/productivity/md-to-pdf/` |
| Claude Code | `~/.claude/skills/md-to-pdf/` or `<project>/.claude/skills/md-to-pdf/` |
| Other agents | the agent's skills folder; see its docs |

To keep one copy and share it across agents:

```bash
git clone <your-repo> ~/skills            # or unzip md-to-pdf.zip into ~/skills
ln -s ~/skills/md-to-pdf ~/.hermes/skills/productivity/md-to-pdf
ln -s ~/skills/md-to-pdf ~/.claude/skills/md-to-pdf
```

Then install an engine (Typst is recommended):

```bash
brew install pandoc typst poppler          # macOS
md-to-pdf/scripts/md2pdf.sh --check
md-to-pdf/scripts/md2pdf.sh md-to-pdf/assets/examples/sample-runbook.md -o /tmp/sample.pdf
```

## Layout

```text
md-to-pdf/
├── SKILL.md                    instructions the agent loads
├── scripts/
│   ├── md2pdf.sh               converter (typst | eisvogel | docker)
│   └── verify-pdf.sh           post-render checks + page previews
├── references/
│   ├── front-matter.md         the engine-neutral YAML schema
│   ├── style-guide.md          authoring rules + design system
│   └── engines.md              install, customize, troubleshoot
└── assets/
    ├── typst/report.typst      pandoc → Typst template (default look)
    ├── eisvogel/               Eisvogel 3.5.1 LaTeX template + LICENSE
    ├── filters/md2pdf.lua      callouts, page breaks, title, metadata mapping
    ├── fonts/                  Inter + JetBrains Mono (OFL) for identical output
    └── examples/               sample-runbook.md + image
```

## Licenses

- Skill files: MIT. See `LICENSE`.
- `assets/eisvogel/eisvogel.latex`: BSD-3-Clause, © Pascal Wagler and John
  MacFarlane. See `assets/eisvogel/LICENSE`.
- `assets/fonts/`: SIL Open Font License 1.1. See `OFL-Inter.txt` and
  `OFL-JetBrainsMono.txt`.
