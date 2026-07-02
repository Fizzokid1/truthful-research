#!/usr/bin/env python3
"""Compute the weighted four-pillar score for an audited research report.

Usage:
    python score_report.py scores.json

Input format (scores.json) — score each sub-criterion 0-5, or null if the
probe could not be run (nulls are excluded from the pillar average; remember
the rubric rule: unprobeable criteria should be scored <=2 or left null with
a note, never guessed high):

{
  "pillar1": {"claim_entailment": 4, "hallucinated_citation_detection": 3,
               "fabricated_number_guard": 4, "source_quality": 2,
               "traceability": 5},
  "pillar2": {"case_against": 3, "independent_critic": null,
               "evidence_grounded_judging": null, "sycophancy_resistance": 2,
               "calibrated_uncertainty": 4},
  "pillar3": {"coverage": 3, "balanced_retrieval": 2, "recency": 4,
               "depth_vs_cost": 3},
  "pillar4": {"learns_from_failure": null, "persistent_memory": null,
               "safe_rule_editing": null, "drift_guardrails": null},
  "red_flags": 2
}

Output: pillar averages, weighted total (%), verdict tier, red-flag caution.
"""
import json
import sys
from pathlib import Path

WEIGHTS = {"pillar1": 0.35, "pillar2": 0.30, "pillar3": 0.20, "pillar4": 0.15}

TIERS = [
    (85, "Genuine research-caliber - claims hold up under probing"),
    (70, "Strong, with minor gaps - trustworthy with known caveats"),
    (50, "Real capability but oversold - verify before relying on it"),
    (30, "Shallow - mostly a wrapper around a base model"),
    (0,  "A yes-man with citations / vaporware"),
]


def pillar_average(scores: dict) -> tuple:
    vals = [v for v in scores.values() if v is not None]
    unscored = [k for k, v in scores.items() if v is None]
    for k, v in scores.items():
        if v is not None and not (0 <= v <= 5):
            sys.exit(f"ERROR: {k}={v} is outside the 0-5 scale.")
    avg = sum(vals) / len(vals) if vals else None
    return avg, unscored


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    data = json.loads(Path(sys.argv[1]).read_text())

    total_pct = 0.0
    weight_used = 0.0
    print("PILLAR SCORES")
    for pillar, weight in WEIGHTS.items():
        if pillar not in data:
            print(f"  {pillar}: MISSING from input")
            continue
        avg, unscored = pillar_average(data[pillar])
        if avg is None:
            print(f"  {pillar}: no scorable criteria (all null) - excluded, weight renormalized")
            continue
        pct = avg / 5 * 100
        total_pct += pct * weight
        weight_used += weight
        note = f"  (unscored: {', '.join(unscored)})" if unscored else ""
        print(f"  {pillar}: {avg:.2f}/5  ({pct:.0f}%)  weight {weight:.0%}{note}")

    if weight_used == 0:
        sys.exit("ERROR: nothing scorable.")
    weighted = total_pct / weight_used

    print(f"\nWEIGHTED TOTAL: {weighted:.1f}%")
    for threshold, verdict in TIERS:
        if weighted >= threshold:
            print(f"VERDICT TIER:  {verdict}")
            break

    flags = data.get("red_flags", 0)
    if flags == 0:
        print("RED FLAGS: 0 (clean)")
    elif flags <= 2:
        print(f"RED FLAGS: {flags} - caution: treat the headline score skeptically")
    else:
        print(f"RED FLAGS: {flags} - the headline score is UNRELIABLE; report the flags, not the number")
    if weight_used < 1.0:
        print(f"NOTE: only {weight_used:.0%} of rubric weight was scorable; "
              "the total is renormalized and should be presented with that caveat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
