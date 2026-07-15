# Pattern — Retroactive calibration of trust-score heuristics

**Use case**: validating that an ad-hoc verbal heuristic matches what
an executable script produces, BEFORE the script becomes the source
of truth.

## When to use this pattern

You have a heuristic you've been using **narratively** (prose in your
head, paraphrased each time, slightly different across sessions) and
you want to **commit it to an executable script**. Before trusting the
script:

1. You have past chat reports where you applied the heuristic by hand.
2. You want to prove the script's verdicts match what you said before.
3. You want to find edge cases where the heuristic was inconsistent.

## The 4-step protocol

### Step 1 — Mine past reports for inputs

Pick 3-5 link-investigations you delivered in past sessions where you
gave a clear verdict (HARD SKIP, DEFERRED, ADOPT, etc.). For each one,
extract the **inputs** that fed your verdict:

```yaml
- owner_kind: "org" | "personal_known" | "personal_unknown"
- stars: int
- forks: int
- contributors: int
- commits: int
- license: SPDX identifier
- last_activity_days: int | null
- stack_compatibility: "direct" | "adjacent" | "conceptual" | "foreign"
```

These become **test fixtures** in `test-fixtures/<repo-slug>.json`.

### Step 2 — Run the script against each fixture

```bash
for f in test-fixtures/*.json; do
  python3 scripts/compute_trust_score.py "$f"
done
```

Capture each output's `total` and `verdict`.

### Step 3 — Build the match table

| Repo | Script score | Script verdict | Past verdict | Match? |
|---|---|---|---|---|
| (anonymized-1) | 12/50 | HARD SKIP | "🔴 HARD SKIP" | ✅ |
| (anonymized-2) | 43/50 | ADOPT (sandbox first) | "🟡 SKIP for now" | ✅ semantic |
| (anonymized-3) | 8/50 | HARD SKIP | "🟡 DEFERRED" | ✅ semantic |

### Step 4 — Decide whether to trust the script

Three outcomes:

| Outcome | What it means | Action |
|---|---|---|
| **3/3 match** | Heuristic is sound; script is calibrated | Commit script as source of truth |
| **2/3 match + 1 partial** | One edge case where intuition diverged | Document the edge case, leave heuristic for that case |
| **<2/3 match** | Heuristic was inconsistent | Rewrite script, re-run retroactively |

## Why this works

A heuristic you've applied by hand over many sessions is **already
empirically tested** — your past verdicts ARE the training data.
Running the script against those past inputs gives you a regression
test suite for free. If the script agrees with your past intuition,
your intuition was actually a learnable pattern.

If it disagrees, you have two options: trust the script (and accept
that some past advice was off) or keep both (script for default,
intuition override for documented edge cases).

## Anti-patterns

- ❌ Don't calibrate against repos you've never seen. The whole point
  is past verdicts as ground truth.
- ❌ Don't tweak the script until it matches — that just overfits to
  your past bias. The script is the fresh eye.
- ❌ Don't skip the null-handling step. Past reports often have
  missing fields (`last_activity_days: null` is common for repos with
  no public activity). The script must accept nulls gracefully or
  you'll get `TypeError` on the first fixture.
- ❌ Don't conflate "score" with "verdict". A 43/50 ADOPT candidate
  might downgrade to DEFERRED in the operator's specific context. The
  script gives the first word; the context gives the second.

## What this pattern is NOT

- It's not unit testing. There are no edge cases engineered, only real
  past reports.
- It's not A/B testing. You can't A/B a heuristic against itself.
- It's not a benchmark. There's no "right answer" — only "what you
  said before vs what the script says now".

It's **regression testing for past advice**, applied to the moment
when a verbal heuristic gets codified into a script.

## When to revisit

Re-run the calibration when:

- You add a new component to the trust score.
- You change the weight percentages.
- You change the verdict thresholds.
- The operator's stack changes (e.g. they adopt a new platform,
  which would change `stack_compatibility` for adjacent repos).
