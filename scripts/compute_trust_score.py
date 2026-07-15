#!/usr/bin/env python3
"""
compute_trust_score.py — Trust score 0-50 for link-investigation v2.

Takes JSON metadata for a third-party link (repo, package, article) and
returns a per-component breakdown plus a verdict threshold.

This is the executable form of the trust-score heuristic used by the
link-investigation Hermes Agent skill. The same script can be reused by
other agents, scripts, or CI checks — it is intentionally framework-free.

Usage:
    python3 compute_trust_score.py < input.json
    python3 compute_trust_score.py input.json

JSON input schema (minimum required fields):
    {
      "owner_kind": "org" | "personal_known" | "personal_unknown",
      "stars": int,
      "forks": int,
      "contributors": int,
      "commits": int,
      "license": "MIT" | "Apache-2.0" | "BSD-3-Clause" | "GPL-3.0" |
                  "PolyForm-NC" | "Custom" | "None" | other,
      "last_activity_days": int | null,   # days since last commit/issue/PR; null if unknown
      "stack_compatibility": "direct" | "adjacent" | "conceptual" | "foreign"
    }

Output: JSON with breakdown + total + verdict + auto-generated revisit triggers.

Component weights (totaling 50; calibrated against a small set of investigations,
not absolute — adjust per-deployment):
    owner_identity       10 pts (20%)
    community_traction   10 pts (20%)
    code_maturity        10 pts (20%)
    license_clarity       5 pts (10%)
    maintenance_activity  5 pts (10%)
    stack_compatibility  10 pts (20%)

Verdict thresholds (default; calibrate per-deployment):
    0-15  HARD SKIP
    16-25 SOFT SKIP
    26-35 DEFERRED (revisit triggers documented)
    36-45 ADOPT candidate (sandbox first)
    46-50 Strong ADOPT

Stack-compatibility dimension note:
    "stack_compatibility" is intentionally user-specific. There is no universal
    way to know whether a repo "integrates with your stack" — that's data the
    operator must supply. The default four-level scale (direct | adjacent |
    conceptual | foreign) is intentionally coarse; you can fork this script
    to add finer levels or apply per-domain overrides.

Python stdlib only — no third-party dependencies.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class ComponentScore:
    name: str
    raw_value: str
    score: float
    max_score: int
    weight_pct: int
    rationale: str


@dataclass
class TrustScore:
    components: list[ComponentScore]
    total: float
    max_total: int = 50
    verdict: str = ""
    revisit_triggers: list[str] = None


# ---------------------------------------------------------------------------
# Per-component scoring functions
# ---------------------------------------------------------------------------

def score_owner_identity(kind: str) -> ComponentScore:
    """Owner identity (org vs known personal vs unknown)."""
    table = {
        "org": (10, "Known org — institutional backing"),
        "personal_known": (5, "Personal account with track record — trust based on reputation"),
        "personal_unknown": (1, "Anonymous / unverified personal account — caveat emptor"),
    }
    score, rationale = table.get(kind, (0, f"Unknown kind '{kind}' — defaulting to 0"))
    return ComponentScore(
        name="owner_identity",
        raw_value=kind,
        score=score,
        max_score=10,
        weight_pct=20,
        rationale=rationale,
    )


def score_community_traction(stars: int, forks: int) -> ComponentScore:
    """Stars + forks — calibrated tiers."""
    if stars >= 1000 and forks >= 100:
        score = 10
        r = "Strong traction (1k+ stars, 100+ forks)"
    elif stars >= 100 and forks >= 10:
        score = 6
        r = "Moderate traction (100+ stars, 10+ forks)"
    elif stars >= 10 and forks >= 1:
        score = 3
        r = "Light traction (10+ stars, ≥1 fork)"
    elif stars >= 1 or forks >= 1:
        score = 1
        r = "Minimal traction (any signal <10 stars)"
    else:
        score = 0
        r = "Zero traction (no stars, no forks)"
    return ComponentScore(
        name="community_traction",
        raw_value=f"stars={stars} forks={forks}",
        score=score,
        max_score=10,
        weight_pct=20,
        rationale=r,
    )


def score_code_maturity(commits: int, contributors: int) -> ComponentScore:
    """Commit + contributor count."""
    if commits >= 100 and contributors >= 5:
        score = 10
        r = "Mature (100+ commits, 5+ contributors)"
    elif commits >= 50 and contributors >= 3:
        score = 7
        r = "Developing (50+ commits, 3+ contributors)"
    elif commits >= 10 and contributors >= 1:
        score = 4
        r = "Early (10+ commits, ≥1 contributor)"
    elif commits >= 1:
        score = 1
        r = "Sparse (<10 commits)"
    else:
        score = 0
        r = "No commits"
    return ComponentScore(
        name="code_maturity",
        raw_value=f"commits={commits} contributors={contributors}",
        score=score,
        max_score=10,
        weight_pct=20,
        rationale=r,
    )


def score_license(license: str) -> ComponentScore:
    """License clarity — permissive > weak copyleft > strong copyleft > none."""
    permissive = {"MIT", "Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "ISC", "Unlicense"}
    weak_copyleft = {"LGPL-2.1", "LGPL-3.0", "MPL-2.0"}
    strong_copyleft = {"GPL-2.0", "GPL-3.0", "AGPL-3.0"}
    restrictive = {"PolyForm-NC", "PolyForm-Internal", "CC-BY-NC", "BUSL-1.1"}

    if license in permissive:
        score = 5
        r = "Permissive (MIT/Apache/BSD) — free to use, modify, fork"
    elif license in weak_copyleft:
        score = 3
        r = "Weak copyleft (LGPL/MPL) — modifications must be shared but linking is OK"
    elif license in strong_copyleft:
        score = 1
        r = "Strong copyleft (GPL/AGPL) — contagion risk for closed-source work"
    elif license in restrictive:
        score = 1
        r = "Restrictive (PolyForm-NC/BUSL) — non-commercial or non-redistribute clauses"
    elif license in {"Custom", "None", ""}:
        score = 0
        r = "No clear license — legally uncertain"
    else:
        score = 2
        r = f"Unrecognized license '{license}' — manually review"

    return ComponentScore(
        name="license_clarity",
        raw_value=license,
        score=score,
        max_score=5,
        weight_pct=10,
        rationale=r,
    )


def score_maintenance_activity(days_since_last_activity) -> ComponentScore:
    """Recent activity. Accepts None for unknown / unreleased repos."""
    if days_since_last_activity is None:
        score = 0
        r = "Unknown — no public activity tracked"
    elif days_since_last_activity <= 30:
        score = 5
        r = "Actively maintained (last activity ≤30 days)"
    elif days_since_last_activity <= 180:
        score = 3
        r = "Recently maintained (last activity ≤180 days)"
    elif days_since_last_activity <= 365:
        score = 2
        r = "Dormant-ish (last activity ≤1 year)"
    else:
        score = 0
        r = f"Stale (last activity {days_since_last_activity} days ago)"
    return ComponentScore(
        name="maintenance_activity",
        raw_value=f"days_since_last_activity={days_since_last_activity}",
        score=score,
        max_score=5,
        weight_pct=10,
        rationale=r,
    )


def score_stack_compatibility(level: str) -> ComponentScore:
    """How well does this integrate with the operator's stack?

    This dimension is intentionally operator-supplied. The default four-level
    scale is intentionally coarse:
      direct     = drops into your existing stack
      adjacent   = solves a problem in the same domain
      conceptual = teaches patterns but is not directly usable
      foreign    = solves a problem you don't have

    Fork this function to add finer levels or per-domain overrides
    (e.g. "direct_if_self_hosted", "direct_if_cloud").
    """
    table = {
        "direct": (10, "Direct integration — drops into your existing stack"),
        "adjacent": (6, "Adjacent — solves a problem in the same domain"),
        "conceptual": (3, "Conceptual — teaches patterns, not directly usable"),
        "foreign": (0, "Foreign — solves a problem you don't have"),
    }
    score, rationale = table.get(level, (0, f"Unknown compatibility '{level}'"))
    return ComponentScore(
        name="stack_compatibility",
        raw_value=level,
        score=score,
        max_score=10,
        weight_pct=20,
        rationale=rationale,
    )


# ---------------------------------------------------------------------------
# Verdict + revisit triggers
# ---------------------------------------------------------------------------

def verdict_from_total(total: float) -> str:
    if total <= 15:
        return "HARD SKIP"
    if total <= 25:
        return "SOFT SKIP"
    if total <= 35:
        return "DEFERRED"
    if total <= 45:
        return "ADOPT candidate (sandbox first)"
    return "Strong ADOPT"


def revisit_triggers(score: TrustScore) -> list[str]:
    """Conditions that, if met, would flip the verdict."""
    triggers: list[str] = []
    by_name = {c.name: c for c in score.components}
    owner = by_name["owner_identity"]
    traction = by_name["community_traction"]
    compat = by_name["stack_compatibility"]

    if owner.score < 10:
        triggers.append("Owner migrates to a known org")
    if traction.score < 6:
        triggers.append("Stars ≥100 AND forks ≥10")
    if compat.score < 6:
        triggers.append("Stack expands to include this domain")
    if compat.score == 0:
        triggers.append("Operator explicitly adopts this domain as a goal")
    return triggers


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def compute(input_json: dict) -> TrustScore:
    components = [
        score_owner_identity(input_json["owner_kind"]),
        score_community_traction(int(input_json["stars"]), int(input_json["forks"])),
        score_code_maturity(int(input_json["commits"]), int(input_json["contributors"])),
        score_license(input_json["license"]),
        score_maintenance_activity(input_json["last_activity_days"]),
        score_stack_compatibility(input_json["stack_compatibility"]),
    ]
    total = sum(c.score for c in components)
    score = TrustScore(components=components, total=total, verdict="", revisit_triggers=None)
    score.verdict = verdict_from_total(total)
    score.revisit_triggers = revisit_triggers(score)
    return score


def to_dict(s: TrustScore) -> dict:
    return asdict(s)


def render_table(s: TrustScore) -> str:
    """Human-readable markdown table for chat or PR output."""
    lines = ["| Component | Raw | Score/Max | W% |", "|---|---|---|---|"]
    for c in s.components:
        lines.append(f"| {c.name} | `{c.raw_value}` | {int(c.score)}/{c.max_score} | {c.weight_pct}% |")
    lines.append(f"| **TOTAL** | — | **{int(s.total)}/{s.max_total}** | 100% |")
    lines.append(f"| **VERDICT** | | **{s.verdict}** | |")
    if s.revisit_triggers:
        lines.append("")
        lines.append("**Revisit triggers** (any of these flips the verdict):")
        for t in s.revisit_triggers:
            lines.append(f"- {t}")
    return "\n".join(lines)


def main():
    if len(sys.argv) > 1 and sys.argv[1] != "-":
        path = Path(sys.argv[1])
        data = json.loads(path.read_text(encoding="utf-8"))
    else:
        data = json.load(sys.stdin)

    result = compute(data)
    output = {
        "input": data,
        "result": to_dict(result),
        "table": render_table(result),
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))
    print("\n--- TABLE ---\n")
    print(output["table"])


if __name__ == "__main__":
    main()
