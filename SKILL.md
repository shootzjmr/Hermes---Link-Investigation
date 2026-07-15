---
name: link-investigation
description: Investigate a third-party GitHub repo, npm package, PyPI project, Docker image, URL, or skill claim that someone shared in chat. Invoke when the user pastes a link to code/repo/package that they want to evaluate before installing, using, or recommending. Returns a structured pros/cons report with a verdict, NOT a code execution or installation. Persona-aware — distinguishes "shared by trusted source", "random Discord post", or "claimed official" before deciding how aggressive to be.
version: 2.0.0
platforms: [linux, macos, windows]
author: Hermes Agent contributors
license: MIT
homepage: https://github.com/NousResearch/hermes-agent
prerequisites:
  python: ">=3.10"
metadata:
  hermes:
    tags: [osint, due-diligence, repo-evaluation, github, trust-score, verdict-card, link-investigation]
    category: integrations
    related_skills:
      - osint-investigation   # cross-reference framework + script patterns
      - secure-credential-handling  # routing for credential-paste URLs
---

# Link Investigation Skill

Pattern for evaluating third-party links an operator pastes in chat — a
GitHub repo, npm / PyPI package, Docker image, "official" link from
Discord, skill recommendation from a Reddit thread, or anything of the
shape "should I install this?".

**Tone: investigation, not installation.** This skill NEVER clones,
installs, or runs code from a link. It reads metadata + file listings +
a few headlines, then reports.

## When to invoke

The operator pastes a URL with or without an explicit "investigate"
prefix. Any framing, any language, bare URL — all qualify. Common
patterns:

- "what's this repo / package about"
- "found it on Discord, is it worth installing?"
- "is it safe to install X?"
- "investigate / audit / give me the report on Z"
- raw URL with no context (treat as "needs investigation")
- "look at / check / analyze" + link — always invoke
- bare URL with no prefix — still invoke

## When NOT to invoke

- The user explicitly wants the repo installed → different skill
- The user wants the code audited line-by-line (full source review) → much heavier
- The URL points to internal Hermes files (`~/.hermes/`) → don't even start
- The user wants to share their OWN code → not this skill

## Output format (CONTRACT — do not deviate)

Operators want compact reports. The 4 sections below are obligatory, but
stay SHORT. Default target: ~30 lines total, max ~80 lines for complex
investigations. If a section is empty (e.g., no real risks), say
`None.` and move on. **No walls of text. No excessive markdown formatting.**

### 1. Executive summary (3 bullets exact)

What the thing is, what it claims, what's the trust signal at first glance.

### 2. Pros / Cons (table, max 6 rows)

Always paired. Use icons only — no prose:

- 🟢 positive signal, low risk
- 🟡 neutral / context-dependent
- 🔴 serious concern, blocker

### 3. What the operator actually gets (gain)

One line per category:

- **New**: vs what they have today
- **Different**: how the approach differs
- **Same as already have**: complement, not replacement

### 4. Risks + Rollback (5 lines max)

- Credential exposure: ...
- Auto-update path: ...
- Data touched: ...
- Rollback: 1-line

End with: `VERDICT: <one line>.` Plain text. No emoji rain.

### Length discipline

- Reported investigations in typical sessions average ~150 lines of
  output. Operators consistently report wanting them shorter — cut by
  60%.
- Don't repeat metadata you already showed. Synthesize.
- Skip the executive summary if it just paraphrases the pros.
- Tables > bullet lists for pairwise comparison.
- **Target: 20-40 lines for typical repos. 60 lines MAX.** Longer is a bug,
  not thoroughness.

### Verdict goes at the top — always

This was validated as the most common operator pushback pattern. The
**verdict card (see `templates/verdict-card.md`)** is mandatory at the
**top** of the report, not buried:

```
**VEREDICT: <install | skip | investigate later | cherry-pick | wait>**
```

The verdict must include a "what to do NEXT" — 1-line actionable:
"Install via curl | bash", "Skip for now, revisit when X happens",
"Cherry-pick the Y pattern from this repo", etc. Not just "this is
interesting".

