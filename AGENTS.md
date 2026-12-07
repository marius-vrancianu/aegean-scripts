# AGENTS.md

The rules for this repository are in [`CLAUDE.md`](CLAUDE.md). They bind every agent, whatever the model; the file keeps its name because hypotheses, code and reviews cite it as `CLAUDE.md`. Read it completely before doing anything.

Agents in Google Antigravity: also read [`GEMINI.md`](GEMINI.md). Where it and `CLAUDE.md` disagree, `CLAUDE.md` wins.

This file is a rule file: changing it is review-gated (`CLAUDE.md` → Merging).

<!-- The next line uses Antigravity's include syntax (an at sign, a label in square brackets, a path in parentheses; antigravity.google/docs/rules): Antigravity inlines CLAUDE.md here, so the rules are in every turn's context. Other tools see a link. An include must point to a rule file inside the repository (CI checks this). -->
@[CLAUDE.md](CLAUDE.md)
