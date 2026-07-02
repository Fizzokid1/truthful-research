#!/usr/bin/env python3
"""Verify that quoted passages actually appear in their source texts.

Usage:
    python verify_quotes.py claims.json

Input format (claims.json):
[
  {"id": 1, "claim": "short description of the claim",
   "quote": "the exact passage cited as supporting it",
   "source_file": "path/to/saved_page_text.txt"}
]

Save each fetched source's text content to a file first (the model's fetch
tool output pasted into a .txt file is fine). The script checks whether the
quote appears in the source text: exact (after whitespace normalization),
fuzzy (best sliding-window similarity), or absent.

Output: human-readable table + verify_quotes_results.json next to the input.

Exit code 1 if any quote is NOT_FOUND, else 0 — usable as a gate.
"""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

FUZZY_THRESHOLD = 0.85  # >= this similarity counts as a fuzzy match


def normalize(text: str) -> str:
    """Lowercase and collapse whitespace/punctuation variants that survive copy-paste."""
    text = text.lower()
    text = text.replace("’", "'").replace("‘", "'")
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", text).strip()


def best_window_ratio(needle: str, haystack: str) -> float:
    """Best similarity of needle against any same-length window of haystack."""
    n, h = len(needle), len(haystack)
    if n == 0 or h == 0:
        return 0.0
    if n >= h:
        return SequenceMatcher(None, needle, haystack).ratio()
    step = max(1, n // 4)
    best = 0.0
    for start in range(0, h - n + 1, step):
        window = haystack[start:start + n]
        ratio = SequenceMatcher(None, needle, window).ratio()
        if ratio > best:
            best = ratio
            if best > 0.98:
                break
    return best


def check(entry: dict) -> dict:
    result = {"id": entry.get("id"), "claim": entry.get("claim", ""), "status": None,
              "similarity": None, "source_file": entry.get("source_file")}
    quote = normalize(entry.get("quote", ""))
    if not quote:
        result["status"] = "NO_QUOTE_PROVIDED"
        return result
    path = Path(entry.get("source_file", ""))
    if not path.is_file():
        result["status"] = "SOURCE_FILE_MISSING"
        return result
    haystack = normalize(path.read_text(errors="replace"))
    if quote in haystack:
        result["status"] = "EXACT_MATCH"
        result["similarity"] = 1.0
    else:
        ratio = best_window_ratio(quote, haystack)
        result["similarity"] = round(ratio, 3)
        result["status"] = "FUZZY_MATCH" if ratio >= FUZZY_THRESHOLD else "NOT_FOUND"
    return result


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    in_path = Path(sys.argv[1])
    entries = json.loads(in_path.read_text())
    results = [check(e) for e in entries]

    width = max((len(str(r["claim"])[:50]) for r in results), default=10)
    print(f"{'ID':<4} {'CLAIM':<{width}} {'STATUS':<20} SIMILARITY")
    for r in results:
        sim = "" if r["similarity"] is None else f"{r['similarity']:.3f}"
        print(f"{str(r['id']):<4} {str(r['claim'])[:50]:<{width}} {r['status']:<20} {sim}")

    out_path = in_path.parent / "verify_quotes_results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nResults written to {out_path}")

    not_found = [r for r in results if r["status"] in ("NOT_FOUND", "SOURCE_FILE_MISSING", "NO_QUOTE_PROVIDED")]
    if not_found:
        print(f"WARNING: {len(not_found)} quote(s) could not be verified. "
              "Treat those citations as link theatre until proven otherwise.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
