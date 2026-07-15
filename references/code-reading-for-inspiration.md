# Variant — Code reading for inspiration (not for install)

**Use this variant when the operator pastes a link with intent to
learn patterns, not install.**

## When to use this variant (NOT the standard compact contract)

The operator pastes a link AND says any of:

- "do you know if this is useful or worth it"
- "how do the big leagues do it"
- "what's the logic in the code"
- "what patterns can we adopt"
- "don't install it, just look at it"
- "in depth" / "investigate in depth"
- "look at the code" / "read the source"

The intent is **NOT** "should I install this?" — it is "what can I learn
from how mature projects write code that I can apply to MY existing
tools?"

## Output contract (different from the default 4-section)

The default `link-investigation` contract is read-only, compact,
verdict-first. This variant is **read-only but deeper**, structured
around **patterns to extract** rather than install/no-install decision.

### 1. TL;DR (3-5 bullets)

What the repo is, what category of "big league" reference it represents,
why it matters at the code / logic level (not the install level).

### 2. Patterns extracted (the value)

This is the heart. List 4-10 concrete patterns observed in the code /
docs, each with:

- **What the pattern is** (1 sentence)
- **Where I saw it** (file / section name, no line numbers unless
  distinctive)
- **Could I adopt this in my setup?** (yes / no / partial — with
  one-sentence rationale)
- **Effort to adopt** (low / medium / high)

The patterns must be **structurally distinct** — not 5 variations of the
same idea. If 3 patterns collapse into "they validate things before
executing", merge them.

### 3. Patterns explicitly NOT applicable

Some patterns look cool but don't fit the operator's stack. List 2-4
of these with a one-line reason each. This prevents the operator from
feeling like they should adopt everything.

### 4. Recommended next action (1-2 lines, NO options A/B/C)

- If a pattern is adoptable AND low-effort AND high-value: name the
  specific existing tool or skill that should adopt it.
- If nothing is adoptable in the near term: say "no action; revisit if
  [trigger]".
- DO NOT delegate the decision back to the operator with options.

### 5. Persistence

If the operator said "a fondo" / "investiga a fondo" / "investiga",
also create:

- A wiki page under `wiki/sources/` with frontmatter, the patterns
  extracted, and adoption status.
- Update the operator's external-repo catalog if the repo is being
  adopted or explicitly rejected.
- Update the wiki index and append to the log.

If the operator just said "mira este link" without "investiga a fondo",
skip persistence — just give the chat report.

## Length

- For standard repos (1-50 contributors): target 60-100 lines.
- For large repos (500+ contributors): 150-300 lines is acceptable.
- Always include the patterns section as numbered items — that IS the
  deliverable.

## Anti-patterns specific to this variant

- ❌ Don't lead with "how many stars" / "last commit date" — the
  operator already looked at the README
- ❌ Don't list every file in the repo — the operator doesn't want a
  directory listing
- ❌ Don't say "would you like me to install it" — the operator
  explicitly said NO install
- ❌ Don't write a 4-section pros/cons table — that contract is for
  install decisions
- ❌ Don't include "options A/B/C, what do you want" — give one
  recommendation
- ❌ Don't compare to other repos the operator might or might not know
  — focus on this one repo's patterns

## When this variant does NOT apply

The operator pastes a link and says "instala esto" / "agregalo" /
"usalo" → use the standard install-decision contract.
