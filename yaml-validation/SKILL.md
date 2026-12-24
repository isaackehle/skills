---
name: yaml-validation
description: Validate and repair YAML — syntax checking, the failure modes that pass a parser but mean the wrong thing, and schema-specific checks for docker-compose and generated config. Use when creating, editing, or debugging any YAML file.
license: MIT
metadata:
  version: "2.0.0"
---

# YAML Validation

## When to use

- After editing any YAML file, before considering the edit done
- A service fails to start and YAML is a plausible cause
- Before deploying a compose file or a generated config

## 1. Parse it

The only authoritative check. Run it after every edit — an edit that "looks
right" and an edit that parses are different claims.

```bash
python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" path/to/file.yml && echo OK
```

Multi-document files (`---` separators) need `safe_load_all`, or the parser
silently returns only the first document:

```bash
python3 -c "import yaml,sys; list(yaml.safe_load_all(open(sys.argv[1])))" file.yml && echo OK
```

## 2. Check what a parser won't catch

These produce valid YAML that means something other than intended. They are the
expensive ones, because nothing fails until runtime.

**The Norway problem.** Unquoted `no`, `yes`, `on`, `off`, `y`, `n`, and `true`/
`false` become booleans in YAML 1.1 (which PyYAML and many tools still use).
`country: NO` is the boolean false, not Norway. Quote any string that could be
read as a boolean.

**Numbers that aren't.** A leading zero can make an octal (`0755` → 493). Version
strings lose precision (`version: 1.10` → the float 1.1). MAC addresses, phone
numbers, and zip codes all need quoting.

**Duplicate keys.** Legal YAML; the last one silently wins. A long file can carry
two definitions of the same key hundreds of lines apart.

```bash
python3 - <<'EOF' path/to/file.yml
import sys, yaml
class Dup(yaml.SafeLoader): pass
def check(loader, node, deep=False):
    seen = set()
    for k, _ in node.value:
        key = loader.construct_object(k, deep=deep)
        if key in seen:
            print(f"DUPLICATE KEY: {key} (line {k.start_mark.line + 1})")
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)
Dup.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, check)
yaml.load(open(sys.argv[1]), Dup)
EOF
```

**Tabs.** YAML forbids them for indentation. The parse error can point at a line
far from the tab. `grep -nP '\t' file.yml` finds them.

**`:` inside an unquoted value.** `title: Report: Q3` is a parse error or a nested
map depending on position. Quote the value.

## 3. Schema checks

Parsing proves the syntax, not that the file says anything useful.

```bash
docker compose -f docker-compose.yml config   # resolves and validates
```

For other formats, load the file and assert on structure — required keys present,
references resolving to things that exist. A reference to a name that no longer
exists parses fine and fails at runtime — the general failure mode is config
drift: references that still parse but point at something retired or renamed.

## 4. Never hand-edit generated YAML

Many YAML files are produced by a generator, or contain a marker-bounded block
that is — a generator's per-target output tree is exactly this. Editing them
works and is silently reverted on the next generator run. Check for a header
comment or `BEGIN GENERATED` markers first; edit the source and regenerate
instead.

## Repairs

Safe and mechanical: convert tabs to spaces, strip trailing whitespace, quote
ambiguous scalars.

```bash
expand -t 2 file.yml | sed 's/[[:space:]]*$//' > file.fixed.yml
python3 -c "import yaml; yaml.safe_load(open('file.fixed.yml'))" && mv file.fixed.yml file.yml
```

Validate the fixed copy before overwriting the original, not after.

**Do not reformat by round-tripping through `yaml.safe_load` + `yaml.dump`.** It
discards every comment, reorders keys, and rewrites the whole file — a huge diff
that buries the real change and destroys the rationale comments that make a config
maintainable. Edit in place; see `reliable-patch` for how.

## Verify

1. Parses (`safe_load`, or `safe_load_all` for multi-document)
2. No duplicate keys
3. Schema check for the format, where one exists
4. The consuming service actually loads it — the only end-to-end proof

## Related skills

- `reliable-patch` — the editing discipline this validation follows.
