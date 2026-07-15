# Trust Score Table Template

Use this template to render the trust score output of
`scripts/compute_trust_score.py` into chat or a PR comment.

The script outputs Markdown like:

```
| Component | Raw | Score/Max | W% |
|---|---|---|---|
| owner_identity | `personal_unknown` | 1/10 | 20% |
| community_traction | `stars=0 forks=0` | 0/10 | 20% |
| code_maturity | `commits=1 contributors=1` | 1/10 | 20% |
| license_clarity | `MIT` | 5/5 | 10% |
| maintenance_activity | `days_since_last_activity=0` | 5/5 | 10% |
| stack_compatibility | `foreign` | 0/10 | 20% |
| **TOTAL** | — | **12/50** | 100% |
| **VERDICT** | — | **HARD SKIP** | |
```

Replace the placeholders with the actual values.

## Placeholders

- `{{owner_kind}}` — one of `org | personal_known | personal_unknown`
- `{{stars}}` / `{{forks}}` / `{{commits}}` / `{{contributors}}` —
  integers
- `{{license}}` — SPDX identifier (e.g. `MIT`, `Apache-2.0`, `None`)
- `{{last_activity_days}}` — integer or `null`
- `{{stack_compatibility}}` — one of `direct | adjacent | conceptual | foreign`
- `{{total}}` — integer 0-50
- `{{verdict}}` — one of `HARD SKIP | SOFT SKIP | DEFERRED | ADOPT candidate (sandbox first) | Strong ADOPT`

## Verdict thresholds (default)

| Score range | Verdict | What to do |
|---|---|---|
| 0-15 | HARD SKIP | Don't install. Don't even consider. |
| 16-25 | SOFT SKIP | One component would flip the verdict. Document why. |
| 26-35 | DEFERRED | Revisit triggers documented. Do nothing today. |
| 36-45 | ADOPT candidate (sandbox first) | Install in isolated env, validate, then promote. |
| 46-50 | Strong ADOPT | Install directly. |

These thresholds are intentionally conservative defaults. Different
operators may want different bands (e.g. a security-sensitive operator
might raise the ADOPT bar to 48+). Edit the script before relying on
its verdicts for your environment.

## Revisit triggers block

If the score is below 36, ALWAYS include a "Revisit triggers" section
listing concrete events that would flip the verdict. Example:

```
**Revisit triggers** (any of these flips the verdict):
- Owner migrates to a known org
- Stars ≥100 AND forks ≥10
- Operator's stack expands to include this domain
```

The script outputs these automatically — copy / paste them.
