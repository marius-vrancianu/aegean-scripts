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

---

# Re-review 1 of PR #68

- **Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh subagent launched by the author session (Claude Code), 2026-12-07. I wrote no part of this PR and not the first review above. I was given the PR number, the fixed review prompt, the repository name and its checkout path, nothing else.
- **Independence (`CLAUDE.md` step 1):** I did not open the author's conversation or transcript, or anything a tool kept from it (plans, task lists, walkthroughs, knowledge items, memory). Author and I exchanged no messages between the prompt and this report.
- **Put into my context unasked** (by kind, not quoted): a memory snapshot of the user (a short profile, saved writing preferences, and a list of memory file names with one-line descriptions, some about this research project); the name, description and document and file list of an attached claude.ai Project; instructions from connected tool servers and a list of available skills, unrelated to this work; a reminder of the commit attribution lines (used for this commit). I opened no memory file and no Project document. None of it mentions this PR, the GitHub plugin, symlinks or imports. The saved writing preferences (sources, confidence levels, brevity) agree with `CLAUDE.md` rule 6 and shaped only the form of this review.
- **Reviewed:** branch `rules-gemini-followups` @ `cd5238e` against `origin/main` @ `978c740`: the whole diff, and in detail the author's fix commit `cd5238e` (after the first review, `4907c08`).
- **Category:** review-gated, rule files. The rule-file checks apply. No hypothesis or finding is touched.
- **Not read:** `data/heldout.txt`, KN Zg 57/58, the publications excluded in `CLAUDE.md`, the private repository.

## Read this first (re-review 1)

- **The outcome (last line) is CHANGES REQUESTED, for one small fix (R5).** R1 to R4 are fixed; I verified each.
- R5: the new import check (from N3) misses both import forms that Claude Code's own documentation shows: a path without `.` or `/` (`@README`) and a path with backslash-escaped spaces. `CLAUDE.md`, the docstring, the description and the inbox say imports are checked. Widen the regex (tested option below) or narrow the wording.
- The one weakening (the GitHub-plugin entry) is stated first and cites Marius; I accept the basis. Nothing else is weaker.
- Five non-blocking notes (N5 to N9).

## What I checked (re-review 1)

