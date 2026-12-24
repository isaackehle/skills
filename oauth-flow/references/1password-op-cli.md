# 1Password CLI Authentication with Service Accounts

## Non-Interactive Authentication via Service Account Token

Use `OP_SERVICE_ACCOUNT_TOKEN` environment variable to bypass interactive Touch ID prompts for `op` CLI operations, both
locally and remotely via SSH.

### Extracting the Service Account Token

```bash
# From the 1Password item holding your service account token
op read 'op://my-vault/service-account-token-item/credential' 2>/dev/null
```

### Using on Remote Hosts via SSH

```bash
# Set the token as env var, then run op commands
ssh myhost "PATH=/opt/homebrew/bin:\$PATH OP_SERVICE_ACCOUNT_TOKEN='\$TOKEN' op account list 2>&1"

# Verify secret resolution works
ssh myhost "PATH=/opt/homebrew/bin:\$PATH OP_SERVICE_ACCOUNT_TOKEN='\$TOKEN' op read 'op://my-vault/my-item/credential' 2>&1"
```

### Key Details

- **Binary location**: `/opt/homebrew/bin/op` (Homebrew install on macOS)
- **SSH PATH is limited**: `/usr/bin:/bin:/usr/sbin:/sbin` — must prepend `/opt/homebrew/bin`
- **Token format**: long JWT-like string starting with `ops_eyJ`

### SSH stderr Gotcha

SSH always prints `Pseudo-terminal will not be allocated because stdin is not a terminal.` to stderr, which contaminates
captured output. Always redirect stderr:

```bash
# WRONG — token will contain stderr text
TOKEN=$(ssh myhost "op read 'op://my-vault/my-item/credential'")

# RIGHT — clean capture
TOKEN=$(ssh -o StrictHostKeyChecking=no myhost "op read 'op://my-vault/my-item/credential' 2>/dev/null")
```

### Alternative: 1Password SSH Agent

For long-running SSH sessions, set up the 1Password SSH agent:

```bash
op ssh-agent start
```
