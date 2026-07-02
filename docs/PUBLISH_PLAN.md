# Publish plan — step-by-step (hand this file to Claude Code)

Goal: publish the `truthful-research-repo/` folder as a public GitHub repository named `truthful-research`, with the packaged skill attached to a v0.7 release.

## Prerequisites (human steps, one-time)
1. A GitHub account you control (your personal account is fine — this is your portfolio piece).
2. Install git and the GitHub CLI (`gh`). On macOS: `brew install git gh`. Then `gh auth login` (choose HTTPS, authenticate via browser).
3. Unzip `truthful-research-repo.zip` somewhere permanent, e.g. `~/Projects/truthful-research`. The folder name becomes the repo — rename it from `truthful-research-repo` to `truthful-research`.

## Steps for Claude Code (run from inside the unzipped folder)

### 1. Sanity pass before anything is public
- Read every file. Confirm nothing contains personal data, machine paths (e.g. `/Users/...` or `/sessions/...`), or session IDs. Fix any found.
- Update `LICENSE` copyright line to the name/handle I want public.
- In `README.md`, check the Provenance section says what I want it to say.
- Run the scripts once to confirm they work on this machine:
  `python3 skill/scripts/verify_quotes.py` (should print usage), same for `score_report.py` and `entailment_check.py`.

### 2. Initialize and commit
```
git init
git add -A
git commit -m "feat: truthful-research v0.7 - verification-first research skill, rubric, and benchmark"
```
Commit as me (check `git config user.name` / `user.email` are set to my GitHub identity).

### 3. Create the repo and push
```
gh repo create truthful-research --public --source=. --push \
  --description "Verification-first research skill for Claude: no quote, no citation. Plus the rubric to grade any research agent."
```

### 4. Package the skill and cut a release
```
cd .. && cp -r truthful-research /tmp/truthful-research-skillpkg
# the .skill file is just a zip of the skill/ directory renamed:
cd truthful-research && python3 -m zipfile -c truthful-research.skill skill/
gh release create v0.7 truthful-research.skill \
  --title "v0.7" \
  --notes "First public release. Two modes (research protocol + auditor), three verification layers (quote existence, independent entailment judging, deterministic scoring), persistent lessons memory, political-topic handling via certainty ladder. See README for benchmark results and their caveats."
```
Note: the `.skill` zip must contain a top-level folder with `SKILL.md` inside it. Verify with `python3 -m zipfile -l truthful-research.skill` — if `skill/SKILL.md` is listed, rename the inner folder: rebuild the zip from a copy of `skill/` renamed to `truthful-research/`.

### 5. Repo polish (10 minutes, disproportionate payoff)
- Add topics: `gh repo edit --add-topic claude,ai-agents,fact-checking,claude-skills,research,verification`
- Pin the benchmark table: it's already in README — confirm it renders correctly on the repo page.
- Enable Issues. Create one open issue per roadmap item from the README (blind re-grading, mirrored-framing bias eval, CrossRef checker, numeric verification, subtler fixtures). Open roadmap issues signal a live project and invite contributors.

### 6. Do NOT do these
- Don't promote it anywhere yet (no HN/Reddit/dev.to posts) — first let 1-2 weeks of my own real usage harden it. Premature promotion of AI-built tools gets torched (we learned this from watching others).
- Don't add stats or claims to the README beyond what benchmarks/ actually contains.
- Don't commit any `lessons.md` or `.truthful-research/` directories (already gitignored).

## After publishing (my checklist, not Claude Code's)
- Use the skill for real research for a couple of weeks; file issues against my own repo when it annoys me. Visible self-issues + fixes = the credibility flywheel.
- Then tackle roadmap item 1 (blind re-grading) before ever posting the benchmark numbers anywhere public.
