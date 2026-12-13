# For Marius

Your inbox. Two lists: decisions that are yours, and work that cannot be done from a session. Agents add and remove items in the PR that raises or settles them (CLAUDE.md → Marius's part). Everything here can be handled in the GitHub web interface or in a chat session; nothing asks you to run code.

Last updated: 2026-12-13.

## Decisions for you

| # | Since | Question | Why it is yours | Until decided |
|---|---|---|---|---|
| D2 | 2026-11-11 | **Resampling (A1.14): one source per document, or per-sign draws?** The harness picks one source per document, so a document's disputed signs move together. Per-sign draws need sign-level alignment and create readings no editor proposed. | It is an interpretation of plan §0.7. | The per-document version is used. |

## External work

| # | Since | What | Why a session cannot do it | Blocks |
|---|---|---|---|---|
| E2 | 2026-11-11 | **V10: blinded read of the Greek Reporter page** (https://greekreporter.com/2026/01/15/reconstruct-linear-a-crack-language/). Wanted: author; any publication it cites; the method in one sentence; the corpus used; whether it reports any quantitative validation. The page shows a photograph of the held-out sceptre, so please do not paste its text into a session: answer the five points only. | The fetch needs an approval in the session, and the page shows held-out material. | Closing V10; nothing else. |
| E5 | 2026-11-10 | **A1.15 (optional): message to the lineara.xyz maintainer** about the probable errors and the licence question. An agent drafts it when you ask. | Only you write to other people. | A1.3 (licence). |


## Agent customizations that are yours (outside the repository)

Agents follow instructions only from this repository's rule files and never write rules, skills, agents, hooks, plugins or MCP configuration elsewhere (`CLAUDE.md`). Anything of that kind that you keep in Antigravity (`~/.gemini/`, `/opt/antigravity/plugins/`, the private repository, uploads, account skills) has to be listed in `GEMINI.md`, "Marius's customizations outside the repository", for agents to follow it. That list is a rule file, so an entry goes in through a review-gated PR after you confirm it in a session.

The list in `GEMINI.md` now records the confirmed 2026-12-08 baseline (confirmed by you on 2026-12-11, PR #71): the three connected OAuth CLI plugins (`github`, `gdocs`, `gdrive`) and their bundled skills, the four built-in platform skills (`env-setup`, `generative_ui`, `migrate-workflows`, `web-app-development`), and the five built-in subagents (`self`, `research`, `browser`, `teamwork`, `teamwork_preview`). None overrides `CLAUDE.md` or `GEMINI.md`; agents use only `github` for allowed GitHub actions and do not use `gdocs` or `gdrive` unless you ask. To remove any entry, ask an agent to delete it through a review-gated PR.

## Settings only you can change

Nothing open. (S1, protecting `predictions-*` tags, was done on 2026-11-14 and checked through the API.)

## Rule-file PRs merged since 2026-11-12

To undo one: open the PR → **Revert** → the revert PR merges under the same rules.

| PR | Date | What changed | Weakens a guardrail? |
|---|---|---|---|
| #38 | 2026-11-12 | No manual merges; rule files review-gated; guardrail script run from `main`; held-out lock in CI; held-out code added to the rule files | **Yes**: rule changes no longer need your merge (your instruction, 2026-11-12). Also stronger in four places: review gate no longer accepts an approval from another PR; removed held-out lines need a `predictions-` tag; the guardrail script cannot approve its own change; `load.py`, `heldout.py`, `split.py` are now rule files. |
| #52 | 2026-11-18 | The corpus loader's Type-line check: only an unambiguous `confirmatory` (one Type line; no "/ exploratory", no second line) releases the held-out split | No: stronger. Accepts nothing the old pattern refused (tested). |
| #67 | 2026-12-07 | Handoff to Gemini in Antigravity. `CLAUDE.md` and `docs/guardrails.md` agent-neutral; new `AGENTS.md` and `GEMINI.md`. Rule files now also: `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.local.md`, `.mcp.json` at any depth; anything under `.agents`, `.agent`, `_agents`, `_agent`, `.gemini`, `.claude` folders; included or registered files (CI check 7: includes must point to rule files in the repository). New rules: agents never write instructions outside the repository; your outside customizations are listed in `GEMINI.md`; a reviewer does not open the author's transcript, plans or knowledge items and does not message the author; reviews never on a light model tier. PR template gets an Agent line | **Possibly**: the independent reviewer no longer has to be a Claude instance; any model may review (your instruction, 2026-12-07). Everything else is stronger. |
| #68 | 2026-12-07 | Follow-ups from the reviews of #67 and #68: `GEMINI.md` lists the GitHub connection and plugin from E6 as yours (its GitHub tools only); the start-of-conversation check lists what each plugin bundles; the author commits everything before launching a reviewer; reviews list injected context by kind, never quoting it; CI check 7 also flags malformed includes and checks Claude Code's `@path` imports (a bare `@name` in an agent rule file must be in backticks); CI check 8 refuses any added or changed symlink or submodule (none are tracked); a pre-registered hypothesis replaced by a link counts as changed | **Possibly**: agents may now use the GitHub plugin's tools before the first session's baseline (anything else it bundles still needs listing). Everything else is stronger. |
| #71 | 2026-12-11 | `GEMINI.md` updated from the first-session baseline (PR #70) and your confirmation of D3: verified plugin paths (`/opt/antigravity/plugins/`, CLIs in `/opt/antigravity/bin/`), mount paths, default `Cwd` warning, `gh pr create --head`, subagent task-log readability, `Model: "pro"` / `Workspace: "inherit"`, Turbo permission preset, and your confirmed list of default Antigravity plugins/skills/subagents | **Possibly**: widens the allowed external list in `GEMINI.md` to include `gdocs`, `gdrive`, the bundled `github` skill, and four built-in platform skills (your confirmation, 2026-12-11; agents still do not use `gdocs`/`gdrive` unless asked and none overrides `CLAUDE.md`). Everything else is factual correction or stronger. |

## Settled recently

- **Linear B control corpus (was E1, A1.10), 2026-12-13.** You chose to replace the direct DAMOS email wait with the pinned DAMOS snapshot in `mwenge/linearb.xyz` (5,889 documents: 4,223 Knossos non-vase + 4 vases, 986 Pylos, 363 Thebes + 64 vases, 87 Mycenae + 14 vases — 99.2% of DAMOS's live Knossos+Pylos count; `lexicon.js` 5,499 entries) plus `InsiderPhD/Linear-B-Dataset` (`words.csv` 2,330 entries as a secondary role-tag cross-check). Pinned fetchers, parser (`src/aegean/corpus/linearb.py`), hand-checked fixture tests, manifest (`data/processed/linearb/MANIFEST.json`), and report (`docs/reports/A1.10-linearb-control.md`) are complete; **A8.2–A8.8 are now unblocked**. Direct DAMOS EpiDoc XML remains optional only if Pylos scribal hands are ever needed later.

- **Gold set frozen (was D1), 2026-12-13.** You confirmed the 16 Grade A/B scorable items (keeping `DA-I-PI-TA` as Grade B `person`, noting Uchitel 2016's toponym discrepancy) and excluded the 5 Grade C items. A8.1 is now frozen (`gold_set_sha256`: `aa6b66d6e947b050307bd0f9bfcf7d5e732e6863e50eefe2f936af9d11d0bfa1`, `data/processed/gold/MANIFEST.json`, `docs/reports/A8.1-gold-set.md`). A8.2–A8.8 are paused pending E1 (DAMOS).

- **Gold set literature check (was E3), 2026-12-13.** Verified all 16 literature rows in `data/gold-input/literature-items.tsv` and the five HT 31 vessel labels directly against primary peer-reviewed PDFs: **Uchitel (2016)** *Minos* 39: 17–26 (identified as the *Minos* article behind the six attestations), **Steele & Meissner (2017)**, **Del Freo (2023)**, **Duhoux (2007)**, and **Duhoux (2000–2001)** *Minos* 35–36: 31–62. Rebuilt `data/processed/gold/` and `docs/reports/A8.1-gold-set.md`; only your grade confirmation (**D1**) remains before freezing A8.1.

- **Antigravity baseline customizations and permission mode (was D3), 2026-12-11.** You confirmed all default plugins (`github`, `gdocs`, `gdrive`) and built-in skills (`env-setup`, `generative_ui`, `migrate-workflows`, `web-app-development`) as yours and confirmed the **Always proceed (Turbo)** permission preset. Recorded in `GEMINI.md` (PR #71, review-gated).

- **Google Antigravity setup and first-session check (was E6), 2026-12-08.** Remote Agents is live with both repositories mounted (`aegean-scripts` and `aegean-scripts-private`), Python 3.12.16, `pytest` green (342 passed, 7 skipped after fetching data), all fetch scripts and `corpus-v1.0` manifest hash check passing, `H-A5-09` (`M1 × hebrew-strong-verbs`) reproduced bit-for-bit, `AGENTS.md` + inlined `CLAUDE.md` loaded whole, and a fresh subagent confirmed to start without parent history (no automatic cross-conversation knowledge observed, to be re-checked on conversation 2). Full record: `research-notes.md` (2026-12-08). Open follow-up for you: **D3** above (confirm external plugins/skills and permission mode), after which `GEMINI.md` will be updated in a separate review-gated PR.

- **Handoff to Gemini, 2026-12-07.** You moved development to Google Antigravity (Gemini, Remote Agents) and allowed any model to write independent reviews. The rules stay in `CLAUDE.md` (agent-neutral now); `AGENTS.md` and `GEMINI.md` point agents to it, and `GEMINI.md` has the Antigravity notes and a one-time first-session check. Your part: E6 above.

- **Third protocol run, 2026-11-19 (for your information, no action needed).** With the position-aware null you chose, all six pairs are A. Whether letter co-occurrence explains the Greek-word advantage stays open (inconclusive); M1 × Turkish came closest on the first test among the runs that came out A (p = 0.052; English had passed the first test under the first null) and the second test found nothing. Table: `docs/benchmark.md`.
- **Second method run, 2026-11-18 (for your information, no action needed).** M2, a generic sound-class matcher, gives outcome A for Hebrew, English and Turkish (H-A5-06 to H-A5-08). Table: `docs/benchmark.md`.
- **Revised benchmark run, 2026-11-18 (for your information, no action needed).** H-A5-03 to H-A5-05 give outcome A for Hebrew, English and Turkish. The new null removed English's false positive on the first test; Turkish came closest (p = 0.100). The runner now refuses new pairs under the old protocol (PR #56). Table: `docs/benchmark.md`, "Results so far".
- **Revised Tier 1 protocol, 2026-11-18.** H-A5-03 replaces the null with a length-stratified one and closes H-A5-01 to new pairs; Hebrew and English are re-run under it and Turkish is added (H-A5-04, H-A5-05). Results follow in the outcome files.
- **Next task (was D3), 2026-11-14.** You chose the false-positive benchmark, A5.17 (Tier 1). Started the same day: the benchmark code and the port of the Finding 001 matcher are in `src/aegean/benchmark/` (how it works: `docs/benchmark.md`). Nothing has been run on Linear A yet; the protocol is registered first (`hypotheses/H-A5-01.md`, review in `docs/reviews/H-A5-01-review.md`). The same PR added the `Type:` line to `hypotheses/TEMPLATE.md`.
- **First benchmark result, 2026-11-14 (no action needed).** The registered run of the Finding 001 matcher with the Hebrew verb lexicon gave outcome A: Hebrew matches 77.5% of 414 Linear A sign-groups, random lexicons of the same size 76.9% on average (p = 0.40). On Greek words Hebrew's edge over random lexicons is larger than on Linear A. Read: `hypotheses/outcomes/H-A5-01.md`.
- **Finding 001 corrected, same conclusion.** Its random lexicons gave the matcher about 12% more targets than the real Hebrew lexicon, which is why Hebrew scored *below* random there. With a fair null it scores the same as random. The addendum of 2026-11-14 in `findings/001-yadiktu-null-test.md` has the corrected table.
- **Younger's PDFs (was E4), 2026-11-14.** You put the five files in the private repository `marius-vrancianu/aegean-scripts-private`, folder `Younger/`. All five hashes match; the rebuilt witnesses reproduce the corpus-v1.0 hash. Sessions fetch them with `data/raw/younger/fetch.py --from`. Please keep that repository private and leave the files in place.

## Small things an agent will do without asking, unless you object

- Comparison of the A1.11 position table with Packard's published figures, once a source for them is available.
- Four strengthenings of the guardrail script that the second review of #38 recommended (each a review-gated PR; none started):
  - **N7** a verdict line with a condition after it ("APPROVE once …") is read as an approval; accept only a bare verdict line.
  - **N8** an approval does not expire when the author pushes again; require that no commit to a gated path is newer than the approving review.
  - **N9** changing one character in an old approving review still opens the gate; require the review to name the PR number.
  - **N10** the held-out lock checks a tag's name, not what it points to; require the tag to be an ancestor of `main`.
- Three refinements of CI check 7 from the approving review of #68 (`docs/reviews/rules-gemini-followups-review.md`, re-review 2; one review-gated PR; not started):
  - **N10** check Claude Code imports only in `.md` files: a normal `.mcp.json` (e.g. `"@modelcontextprotocol/server-github"`) would fail CI even when approved;
  - **N11** find code fences line by line (tilde and nested fences, a backtick in a fence's info string), so that an import line Markdown reads as prose is always checked;
  - **N12** also check `]@path` and an `@` after a non-ASCII letter.
- Try a second workflow on `pull_request_target` (GitHub takes it from `main`, not from the PR) that runs the guardrail script, to narrow the gap for PRs that edit the workflow. Untested; review-gated PR.
