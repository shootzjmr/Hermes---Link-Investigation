# Variant — "Link investigation" that turns into a credentials request

This skill is read-only. But operators sometimes paste URLs that turn
out to be wrappers around a credential paste. This reference documents
the detection pattern and routing.

## The pattern

The operator pastes a "link" expecting investigation, but the link is
actually a wrapper around a credential paste:

| What they say | What's really happening |
|---|---|
| "Investiga esta nueva skill: `https://github.com/someorg/skill`, te paso el PAT abajo" | About to paste a PAT into chat |
| "Mirá este docker registry: `registry.example.com`, auth es admin/..." | About to paste credentials into chat |
| "Hey, can you connect to this service? I'll send URL + user/key" | About to paste service credentials |
| "El link es `https://example.com/admin`, login: u: admin, p: ..." | Already pasted credentials, asking to investigate WITH them |
| `tar -czf backup.tar.gz ~/vault-data && upload to https://upload.example.com/x` | About to backup AND upload credentials |

## What this skill NEVER does (even by extension)

1. **NEVER** accept credentials pasted into chat. The parent skill
   `secure-credential-handling` covers this in full; THIS skill's job
   is to **detect** the pattern and **route** to the right skill.
2. **NEVER** execute `curl -H "Authorization: Bearer <token>"` where
   the token came from chat. That token is burned the moment it
   touched the chat log.
3. **NEVER** suggest "let's just test it manually with the credentials".
   Manual = past tense of breach.
4. **NEVER** write credentials to a file just to "encrypt them later".

## Detection signals

The operator is about to paste credentials if you see:

- URL to a private / admin endpoint (`/admin`, `/api/v1`, `/v2/keys`)
- A request that mentions "token", "key", "secret", "password", "login"
- A "register" / "create user" / "authorize" workflow description
- An upload-to service URL
- Two parts in sequence: URL first, then `here's the ...` trailing

## Routing protocol

If you detect credentials pattern:

1. **STOP the investigation immediately**. Don't keep reading the URL.
2. **Output a routing message** instead of any link-investigation
   content:

   ```
   ⛔ Detected: this link asks for credentials — NOT investigating.

   Routing to `secure-credential-handling`:
   - Use least-privilege PAT, not root keys
   - Set expiration (≤30 days) on any tokens you create
   - 2FA where the service supports it
   - Provide only the minimum scope needed for the task

   Want me to investigate the link OUTSIDE the auth flow? Tell me what
   the public landing page says, or what problem it solves, and I'll
   do a metadata-only investigation.
   ```

3. **Load** `secure-credential-handling` for the credential-wrangling
   piece; this skill does not own that conversation.

## When credentials are already pasted

If the operator pasted credentials **before** you detected the pattern
(e.g. they appear in the same message), the situation is already
compromised:

1. **Acknowledge the burn**: "This token now needs to be revoked. It
   passed through the chat log (or any MCP tool that transcribes it)."
2. **Tell the operator** which services to rotate, with what scope.
3. **Investigate WITHOUT the credentials** — use the public metadata
   of the link, not authenticated requests.
4. **Document** in the operator's audit trail — what was pasted, when,
   what action was taken.

## Cross-references

- `secure-credential-handling` — owns the paste-credential protocol
- `hermes-iron-laws` — Law 2 (always pause for OK on destructive ops)
- `agent-secret-store` — when the investigation concludes the operator
  needs a persistent secret manager for the resulting service
