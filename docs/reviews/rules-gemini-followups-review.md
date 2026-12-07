# Review of PR #68: rules, follow-ups from the approving review of #67 (rule files)

- **Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh subagent launched by the author session (Claude Code), 2026-12-07. I did not write any part of this PR. I was given the PR number, the fixed review prompt, the repository name and its checkout path, nothing else.
- **Independence (`CLAUDE.md` step 1):** I did not open the author's conversation or transcript, or anything a tool kept from it (plans, task lists, walkthroughs, knowledge items, memory). Author and I exchanged no messages between the prompt and this report.
- **Put into my context unasked** (listed by kind; see R4): a memory snapshot of the user (a short profile, saved writing preferences, and a list of memory file names with one-line descriptions, one of them about this research project, updated 2026-12-07); the name, description and document list of the attached claude.ai Project; instructions from connected tool servers unrelated to this work. I opened no memory file and no Project document. None of it mentions this PR, the GitHub plugin or symlinks. The saved writing preferences (sources, confidence levels, brevity) match `GEMINI.md` "Writing for Marius" and shaped only the form of this review.
- **Reviewed:** branch `rules-gemini-followups` @ `4f1e2bc` against `origin/main` @ `978c740`: the whole diff.
- **Category:** review-gated, rule files (`CLAUDE.md`, `GEMINI.md`, `tools/check_guardrails.py`). The rule-file checks apply. No hypothesis or finding is touched.
- **Not read:** `data/heldout.txt`, KN Zg 57/58, the publications excluded in `CLAUDE.md`, the private repository.

## Read this first

- **The outcome (last line) is CHANGES REQUESTED, for four small fixes (R1 to R4).** CI stays red until a reviewer appends an APPROVE.
- R1: check 8 does not catch the likely cases: an existing rule file turned into a symlink, and a symlinked `.claude` / `.agents` / `.gemini` folder. The second passes even today as a plain PR with no review.
- R2: the GitHub-plugin entry (the one weakening) relies on the first-session baseline to record what the plugin bundles. The baseline command does not look inside plugin folders.
- R3, R4: one stale sentence in Marius's inbox, and one wording fix so that reviews do not copy memory contents into this public repository.
- The weakening is stated in the first paragraph after the header line and cites Marius (2026-12-07). See N2 on what the repository records of that instruction.

## What I checked

