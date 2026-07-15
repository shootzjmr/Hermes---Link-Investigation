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
      - osint-investigation
      - secure-credential-handling
---

# link-investigation

A Hermes Agent skill for evaluating third-party links before installing, using, or recommending them.

This skill is intentionally **read-only**: it never installs, clones, or executes anything from a link you share with it. It reads metadata + file listings + a few headlines, then reports. **Verdict first, evidence below**, never the other way around.

This is the public, environment-agnostic version. The configuration that's specific to any single operator's stack is supplied at evaluation time (the single `stack_compatibility` input field in the trust-score JSON).

## When this triggers

Anyone in a Hermes Agent session pastes a URL — any framing, any
language, with or without an explicit "investigate" prefix. Common
trigger phrases include (English and Spanish both count; bare URL with
no context also qualifies):

- "what's this repo / package about"
- "found it on Discord, is it worth using?"
- "is it safe to install X?"
- "investigate / audit / give me the report on Z"
- bare URL with no prefix
- "look at / check / analyze" + link

If the link instead asks for credentials (a PAT, an API key, a
login), see `references/chat-pasted-credentials-burned.md` for the
routing protocol — this skill does not handle live credentials.

## What you get

A compact chat report with:

1. **Verdict card at the top** (mandatory): `HARD SKIP` / `SOFT SKIP` / `DEFERRED` / `ADOPT candidate` / `Strong ADOPT`
2. **Trust score 0–50** computed by an executable script with per-component rationale
3. **Pros / cons table** (max 6 rows)
4. **What the operator actually gets** (gain: new vs different vs same-as-already-have)
5. **Risks + 1-line rollback**

Plus, on demand:

- A wiki page in your vault (`wiki/sources/<repo>-investigation.md`) if you want persistence
- An entry in your external-repo catalog with the trust score and revisit triggers

## What's in the box

```
link-investigation/
├── SKILL.md                                      # the skill itself
├── README.md                                     # this file
├── LICENSE                                       # MIT
├── pyproject.toml                                # installable Python package
├── scripts/
│   └── compute_trust_score.py                    # executable trust-score (stdlib only)
├── templates/
│   ├── verdict-card.md                           # mandatory verdict-card template
│   └── trust-score-table.md                      # trust-score rendering template
├── references/
│   ├── code-reading-for-inspiration.md           # variant for "learn patterns" intent
│   ├── chat-pasted-credentials-burned.md         # routing when URL asks for credentials
│   ├── noxem-investigation-2026-07-04.md         # worked example (deep-dive investigation)
│   └── retroactive-calibration-pattern.md       # how to codify a verbal heuristic into a script
└── test-fixtures/
    ├── anonymized-low-trust-crypto-plugin.json
    ├── anonymized-canonical-org-forked.json
    └── anonymized-newborn-adjacent.json
```

## Install (for use with Hermes Agent)

```bash
# Clone or copy this repo into your Hermes skills directory
mkdir -p ~/.hermes/skills/integrations
git clone https://github.com/<owner>/Hermes-link-investigation-skill.git \
           ~/.hermes/skills/integrations/link-investigation

# Or, as a Python package (optional)
pip install -e .
```

The skill is picked up automatically by Hermes Agent on next session start.

## Use the executable trust score in CI / scripts

The `scripts/compute_trust_score.py` is a standalone Python script — no third-party deps. You can also use it outside Hermes Agent:

```bash
# Pipe JSON in
echo '{"owner_kind":"org","stars":1000,"forks":50,"contributors":10,"commits":300,"license":"MIT","last_activity_days":5,"stack_compatibility":"adjacent"}' \
  | python3 scripts/compute_trust_score.py
```

```bash
# Or test against the bundled fixtures
for f in test-fixtures/*.json; do
  echo "=== $f ==="
  python3 scripts/compute_trust_score.py "$f" | grep -E "total|verdict"
done
```

### Input schema

```yaml
owner_kind:            "org" | "personal_known" | "personal_unknown"
stars:                 int
forks:                 int
contributors:          int
commits:               int
license:               SPDX identifier (e.g. "MIT", "Apache-2.0", "None")
last_activity_days:    int | null   # null if unknown / unreleased
stack_compatibility:   "direct" | "adjacent" | "conceptual" | "foreign"
```

### Output

- Per-component score + 1-line rationale
- Total /50
- Verdict (HARD SKIP / SOFT SKIP / DEFERRED / ADOPT / Strong ADOPT)
- Auto-generated "revisit triggers"

## Customizing

Stack compatibility is the only operator-specific input. If the default four-level scale doesn't fit your deployment (e.g. you want different bands for cloud-only vs self-hosted-only stacks), fork the `score_stack_compatibility` function in `scripts/compute_trust_score.py`.

Threshold re-calibration for environments where trust matters more or less (a security-sensitive operator may want to push the ADOPT band to 48+):

```python
def verdict_from_total(total: float) -> str:
    if total <= 12:    return "HARD SKIP"     # lowered from 15
    if total <= 22:    return "SOFT SKIP"     # lowered from 25
    if total <= 40:    return "DEFERRED"      # raised to 40
    if total <= 48:    return "ADOPT candidate (sandbox first)"
    return "Strong ADOPT"
```

## What this skill is NOT

- It is not an installer. It reads metadata; it never installs anything.
- It is not a code auditor. For a line-by-line audit, that's a much heavier
  skill (and probably should be done by humans + dedicated tools).
- It is not a verdict in a vacuum. The script's score is the *first* word;
  the operator's specific context (which only the operator knows) is the
  *second* word. Both should agree before any install action.

## Contributing

PRs welcome:

- Add new references in `references/` for worked examples of patterns
  other people have found useful.
- Add new test fixtures in `test-fixtures/`.
- Improve the script's calibration by submitting *your* past reports
  (with personally identifying metadata anonymized) — see
  `references/retroactive-calibration-pattern.md`.

## License

MIT. See `LICENSE`.

---

Built by the Hermes Agent community. The original instinct came from
operators who kept being sent random skill links from Discord and
Reddit and wanted a structured way to evaluate them without breaking
their homelabs. The script-based scoring in v2.0.0 was the natural
next step from "I have a verbal heuristic" to "I have a regression
test suite for my own past advice".
