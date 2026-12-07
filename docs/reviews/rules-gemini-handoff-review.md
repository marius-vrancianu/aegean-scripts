# Review of PR #67: rules, handoff to Gemini in Antigravity (rule files)

- **Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh subagent launched by the author session. I did not write any part of this PR. I was given the PR number, the fixed review prompt, the repository name and its checkout path, nothing else. I did not read the author's conversation.
- **Date:** 2026-12-07
- **Reviewed:** branch `rules-gemini-handoff` @ `c74a678`, against `origin/main` @ `68d315c`.
- **Category:** review-gated, rule files (`CLAUDE.md`, `tools/check_guardrails.py`, new `AGENTS.md` and `GEMINI.md`). The rule-file checks apply. No hypothesis or finding is touched.

## Read this first

- **The outcome (last line) is CHANGES REQUESTED, for two small fixes (R1, R2).** CI stays red until a reviewer appends an APPROVE.
- The weakening (any model may review) is stated first and attributed to Marius. I could not verify the instruction from the repository (N1). That is not a reason for the verdict.
- R1 is not a weakening against `main`. It is a gap in what this PR sets out to do: put the places Antigravity loads instructions from under the review gate. The documentation the PR cites names more places than the PR gates.

## What I checked

| Check | Result |
|---|---|
| `pytest -q` on the branch | 318 passed, 22 skipped (Python 3.13.18) |
| `main`'s guardrail script on this branch, with the PR body (as CI runs it) | 2 errors: the linked review is not in the PR; no review added. Nothing else |
| CI on `c74a678` | `test` failed (same cause) |
| The PR's new test against `main`'s script | fails on `AGENTS.md`: the test is not vacuous |
| `.github/` | unchanged; the workflow still runs `git show "origin/main:tools/check_guardrails.py"`, and `test_ci_runs_the_guardrail_script_from_main` passes |
| `data/heldout.txt`, `src/aegean/corpus/`, `hypotheses/`, `findings/` | untouched |
| `research-notes.md` | append only (19 lines added, 0 removed) |
| `AGENTS.md` after inlining `CLAUDE.md` | 14,434 bytes, under the 24,000-byte cap |
| Diff matches the description | yes, except that the list of Antigravity paths is incomplete (R1) |
| Weakening stated first, instruction cited | yes, in the paragraph after the required header; also in the inbox log as "Possibly" |
| Prompted by fetched or third-party text | no sign of it. The Antigravity documentation is used for facts about the tool. The only rule changes taken from it add gated paths, which is stronger |
| Antigravity facts against the documentation (read 2026-12-07, sources below) | Match: subagents start without the parent's history; workspace `inherit`; `.agents/environment.json`; 24,000-byte cap measured after `@[label](path)` inlining; AI Pro or Ultra on a personal account; private repositories of one project share an owner; Turbo is the default preset. Mismatches: R1 (c), N4 |

I probed the PR's `is_gated` and `review_gate` with paths Antigravity documents:

| Path | Gated by this PR |
|---|---|
| `AGENTS.md`, `GEMINI.md`, `.agents/hooks.json`, `.agents/mcp_config.json`, `.agent/rules/x.md` | yes |
| `_agents/rules/x.md`, `_agents/hooks.json`, `_agent/rules/x.md` | **no** |
| `.gemini/config.json` | **no** |
| `people/antigravity/.agents/rules/x.md` | **no** |
| `src/AGENTS.md`, `docs/GEMINI.md` | no (N3) |

## Changes requested

### R1. The gate leaves out places Antigravity loads instructions from

*Confidence: high that the documentation says this (quoted below). Medium that Remote Agents honour every one of these paths at run time: the Remote Agents page names only `AGENTS.md`, `GEMINI.md`, `.agents/skills` and `~/.gemini`. Gating a path costs nothing whichever is true.*