Lead with the WHAT before the technical structure. Operators want
"tell me what it does for me" BEFORE "show me the architecture".
Lead with the use-case, not the implementation details.

**Drop the "options A/B/C/D, what do you want?" framing.** Operators
consistently want the investigator's recommendation, not a delegated
choice. Replace "what do you want me to do?" with
`My recommendation: <install | skip | wait>` + 1-sentence rationale.

## Special case: "awesome list" repos

When the link turns out to be a curated reading list (e.g.
`awesome-llms`, `awesome-mcp-servers`), the 4-section contract above is
**too aggressive** — these repos are reference catalogs, not install
candidates. Adjust:

- The repo IS a curated reading list → change the contract from "is it
  safe to install?" to "which 4-8 entries are most relevant to MY
  current setup?"
- Skip the "Verdict: install/skip" line. Replace with "Apply later when
  X is needed" or "Skip for now" (no immediate relevance).
- Do NOT dump the full table of contents or signal every section. Pick
  the 4-8 entries that touch the operator's actual stack and present
  them as a short table with: name, one-line description, why it touches
  the operator's setup.
- Mention "this has N total entries, mostly out of scope" once at the top.

## Special case: "what name defines you?" identity prompts

Operators sometimes ask the agent to invent its own identity (avatar,
name, motto, signature). This is **not** a link investigation, even
though it sometimes ends with a URL. Detect:

Detect:

- Phrases: "design an image that represents you", "give me a name
  that defines you", "how do you see yourself?", "what do you see?".
- Wrong response: treat as a generic investigation or open a clarify
  cycle asking what name to use.
- Right response: do the creative work in-process (build a shortlist,
  pick one with rationale), commit to a decision, then ask the operator
  to ratify or push back.

The skill has variants for specific intents:

- `references/code-reading-for-inspiration.md` — variant for "learn patterns" intent
## Self-check before posting the report

1. **"Did I duplicate metadata?"** — tables should be 1 row per fact,
   not 1 row per paragraph. If a row says "MIT license" and the next
   row says "BSD-compatible permissive", that's 1 fact.
2. **"Could the operator finish the decision from the first 10 lines?"**
   — verdict + 1-line "why" must be visible without scrolling.
3. **"Is the wall of text justified by the link's complexity?"** —
   for a 1-person repo, 30 lines is fine. For a 200-contributor open
   standard, 60 lines is fine. For an awesome list, 30 lines max.

## Investigation steps (template)

1. **URL parse → owner, repo, package, version**. Get SHA / commit /
   version timestamp.
2. **Owner profile**: creation date, public repos, followers, bio.
   Tabula rasa = red flag.
3. **Repo metadata**: stars, watchers, last push, license, archived?,
   default branch.
4. **Stargazers sample**: 3-5 of them. Random strings → bot farms.
   Active devs → real users.
5. **Commit history**: 3-5 commits. Single-author chain → fine, no
   community. Many contributors → active.
6. **File tree top-level** (no deeper): `adapters/`, `packages/`,
   `skills/`, `tests/` etc. Looks like a real project vs
   `index.js + README.md` only.
7. **README headline** (first 500 chars only). Detect hype language
   vs technical content.
8. **`pyproject.toml` / `package.json` / `setup.py`** for: deps count,
   install hooks, entry points, official repo URL.
9. **Cross-reference**:
   - GitHub Search: same project elsewhere
   - skills.sh registry for Hermes skills
   - PyPI / npm directly: package exists? versions? download counts?
10. **License**: MIT / Apache2 → permissive. GPL → contagion risk. No
    license → uncertain.

Do NOT need all 10 for every link. Spend more time on obscure stuff,
less on famous stuff. The persona adjusts the depth.

## Trust signals (prioritized, look in this order)

1. ✅ **Same author as the official org / maintainer**
2. ✅ **Listed in the project's official registry** (npm for packages, etc.)
3. ✅ **Linked from official docs**
4. ✅ **License file present + SPDX identifier**
5. ✅ **Many real contributors + real issue activity**
6. ✅ **Pre-2024 origin** (for repos claiming integration with 2024+
   projects)
