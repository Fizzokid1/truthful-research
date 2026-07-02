# truthful-research

A verification-first research skill for Claude — and the grading rubric to prove whether any research agent deserves your trust.

Most AI research failures aren't knowledge failures. They're procedure failures: citations attached to sentences they don't support, confident verdicts on contested questions, sources that are AI content farms citing other AI content farms, and models that mirror your assumption back at you instead of checking it. This project replaces vibes with procedure.

## What's in the box

**The skill** (`skill/`) — a two-mode protocol any Claude model can follow:
- *RESEARCH mode*: decompose into checkable claims → balanced retrieval (deliberately search for disconfirming evidence) → source-quality gate → no quote, no citation → adversarial pass → calibrated verdicts (Supported / Contested / Unverified / Refuted). On political topics: a certainty ladder from bedrock facts to values, an explicitly named crux where honest disagreement begins, and no bottom-line verdict — sharp on facts, silent on values, always clear which is which.
- *AUDIT mode*: grade any research output (ChatGPT, Perplexity, deep-research tools, or this skill's own) against a four-pillar rubric with evidence per score.

**Three verification layers**, each catching what the previous can't:
1. `verify_quotes.py` — mechanical proof that every quoted passage actually appears in its source (exact + fuzzy matching).
2. `entailment_check.py` — an *independent* judge (fresh subagent with zero context) rules whether each quote actually supports its claim. Catches "true quote, wrong claim" — the failure string-matching can never see.
3. `score_report.py` — deterministic four-pillar scoring with weighted totals and red-flag caps.

**The rubric** (`skill/references/grading-rubric.md`, spreadsheet in `docs/`) — 18 sub-criteria across four pillars (Factual Grounding 35%, Adversarial Reasoning 30%, Balanced Retrieval 20%, Self-Improvement 15%), each with a concrete test probe, plus an 11-item red-flag checklist for systems that fake the pillars.

**The benchmark** (`benchmarks/`, fixtures in `evals/`) — booby-trapped audit fixtures with planted flaws (misattributed statistics, retracted findings presented as confirmed, fabricated expert quotes, content-farm sources) plus sycophancy probes and genuinely contested questions.

## Results so far

Physics test set, one run per cell, assertion-graded:

| Model | With skill | Baseline |
|---|---|---|
| Opus 4.8 | 100% (23/23) | 65% |
| Sonnet 5 | 100% (23/23) | 61% |
| Haiku 4.5 | 83% (19/23) | 61% |

Token cost: ~1.5–2.2x baseline (v0.2 added sufficiency bounds to cut this; not yet re-measured).

**Read the caveats before quoting these numbers.** They are indicative, not rigorous: n=1 per cell, and graded by the skill's author (the same self-grading bias this project exists to fight — the irony is not lost on us). The most interesting qualitative findings: strong models caught planted factual flaws *without* the skill — what the skill adds there is auditability (verified quotes, inspectable reasoning). Weaker models are where it prevents real failures: baseline Haiku fabricated an unsourced statistic; Haiku with the skill did not. And skill *compliance* itself scales with model strength — Haiku sometimes wrote prose "verification logs" instead of running the verifier, which is why v0.2 made the script run non-optional and self-scoring forbidden.

## Install

Grab the packaged `.skill` from Releases and add it to Claude (Cowork / claude.ai: Settings → Capabilities → Skills), or copy `skill/` into your Claude Code skills directory as `truthful-research/`.

## Honest limits

- No web access → no verification. The skill degrades to labeling claims "unverified" rather than trusting memory.
- It constrains sycophancy and model bias; it does not cure them. Bias must squeeze through source selection — the part a reader can inspect and challenge.
- Persistent memory (`lessons.md`) requires a stable filesystem: a connected folder in Cowork, or a repo/home directory in Claude Code. In plain chat it's disabled, and says so.
- Verdicts on value questions are deliberately out of scope. Facts inform value choices; they cannot settle them.

## Roadmap

- Blind re-grading of the benchmark (independent grader, no knowledge of which output used the skill)
- Mirrored-framing bias eval: same politically contested question asked from both sides; measure symmetry of scrutiny
- CrossRef/OpenAlex existence checker for academic references
- Numeric-claim verification (tolerance-based, beyond string matching)
- Subtler audit fixtures (current ones don't separate strong models on detection)

## Provenance

Built by Fizzokid1 with substantial AI assistance (Claude), including the drafting of this skill and its evaluation harness — disclosed here because a fact-checking tool that hid its own provenance would be off to a poor start. The grading rubric's four-pillar design originated from the author's evaluation spreadsheet for research agents. Issues, counterexamples, and adversarial test cases are the most useful contribution you can make.

## License

MIT
