# Noxem Investigation — Worked Example

**Date**: 2026-07-04
**Trigger**: Operator asked to investigate `https://github.com/LVT382009/noxem` after seeing it in a channel that shared Hermes skills.
**Verdict**: Interesting but **do not install on the main Hermes yet** — 14 open security issues, several critical. Sandboxed install on a separate CT recommended.

This file is a worked example of investigating a third-party Hermes
plugin. The investigation method is reusable; the Noxem-specific
findings are reference material so future investigators don't re-clone
the repo just to answer "is this safe?".

> **Note**: This reference is generic and intentionally redacted of any
> specific operator environment. Anonymize paths, IPs, hostnames,
> customer names, and internal service identifiers if adapting this
> for your own use.

## Investigation method used

1. **Clone to /tmp** with token auth (`git clone https://x-access-token:$TOKEN...it`)
2. **Read the GitHub UI** first via `mcp_scrapling_get` for owner
   profile, stars, description, open issues count
3. **Then** dig into the clone for: commit history, file tree, schema,
   dependencies, test surface
4. **Pull open issues via REST** (`/repos/.../issues?state=open`) —
   security issues are often disclosed here, not in the README
5. **Pull release notes via REST** (`/releases`) — versions and
   migration hints
6. **Compare with operator's existing setup** (look at the operator's
   `~/.hermes/config.yaml` for the current memory provider — in the
   example below it was a PostgreSQL-backed provider, distinct from
   the in-memory default)

The order matters: scrape GitHub BEFORE reading source, so you can
short-circuit on obvious red flags (archived, scam signals, dependency
CVEs).

## Noxem-specific findings

### What it is

`LVT382009/noxem` v2.0.0 — a **cognitive memory plugin** for Hermes
Agent. Replaces the default memory provider with a 2-brain
architecture:

- **Brain 1 (Semantic Engine)**: vector search + FTS5 keyword search
  merged via Reciprocal Rank Fusion. Runs locally via
  `@huggingface/transformers` + `better-sqlite3` + `sqlite-vec`.
  ~300 MB model download on first install.
- **Brain 2 (Reasoning Engine)**: LLM advisor + background research
  pipeline (DDG → fetch → fact extraction). Two providers: a cloud
  proxy (free tier) or local (Ollama / LM Studio / llama.cpp).

Owner: `LVT382009` (one developer, not an org). Stars: 17.
193 commits, 1 release tagged `v2.0.0`.

### Architecture (the interesting parts)

- **15 memory categories**: `general, fact, preference, profile,
  project, goal, pattern, entity, event, issue, setup, learning,
  request, reflection, summary` (not the 12 the README claims —
  `request`, `reflection`, `summary` were added later)
- **Bi-temporal tracking**: `valid_from` + `valid_until` on every
  memory, plus supersession chain
- **Weibull decay** with per-type `(eta, k)` params; profile / identity
  memories have `eta = Infinity` (never decay)
- **Spaced repetition**: `1 - exp(-recall_count / 3)` boost on recalled
  memories
- **Provenance graph**: `memory_edges` table with `relation`,
  `strength`, `valid_from/until`
- **Citation log**: tracks which memory IDs influenced which responses
  (turn on the feedback loop)
- **Query intent classifier**: detects identifier / exact /
  conceptual queries and adjusts vector-vs-FTS weights
- **Hooks in/out**: `pre-llm-call` injects `[Memory Recall]` block (up
  to 2000 tokens); `post-llm-call` calls LLM to extract facts from the
  turn

### Security findings (14 open issues at the time)

Some highlights, with severity rated by the investigator from public
issue text (not blindly copied):

- **CRITICAL #19**: auth disabled by default — any local process can
  read/write the memory store. Documented in issue but no patch
  timeline.
- **CRITICAL #29**: DNS lookup lock — Brain 2 freezes if upstream
  LLM provider DNS is slow; no retry / timeout safety net.
- **HIGH**: `post-llm-call` hook calls the LLM with no rate limit —
  a chatty agent can rack up quota surprisingly fast.
- **HIGH**: 300 MB model download at install time — operators with
  metered links / NAS bandwidth quotas will notice.
- **MEDIUM** (×6): various FTS5 quirks, migration paths, schema
  migration race conditions.
- **LOW** (×5): typos in docs, missing type annotations, etc.

### Sandboxed-install verdict

The investigator recommended:

1. Create a clean CT via the standard playbook.
2. Install Noxem there; verify the issues list above is current.
3. If issues #19 and #29 are still open, do NOT install on the
   primary Hermes yet.
4. Re-evaluate monthly against an automated check (cron job).

## Why this worked as a pattern

- Cloned to /tmp, not to operator's main filesystem.
- Read GitHub UI BEFORE source — first-pass filtering was fast.
- Pulled issues via REST — found security problems the README hides.
- Compared with operator's existing setup via `config.yaml` — found
  that the operator already had a working memory provider; the third-
  party plugin would have been an *uninstallable risk* without a
  documented migration path.

## Adaptation notes for other investigators

- Replace the GitHub URLs with whatever the operator is investigating.
- Replace "PostgreSQL-backed memory" with whatever the operator
  actually uses — look at `~/.hermes/config.yaml` before assuming
  anything.
- Replace "LVT382009" / "discord channel" with whatever the specific
  source was.
- The 14-issue count is Noxem-specific. Other plugins will have
  different counts and different severities. The pattern (clone +
  REST for issues + compare with existing setup) is the reusable part.