7. 🟡 New repo, single author, well-scoped — neutral, OK with caveats
8. 🔴 Anonymous + new + ambitious claim
9. 🔴 "Official org" URL in pyproject but org doesn't exist
10. 🔴 Long user agent history empty + repo at >100 stars in <30 days
    (farm)

## Persona-aware verdicts

The skill must distinguish WHO shared the link:

- **Operator explicitly found it** (e.g., from their own research) —
  full investigation, complete report
- **Random Discord / X / Reddit post** — extra suspicion, look at
  who/when/why
- **Claimed "official" from someone** — verify against the official
  source first
- **Re-shared by operator** — treat as unknown; investigate fully

When the operator can't or won't say who shared the link, default to
**highest suspicion mode**. That means 10/10 checks above + reading the
README headline for promotional language.

## Time budget

Aim for **2–5 minutes** of research. Not less (missed signals), not
more (yak shaving). If a link needs more than 5 min, escalate and ask.

## Anti-patterns

- ❌ "Install and find out" — never
- ❌ "Run the code and see if it errors" — never
- ❌ Clone to inspect — only when explicitly authorized
- ❌ `curl | bash` style — never
- ❌ Quote only the positive / only the negative — always pair

## Edge cases / tricky

- Link with no path (`github.com/foo`) — ask the operator to clarify,
  don't guess
- Link with hash + path (deep link) — find parent first
- URL with redirect — follow manually
- Code pasted directly (not a link) — treat as "investigate this code"
  trigger, adapt format

## What this skill NEVER does

- Does NOT install / clone / pip install
- Does NOT execute anything from the link
- Does NOT modify the user's `~/.hermes/`
- Does NOT save anything to memory until the operator decides
- Does NOT spend more than 5 minutes

## Pre-investigation check: does the operator ALREADY have this?

**Always grep the operator's wiki / portfolio BEFORE recommending install
of a third-party tool.** If the operator already has a custom-built
version of the same class of problem, surface it first and treat the
shared link as a *source of inspiration* (specific patterns to port,
features the operator doesn't have yet) instead of as an install
candidate.

## Update history

- 0.1.0 (initial): Created from "investigate random Discord skill
  links" workflow, validated against mixed-real-but-not-official repos
  and against marketing-vs-truth articles.
- 0.2.0: Added `references/noxem-investigation-2026-07-04.md` — worked
  example of a deep-dive investigation (third-party memory plugin, 193
  commits) when the operator explicitly asks for depth.
- 0.2.1: Added the **"if asked for depth, assume they want it persisted"**
  lesson. The compact contract is read-only; deeper investigations should
  produce a wiki page AS PART OF the work.
- 2.0.0: Trust-score heuristic codified into an executable script
  (`scripts/compute_trust_score.py`) with per-component rationale and
  auto revisit-triggers. Added `templates/verdict-card.md` and
  `templates/trust-score-table.md`. Added the previously-missing
  `references/chat-pasted-credentials-burned.md`. Added
  `test-fixtures/` with JSON inputs. Verdict card is now mandatory at
  the TOP of the report. Stack-compatibility dimension remains the only
  operator-supplied input and is intentionally coarse to keep the
  script reusable across stacks.

## On-demand references

- `references/noxem-investigation-2026-07-04.md` — deep-dive of
  `LVT382009/noxem` (third-party Hermes memory plugin). 2-brain
  architecture, 14 open security issues catalogued with severity,
  sandbox-install verdict. Worked example when the operator explicitly
  asks for depth.
- `references/code-reading-for-inspiration.md` — variant contract for
  when someone pastes a link with intent to **learn patterns**, not
  install. Trigger phrases, output format, persistence rule.
- `references/chat-pasted-credentials-burned.md` — see also
  `secure-credential-handling`; this variant applies when a "link to
  investigate" turns out to require credentials that are about to be
  pasted into chat.
- `references/retroactive-calibration-pattern.md` — pattern for
  committing a verbal heuristic to an executable script with regression
  tests against past chat reports.
