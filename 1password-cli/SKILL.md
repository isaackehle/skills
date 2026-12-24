---
name: 1password-cli
description: "Configure, extend, and use 1Password CLI for scripting and secrets management"
license: MIT
metadata:
  version: "2.0.0"
---

# `op` CLI — 1Password for scripting

Use this skill when:

- User needs secrets from 1Passwords on the command line (reading, writing, scripting with vault content)
- User wants to set up or configure 1Passwords CLI for agent scripting
- User needs to export/import secrets between vaults or files

## Authentication

```bash
op account list     # ALWAYS check first before op item calls — expired auth hangs the session
op signin           # interactive, prompts TouchID (use pty for terminal access)
```

**`op signin --raw` does NOT print a session token to stdout.** It silently authenticates and writes the token to
`~/.1pass-auth-token`. In PTY mode the token gets persisted to that file. Use the file contents as `$OP_TOKEN` envvar
for subsequent calls.

**Service account tokens don't expire** (revoking is the only way to invalidate). Save them securely and use as
`$OP_TOKEN`. They authenticate to both the `op` CLI **and** the REST API.

**REST API vs session token mismatch**: `~/.1pass-auth-token` contains a CLI session token (works for `op read`,
`op item get`, `op item create --template`), but the REST API endpoint `PUT /v1/items/{id}` requires an
`X-1Password-Automation` header with a *service account* token. Session tokens return 403 on the REST API.

### Service account auth over SSH

When running `op` on a remote machine via SSH, avoid interactive login by setting `OP_SERVICE_ACCOUNT_TOKEN` as an
environment variable. The remote machine must have this token in its environment (e.g., `~/.env` or the user's shell
profile).

```bash
# On the remote machine, ~/.env should contain:
# export OP_SERVICE_ACCOUNT_TOKEN=<service-account-token>

# Then run op commands over SSH:
ssh myhost "OP_SERVICE_ACCOUNT_TOKEN=\$OP_SERVICE_ACCOUNT_TOKEN /opt/homebrew/bin/op read 'op://my-vault/my-item/username'"
```

Key points:

- Escape `$` in SSH double-quoted strings: `\$OP_SERVICE_ACCOUNT_TOKEN` so the local shell doesn't expand it before
  sending to the remote host.
- Service account tokens work identically to session tokens for `op read`, `op item get`, etc.
- **Always use the full path to `op`** on remote machines — Homebrew binaries are not on the default SSH PATH (e.g.,
  `/opt/homebrew/bin/op`).

## Reading secrets

```bash
op read "op://vault/item/field"
op item get <name> --vault <uuid> --format json
op run --secret=VAR1=op://vault/Item/field1 --secret=VAR2=op://vault/Item/field2 ./script.sh
op run --env-file=.env -- <command>   # resolves op:// refs from .env at runtime (no plaintext)
```

## Writing items using --category Secure Note

The `password` category requires a `ps` field. For arbitrary fields, use `SECURE NOTE`.

### Assignment args — the reliable approach

```bash
op item create --vault <uuid> --category 'Secure Note' --title 'ItemName' \
  "FieldOne=value1" "FieldTwo=value2"
```

- Quote values with whitespace.
- **One level deep only: `[Section.]Field=value`** — the `op` CLI allows exactly one optional section prefix followed by
  one period and the field name. Fields with underscores in their names (`ANTHROPIC_API_KEY`) are fine. Values starting
  with `--` or `-` must use `--` separator before the assignment args, or pass a JSON template file.
- **No nested sections** — `Section.Sub.Field=value` fails with "more than 1 unescaped period detected". To simulate
  grouping, keep it as `SectionName.VARNAME=value` with underscores preserved.
- Use `--` separator to separate flags from assignment args when values start with `-` (e.g., a value like
  `-1234567890`).

### JSON Template — use `--template=@path` or `--template=path`

```bash
# 1. Build JSON template
python3 << 'PYEOF' > /tmp/template.json
import json
template = {
    'name': 'cli-env-vars',
    'category': 'SECURE NOTE',
    'vaultUUID': 'vault-uuid',
    'fields': [
        {'label': str(k), 'value': str(v), 'type': 'CONCEALED'}
        for k, v in {k: str(v)}.items()
    ]
}
json.dump(template, open('/tmp/template.json', 'w'))
PYEOF
# 2. Create the item
op item create --template=/tmp/template.json
```

**Use `--template=@path` for absolute paths or `--template=path` for relative.** `--template` with pipe input `<<` drops
custom fields.

### Writing structured sections

1Password item templates support `sectionTemplates` (with nested `fields[]`), but only via the REST API (see below) —
the CLI `--template` silently drops custom fields for Secure Note items.

## Pitfalls

### "Secure Note" template fields silently dropped

The JSON template approach `op item create --template=...` reliably drops all custom FIELD-type fields for "Secure Note"
items — only the built-in notesPlain survives. Confirmed in `op` 2.85.3+. Always verify with `op item get --format=json`
and check ALL fields have content. The 1password CLI reports success (exit 0) even when fields are silent-dropped.

  Confirmed alternatives:

- **Option A**: `op item create --category "Secure Note" Field=value ...` — assignment args work but max one period per
  assignment. For 27+ vars with groupings, consider Option B.
- **Option B**: `op secret put item-name field-name value` for each field individually. Only works for updating existing
  items.
- **Option C: REST API** — call `PUT https://api.1password.com/v1/items/{id}?vault_id={vault_uuid}` with Content-Type
  `application/x-1password.v2+json` and the correct body structure. Requires a **service account** token in
  `X-1Password-Automation` header (session tokens → 403). Base64-encode all string values and labels. See
  `references/rest-api.md` for the full example.
- **Key verification**: Always `op item get --format json` after creation/update.

### `--template=@path` vs piping

Piped JSON (`<<EOF`) silently drops custom fields. Generate a JSON file on disk and reference it. Use `--template=@path`
for absolute paths.

### Vault name case sensitivity

Use the proper vault name (e.g., `secrets` with capital S). `op vault get` may return nothing while `op vault list`
shows it, and names are case-sensitive in `op item get --vault`.

### `op vault create` fails with 403

  You don't have admin permissions — use an existing vault (USER_CREATED type).

### `op vault get vault` fails silently

  Use `op vault list` instead and parse the ID from the output.

## Useful commands cheat sheet

```bash
op vault list                    # show vaults
op item list --vault=<vault-name>
op item get <name> --format json
op item create --help
op item template get Password    # see schema
op item template get Secure Note # see schema
op service-account list          # list service accounts
op account list                  # verify auth — ALWAYS check!
```

## REST API (programmatic JSON item updates)

When template drops fields, the REST API works as a fallback:
`PUT https://api.1password.com/v1/items/{item_id}?vault_id={vault_uuid}` with body
`{"name": b64("ItemName"), "category_name": b64("Secure Note"), "fields": [{"label": b64("VARNAME"), "value": b64("value"), ...}]}`.
Auth: `X-1Password-Automation: <service-account-token>`. See `references/rest-api.md` for the full example.