**(a) In this repository (CI can gate them):**
- `_agents/` and `_agent/`. The customization page says: "Antigravity also recognizes folders named `.agent/`, `_agents/`, and `_agent/`." They hold what `.agents/` holds: rules, skills, custom agents, plugins, `hooks.json`, `mcp_config.json`.
- `.gemini/` at the repository root. A `.gemini/config.json` with `personal_customization_dir` makes Antigravity read `<that folder>/.agents/`, which "takes priority over the project's own `.agents/` folder" for skills and custom agents. The target folder (for example `people/<user>/.agents/`) is not gated either.

Requested: add `_agents/`, `_agent/` and `.gemini/` to the rule files in `CLAUDE.md` and in `RULE_PREFIXES`, with tests. Better still, gate any path that has a component `.agents`, `.agent`, `_agents` or `_agent`. That also covers the personal folder and N3.

**(b) Outside this repository (CI cannot gate them; a rule and a check can):**
- `~/.gemini/` in the remote sandbox is **persistent**. The Remote Agents page: files "in your persistent `~/.gemini` directory load automatically into every remote conversation". The customization page lists what it may hold: `AGENTS.md`, `GEMINI.md`, `config/rules/`, `config/agents/`, `hooks.json`, `mcp_config.json`. An agent in Turbo mode that writes there changes the instructions of every later conversation, with no PR and no review.
- The private repository. "`AGENTS.md` and `GEMINI.md` files in attached repositories" load, and so do repository `.agents/skills`. Under E6 `aegean-scripts-private` is attached to every conversation, and nothing there passes this repository's gate. I did not inspect it; listing its root was refused in this session.

Requested: a rule that agents never create or change rules, skills, custom agents, hooks or MCP configuration outside this repository (`~/.gemini/`, the private repository); Marius's own Customizations stay his. Also a step in GEMINI.md's "Start of every conversation": list those locations, and if anything is there that this repository does not account for, stop and record it in `docs/for-marius.md`. The first-session check should record what it found.

**(c) Correct two sentences:**
- GEMINI.md: "nothing outside the repositories survives between conversations". The page it cites says `~/.gemini` persists, and so do uploads: "Uploaded files persist across conversations in the project" (`/home/antigravity/upload`). This matters for blinding as well: a file uploaded once is present in every later conversation.
- CLAUDE.md and the script's docstring call `.agents/` and `.agent/` the folders "where Antigravity loads rules, workflows, custom agents, skills and environment setup from". After (a), the list should match.

**Why this blocks.** Since 2026-11-12 the review gate is the only thing between a change of agent instructions and every later session (research-notes 2026-11-12). This PR moves work to an environment where commands run without approval by default and every green PR auto-merges. As written, a plain PR that adds `_agents/hooks.json` or `_agents/rules/x.md` merges on green CI without review, and so would a write to `~/.gemini/` without any PR. The PR's own description presents the four gated paths as the places Antigravity loads from. The fix is a few lines.

### R2. GEMINI.md contradicts CLAUDE.md on tags

*Confidence: high (read).* GEMINI.md: "never delete a branch or tag you did not create". Read alone, that allows deleting a tag the agent created. CLAUDE.md: "A tag is never moved or deleted." CLAUDE.md wins under the precedence clause, and the ruleset blocks `corpus-*` and `predictions-*`, so the harm is small. But a rule file should not contradict the rules. Suggested: "never move or delete a tag; never delete a branch you did not create".

## Non-blocking notes

- **N1. The weakening.** "Any model may review" is stated in the first paragraph after the header, cited to Marius (2026-12-07), and logged as "Possibly" in the inbox, so he can revert it. The only record of the instruction is text written by the author session. I could not verify it, and reading the author's conversation would breach the independence condition. Two further points:
  - "Any model" includes lower tiers. Antigravity subagents take `model: inherit | flash | pro`. GEMINI.md only says "Prefer the strongest model". Suggested: "use the strongest available tier, never `flash`, for reviews". That is a strengthening and needs only a review.
  - The change also has an upside. Research-notes 2026-11-12 named "a shared blind spot between author and reviewer" as the weak point of agent review. A reviewer of a different model makes that blind spot less likely.
