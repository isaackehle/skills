---
name: oauth-flow
description: Handle OAuth 2.1 PKCE auth flows with local HTTP callback servers for MCP servers and CLI tools.
license: MIT
metadata:
  version: "1.0.0"
---

## OAuth 2.1 PKCE Auth with Local Callback Servers

For MCP servers or CLIs that use OAuth 2.1 with PKCE and require a local HTTP callback (e.g.,
`http://localhost:8080/callback`), follow this pattern:

### Step 1: Start the Auth Server

Run the auth/authorization command **before** opening any URL. The server must be listening on the callback port
*before* the provider redirects back.

```bash
# Start the auth server in the background (adjust path/command to your MCP server or CLI)
cd /path/to/mcp-server && node dist/index.js auth &
sleep 3

# Verify the server is listening
lsof -i :8080 2>/dev/null | grep -v PID
```

### Step 2: Get the Authorization URL

The auth server should print the authorization URL. If it doesn't print one, look for it in the source code or generate
it:

```text
https://<provider>/oauth/authorize?client_id=<ID>&response_type=code&redirect_uri=<URI>&scope=<SCOPES>&state=<STATE>&code_challenge=<CHALLENGE>&code_challenge_method=S256
```

### Step 3: USER OPENS THE URL (Critical)

**NEVER use `open()` from Node.js to auto-open the authorization URL.** The `open()` library launches a separate browser
instance that won't share cookies/session with the user's main browser. When the provider redirects back to `localhost`,
it goes to the orphaned window, not the user's browser.

Instead:

1. Print the URL to the terminal with clear instructions
2. User opens it in their normal browser
3. User completes authorization on the provider's page
4. Provider redirects to `localhost:PORT/callback`
5. Auth server receives the callback and exchanges the code for tokens

### Step 4: Verify Token Storage

After authorization completes:

```bash
# Check for the credentials file (exact name varies by tool)
ls -la ~/.<tool>-credentials.json
cat ~/.<tool>-credentials.json
```

## Common Pitfalls

- **Port collision**: Kill any process on the callback port before starting a new auth server.
- **Redirect URI mismatch**: The `redirect_uri` in the authorization request must exactly match what's registered in the
  provider's developer console (protocol, host, port, path).
- **Firewall/Ad blockers**: Some browser extensions intercept `http://localhost` requests and block the callback.
- **Timeout**: Add a reasonable timeout (600s for interactive flows; 120s is too short for users who need to log in and
  approve access).

### Short auth code = provider error (not a real code)

When the provider redirects to `localhost:PORT/callback` but the `code` parameter is suspiciously short (6-10 characters
instead of 40+), it is a **provider error code**, not a successful authorization. Examples:

- TickTick returns codes like `lNxNnf`, `LBAgug` — these mean the authorization was rejected before a real code could be
  generated.
- This typically happens when the redirect URI is not registered, the client_id is invalid, the scope format is wrong,
  or the provider showed an error page.

**Diagnostic step**: Always ask the user what message they saw on the provider's final page before the redirect. A
successful flow shows "Success!" or "You can close this window."

## Provider Registration

Many providers (TickTick, etc.) require you to pre-register the redirect URI in their developer console:

- TickTick: <https://developer.ticktick.com/manage>
- Add `http://localhost:8080/callback` (or whatever URI the server uses)
- The URI must match exactly

## References

- See `references/1password-op-cli.md` for 1Password CLI authentication patterns
- See `references/ssh-env-injection.md` for injecting env vars via SSH
