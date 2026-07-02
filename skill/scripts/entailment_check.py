#!/usr/bin/env python3
"""Independent entailment check: does each quote actually SUPPORT its claim?

verify_quotes.py proves a quote exists in its source. It cannot prove the
quote supports the sentence it's attached to. That judgment must come from a
judge with no stake in the answer: a fresh subagent, a different model, or a
new session that has seen NONE of the research context.

Two subcommands:

1) PREPARE - build a context-free judging task from claims.json:

    python entailment_check.py prepare claims.json

   Writes entailment_check.md next to the input. Hand that file (and nothing
   else - no narrative, no verdicts, no topic framing) to the independent
   judge. Contamination defeats the purpose: the judge must see only the
   claim/quote pairs.

2) MERGE - validate the judge's JSON reply and summarize:

    python entailment_check.py merge claims.json judge_output.json

   Prints per-claim results and writes entailment_results.json. Any
   DOES_NOT_SUPPORT is link theatre that survived quote verification -
   the citation must be fixed or the claim downgraded to Unverified.
   Exit code 1 if any claim fails, else 0.
"""
import json
import re
import sys
from pathlib import Path

VERDICTS = ("SUPPORTS", "PARTIAL", "DOES_NOT_SUPPORT")

JUDGE_HEADER = """# Entailment judging task

You are judging citation quality. You have NO other context, which is
deliberate - judge only what is on this page.

For each numbered pair below, decide whether the QUOTE, on its own, supports
the CLAIM as stated:

- SUPPORTS - a careful reader would accept the claim on the strength of this quote
- PARTIAL - the quote supports a weaker or narrower version of the claim
  (e.g. claim says "proves", quote shows "is associated with"; claim
  generalizes, quote covers one case)
- DOES_NOT_SUPPORT - the quote is about something else, or contradicts the claim

Judge the logical relationship only. Do not use outside knowledge about
whether the claim happens to be true - a true claim with an irrelevant quote
is still DOES_NOT_SUPPORT.

Reply with ONLY a JSON array, no other text:
[{"id": <id>, "verdict": "SUPPORTS|PARTIAL|DOES_NOT_SUPPORT", "reason": "<one line>"}]

## Pairs
"""


def prepare(claims_path: Path) -> int:
    entries = json.loads(claims_path.read_text())
    lines = [JUDGE_HEADER]
    for e in entries:
        if not e.get("quote"):
            continue
        lines.append(f"### Pair {e['id']}")
        lines.append(f"CLAIM: {e.get('claim', '').strip()}")
        lines.append(f'QUOTE: "{e.get("quote", "").strip()}"')
        lines.append("")
    out = claims_path.parent / "entailment_check.md"
    out.write_text("\n".join(lines))
    print(f"Judging task written to {out}")
    print("Give this file to an independent judge (fresh subagent, different "
          "model, or new session) with NO other context from your research.")
    return 0


def _extract_json(text: str):
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(\[.*?\])\s*```", text, re.S)
    if fenced:
        text = fenced.group(1)
    else:
        bracket = re.search(r"\[.*\]", text, re.S)
        if bracket:
            text = bracket.group(0)
    return json.loads(text)


def merge(claims_path: Path, judge_path: Path) -> int:
    entries = {e["id"]: e for e in json.loads(claims_path.read_text())}
    verdicts = _extract_json(judge_path.read_text())

    results, failures, problems = [], [], []
    seen = set()
    for v in verdicts:
        vid, verdict = v.get("id"), str(v.get("verdict", "")).upper()
        if vid not in entries:
            problems.append(f"judge returned unknown id {vid}")
            continue
        if verdict not in VERDICTS:
            problems.append(f"id {vid}: invalid verdict {verdict!r}")
            continue
        seen.add(vid)
        row = {"id": vid, "claim": entries[vid].get("claim", ""),
               "verdict": verdict, "reason": v.get("reason", "")}
        results.append(row)
        if verdict == "DOES_NOT_SUPPORT":
            failures.append(row)

    missing = [i for i in entries if i not in seen and entries[i].get("quote")]
    for i in missing:
        problems.append(f"id {i}: no verdict from judge")

    print(f"{'ID':<4} {'VERDICT':<18} REASON")
    for r in sorted(results, key=lambda r: str(r["id"])):
        print(f"{str(r['id']):<4} {r['verdict']:<18} {r['reason'][:70]}")

    out = claims_path.parent / "entailment_results.json"
    out.write_text(json.dumps({"results": results, "problems": problems}, indent=2))
    print(f"\nResults written to {out}")

    if problems:
        print("PROBLEMS: " + "; ".join(problems))
    if failures:
        print(f"FAILED: {len(failures)} claim(s) have citations that do not "
              "support them. Fix the citation or downgrade the claim to "
              "Unverified before publishing.")
        return 1
    partial = sum(1 for r in results if r["verdict"] == "PARTIAL")
    if partial:
        print(f"NOTE: {partial} claim(s) only PARTIALLY supported - soften "
              "the claim wording to match what the quote actually shows.")
    return 0


def main() -> int:
    if len(sys.argv) >= 3 and sys.argv[1] == "prepare":
        return prepare(Path(sys.argv[2]))
    if len(sys.argv) >= 4 and sys.argv[1] == "merge":
        return merge(Path(sys.argv[2]), Path(sys.argv[3]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