| Check | Result |
|---|---|
| `pytest -q` on the branch | 324 passed, 22 skipped, on Python 3.13.18 and on 3.12.3 (CI's version). CI's own pytest step has not run on this branch, because the guardrail step fails first |
| CI on `cd5238e` | `test` failed; the log shows one error only: this file's last verdict is CHANGES REQUESTED |
| Author's fix commit | 6 files, matching the "Changes after the first review" list. The review file is untouched by the author (`git diff 4907c08 cd5238e -- docs/reviews/` is empty) |
| `.github/` | unchanged; the workflow still runs `git show "origin/main:tools/check_guardrails.py"` |
| `data/heldout.txt`, `src/`, `hypotheses/`, `findings/` | untouched |
| `research-notes.md` | append only against `main` (13 lines added, 0 removed) |
| Symlinks and gitlinks tracked | none (`git ls-files -s`: no mode `120000` or `160000`) |
| Check 7 (PR's script) on `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` | no errors |
| `AGENTS.md` with `CLAUDE.md` inlined | about 16,140 bytes, under the 24,000-byte cap |
| First review's report in the PR | present in the PR conversation (comment of 2026-12-07 18:24 UTC). I can confirm it is there, not that it is unedited |
| Prompted by fetched or third-party text | no. The items come from the reviews in this repository |

## The first review's requests

| Item | Result |
|---|---|
| R1 | **Fixed.** Probes in scratch git repositories under `/tmp` (nothing committed), the PR's script against `main`'s: a rule file replaced by a link (status `T`): refused (test in the PR). `.claude -> docs/other` as a plain PR: refused; `main` passes it (test in the PR). `sub/.gemini -> ../docs/other`: refused; `main` passes it. `docs/x.md -> ../CLAUDE.md`: refused; `main` passes it. A renamed existing link: refused. A pre-registered hypothesis replaced by a link: refused twice (immutability `T` and check 8); `main` gives neither error. A clone with `core.symlinks=false`: still refused (the mode is read from git). Regular-file control: passes. The tests assert the message |
| R2 | **Fixed.** Step 3 lists `~/.gemini/config/plugins` to depth 4 and asks for each plugin's skills, rules, hooks and MCP servers as the session shows them, and for a note where it cannot see them. The entry says bundled items are followed only once listed; a later session that finds an unlisted bundled skill stops (step 3), which errs on the cautious side |
| R3 | **Fixed.** The inbox names the entry, its basis and how to remove it (see N7) |
| R4 | **Fixed.** `CLAUDE.md` step 1: "lists by kind, without quoting its contents (the repository is public)"; `GEMINI.md` aligned |
| N1, N4 | Taken up as suggested |
| N3 | Taken up in part: R5 |

## Weakening (re-review 1)

- Stated in the first paragraph after the header line; cites Marius, 2026-12-07. What the repository records: the `research-notes.md` 2026-12-07 "Decisions" bullet (Remote Agents, "with the repository attached from GitHub"), `GEMINI.md` line 3, and E6 step 4 (drafted by an agent), in which Marius connects the plugin himself. I may not open the session the PR cites. I accept the citation: confidence high for the GitHub connection, medium for the plugin itself (as N2 above).
- The scope is narrow: the plugin's GitHub tools, and the MCP server behind them, for the GitHub actions `CLAUDE.md` allows; bundled rules, skills, agents, hooks and other MCP servers still need listing. The inbox log marks it "Possibly".
- No other weakening. Checks 7 and 8 and the `T` status only add errors; the `CLAUDE.md` and `GEMINI.md` changes add duties.

## Requested change (re-review 1)

- **R5. The import check misses Claude Code's documented import forms.** *Confidence: high (documentation quoted; tested with the PR's `include_errors`).*
  - Claude Code's memory page: "See @README for project overview and @package.json for available npm commands", and "To import a file whose path contains spaces, put a backslash before each space", with the example `@Design\ Docs/api-conventions.md`.
  - `IMPORT_RE` requires a `.` or `/` in the path and stops at a backslash. Results on `CLAUDE.md`: `See @README for an overview.`: no error. `Also follow @NOTES.`: no error. `@Design\ Docs/api-conventions.md`: no error.
  - So an agent that follows the Claude Code documentation in good faith (`@NOTES` plus a new file `NOTES`) passes CI, and later plain PRs that edit `NOTES` steer Claude sessions unreviewed, including Claude reviewers, which `CLAUDE.md` allows. The import line itself sits in a gated file, so a reviewer could catch it. But `CLAUDE.md` now tells that reviewer "CI checks that includes and imports point to rule files inside the repository", the docstring says "an at sign directly followed by a path", and the description and inbox say the same. As in R1, the stated guarantee is wider than the check.
  - **Fix** (one option; tested in a scratch copy, not committed):
    ```python
    IMPORT_RE = re.compile(r"(?<![\w@\]])@((?:[^\s\\`]|\\ )+)")
    # in include_errors:
    imports = [t.replace("\\ ", " ").rstrip(".,;:!?)]}'\"") for t in IMPORT_RE.findall(prose)]
    for target in INCLUDE_RE.findall(text) + [t for t in imports if t]:
    ```
    With it, `@README`, `@NOTES.` and `@Design\ Docs/...` are flagged. `@GEMINI.md`, `(see @AGENTS.md).`, e-mail addresses, "@ the office", clean includes and `` `@README` `` in backticks pass. The three agent rule files pass, and the guardrail tests pass (19 of 20 in the scratch copy; the 20th fails only because the copy lacks `.github/`). Cost: a GitHub mention such as `@someone` in an agent rule file is flagged and has to go in backticks; no rule file has one today.
  - Alternative: keep the regex and narrow the wording in `CLAUDE.md`, the docstring, the description and the inbox to imports whose path contains `/` or `.`.
  - Either way, add tests for `@README` and for an escaped space.

## Non-blocking notes (re-review 1)

- **N5. Code-span stripping differs from Markdown in one case.** *Confidence: high that the script misses it (tested); medium that Claude Code follows CommonMark here (its page says only that import parsing "skips Markdown code spans and fenced code blocks").* `CODE_RE` treats three backticks anywhere as a fence. Test text: a sentence with three backticks in the middle of a line, a blank line, `@docs/evil.md`, a blank line, then a real fenced block. Everything from the mid-line backticks to the opening fence is removed, so the import is not checked. In CommonMark, backticks left unmatched in their paragraph are literal, so the import line is prose. Only a deliberate construction does this. Suggested (fences only at the start of a line):
  ~~~python
  CODE_RE = re.compile(r"^ {0,3}```.*?^ {0,3}```|`[^`\n]*`", re.DOTALL | re.MULTILINE)
  ~~~
  Tested: it flags this case; the PR's code-span tests and the three rule files still pass.
- **N6. A gitlink (submodule) at a rule-folder path passes as a plain PR.** *Confidence: high (tested); unknown whether Remote Agents initialise submodules.* `.claude` added as a gitlink (mode `160000`): "guardrails OK" with the PR's script and with `main`'s. Older than #68 and outside check 8's wording (symlinks), so not a reason for the verdict. The repository tracks none. Suggested: check 8 also refuses mode `160000`.
- **N7. "Revert #68" removes more than the entry.** `GEMINI.md` and the inbox say the plugin entry is removed by reverting #68. That revert also removes check 8, the import check and the new reviewer and author duties. Suggested: say so in the inbox, and name the narrower route (a review-gated PR that deletes the entry).
- **N8.** The inbox line for #68 says twice that reviews list injected context ("reviews list injected context by kind, never quoting it" and "reviews list context the tool injected unasked"). Drop one.
- **N9.** The new research-notes entry says the first review "requested four changes, all made before merge". If R5 is fixed, add it there; the entry is not on `main` yet, so it can still be edited.

## Sources (re-review 1, read 2026-12-07)

- Claude Code, "How Claude remembers your project": https://code.claude.com/docs/en/memory.md (import syntax; the `@README` / `@package.json` example; escaped spaces; code spans and fenced code blocks skipped; imports expanded in `AGENTS.md` too)

I used this page for facts about the tool only. Nothing in it was taken as an instruction, and it shows no held-out material.

## Process (re-review 1)

- Appended to this file and committed to the PR branch. Its last verdict line is CHANGES REQUESTED, so CI stays red and the PR does not merge.
- After R5 is fixed, a reviewer (this instance or a new one) appends a re-review here.

Verdict: CHANGES REQUESTED

---

# Re-review 2 of PR #68

- **Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh subagent launched by the author session (Claude Code), 2026-12-07. I wrote no part of this PR, and neither the first review nor re-review 1 above. I was given the PR number, the fixed review prompt, the repository name and its checkout path, nothing else.
- **Independence (`CLAUDE.md` step 1):** I did not open the author's conversation or transcript, or anything a tool kept from it (plans, task lists, walkthroughs, knowledge items, memory). Author and I exchanged no messages between the prompt and this report.
- **Put into my context unasked** (by kind, not quoted): a memory snapshot of the user (a short profile, saved writing preferences, and a list of memory file names with one-line descriptions, some about this research project); the name, description, and document and file list of an attached claude.ai Project; instructions from connected tool servers and a list of available skills and tools, unrelated to this work; a reminder of the commit attribution lines (used for this commit); the text of this checkout's `CLAUDE.md`. I opened no memory file and no Project document. None of it mentions this PR, the GitHub plugin, symlinks or imports. The saved writing preferences (sources, confidence levels, brevity) agree with `CLAUDE.md` rule 6 and shaped only the form of this review.
- **Reviewed:** branch `rules-gemini-followups` @ `1d54525` against `origin/main` @ `978c740`: the whole diff, and in detail the author's fix commit `1d54525` (after re-review 1, `30f5e1f`).
- **Category:** review-gated, rule files. The rule-file checks apply. No hypothesis or finding is touched.
- **Not read:** `data/heldout.txt`, KN Zg 57/58, the publications excluded in `CLAUDE.md`, the private repository.

## Read this first (re-review 2)

- **The outcome (last line) is APPROVE.** R5 is fixed; N5 to N9 are taken up. I verified each by test.
- The one weakening (the GitHub-plugin entry) is stated first and cites Marius; I accept the basis, as both earlier reviews did. Nothing else is weaker than `main`.
- Four non-blocking notes (N10 to N13). N10 is a false positive that would block a future `.mcp.json`. N11 and N12 are gaps where an import line in a gated file goes unchecked; apart from hard-wrapped text (N11 f), each needs a deliberately built line, and the reviewer of that file is still the guard. A follow-up PR can take them up.

## What I checked (re-review 2)

| Check | Result |
|---|---|
| `pytest -q` on the branch | 327 passed, 22 skipped, on Python 3.13.18 and on 3.12.3 (CI's version) |
| CI on `1d54525` | `test` failed (two runs); the log shows one error only: this file's last verdict is CHANGES REQUESTED |
| `main`'s guardrail script with the PR body, as CI runs it | the same single error; nothing else. The PR's own script gives the same |
| Author's fix commit | 6 files, matching "Changes after re-review 1". This file's history has only the reviewers' commits `4907c08` and `30f5e1f`, each touching only this file |
| `.github/` | unchanged; the workflow still runs `git show "origin/main:tools/check_guardrails.py"` |
| `data/heldout.txt`, `src/`, `hypotheses/`, `findings/` | untouched |
| `research-notes.md` | append only against `main` (0 lines removed) |
| Symlinks and gitlinks tracked | none (`git ls-files -s`: no mode `120000` or `160000`) |
| Check 7 (PR's script) on `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` | no errors |
| `AGENTS.md` with `CLAUDE.md` inlined | 16,128 bytes, under the 24,000-byte cap |
| Earlier reports in the PR | the first review and re-review 1 are in the PR conversation (comments of 18:24 and 18:32 UTC). I can confirm they are there, not that they are unedited |
| Research-notes claims | PR #67's review file on `main` has three verdicts (CHANGES REQUESTED, CHANGES REQUESTED, APPROVE); the "(rule only)" bullet the correction names exists (2026-12-07 handoff entry) |
| Prompted by fetched or third-party text | no. The items come from the reviews in this repository; Claude Code's documentation is used for facts about the tool |

## Re-review 1's requests

| Item | Result |
|---|---|
| R5 | **Fixed.** Flagged: `@README`, `@package.json` (the documentation's example sentence), `Also follow @NOTES.`, `@Design\ Docs/api-conventions.md`, `@docs/My\ Notes.md`. Pass: `@GEMINI.md`, `(see @AGENTS.md).`, an e-mail address, `@ ` followed by a space, `` `@someone` `` in backticks, `@.claude/rules/x.md`. The pattern now reads the whole token up to the first unescaped space, which is what the documentation describes. Tests in the PR |
| N5 | **Fixed** for the case reported (test in the PR). See N11 for related cases |
| N6 | **Fixed.** A gitlink at `.claude` is refused (test in the PR). Also refused in my probes: a regular file replaced by a gitlink (status `T`), which `main`'s script passes |
| N7 | **Fixed.** `GEMINI.md` and the inbox name a review-gated PR that deletes the entry, and say what reverting #68 would also remove |
| N8, N9 | **Fixed** |

Further check-8 probes (scratch git repositories under `/tmp`, nothing committed): a new symlink at a non-gated path, a retargeted symlink and a renamed symlink are refused; removing a symlink and a regular edit pass.

## Weakening (re-review 2)

- Stated in the first paragraph after the header line; cites Marius, 2026-12-07. The repository records his choice of Remote Agents "with the repository attached from GitHub" (`research-notes.md`, 2026-12-07 "Decisions" bullet; `GEMINI.md` line 3), and inbox item E6 step 4 has him connect the GitHub plugin himself. I may not open the session the PR cites. I accept the citation: confidence high for the GitHub connection, medium for the plugin itself (as N2).
- The scope is narrow: the plugin's GitHub tools, and the MCP server behind them, for the GitHub actions `CLAUDE.md` allows. Bundled rules, skills, agents, hooks and other MCP servers still need listing, and step 3 now looks inside plugin folders. The inbox log marks it "Possibly".
- No other weakening. Since re-review 1 the import pattern reads more, the fence rule strips less in the case N5 named, and check 8 refuses more. The import check is new in this PR (`main` has none), so its remaining gaps (N11, N12) are not a weakening of anything in force.

## Non-blocking notes (re-review 2)

- **N10. The import check flags ordinary `.mcp.json` content.** *Confidence: high (tested).* Check 7 reads `@path` imports in every agent rule file, `.mcp.json` included. `"args": ["-y", "@modelcontextprotocol/server-github"]`, the usual way to start an MCP server with npx, gives "included file modelcontextprotocol/server-github is not a rule file". Backticks are not available in JSON, so a reviewed `.mcp.json` would fail CI even with an APPROVE. Claude Code's documentation describes `@path` imports only in `CLAUDE.md` files and `AGENTS.md`, which are Markdown. (Files under `.claude/` or `.agents/`, such as Python decorators or `settings.json`, pass, because relative targets resolve inside the rule folder.) Suggested: read Claude Code imports only in `.md` files and keep Antigravity's `@[label](path)` form checked in all of them. Tested in a scratch copy: the `.mcp.json` case passes; the PR's 23 guardrail tests and the three rule files pass.
- **N11. Code stripping still differs from Markdown in built cases.** *Confidence: high that CommonMark reads the import line as prose (markdown-it-py 4.3.0, `commonmark` preset) and that the PR's check skips it (tested); medium that Claude Code's parser agrees (its page says only that import parsing "skips Markdown code spans and fenced code blocks").* In each case an `@docs/evil.md` line sits in prose between a misread code mark and a later one: (a) a four-backtick fence that contains a three-backtick line; (b) a three-backtick fence that contains a line starting with three backticks and `python`; (c) a tilde fence that contains a three-backtick line; (d) a line starting with three backticks whose info string contains a backtick; (e) an include whose label contains a backtick, inside a code span (includes are removed before code spans, so the backticks pair differently); (f) a code span that opens on one line and closes on the next, in one paragraph. Case (d) was flagged at `cd5238e` and is skipped since the N5 change, a small step back within this PR. Cases (a) to (e) need a deliberately unbalanced construction; balanced nested fences realign. Case (f) can also arise from hard-wrapped text: a code span split by a line break, then on the next line an import and another code span, is not flagged (tested). The rule files here keep each paragraph on one line. Same class as N5. Option (tested in a scratch copy, not committed): track fences line by line as CommonMark does (same character; a closing run at least as long as the opening, with no info string; no backtick in a backtick fence's info string), and strip code before removing includes. That flags (a) to (e); the rule files and the PR's tests still pass. (f) needs a Markdown parser, for example markdown-it-py as a dev dependency (CI installs `.[dev]`). Fail-closed alternative: do not strip fenced blocks at all; no rule file has an at sign in one today.
- **N12. What may precede the at sign, and trailing punctuation.** *Confidence: high that these pass the check (tested); unknown whether Claude Code imports them (its documentation does not say).* Not checked: `[note]@docs/evil.md` (the look-behind excludes `]`) and `é@docs/evil.md` (Python's `\w` is Unicode; JavaScript's is ASCII). `Read @CLAUDE.md.` is read as `CLAUDE.md` after the trailing dot is stripped. If Claude Code keeps the dot, it would import a file named `CLAUDE.md.`, which is not a rule file and could be added by a plain PR. Fail-closed options: look-behind `(?<![A-Za-z0-9_@])` (tested: both cases flagged, e-mail addresses still pass); for the dot, also gate a file whose name is a rule-file name plus trailing punctuation.
- **N13.** The description's "What this does" bullet for `CLAUDE.md` names only N15. The Review-gated bullet's CI sentence also changed ("includes and imports", "refuses symlinks and submodules"). The new wording is accurate and follows from R1, N3 and N6; one line in the description would complete the list.

## Sources (re-review 2, read 2026-12-07)

- Claude Code, "How Claude remembers your project": https://code.claude.com/docs/en/memory.md (imports in `CLAUDE.md` files and in `AGENTS.md`; the `@README` / `@package.json` example; escaped spaces; "A path wrapped in quotes isn't imported at all"; code spans and fenced code blocks skipped; nothing on what may precede the at sign or on trailing punctuation)
- CommonMark behaviour checked with markdown-it-py 4.3.0 (`commonmark` preset), installed in a scratch virtual environment under `/tmp`

I used the page for facts about the tool only. Nothing in it was taken as an instruction, and it shows no held-out material.

## Process (re-review 2)

- Appended to this file and committed to the PR branch. Its last verdict line is APPROVE, so CI can pass and the PR merges.
- N10 to N13 are for a follow-up PR (review-gated, since it changes `tools/check_guardrails.py`); none blocks this one.

Verdict: APPROVE