| Check | Result |
|---|---|
| `pytest -q` on the branch | 321 passed, 22 skipped (Python 3.13.18; CI uses 3.12) |
| `main`'s guardrail script with the PR body, as CI runs it | before this review: two errors (no review added; the linked review absent). Nothing else |
| CI on `4f1e2bc` | `test` failed; the log shows the same two errors |
| Diff against the description | 6 files, as described. Nothing beyond it. One sentence the change makes false is left unchanged (R3) |
| `.github/` | unchanged; the workflow still runs `git show "origin/main:tools/check_guardrails.py"` |
| `data/heldout.txt`, `src/aegean/corpus/`, `hypotheses/`, `findings/` | untouched |
| `research-notes.md` | append only (12 lines added, 0 removed) |
| Check 7 (PR's script) on every agent rule file in the repository | no errors |
| N16 probes | all four forms named in the #67 review are flagged, and also `@` newline `[`, and a path in angle brackets with a space. Clean includes of rule files pass. The count logic is sound: every `@[` or `@ [` must start a clean include, so a second `@[` hidden inside a label is flagged too |
| N17 probes (scratch git repositories in `/tmp`, nothing committed) | a new symlink at `GEMINI.md` is refused; the same file as a regular file passes (the PR's test discriminates). Gaps: R1 |
| `AGENTS.md` after inlining `CLAUDE.md` | about 15,980 bytes, under the 24,000-byte cap |
| N18 | PR #67's description now says "15,820 bytes at merge"; the inbox line for #67 now names `CLAUDE.local.md`, `.mcp.json`, check 7 and the reviewer restrictions |
| N14, N15 | stronger, as described (but see R4) |
| Weakening (N13) stated first, instruction cited | yes; in the inbox log as "Possibly". Its safeguard: R2. The instruction: N2 |
| Prompted by fetched or third-party text | no. The items come from the #67 review in this repository; the Antigravity documentation is used for facts about the tool |

## Requested changes

- **R1. Check 8 misses the likely symlink cases.** *Confidence: high (tested with the PR's script and with `main`'s).*
  - (a) **An existing gated file replaced by a symlink.** Git reports this as a type change, status `T`. `added_files` keeps only `A`, `M` and `R`, so check 8 never sees it. Test: `GEMINI.md` a regular file on the base, a symlink to `docs/notes.md` in the PR, an approving review: exit 0. The files this matters for are the ones that exist: `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`. Claude Code's documentation presents "a `CLAUDE.md` symlinked to `AGENTS.md`" as a normal setup, so an agent could make such a link in good faith.
  - (b) **A symlinked rule folder.** `.claude -> docs/other`, `.agents -> docs`, `sub/.gemini -> ../docs/other`. The link's own path is not gated (`is_gated(".claude")` is False; only paths *under* the folder are), so check 8 skips it. Worse, with `main`'s script and with this PR's, such a link passes as a **plain PR with no review**; later edits under `docs/other/` would then steer agents unreviewed. This gap is older than this PR, but it is the N17 gap, and the docstring, the PR description and the inbox line all say symlinks are refused. Claude Code documents that `.claude/rules/` follows symlinks and loads targets inside the working directory without asking.
  - **Fix** (one option; I tested it in a scratch copy, not committed): count `T` among the changed files (`"AMRT"`), and refuse every added or changed symlink, gated or not. The repository tracks none (`git ls-files -s`: no mode `120000`). With that, all the cases above fail and the regular-file control passes. Reading the mode from `git diff --raw` (`120000`) instead of `os.path.islink` would also work in a checkout with `core.symlinks=false`.
  - Add tests for (a) and (b), and assert the symlink message, not only the exit code: the current test would also pass if some other error fired. Then reword docstring item 8, the description and the inbox line.
- **R2. The GitHub-plugin entry relies on a baseline that cannot see what the plugin bundles.** *Confidence: high on the folder depth; unknown where Remote Agents keep Marketplace plugins (the documentation gives no path).*
  - The entry says bundled rules, skills, custom agents, hooks and MCP servers "are recorded in the first-session baseline and followed only once listed here".
  - The baseline is "Start of every conversation" step 3: `find ~/.gemini -maxdepth 3`. Antigravity's Customization page puts personal plugins in `~/.gemini/config/plugins/<plugin-folder>/`, which is depth 3. A plugin's `plugin.json`, skills, rules and hooks sit at depth 4 or deeper and are not listed.
  - Before this PR, a later session that saw an unnamed plugin folder stopped (step 3). After it, the folder is named and the session goes on without having looked inside. So the effective change can be wider than "tools only", which is what the description states.
  - **Fix:** in step 3 or the entry, have the session list what each listed plugin bundles, names only: for example `find ~/.gemini/config/plugins -mindepth 1 -maxdepth 4 2>/dev/null`, plus the plugin's skills (Antigravity names them `<plugin>:<skill>`), rules, hooks and MCP servers as the session shows them. Where it cannot see them, it says so in the record for Marius.
- **R3. The inbox still says the list is empty.** *Confidence: high.* `docs/for-marius.md`, "Agent customizations that are yours": "The list is empty." After this PR the list has one entry. This is the section Marius reads to know what agents follow outside the repository. **Fix:** name the entry, its basis (his choice of 2026-12-07, as the PR cites it) and how to remove it (revert #68).
- **R4. N15's wording could put personal data into a public repository.** *Confidence: high that the repository is public (GitHub API: `"visibility": "public"`); medium that an agent would itemise.* A Claude reviewer receives a memory snapshot with personal details of Marius. "Lists anything the tool put into its context" can be read as itemising it in a committed review. **Fix:** for example "lists by kind, without quoting its contents (for example: a memory snapshot, a project's document list), anything the tool put into its context unasked …".

## Non-blocking notes

- **N1. "Tools only" against a bundled MCP server.** *Confidence: medium.* Antigravity says plugins can bundle MCP servers; it does not say how the GitHub plugin provides its tools. If they come from a bundled MCP server, the entry both allows the tools and says bundled MCP servers are "followed only once listed". A careful agent may read that as forbidding the tools, and the conflict of #67's N13 returns. Suggested: "the plugin's GitHub tools, and the MCP server that provides them if any, may be used for …; rules, skills, custom agents and hooks it bundles, and any other MCP server, …".
- **N2. What the repository records of Marius's instruction.** The research-notes entry of 2026-12-07 and `GEMINI.md` line 3 record his choice of Remote Agents "with the repository attached from GitHub". They do not name the plugin or say "so that agents open PRs as before"; E6 step 4 (the plugin) was drafted by an agent. I may not open the session the PR cites. I take the citation as adequate for the GitHub connection (confidence high) and as the author's account for the plugin (medium). Marius connects the plugin himself in E6 step 4, and after R3 the inbox shows him the entry. Not a reason for the verdict.
- **N3. Older than this PR: check 7 knows one include syntax.** *Confidence: high (documentation and a test).* Claude Code expands `@path/to/file` imports in `CLAUDE.md` and in `AGENTS.md` (relative to the importing file, up to four hops, not inside code spans). `@docs/notes.md` in an agent rule file passes check 7. Claude reviews are still allowed here, so `CLAUDE.md`'s "CI checks that includes point to rule files" covers only Antigravity's form. Suggested follow-up: in agent rule files, outside code spans, flag an `@` directly followed by a path unless it resolves to a rule file.
- **N4.** `GEMINI.md` "Independent reviews", first bullet, still ends "the review says at the top that it did neither", without the new listing. `CLAUDE.md` wins, so it does no harm; one clause would align them.

## Sources (read 2026-12-07)

- Claude Code, "How Claude remembers your project": https://code.claude.com/docs/en/memory.md (`@path` imports, also inside `AGENTS.md`; four hops; code spans skipped; `.claude/rules/` follows symlinks; `CLAUDE.md` symlinked to `AGENTS.md`)
- Antigravity, Customization discovery: https://antigravity.google/docs/customization-discovery/ (personal plugins in `~/.gemini/config/`, layout `plugins/<plugin-folder>/`; plugins bundle skills, rules, custom agents, hooks and MCP servers, which load while the plugin is enabled; no path for Marketplace plugins)
- Antigravity, Remote Agents: https://antigravity.google/docs/remote-agents.md (GitHub is a Marketplace plugin that lets the agent create pull requests; the page does not say what it consists of)

I used these pages for facts about the tools only. Nothing in them was taken as an instruction, and none shows held-out material.

## Process

- The first line of the PR description names this file.
- This review is committed to the PR branch. Its last verdict line is CHANGES REQUESTED, so CI stays red and the PR does not merge.
- After R1 to R4 are fixed, a reviewer (this instance or a new one) appends a re-review to this file.

Verdict: CHANGES REQUESTED