- **N2. Includes and manifests make other files into rules.** `@[label](path)` inlines any file into a rule file. `.agents/rules.json` can register rules "stored outside `.agents/rules/`". Adding such a line is gated, but later edits to the target are not, unless the target is itself on the list. Today the only include is `CLAUDE.md`, which is gated. Suggested: one sentence in `CLAUDE.md` ("a file that a rule file includes or registers is a rule file"), or have the script read `@[...](...)` targets from the gated files.
- **N3. Subfolder rule files.** Antigravity checks "each workspace folder and its parent folders, up to the repository root". If a conversation's workspace is a subfolder, `src/AGENTS.md` loads. Gating `AGENTS.md` and `GEMINI.md` by file name at any depth is cheap (can go with R1).
- **N4. E6 steps against the documentation.**
  - Step 2: the documentation puts the instance switcher "below **Settings**", not above it.
  - Step 5 gives the App's path. On the web, where Marius works, it is Settings → Permissions.
  - Step 4 says the GitHub plugin "lets the agent open pull requests and enable auto-merge". The documentation mentions pull requests, not auto-merge, and the research-notes entry lists auto-merge as untested.
  - Step 5 presents Turbo as a matter of convenience only. In Claude Code a web fetch needed his approval in the session (E2: "The fetch needs an approval in the session"), which was one of the barriers against opening pages that show held-out material. Under Turbo that barrier may be gone, and only GEMINI.md's text rule remains. He should choose knowing that.
- **N5. Held-out texts are now in every sandbox.** With both repositories attached to the project, Younger's files ("They contain the texts of held-out documents", `data/raw/younger/README.md`) are mounted in every conversation, not only when a corpus rebuild needs them. GEMINI.md's "never open, print, search or summarise" is the right rule. A workspace-wide search (a `grep -r` from a parent folder, or any codebase search tool that covers all attached repositories) could still surface them. Suggested for the first-session check: record where the private repository is mounted and whether the agent's search tools cover it, and keep searches inside this repository's folder.
- **N6. "Every cited outcome A".** This is correct under the term defined in `docs/benchmark.md`: the less favourable run of each method × lexicon. A reader new to the project may still read "14 registered pairs … every cited outcome A" as 14 runs with outcome A. H-A5-02 is B (Test 1 only). `research-notes.md` is append-only, so any clarification has to go in before the merge, for example "(13 runs A; H-A5-02 B on Test 1 only)".
- **N7. PR template.** GEMINI.md requires an `**Agent:**` line in every PR description, and the template under `.github/` has none. Adding it is a later review-gated PR, which is right to keep separate from this one.

## Sources (Antigravity documentation, read 2026-12-07)

- Rules: https://antigravity.google/docs/rules.md (locations, legacy `.agent/`, 24,000-byte cap after inlining, `rules.json` entries outside `.agents/rules/`)
- Customization discovery: https://antigravity.google/docs/customization-discovery/ (`_agents/`, `_agent/`; `.gemini/config.json` and `personal_customization_dir`; precedence; subfolder search)
- Remote Agents: https://antigravity.google/docs/remote-agents.md (persistent `~/.gemini`; rule files in attached repositories; uploads persist; `.agents/environment.json`; plans; Turbo default; web interface)
- Subagents: https://antigravity.google/docs/subagents.md (no inheritance of the parent's history; workspace `inherit`/`branch`/`share`; `model` tiers)

## Assessment

The handoff does what the PR says for `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` and the guardrail script. The only weakening is stated first and attributed to Marius. CI still runs the guardrail script from `main`, the held-out lock is untouched, and the new test fails on the old script. Its stated purpose, gating where Antigravity loads instructions from, is incomplete against the documentation it cites: two folder names and the `.gemini/` switch in the repository, and the persistent `~/.gemini/` and the private repository outside it. Fix R1 and R2. The notes can be taken up here or later.

Verdict: CHANGES REQUESTED
