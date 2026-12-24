---
name: reliable-patch
description: Robust file patching when exact string matching is critical — read-before-patch, unique context selection, and escalation when a match repeatedly fails. Use for JSONC, YAML, and other whitespace-sensitive config files.
license: MIT
metadata:
  version: "2.0.0"
---

# Reliable Patch

A discipline for edits where exact string matching decides success or failure.
The recurring failure is not a bad edit — it is a stale assumption about what
the file currently contains.

## When to use

- About to edit a file not yet read in this session
- A previous edit failed with "no match found"
- The file may have been changed by another process, another agent, or the user
- Working with JSONC, YAML, TOML, or anything whitespace- or comment-sensitive

## The pattern

### 1. Read fresh, always

Read the file immediately before editing. Never edit from an earlier snapshot,
from memory, or from truncated tool output. Truncated output is the single most
common source of a confidently wrong `old_string`.

### 2. Choose a target that is unique but not brittle

Include 2–3 lines of surrounding context — enough to be unique, not so much that
incidental whitespace variation breaks the match.

Good: a few real lines including a distinctive key and its neighbours.
Bad: a single common line (matches many places), or a long block with escaped
newlines and hand-transcribed indentation (matches nothing).

Prefer anchoring on a distinctive identifier over anchoring on formatting.

### 3. Verify before committing to the edit

When the edit is risky or the file is large, confirm the target exists and is
unique first:

```bash
grep -c 'distinctive-anchor' path/to/file    # expect exactly 1
```

### 4. Escalate rather than retry blindly

After a failed match, do not re-attempt the same string. In order:

1. Re-read the file — it may differ from what you assumed.
2. Widen the context, or re-anchor on a different unique landmark.
3. Switch to a read-modify-write script when the target resists anchoring:
   read the file, transform in memory, write it back. This sidesteps string
   matching entirely.
4. After two genuine failures, stop and ask — see `retry-logic`. Repeated
   failure usually means the file is not what you think it is, and a third
   attempt compounds the error.

## Scripted edits

For multi-file or structural changes, write a short script that reads and
rewrites the files itself, rather than issuing many fragile edits. Two rules:

- The script reads the file; it never contains a re-typed copy of file content.
- Assert before mutating — `assert s.count(old) == 1` turns a silent wrong-place
  edit into a loud failure.

```python
import io
p = "path/to/file"
s = io.open(p, encoding="utf-8").read()
assert s.count(old) == 1, "anchor not unique — widen it"
io.open(p, "w", encoding="utf-8").write(s.replace(old, new))
```

## Pitfalls

**Trailing commas.** JSON forbids them; JSONC allows them. Do not "fix" a
trailing comma in a `.jsonc` file, and do not parse `.jsonc` with a strict JSON
parser without stripping comments first.

**Line endings.** A file may use CRLF. Do not hardcode `\n` in a hand-written
match string; let the file supply its own line endings.

**Hidden characters.** BOM markers, non-breaking spaces, and zero-width
characters defeat visual inspection. If a match fails on a string that looks
identical, inspect the bytes (`head -c 200 file | xxd`) before assuming the tool
is at fault.

**Generated files.** Some files carry "do not hand-edit" markers and are
regenerated from a source of truth — a generator's output tree, or
marker-bounded blocks inside a larger config file, are exactly this. Editing
the generated file works and is silently reverted on the next generator run.
Check for a marker comment before editing anything that looks machine-produced.

## Verify after

Re-parse structured files after editing — `python3 -c "import yaml; yaml.safe_load(open(p))"`
or the equivalent — rather than assuming a successful write means valid content.
See `yaml-validation` for the fuller version of this check.

## Related skills

- `retry-logic` — when to stop attempting a failing match and ask.
- `yaml-validation` — deeper checks once a YAML edit parses.
