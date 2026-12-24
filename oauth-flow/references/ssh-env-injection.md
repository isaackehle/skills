# SSH Environment Variable Injection

## Problems with 1Password `op://` References in `.env` Files

Files containing `op://` URIs (e.g., `export MY_APP_CLIENT_ID=op://my-vault/my-item/credential`) are treated as literal
strings by the shell — they don't auto-resolve. The `op` CLI must be invoked in a context where it can resolve these.

### Solutions

#### 1. `op run` (Recommended)

Run commands with `op` resolving env vars from a file:

```bash
op run --env-file=~/.env -- command
```

#### 2. Export PATH Before Running `op`

On macOS hosts where `op` was installed via Homebrew, it lives at `/opt/homebrew/bin/op`, which may not be in the SSH
PATH. Prepend it:

```bash
PATH=/opt/homebrew/bin:$PATH op run --env-file=~/.env -- env
```

#### 3. Add Brew to SSH PATH

In `~/.zshenv` on the remote host:

```bash
# Add Homebrew bin to PATH for SSH sessions
export PATH="/opt/homebrew/bin:$PATH"
```

#### 4. Inline Service Account Token

Store the raw service account token in `.env` (as `OP_SERVICE_ACCOUNT_TOKEN=ops_eyJ...`) and use
`OP_SERVICE_ACCOUNT_TOKEN` to bypass interactive auth entirely.
