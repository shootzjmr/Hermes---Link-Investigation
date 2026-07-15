# Verdict Card Template

Use this template for the closing verdict card of a link-investigation.
Place this at the TOP of the report (per the v2 contract), not buried.

## Compact version (default for normal reports)

```markdown
**VERDICT: <verdict phrase>**

**Trust score: <X>/50** (owner <Y>/10, community <Z>/10, maturity <W>/10,
license <A>/5, activity <B>/5, stack <C>/10)

**Why**: <one line — the dominant factor that decided this>

**Action**: <one-line concrete next step, no options A/B/C>

**Revisit**: <list of concrete events that flip the verdict, or "Adopt now">
```

## Verdict phrases (literal — copy verbatim)

- `HARD SKIP` — score 0-15
- `SOFT SKIP` — score 16-25
- `DEFERRED — revisit when X` — score 26-35
- `ADOPT candidate (sandbox first)` — score 36-45
- `Strong ADOPT` — score 46-50

## Anti-patterns

- ❌ Bury the verdict at the bottom of the report
- ❌ Use options A/B/C/D ("would you like me to install?")
- ❌ Combine a low score with green "but actually" caveats
- ❌ Omit the trust score (operator can't validate the reasoning)
- ❌ Use emoji rain (e.g. "🚨🔴⛔ HARD SKIP ⛔🔴🚨")

## Worked example — third-party memory plugin (anonymous identifier)

```markdown
**VERDICT: HARD SKIP**

**Trust score: 12/50** (owner 1/10, traction 0/10, maturity 1/10,
license 5/5, activity 5/5, stack 0/10)

**Why**: Scope creep (registers X tool beyond the documented surface)
plus unknown owner identity plus zero community traction plus domain
conflicts with the operator's existing security stance.

**Action**: No install. No persist. Track only if the operator
explicitly wants to track crypto / payment tooling they rejected.

**Revisit**:
- Owner migrates to a known org
- Stars ≥100 AND forks ≥10
- Operator expands their stack to include this domain
```

## Worked example — canonical org / Apache 2.0, platform-flavoured

```markdown
**VERDICT: DEFERRED — adopt only the X pattern**

**Trust score: 43/50** (owner 10/10, traction 10/10, maturity 10/10,
license 5/5, activity 5/5, stack 3/10)

**Why**: Top-tier tech (well-known org, permissive license, large
community, healthy activity) but the operator's stack does not run on
that platform. Patterns are extractable; tools are not directly usable.

**Action**: Cherry-pick one named pattern (e.g. safety tiers,
denylist, dry-run, decision tree, WAF checklist) and adapt it locally.
Skip the platform-specific tools.

**Revisit**: Operator's stack expands to include that platform, OR a
concrete need for that platform emerges.
```

## Worked example — newcomer repo adjacent to a real problem

```markdown
**VERDICT: HARD SKIP**

**Trust score: 8/50** (owner 1/10, traction 0/10, maturity 1/10,
license 0/5, activity 0/5, stack 6/10)

**Why**: Newborn repo, no license, adjacent problem (matches the
operator's domain) but no reported pain from the operator.

**Action**: No install. Track as "evaluated, no adoption, no concrete
pain" if such tracking matters to the operator.

**Revisit**:
- Owner migrates to a known org
- Stars ≥100 AND forks ≥10
- Operator reports the specific pain this would solve
```
