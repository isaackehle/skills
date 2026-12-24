---
name: rumdl-markdown-linting
description: Set up rumdl markdown linting with a git hook — lefthook or pre-commit, configuration, the noisy rules worth disabling, and troubleshooting. Use when adding markdown linting to a repo or fixing lint failures.
license: MIT
metadata:
  version: "2.0.0"
---

# rumdl Markdown Linting

rumdl is a fast Rust markdown linter with markdownlint-compatible rule IDs (MD013,
MD032, …).

## Pick one hook framework, and know which

**lefthook** and **pre-commit** are two different tools that do the same job.
They are frequently conflated, including in older versions of this skill. Check
which a repo already uses before adding either — some repos have both, which is
drift worth resolving rather than copying:

```bash
ls lefthook.yml .pre-commit-config.yaml 2>/dev/null
```

A repo with a `.rumdl.toml` and neither file runs rumdl manually. That is a valid
choice; don't add a hook to a repo that deliberately doesn't have one. (Some of
my own repos are exactly this case: `.rumdl.toml` exists, no hook framework.)

## Install

```bash
brew install rumdl        # or: cargo install rumdl
rumdl --version
```

## Configure: `.rumdl.toml` at the repo root

A relaxed preset for an existing project — enough signal to be useful without
thousands of warnings on day one:

```toml
[global]
exclude = [".git", ".github", "node_modules", "vendor", "dist", "build",
           "CHANGELOG.md", "LICENSE.md"]
respect-gitignore = true

disable = [
  "MD033",  # inline HTML — common in real-world markdown
  "MD041",  # first-line heading — not every file needs one
]

[MD003]
style = "consistent"   # heading style: any, as long as it's uniform
[MD004]
style = "consistent"   # list style
[MD049]
style = "consistent"   # emphasis
[MD050]
style = "consistent"   # strong
```

Also exclude generated files — lockfiles, generated docs, `tests/**/*.md`.
Linting a generated file produces churn that the generator overwrites.

## Hook: lefthook

```yaml
# lefthook.yml
pre-commit:
  parallel: true
  commands:
    rumdl:
      glob: "*.md"
      run: rumdl --config .rumdl.toml fmt {staged_files}
      stage_fixed: true
```

```bash
lefthook install
lefthook run pre-commit
```

`stage_fixed: true` re-stages files the formatter changed — without it, the commit
contains the unfixed version and the fix lands as a confusing follow-up.

## Hook: pre-commit

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: rumdl
        name: rumdl
        entry: rumdl --config .rumdl.toml fmt
        language: system
        types: [markdown]
```

```bash
pre-commit install
pre-commit run --all-files
```

## Commands

```bash
rumdl --config .rumdl.toml check .          # report only
rumdl --config .rumdl.toml fmt .            # auto-fix
rumdl --config .rumdl.toml check docs/x.md  # one file
```

Run `check` before `fmt` on a repo adopting rumdl for the first time — `fmt`
across a large repo produces an enormous diff that buries whatever else you were
changing. Land the formatting as its own commit.

## Frequent rules

| Rule | Meaning | Fix |
|---|---|---|
| MD013 | Line too long | Wrap near 120, or set `line_length` |
| MD032 | List needs a surrounding blank line | Add blank lines around it |
| MD040 | Fenced block has no language | ` ```bash ` not ` ``` ` |
| MD034 | Bare URL | `<https://…>` or a `[link](…)` |
| MD024 | Duplicate heading | Make headings unique, or allow per-section |

Trailing colons in headings (`### Services:`) are a house-style issue rather than
a rule violation — drop the colon.

## Troubleshooting

**`rumdl: command not found` in the hook** — GUI git clients don't inherit your
shell PATH. Use an absolute path in the hook config, or install rumdl somewhere
already on the system PATH.

**Hook not running** — re-install it (`lefthook install` / `pre-commit install`)
and confirm `.git/hooks/pre-commit` exists and names the right framework.

**Config not applied** — rumdl needs `--config` unless `.rumdl.toml` is in the
working directory. A hook running from a subdirectory won't find it.

**Validate the config itself:**

```bash
python3 -c "import tomllib; tomllib.load(open('.rumdl.toml','rb'))" && echo OK
```
