# Research notes (running log)

Dated entries, newest last. Append; never rewrite past entries. Corrections go in a new dated entry that references the old one.

---

## 2026-11-02 — Blinding breach on held-out documents KN Zg 57 / KN Zg 58 (Knossos ivory sceptre)

**Context.** Before committing to the A2.9 held-out test, we checked whether the sceptre contains any arithmetic at all. The plan was a narrow yes/no check (numerals? fractions? KU-RO/KI-RO/PO-TO-KU-RO? logograms?). The fetch tool returned the full text of the article to Claude rather than only the answers. Marius has read only the summary below, not the article.

**Source read.** Kanta, A., Nakassis, D., Palaima, T. G. & Perna, M. 2025. An archaeological and epigraphical overview of some inscriptions found in the Cult Center of the city of Knossos (Anetaki plot). *Ariadne* Suppl. 5, 27–43. doi:10.26248/ariadne.vi.1841. Open access, CC BY-NC-SA 4.0. Accessed 2026-11-02.

**What the article contains (and therefore what Claude has seen):**
- *Ring (KN Zg 57):* the authors state there are **no numerals on any face**. The ring has iconographic and logographic content: 12 animals, at least 10 vases (some with syllabograms in ligature), textile logograms and a series of hide logograms. Face B has six sign-groups plus three logograms. Face C has at least nine sign-groups. About 119 signs in total. The authors note few parallels between its sign-groups and other Linear A texts. Individual sign IDs are named in the palaeographic discussion, but **no sign-group is transliterated**.
- *Handle (KN Zg 58):* the authors call it an accounting text because it has numerals and fractions. The handle has a probable new sign and two Hieroglyphic-attested signs (*180, *181). Face δ has vases with ligatured signs, then units, then **six different fraction signs in sequence**. **No total word is reported.**
- *Fraction claim:* the authors say the six-sign sequence gives *relative* values that differ from all previous proposals, citing Corazza et al. 2021. The article does **not** say which six signs these are, what order they are in, or what values they imply.

**What has not been seen.** Transliterations of any sign-group; which fraction signs occur and in what order; any numeral values beyond "ten". None of these are in this article. They are expected in Kanta (ed.), *Anetaki II* (forthcoming).

**Consequences.**
1. A2.9 cannot be run as originally designed, because there are no totals. It is replaced by an ordering test (plan v1.1, A2.9).
2. Any value set that orders these signs as Corazza et al. 2021 does is now *expected* to fail the ordering test. A sceptre result counts as **confirmatory only for value sets that differ from Corazza's**, and the write-up must say so.
3. Minor contamination for A4: we now know *180 and *181 occur on the handle and that the ring's sign-groups have few parallels. Neither fact constrains sign-value predictions.
4. Remaining safeguards:
   - Freeze and hash all A2 and A4 predictions before reading *Anetaki II* or the Kanta–Perna paper "New light on the fractional system in the Linear A script" (2025 Madrid Mycenological Colloquium).
   - Do not read secondary discussions of the sceptre fractions until then.

**Process lesson.** WebFetch does not blind anything: whoever runs it sees the whole page. For future blinded checks, use one of these two approaches:
- (a) a separate agent that reads the source and returns only the pre-specified yes/no fields, kept away from the context in which predictions are made; or
- (b) Marius reads the source himself and the predictions are frozen before he discusses it.

Confidence that the summary above matches the article: high (read directly, pp. 37–42).

---

## 2026-11-04 — Repository set up (A1.1)

**Decisions (Marius, 2026-11-04):**
- One monorepo for the whole project. The public benchmark (A5.16) may be split into its own repo when it is published.
- The repo is **public** from the start.

**Consequences:**
- Third-party data is committed only if its licence allows redistribution. lineara.xyz has no licence file (checked 2026-11-04), so the repo holds a fetch script pinned to commit `9c81beba…` with a SHA-256, not the data. See `DATA_SOURCES.md`.
- Pre-registration works through git: a hypothesis file is registered when merged to `main` and is immutable afterwards. CI enforces this, and also enforces that this file is append-only (`tools/check_guardrails.py`).
- Most work will be done by Claude instances (claude.ai and Claude Code). `CLAUDE.md` is their contract; chat is not a source of truth.

**Not yet in the repo:** the Finding 001 code (`nulltest.py`, `run.py`, `run2.py`). Only the write-up was in the claude.ai project. Marius to add the scripts from wherever they were saved.

---

## 2026-11-04 — Held-out sceptre records found inside the lineara.xyz snapshot

**What:** the pinned lineara.xyz snapshot already contains records `KNZg57a`, `KNZg57b` (support "ivory object", 17 characters of `parsedInscription` each, so apparently partial) and `KNZg58` (support "ivory object", empty `parsedInscription`). Image rights point to the Kanta et al. 2025 *Ariadne* paper. Found while setting up the repo. **Only the metadata fields listed here were printed; the inscription text was not displayed.**

**Consequences:**
1. Every corpus builder must filter through `data/heldout.txt` (loaded by `aegean.corpus.heldout`). The three IDs are listed there.
2. The KU-RO / KI-RO / PO-TO-KU-RO counts reported on 2026-11-02 (34 / 12 / 2) were exact-word matches over the whole file. None of the matched sides is a Knossos document, so the sceptre records did not contribute to them.
3. **Finding 001** (2026-10-28) used the same source and probably included these records' sign-groups among its 696 unique sign-groups. This does not affect Finding 001's conclusion: it is a null test with no predictions about the sceptre, and at most a handful of sign-groups are involved. It should still be checked when the code is moved in, and the finding re-run with the exclusion for the record.
4. Any future source (SigLA, Younger) must be checked for the sceptre on ingest, and its IDs added to `data/heldout.txt` before anything else is done with it.

---

## 2026-11-04 — Finding 001 code restored and reproduced (A1.1 complete)

- The Finding 001 scripts were recovered verbatim from the 2026-10-28 chat's tool calls and committed under `experiments/finding-001/original/`.
- Re-running them on pinned inputs reproduces every reported figure exactly.
- **Correction to the entry above ("Held-out sceptre records…", item 3):** excluding the sceptre records leaves the output byte-identical. They contributed nothing to Finding 001.
- Two reporting gaps in Finding 001 are now documented in its addendum. Neither changes the conclusion:
  - the unreported random-syllable-string null;
  - a lower-case bug that makes `run.py`'s Linear B figure (0.608) the wrong one to cite.
- openscriptures HebrewLexicon pinned at `21c9add1…` (CC BY 4.0).

---

## 2026-11-04 — Merge policy

Decided with Marius:
- `main` requires a PR and passing CI. Force-pushes and deletions are blocked. **No required approvals**, because agents open PRs under Marius's account and GitHub does not let an author approve their own PR.
- Routine PRs may auto-merge on green CI.
- Marius merges by hand any PR that touches:
  - `hypotheses/`, where merging is the act of pre-registration;
  - `findings/`, which are claims;
  - the rules: `CLAUDE.md`, the guardrails script, `.github/`, `data/heldout.txt`.
- The rule is written in `CLAUDE.md` → Workflow → Merging. GitHub cannot enforce it for a single account, so it relies on agents following it.

---

## 2026-11-04 — corpus-v0.1 built; a small held-out leak

**Decision (Marius):** A2 proceeds on a provisional, single-source release, corpus-v0.1 (lineara.xyz only, L0). All A2 results on it carry that caveat and are re-run on corpus-v1.0.

**Build:**
- 1,718 documents and 3,883 entry lines.
- Deterministic: rebuilding gives the same SHA-256, recorded in `data/processed/corpus-v0.1/MANIFEST.json`.
- The JSONL itself is regenerated, not committed (see DATA_SOURCES, lineara.xyz licence).

**Source problems found while building:**
- duplicate ID `KH101`;
- incomplete damage marking;
- entry-based line breaks;
- the data file's public-domain header.

All are documented in `DATA_SOURCES.md`.

**Held-out leak (minor):** while diagnosing a JSON parse error, a Python error message printed a 30-character excerpt of record `KNZg57b`, which included **two signs** of the sceptre ring text. My diagnostic parsed all records before applying the exclusion. Only Claude (this session) saw them; Marius did not.
- Impact: negligible for A2, since the ring has no numerals. For A4, two signs out of about 119 do not constrain any sign-value prediction, but they count as seen.
- Fix: the builder now drops held-out IDs by name before parsing any record (`aegean.corpus.lineara.iter_raw_records`).
- Rule for future agents: never run whole-file diagnostics on a source that contains held-out records. Filter first.

---

## 2026-11-04 — V7 (Corazza et al. 2021) and V3 (DAMOS) checked

- **Corazza et al. 2021 did not fit fraction values to tablet totals.** As far as a web-fetch summary of the open PDF shows (to be verified against the PDF):
  - their values come from six premises solved exhaustively, with the solutions ranked by frequency, typology and optimality;
  - HT 104 and PE 1 appear only as support;
  - no per-tablet constraint list or supplementary data exists.

  Consequence: "reproduce Corazza" (A2.3) means reproducing their solution counts and ranking. H-A2-01 (do their values make the tablet totals more consistent than random value sets do?) is a new test. Given the inventory, at most about 12 KU-RO totals are usable, so its power will be low and the pre-registration must say so.
- **DAMOS:** content CC BY-NC-SA 4.0. Only word-search results can be downloaded, as CSV. A bulk release is planned but not available. The Linear B validation set for A2.4 needs either word-search exports plus the online texts, or a data request to the editor.
- **Not done:** the `corpus-v0.1` git tag. Creating tags or releases is outside what this session is permitted to do. Marius to create it on commit `fc87559`. Results cite `corpus-v0.1 @ fc87559` either way.

---

## 2026-11-04 — Session handoff (state of A2)

**Done:**
- corpus-v0.1 (`fc87559`, rebuilt from a fresh clone to the same hash);
- A2.1 parser;
- A2.2 rule-based inventory;
- V3 and V7 checked;
- pre-registration batch 1 (H-A2-04, H-A2-07) opened as PR #7, **awaiting Marius's merge**.

**Next, in order:**
1. **A2.2 completion.** Check every inventory row with class `complete`, `complete-scope-unclear` or `damaged` against its GORILA facsimile (lineara.xyz `images/<ID>-Facsimile.jpg` at 9c81beba; view in scratch, do not commit). Record legibility per quantity and any corpus errata.
2. **Verify the Corazza et al. 2021 details against the PDF:** the six premises, Table 8, and whether descending order is a premise. H-A2-07's secondary test depends on this.
3. **After PR #7 merges:** run H-A2-07 (value-free, quick), then H-A2-04 (needs the HT 122a/b GORILA check from step 1).
4. **Register H-A2-01/02/03/05** with scope and tolerance rules informed by step 1. Their power will be low, since at most about 12 KU-RO totals are intact; say so in the files.
5. **A2.4 Linear B validation set** via DAMOS word-search CSV (*to-so*), or ask the editor.

**Open items for Marius:**
- the `corpus-v0.1` tag on `fc87559` (this session cannot create tags);
- the repo licence (deferred; DAMOS NC-SA terms matter for it).

---

## 2026-11-05 — First A2 results: H-A2-07 supported, H-A2-04 inconclusive

- **Corazza et al. 2021 verified from the PDF** (supplied by Marius in the claude.ai project; not in the repo). Notes: `docs/references/corazza-2021-notes.md`. Descending order is their **premise 5**, so any order test under their values is circular. The solution counts and Table 8 match what was recorded on 2026-11-04.
- **H-A2-07 (fraction order): supported.** No pair of fraction signs is ever written in both orders on corpus-v0.1. Measured over 41 adjacent pairs, C = 1.00, p < 0.0001. Most pairs are singletons; the six repeated pairs (22 occurrences) all agree.

  Exploratory, n = 1 each: three orders clash with Corazza's values. Two are known reading disputes (ZA 8 "E J", Corazza n. 3; KH 86 "A B B" vs their "A A"). One, **HT 34 "2 H K"**, is unverified. If it is right, it would put H above 1/10, against their tentative H = 1/16. This is a lead for H-A2-05, to check against GORILA and Younger before use.
- **H-A2-04 (HT 122 grand total): inconclusive by rule.** KU-RO 31 (a) + KU-RO 65 (b) = 96, but PO-TO-KU-RO reads 97. The last units of the 97 touch edge damage in the GORILA facsimile. A human second count of the strokes would help. For H-A2-01/02/03: the tolerance rules must handle off-by-one totals explicitly.

**Next:**
1. GORILA check of the remaining KU-RO candidate rows (A2.2 completion). This is the main input for registering H-A2-01/02/03/05.
2. Find Montecchi 2009 and 2013 (calculation errors in Linear A totals). They are the direct prior work and appear to be paywalled.
3. Register H-A2-01/02/03/05, then H-A2-06.

---

## 2026-11-05 — HT 122b entries looked at before the totals tests were registered (disclosure)

While Marius was checking the HT 122b facsimile, we compared side b's entries with its KU-RO. In corpus-v0.1, side b's surviving entries are 7] (damaged), 2, 2, 2, 2 = **15**, against **KU-RO 65**. The KU-RO is not the sum of anything visible on that side. The edges where the entries sit are damaged, so lost entries are the likeliest explanation, but that is an inference.

Consequences:
- H-A2-04 only tested subtotals against the grand total (31 + 65 vs 97). It said nothing about whether the subtotals match their own entries. HT 122 is less reliable than the "grand total" label suggests.
- **H-A2-01 and H-A2-03 (and any totals census) must list in their "What I already know" sections:** the HT 122b entry sum (15 vs 65), and the HT 104 sum (45 J + 20 J + 29 = 95 under J = 1/2, known from the literature).
- Marius's own count of the HT 122b PO-TO-KU-RO read "97, possibly 96". This independently supports the "partly intact" judgement in the H-A2-04 outcome.
- lineara.xyz entry lines are not physical lines: several short entries share one physical line on HT 122b. Anyone checking a facsimile against corpus-v0.1 should expect this.

---

## 2026-11-05 — H-A2-08 census run: inconclusive; most totals untestable

- **Step 1 (GORILA checks) was committed before any summing** (`a151ae3`), then the code (`8de0b44`), then the run. Departures from the protocol are in the checks README.
- **Result:** under strict, cautious rules only **5 of 37 KU-RO totals are testable**: 23 damaged, 7 with fractions, 2 without a total. Of the 5, 2 are exact (HT 117a, HT 88), 1 is off by one (HT 119, 159 vs 160), and 2 are inconsistent (HT 118, ZA 15b). p = 0.049, so **inconclusive** by the frozen rule.
- **Both inconsistencies look like scope failures.** ZA 15b's KU-RO sits below a ruled-off heading and probably totals entries on its other side. On HT 118, the KU-RO 30 probably covers only part of the seven entries above it (sum 50). A commodity- or section-based scope rule is the obvious next idea, but it is now post hoc for these tablets. It may only be registered as a new hypothesis, with its test data specified in advance (e.g. corpus-v1.0 additions, or KI-RO lists).
- **Cheapest way to strengthen this:** a second, human check of the five testable rows, and of a sample of the "damaged" ones, where the cautious standard may have excluded good tablets.

**Next:**
1. GORILA check of the KI-RO rows (for H-A2-03).
2. Register H-A2-01/02 (fraction value sets) and H-A2-03 (KI-RO). The 7 fraction-bearing totals from this census are their test set, and they are equally few, so the files must say how little power they have.
3. Obtain Montecchi 2009 and 2013.

---

## 2026-11-05 — Exploratory full census (all markers, damaged rows and fractions included)

**Requested by Marius** after H-A2-08 came out inconclusive. Full write-up: `experiments/A2/exploratory/README.md`.

**Consequence for pre-registration:** fraction totals have now been evaluated under the Corazza and Schrijver value sets. **H-A2-01/02 can no longer be blind tests on corpus-v0.1.** They can only be confirmed on new material: corpus-v1.0 additions, or the sceptre with H-A2-06. Given the result below, this costs little.

**Results (exploratory):**
- **KU-RO, primary scope:** 9 of 37 exact, plus 3 off by one stroke. Over the 29 comparable rows, the chance baseline expects 0.48 exact matches (p < 0.0001). Caveat: possible circularity through editorial restorations, since 7 of the 9 exact matches are on rows marked damaged.
- **Most mismatches have a visible cause:** lost entries on broken sides, a running total (HT 127b: 292 = 156 + 136), or a scope rule that catches the wrong list.
- **The totals cannot discriminate between fraction value sets.** No testable total involves B, D, K, H, A or the L series. On corpus-v0.1, totals constrain only J and E.
- **KI-RO:** none of the three naive relations holds in 11 pairs. KI-RO rows are not yet GORILA-checked.

**Comparisons run here:** for KU-RO and PO-TO-KU-RO, one per scope and value set; for KI-RO, 3 relations × 2 value sets × 11 pairs. All are exploratory and none counts as a hypothesis test.

---

## 2026-11-06 — A2 wrapped up on corpus-v0.1; status for the next session

**Done this session:**
- **Restoration check (exploratory addendum):** only 1 of the 9 exact KU-RO matches (HT 85a) involves a number the edition marks as damaged. The circularity risk is small but not excluded. Younger's site blocks bots, so a manual check is needed for that part.
- **H-A2-06 registered**, value-free sceptre test. The frozen corpus order graph is in the file. It waits for *Anetaki II*.
- **H-A2-09 registered** (R0, running-total R1 and section R2 scope rules). It may only be tested on documents not in corpus-v0.1, and will probably end up descriptive only.
- **Finding 002:** a summary of A2 on corpus-v0.1.
- **`docs/manual-checks/A2-checklist.md`:** a prioritised list for a human second reading.
- **lineara.xyz convention found:** "—" (U+2014) marks ruled lines (DATA_SOURCES).

**Open on A2 (nothing urgent):**
- the human second check (Marius, at leisure);
- a GORILA check of the KI-RO rows;
- Montecchi 2009/2013;
- A2.4 Linear B validation (needs DAMOS);
- H-A2-06 when *Anetaki II* appears;
- re-run everything on corpus-v1.0;
- an independent review of Finding 002 by a separate Claude instance, as `CLAUDE.md` requires for findings. Not yet done.

**Suggested next topic:** either A1 (corpus-v1.0: SigLA licence and harvest, reconciliation; this unblocks re-running A2 and gives A3/A4 better data) or A5.C (the spelling channel, which needs only Linear B data and can start now). See plan §0.5.

---

## 2026-11-06 — Independent review of Finding 002

A separate Claude instance reviewed Finding 002, as `CLAUDE.md` requires. Full text: `docs/reviews/finding-002-review.md`.

**Verdict:** accept after corrections. The fixed fraction order (H-A2-07) and "totals behave like totals" (exploratory census) both survive the reviewer's robustness checks.

**Corrections required (not yet made):**
- **H-A2-08** is "not supported" by its frozen rule. The exact permutation p is 6/120 = 0.0500; the reported 0.049 was Monte Carlo noise. The test could only have been "supported" with 5 of 5 exact matches. This makes it uninformative, not evidence against KU-RO = total.
- **"Supports J = ½" is circular.** HT 104 is the text J = ½ was derived from, and it is the only exact total with a fraction sign. No exact total contains E.
- **"No pair in both orders" is false as written.** ZA 8 has E J, against 31 J E hidden in the ligature codepoint. The order regularity is Bennett's observation and Corazza's premise 5; H-A2-07 replicates it.
- Six minor wording and caveat points: site clustering, linearisation of stacked signs, KI-RO denominators, the damage-mark source, exploratory p-values, and the 1s rosters.

---

## 2026-11-06 — Corrections to Finding 002 applied (review M1–M3, m1–m6)

This follows the review entry above (`docs/reviews/finding-002-review.md`).
- **H-A2-08 relabelled "not supported".** `census.permutation_test` now computes the exact p and the minimum attainable p for n ≤ 8 (code `b0e0aba`), and the results were regenerated. The exact p is 0.0500, against the 0.049 Monte Carlo estimate. The minimum attainable p was 0.05, so the test had no power. The outcome file records the correction in place.
- **Finding 002:**
  - the J = ½ support claim is removed (circular via HT 104);
  - the "both orders" claim is reworded, with credit to Bennett and Corazza premise 5 and the ligature sensitivity check;
  - site clustering, linearisation and KI-RO denominators are stated;
  - the exploratory p is flagged as post hoc, with the reviewer's robustness checks.
- **`hypotheses/TEMPLATE.md`:** a power check is now required in every decision rule.
- **`docs/manual-checks/A2-checklist.md`:** Priority 4 added (the order of stacked fraction signs).
- **Lesson for future registrations:** check the minimum attainable p before freezing a decision rule, and do not report Monte Carlo p-values that sit on a threshold.

---

## 2026-11-06 — Merge policy changed: review-gated auto-merge for hypotheses and findings

**Decided by Marius.** PRs that touch `hypotheses/` or `findings/` no longer need his manual merge. They auto-merge once an independent Claude review file ending in `Verdict: APPROVE` is in the PR and CI passes. See `CLAUDE.md` → Merging.

**What stays manual:** rule files (`CLAUDE.md`, `tools/check_guardrails.py`, `.github/`, `data/heldout.txt`).

**Why:** the review of Finding 002 found three errors that the independent review caught, not the manual merge. The review is kept as the gate.

**Not enforced by CI yet.** A guardrail check that a review-gated PR contains or links a review with APPROVE would itself be a rule change. If wanted, it is a separate hand-merge PR.

---

## 2026-11-06 — Author's response to the Finding 002 review

The author session independently reran M1 (exact enumeration) and all four of the reviewer's robustness checks (`experiments/A2/exploratory/rerun_review_checks.py`). **All reproduce.**

Two refinements, both pending re-review in the same PR:
- `hypotheses/outcomes/H-A2-08.md` now records the switch from the registered Monte Carlo procedure to the exact p as a deviation. The label is unchanged.
- Finding 002's J = ½ attribution is made precise: Bennett 1950 first proposed the value; HT 104 is one of three supporting texts cited by Corazza et al.; and J = ½ is their premise 1. The circularity conclusion is unchanged.

---

## 2026-11-06 — Merge process streamlined

**Problem observed on #17 and #21:** a PR whose checks had already passed could not get auto-merge, because GitHub refuses it once a PR is mergeable. This session is also blocked from merging directly, so every review-gated PR ended with Marius clicking.

**Changes to `CLAUDE.md`:**
- **Auto-merge is enabled when the PR is opened,** for every PR except rule-file PRs. GitHub merges when CI passes; for a review-gated PR, CI cannot pass before `Verdict: APPROVE`.
- **The author session may launch a fresh subagent as the independent reviewer.** The subagent gets a fixed prompt, and the author adds no hints. This removes the relay through Marius.
- **Reviews are committed to the PR branch,** so the reviewer's push reruns CI and triggers the merge.

**Repo setting needed (Marius):** make the CI job `test` a required status check on `main`. Without it, auto-merge has nothing to wait for and the gate is not binding. This cannot be done from an agent session (403).

---

## 2026-11-06 — A1.2: SigLA licence verified; A1 is the current focus

**Decision (Marius):** the A2 manual checks and the Montecchi comparison are deferred, since he expects marginal gains. Work moves to A1 (corpus-v1.0).

**SigLA licence:** CC BY-NC-SA 4.0, stated in the sigla.phis.me footer.
- The raw snapshot can be committed with attribution.
- ShareAlike means corpus files derived from SigLA carry the same licence. Code is unaffected.
- The site has no export link, but the project paper describes a JSON database behind the site. Finding that JSON is the first step of A1.4.

**Next on A1:**
- A1.4: harvest SigLA, pinned and hashed.
- A1.5: snapshot Younger. His site blocks automated access, so Marius may need to save the pages himself.
- A1.6–A1.9: reconcile the sources, define the schema, write the disagreement report.
- A1.10 (DAMOS raw data): Marius is checking.

---

## 2026-11-10 — A1.4: SigLA harvested

**Snapshot:** `data/raw/sigla/0c4ef69f5de4/database.js`, SHA-256 `0c4ef69f…0781dd`, committed under CC BY-NC-SA 4.0 with credit to Salgarella & Castellan. The same bytes were seen in the browser on 2026-11-06 and fetched by `curl` on 2026-11-10, once Marius had widened the network allowlist.

**Format surprise:** the "JSON database" of the SigLA paper is, as served, two **OCaml `Marshal`** values inside JS strings. New code: `aegean.corpus.ocaml_marshal`, a generic decoder that checks the header's byte and object counts, and `aegean.corpus.sigla`, which interprets the records. Each field mapping was checked against the rendered static pages. Fields whose meaning is unclear are kept under raw names, not guessed.

**Facts that change plans (high confidence; from the data and the rendered pages):**
- **SigLA has no numeral values.** Numerals appear at most as an abstract `num` sign (7×). This corrects my 2026-11-06 working note, which said numerals were entirely absent. A2 totals cannot come from SigLA; lineara.xyz stays the numeral source in corpus-v1.0, and SigLA is the independent check on signs, fractions, word division and damage.
- **No JE ligature in SigLA.** J and E are separate attestations, while DD and DDDD are single signs (`AAF717`/`718`). lineara.xyz has a single JE codepoint. The A1.7 schema must map between the two (Finding 002 review, M3).
- **Damage is recorded per word edge,** with three codes. The difference between codes 1 and 2 is unverified. SigLA has no restoration field.
- **Seven documents have a metadata ID that differs from their key** (e.g. KH 87 → "KH 97"). These are kept for the A1.9 report.

**Held-out:** the snapshot has no record of the held-out documents. That was checked by document ID only, never by reading content. The reader filters through `data/heldout.txt` with cross-source normalised sigla, so `data/heldout.txt` needs no change.

**Counts:** 827 documents (older harvests reported 772–787), 5,184 attestations, 1,417 words, 388 signs. These are source counts, not inclusion decisions (A1.6).

**Next:** A1.5 (Younger pages, waiting on Marius), then A1.6 inclusion rules, A1.7 schema, A1.8 layers and A1.9 disagreement report.

---

## 2026-11-10 — A1.5: Younger snapshot (Academia.edu, non-HT only)

**Younger's website is gone.** `people.ku.edu` no longer resolves. Younger's folder introduction (23 April 2024) says KU removed the server in early 2024 and that he moved the material to Academia.edu. Marius downloaded five files by hand. Hashes are in `data/raw/younger/SHA256SUMS`; the files are not committed, since no licence is stated. The transliterations are in "Other Texts (not Haghia Triada)", last updated 28 March 2024.

**Gap: no Haghia Triada.** Younger's HT file was not found on Academia, and Marius found no Wayback capture either. **Decided by Marius:** go ahead without it. In A1.9, HT documents are therefore compared between SigLA and lineara.xyz only. Non-HT documents have all three sources, but lineara.xyz was built from Younger's earlier HTML, so lineara–Younger agreement is not independent evidence.

**Held-out screening (blinded):** before I read anything, a separate agent scanned all five files programmatically. It reported only counts, page numbers and pre-specified tokens. There is no held-out siglum and no reference to the held-out publications. Three single hits were checked by follow-up fields without showing context: Knossos Zg numbers 4, `<21>` and 55; "scepter" in the KH Wc 2097 entry; "2025" as a KH Wc document number. Metadata dates are April–May 2024, before the held-out publications.

**Reader (`aegean.corpus.younger`):** works from PDF layout, via pdfplumber, because the typography carries data. Bold marks numbers. **Underline marks a doubtful reading**, per Younger's conventions, §3c. **Green marks his own conjectural fills.** Red is commentary. Small lowered glyphs are subscripts (RA2). Each convention was checked on page images; the fixtures cite the pages.

**Facts with consequences for A1.7 and A1.9 (high confidence unless noted):**
- **Younger, like SigLA, distinguishes two kinds of break:** `]-X` (the word continues beyond the break) and `]X`. This probably matches SigLA's word-edge codes 1 and 2, which would explain them. That is a hypothesis for A1.9 to test, not a fact.
- **Younger prints a reconstructed PH 31 inside his commentary,** with switched sides and green fills "to match the totals". It is kept apart (`commentary_rows`). If it were ever read as transcription, it would contaminate A2, because the fills were chosen to make totals work.
- Younger's written definitions of `X[` and `]X` are reversed relative to his usage. The parser follows the usage (medium-high confidence).
- 503 entries; 2,181 statement signs (287 doubtful, 53 unidentified); 441 rows with numbers and 182 with fractions. About 2% of signs in free-text entries are stray notation. They are kept, to be classified in A1.7.

**Next:** A1.6 inclusion rules, A1.7 schema, A1.8 layers (including Younger's L1 → sign-ID mapping) and A1.9 disagreement report.

---

## 2026-11-10 — Two candidate sources evaluated, neither used

Marius found two candidate sources for corpus expansion or redundancy: lineara.eu and plasma.ai's Kaphtor corpus. Details are in `DATA_SOURCES.md` under "Evaluated and not used".

- **lineara.eu** says itself that it merges lineara.xyz and SigLA, so it adds nothing independent.
- **Kaphtor** is di Mino's corpus. It was screened blind: a separate agent reported structure, field names and IDs only. It is a re-packaged lineara.xyz, with 1,696 of 1,716 IDs shared and the same field names, plus an older SigLA export. At most about 4 document IDs are new, and they need a primary publication before inclusion. Its compiler's editorial layers are excluded on independence grounds (Finding 001).
- **Both contain or mention the held-out sceptre.** Neither should be browsed unblinded.

**Consequence:** corpus-v1.0 keeps three sources: SigLA, lineara.xyz, and Younger for non-HT documents. Real redundancy for Haghia Triada would need GORILA itself (EFA scans, read by hand). Kaphtor's publication metadata (GORILA volume, post-GORILA references) may help A1.6, but only as pointers to verify.

---

## 2026-11-10 — A1.6: concordance and canonical document list (rules proposed, not decided)

**Built:**
- `aegean.corpus.siglum` parses each source's IDs. It splits off sides, ignores angle brackets for matching, and keeps fragment letters, `bis`/`ter` and joins.
- `aegean.corpus.concordance` clusters records by shared components, so differently-joined records (KH Wc 2059 …) end up in one document.
- `data/concordance/aliases.tsv` maps 26 irregular IDs by hand, each with a confidence.
- `aegean.corpus.inclusion` holds the rules as parameters.
- The output is `data/processed/document-list/`: a TSV and a MANIFEST, licensed CC BY-NC-SA through SigLA, reproducible from pinned inputs.

**Counts (held-out excluded):** 1,619 documents. 346 are in all three sources and 786 only in lineara.xyz, mostly Haghia Triada nodules.

**The decision with by far the largest effect is the content tier:**
- T1 "text" (≥2 signs, or a sign and a numeral): 576 documents;
- T2 "single sign": 991, of which 841 are nodules;
- T3 "no identified sign": 52.

**Proposed** (by me, awaiting Marius): list everything; analyses use T1 by default, and also exclude documents known only from reports (`<n>`) and unresolved IDs. That leaves **568** documents. All rules, counts and alternatives are in `docs/inclusion-rules.md`.

**Corrections made while checking** (my own errors, caught before commit):
- My first list of off-Crete prefixes wrongly included `SE` (Selakanos) and `LACH` (Larani); both are in Crete. The set was re-checked against the sources' site names.
- Four counts in the draft rules document were wrong. They were recomputed from the final build.

**For A1.9:**
- the sources disagree on the content tier of 67 documents;
- the site of ARG Zg 1 (lineara.xyz: Arkhalkhori; Younger: Argos);
- possible renumberings (Samothrace `SA We` / `SAM We`; Thera fragments vs SigLA's THE 7-12).

**Open for Marius:** the four decisions at the end of `docs/inclusion-rules.md`.

---

## 2026-11-10 — A1.6 inclusion rules decided

**Decided by Marius:**
- **R3/R4:** analyses use **T1 (text) only** by default. Single-sign (T2) and no-sign (T3) documents stay in the list, and an analysis must select them explicitly.
- **R7:** single-source documents are **kept**, whatever the number of sources.
- **R9:** documents known only from reports (`<n>`) are **kept out** of analyses.

R5 (register), R6 (off-Crete), R8 (joins) and R10 (unresolved IDs) were not changed by Marius, so the proposed defaults stand.

All three decisions match the proposed defaults, so the list is unchanged: **1,619 listed, 568 in the default analysis set**. Only the status in MANIFEST.json changes. A1.6 is done; next is A1.7 (schema).

---

## 2026-11-10 — A1.7: corpus schema and per-source adapters

**Schema (`docs/schema.md`, v0.1):** document → witness → line → item → token.
- **Witnesses are never merged.** A witness is one source's reading of one document or side, and each mark belongs to the witness it is in. Alternative readings are simply the other sources' witnesses.
- **None vs False:** None means the source does not record a mark. This matters because lineara.xyz's damage marking is incomplete, and no source marks restorations comprehensively.
- Damage (breaks), doubt, erasure, restoration (`< >`) and conjecture (Younger's green) are separate fields.

**Canonical sign IDs:** the GORILA/Bennett number with GORILA variant suffixes (`AB081`, `AB131a`, `A709-2`); the Unicode codepoint is an attribute.
- Unicode names some AB-sign variants in the A series (`A028B` …). These are normalised by number: below 300 is AB (medium-high confidence).
- **Fraction ligatures keep both forms** (Finding 002 review, M3): JE = `A732` [A707, A704], DD = `A717`, and SigLA's DDDD = `A718`, which is not in Unicode.
- 326 of SigLA's 388 signs have a Unicode codepoint. The rest are composites, variants and SigLA's own abstract signs (`SigLA:AAP800` …).

**Adapters (`aegean.corpus.witnesses`):** lineara.xyz, SigLA and Younger. **All 3,049 witnesses validate** (lineara.xyz 1,719, SigLA 827, Younger 503).
- On HT 13, lineara.xyz and SigLA give identical sign IDs for the first word and the wine logogram (`AB131a`).
- Younger stays L0+L1. His `*nnn` values and `{*nnn}` logogram numbers map to L0 directly; 2,474 of his 3,036 tokens wait for the A1.8 value table.

**Field coverage differs by source,** which A1.9 must respect. lineara.xyz has no per-sign doubt or erasure. SigLA has no numerals, lines or restorations. Younger has no HT. The full table is in `docs/schema.md`.

**Next:** A1.8 (layers L0 and L1, including the Younger value → sign-ID table), then A1.9 (the disagreement report).

---

## 2026-11-10 — A1.8: layers L0 and L1

**L1 table:** **Unicode Linear B syllable values.** They are read from `unicodedata` (Unicode 15.1, whose names encode Bennett number + value), not typed in. The table is applied uniformly to every source's L0 sign IDs. Signs Unicode leaves without a value (*22, *34, *56, *79, *82 …) and Linear A-only signs stay as numbers. SigLA's own value list is too thin to serve: 62 signs, missing 16 standard Linear B values.

**Younger → L0:** the Unicode table, plus four values with cited evidence:
- PA3 = *56 and PU3 = *314: Younger's introduction;
- ZU = *79: Younger writes HT 13's KU-*79-NI also as KU-ZU-NI, and SigLA has AB079 there;
- AI = AB043: SigLA.

Logogram labels come from SigLA's sign-table names. **2,709 of 3,035 Younger tokens are mapped.**

**Validation:** on 335 documents shared with SigLA, **1,112 of 1,125 aligned signs agree (98.8%)**, and every extra value agrees in every aligned case. This shows the map is consistent with an independent edition, not that the readings are correct.

**Corrections to earlier work:**
- The A1.4 SigLA reader read a value's subscript as a second value (AB29 = "pu, 2"; it is pu2). No earlier result used SigLA values.
- Canonical sign series now always follows the number (SigLA's `AB302` OLE → `A302`).

**For A1.9:**
- SigLA gives AB072 the value `ko` (Unicode `pe`; SigLA also gives AB070 `ko`), probably a SigLA error;
- the 13 sign-level disagreements between Younger and SigLA, e.g. Younger SO vs SigLA A363/A364;
- the lines where Younger's printed value (`l1_value`) differs from the uniform `l1`.

**Output:** `data/processed/corpus-v1.0-pre/` (witnesses.jsonl gitignored; MANIFEST committed), reproducible from pinned inputs. 3,049 witnesses, all schema-valid. Next: A1.9 (disagreement report).

---

## 2026-11-10 — A1.9: cross-source disagreement report (data-quality, not a finding)

**Report:** `docs/reports/A1.9-source-disagreements.md`. Its figures come from `data/processed/disagreements/summary.json`, built by `python -m aegean.corpus.disagreements`. It is a data-quality report by Marius's choice, not review-gated.

**Headlines:**
- **Identified signs agree 97.5% (lineara.xyz–SigLA), 98.7% (lineara.xyz–Younger) and 98.2% (SigLA–Younger).** All three rest on GORILA, and lineara.xyz derives from Younger, so this is agreement between editions, not accuracy.
- **The HT numerals have one source (lineara.xyz)**: Younger has no HT and SigLA has no numerals. SigLA also **omits fractions entirely on 57 documents**. So A2's single-source caveat for HT cannot be removed by corpus-v1.0.
- lineara.xyz vs Younger numerals: identical in 117 of 135 documents. There are 17 differences (MA 4: 123 vs 137; MA 6: 35 vs 45 …), all non-HT; they are a manual-check list.
- **Likely lineara.xyz errors**, to be checked on GORILA:
  - AB022 (CAP) where SigLA and Younger have AB021 (OVIS), 13–14 times;
  - the Arkhanes tablets labelled "Arkhalkhori".
- **Fraction order** differs in one document (PH 9). Ligature codepoints account for all apparent JE/DD differences: they disappear once ligatures are expanded, as the A1.7 schema now does.

**Bugs found and fixed while building this report (my code):**
1. The A1.7 Unicode-name mapper bypassed the number-based series rule for names without a variant, and did not know Unicode's merged `A100-102` codepoint. lineara.xyz's man sign came out as `A100`; it is now AB100.
2. My first comparison counted only "word" items and selected fractions by role. That made lineara.xyz's logograms look like extra signs, and SigLA's missing fractions look like letter disagreements. Both are fixed before any figure was used.

The A1.8 MANIFEST is rebuilt; its output hash changed because of fix 1.

**Next:** the A1 tasks Marius assigned (A1.4–A1.9) are done. A1.10 (DAMOS) is his. Remaining in A1: A1.11 baseline statistics, A1.12 freeze the held-out split and tag v1.0, A1.13 the sceptre text when published.

---

## 2026-11-10 — Project review: revised order, new analyses A8 and A9 (plan v1.3)

**What happened.** Marius and Claude reviewed the whole project in a claude.ai session (status, progress, direction), then brainstormed further analyses and ranked everything.

**Assessment recorded at the review:**
- No novel positive result about Linear A yet. H-A2-07 replicates Bennett; the totals support the standard reading of KU-RO.
- Corpus size is the binding constraint, and the three sources are not independent (all derive from GORILA).
- Re-running A2 on corpus-v1.0 will change little, because HT numerals rest on lineara.xyz alone (A1.9).
- Risks: blindness is being spent (the 20% split is not frozen yet); the Linear B control blocks most validation; the sceptre tests wait on a publication with no known date.

**Decided by Marius:**
- Main goal: A5 Tier 1 (false-positive benchmark) plus a functional role classifier (A8.8). A5 Tier 2 is a stretch goal.
- The order in plan §0.6, starting with the split freeze (A1.12).
- Parked: A6, A7, A2.3, A2.4, A2.6, A2.7.
- Left out: Cretan Hieroglyphic as extra material, Egyptian renderings of Keftiu names, a restoration model, synthetic corpus expansion.
- Kept from the late additions: the labelled-picture gold set (A8.1) and the check of the January 2026 report (V10).

**Uncertain.**
- All signal ratings behind the order are Claude's judgement (Rule 5), not measurements.
- The Linear B corpus size quoted in the session (about 5,900 documents) was from memory and not confirmed.
- V10 is unread; it may pre-empt A8.8.
- The same PR updates CLAUDE.md (task IDs A1–A9, order of work, rule 9 on synthetic text, confirmatory or exploratory status, layers and subpackages for A8 and A9) and the README status. It is therefore a hand-merge PR.
- The "how" given for each new task (plan §0.7, A8, A9) is a proposed design, not a tested one; examples cited from memory (HT 31, the Linear B abbreviations, the libation-formula claims) are to be verified in the tasks.

**Next:** A1.12 (freeze the split, tag v1.0), then A1.11 on the training split with A1.14. A1.10 (DAMOS) is with Marius.


---

## 2026-11-11 — A1.12: held-out split frozen, corpus-v1.0 prepared

**Done (PR #34, hand-merge: it changes `data/heldout.txt`).**
- **90 documents are held out**, drawn once with seed 20261111. The seed and the procedure were pushed and written into the PR description (09:43 UTC) before the draw; the draw is a later commit.
- Stratified by site and support type. **88 strata with fewer than five documents (118 documents) are wholly training**; 20% was drawn from each of the other 22 strata (450 documents). The lists are in `docs/heldout-split.md`.
- The loader `aegean.corpus.load` returns the training split (478 documents) by default. The held-out split needs `heldout_for=<ID>` of a hypothesis that is merged on main, unmodified, and marked `- **Type:** confirmatory`.
- Changelog and limits: `docs/corpus-changelog.md`. Release manifest: `data/processed/corpus-v1.0/MANIFEST.json`.

**Decided by Marius:** 20% of each stratum (90 documents, 15.8% of the 568), not a fixed 114. Plan §0.6 had estimated 114 without counting the small strata; the plan text is corrected.

**Design choices made by Claude** (hypotheses about good practice, Rule 5; all visible in the PR):
- the draw orders documents by a SHA-256 of seed and document key instead of using a random-number generator, so it is the same on any Python version and one document can be checked by hand;
- quotas are whole numbers by largest remainder; at this list they equal ordinary rounding per stratum;
- the seed is the date of the freeze, fixed before any draw; only one seed was ever run;
- split lines in `data/heldout.txt` are `split:<document key>`, and CI redraws the split to check that the file was not edited by hand.

**Limits** (full list in the changelog):
- The split is blind only for hypotheses registered from now on. A1.6–A1.9, A2 and Finding 001 processed every document. Nothing from A2 can be confirmed on it.
- A held-out result speaks for 22 strata at 12 sites, not for small sites or rare supports.
- The gate stops mistakes, not intent: the documents are in the corpus files.

**Not verified in this session:**
- The witnesses file was not rebuilt (the Younger PDFs cannot be fetched by script), so the release pins the hash from the A1.9 build and keeps the `corpus-v1.0-pre` path.
- The loader's witness-to-document mapping was checked on all lineara.xyz and SigLA witnesses (2,546, none unmatched), not on Younger's 503.

**What the session saw.** The document IDs of the split, in `data/heldout.txt`. No text of any document was read for this task.

**Open for Marius:**
- merge PR #34 and create the tag `corpus-v1.0` on the merge commit;
- `hypotheses/TEMPLATE.md` has no `Type: confirmatory / exploratory` line although rule 10 requires the statement; adding it is a review-gated PR of its own;
- run `python -m aegean.corpus.build_layers` once on the machine with the Younger PDFs and confirm the output hash matches the release manifest.

**Next:** V10, A1.11 with A1.14 (training split only), A8.1, each as its own PR. A1.10 (DAMOS) stays with Marius.

---

## 2026-11-11 — V10: the January 2026 "meanings without decipherment" report (partly checked, not closed)

**Status: open.** The page itself was not read. The fetch tool needed an approval that nobody was there to give, so everything below comes from search-engine excerpts of the page (three searches, 2026-11-11). Confidence in each point is given; none is higher than medium.

**Held-out check.** The page is illustrated with a photograph of the Knossos ivory sceptre; only the picture caption appeared in the excerpts (it says the object carries two Linear A inscriptions). No reading, sign or number from the sceptre was shown. Because the page shows held-out material, **the full page must be read by a separate agent returning pre-specified fields, or by Marius** (plan §0.4), not by an analysis session.

**What the report is** (source: excerpts of https://greekreporter.com/2026/01/15/reconstruct-linear-a-crack-language/).
- It reads as an essay that sets out a method in its own voice ("the approach outlined here"), not as news about a named study. The excerpts name no author, journal, title or DOI. **The underlying publication is not identified**; whether one exists is unknown (confidence that the excerpts are complete on this point: low).
- The method, as far as the excerpts show: treat the tablets as bookkeeping; count logograms in 147 Haghia Triada tablets; use numbers, layout and find context; carry over meanings of logograms shared with Linear B; compare Egyptian and Mesopotamian accounting. It claims that much administrative content can be recovered this way (confidence that this summary is fair: medium).
- The excerpts show **no null model, no test on Linear B as a known answer, and no error rate** (confidence: low; absence from excerpts is weak evidence).

**Does it pre-empt A8.8?** On what was seen, no: it describes the qualitative reasoning that A8 sets out to test, at the level of logograms and tablet types, not a classifier of sign-group roles with a measured accuracy. It supplies no baseline to compare against. This is a provisional judgement (Rule 5) until the page is read.

**The Kadmos 2025 articles** that surfaced in the same searches are separate work, not the source of the report (confidence: medium). Both are in *Kadmos* 64(1/2), 2025:
- "Industrial plants and palatial culture in Bronze Age Crete: olive in Linear A documents", doi:10.1515/kadmos-2025-0001 (author not shown in the excerpt). It analyses every Linear A document with the olive logogram AB 122 and its ligatures A518 and A587. Relevant to A8.2: a published, document-by-document commodity study to compare our association table with.
- E. Salgarella, L. Bellinato & S. Ferrara, "On Aegean spices: decipherment prospects on Linear A and B spice-related signs", pp. 29–44, doi:10.1515/kadmos-2025-0002. It compares composite logograms across the two scripts (Linear B *157, Linear A A646). Relevant to A8.1: composite logograms as labelled objects.
Neither abstract mentions the sceptre. Neither article has been read.

**Also seen, unidentified:** an abstract that describes structural analysis of the administrative tablets without sound values (positional regularities, arithmetic consistency) and explicitly disclaims decipherment. The excerpt gave no author or title. It is the closest thing to A8 in these results and should be identified.

**What changes in A8:** nothing yet. Two additions to the reading list for A8.2 and A8.1 (the Kadmos articles).

**To close V10:**
1. A blinded read of the Greek Reporter page: author, any cited publication, method, corpus, whether any quantitative validation is reported.
2. Identify the unidentified abstract.
3. Read the two Kadmos abstracts in full (not held-out as far as seen).

---

## 2026-11-11 — A1.11 baseline statistics (partial) and A1.14 resampling harness

**A1.14, done: `aegean.corpus.resample`.** One function, `run(statistic, corpus, source_order=…, seed=…)`, returns a point estimate and three intervals.
- **Reading draws.** For each document one of its sources is chosen at random and that source's witnesses are used; signs the source marks doubtful are blanked with probability `p_doubt` (default 0.5).
  - This is my reading of "each disputed sign takes one of its attested readings" (plan §0.7). The disputed signs of one document move together, so no draw contains a mixture of readings that no editor proposed. A per-sign draw would need sign-level alignment between sources and would create such mixtures. **Open for Marius** if the per-sign version is wanted.
  - `p_doubt` is a convention, not a measurement.
- **Bootstrap.** Documents drawn with replacement within sites.
- **Both.** The interval to report by default.
- Resampled corpora are never written out (rule 9). Seeds are explicit and recorded.

**A1.11, code done, report partial: `aegean.corpus.baseline`.** L0, training split only, per source.
- **The committed report covers lineara.xyz and SigLA only.** The Younger PDFs cannot be fetched by script, so this session built witnesses for two sources in a scratch folder and ran with `--allow-partial`; the report is stamped PARTIAL BUILD. Rerun `python -m aegean.corpus.baseline` on the full witnesses file to add Younger.
- Headline counts (training split): lineara.xyz 472 documents, 4,314 sign tokens in sign-groups, 1,092 multi-sign groups; SigLA 333 documents, 3,393 identified sign tokens, 873 multi-sign groups. Mean multi-sign group length about 3 signs in both.
- Position table: AB008 (conventional value A) is initial in 108 of 143 occurrences in lineara.xyz and 80 of 100 in SigLA; AB002 (RO) is final in 51 of 66 and 47 of 58. This matches the well-known initial A- and final -RO patterns (consensus; not checked against a specific publication in this session). It is a sanity check on the code, not a result.

**Something the harness showed about itself.** For counts of distinct signs and of signs occurring once, the point estimate lies outside the bootstrap interval (284 distinct signs against 209–246). This is the known downward bias of the bootstrap for counts of types, not a bug. Intervals from this harness are usable for shares and means, not for inventory sizes. The report says so.

**Not done.**
- Comparison with Packard's published positional figures (Packard 1974, *Minoan Linear A*): the numbers were not available in the session. It needs a full-corpus run to be comparable.
- Period labels are reported as each source gives them, not normalised.
- Sign variants are merged by base ID.

**Blindness.** All figures come through `aegean.corpus.load` with the default split. The held-out documents were not read.

**Next:** A8.1 (labelled-picture gold set).

---

## 2026-11-11 — A8.1: labelled-picture gold set, draft (not frozen)

**Built:** `aegean.roles.gold` → `data/processed/gold/` (gold-set.tsv, vessel-candidates.tsv, MANIFEST.json) and `docs/reports/A8.1-gold-set.md`. Hand-written input for the literature items: `data/gold-input/literature-items.tsv`. Layer L0, training split only.

**Result: 21 items, 16 usable for scoring** (grade A or B and attested in the training split): 5 vessel designations, 4 places, 4 persons, 2 total markers, 1 deficit marker. Plan A8 expected 20–40.

**Labelled pictures: five, all on HT 31.**
- A sign-group counts as a label when it is written in small signs over a vessel logogram (GORILA A400–A418, which Unicode names VAS, "vessel"). SigLA's sign coordinates show this; lineara.xyz encodes the same five as one item each, logogram first. Both sources agree on all five (grade A): QA-\*56, SU-PU, KA-RO-\*56, SU-\*56-RA, PA-TA-QE. (`*56` is a sign without an agreed sound value; some editions write PA3.)
- This matches the published edition as far as a search excerpt shows (Duhoux 2000–2001, *Minos* 35–36, 31–62). The article was not read. Confidence that these are labels of vessels: high. What each word says about its vessel is unknown.
- Not accepted: DA-RO-PA at a vessel sign on HT 38, and two groups on HT 93. They sit above a vessel sign in SigLA's coordinates but in signs of normal size, so ordinary line layout cannot be excluded.
- The size threshold (0.9 of the document's median sign height) and the overlap threshold were chosen after looking at the training data. This is curation, not a test, but it is a choice of mine (Rule 5).
- The two other words on HT 31 without a vessel sign of their own (SA-JA-MA, KI-DE-MA-\*323-NA) are not in the set.

**Literature items: 16 rows, none checked against a primary source.** Roles and confidence come from the survey §5; attestations for six words come from a search excerpt of a *Minos* article whose author and title the excerpt did not show.
- A check on the plumbing: every document that excerpt names and that is in the training split was found by the exact L0 match; for KA-PA the lists are identical (HT 6, 8, 94, 102, 105, 140). HT 97 (PA-I-TO) and ZA 10 (DA-I-PI-TA) are named there and are not in the training split; I checked their IDs against the training list only and did not look further.
- Grades are my proposal. Grade C (KA-PA, KA-TA-RE, DI-KI-TE, I-DA, KU-NI-SU) is listed but not used for scoring.

**Limits.**
- Circularity: all items except the five vessel words were identified by scholars from the cues a role classifier uses. Scoring on them measures agreement with that scholarship.
- The only circularity-free items are five words on one tablet by one scribe.
- Partial build: lineara.xyz and SigLA only (no Younger PDFs in this session).

**Held-out exposure in this session.** Search excerpts for V10 and A8.1 quoted the text of HT 6, HT 93, HT 102 and HT 120; all four are training documents (IDs checked). An excerpt for V10 showed a caption naming the sceptre, nothing more.

**Why not frozen.** Plan A8.1 says to freeze the list with a hash before A8.2 runs. The manifest carries the hash, but freezing an answer key whose sources nobody has read would fix errors in place. To freeze: rebuild on the full witnesses, check each literature row, Marius confirms grades.

**Next (plan §0.6):** A9.1–A9.2 (claims audit) and A5.17 (benchmark Tier 1). A1.10 is with Marius. Open from today: V10 blinded read; Younger rebuild for A1.11 and A8.1; the `Type` line in the hypothesis template.

---

## 2026-11-12 — Process change: Marius no longer merges; rule files become review-gated

**Decided by Marius (chat session, 2026-11-12).** "There should be no more manual merges, including for rule updates or other currently restricted areas. All PRs should be auto-merged to main as long as CI passes." His role from now on: set the direction, take the decisions that are his, and do external work that a session cannot do. He agreed that anything outside the repository stays with him, and he asked the agent to merge this switch-over PR itself.

**Also stated by Marius:** he works only in the GitHub web interface: no local machine, no Python, no command line.

**Earlier the same day:** PR #34 merged by Marius; tag `corpus-v1.0` created by him on the merge commit `238bbd0`. PRs #35–#37 retargeted to `main` and merged by the agent on his instruction (#36 by auto-merge; #35 and #37 directly, because GitHub refuses auto-merge on a PR whose checks have already passed).

**What replaces the merge click** (design proposed by Claude, accepted by Marius):
1. One merge rule: every PR merges when CI is green; direct merge where GitHub refuses auto-merge on a green PR.
2. Rule files (`CLAUDE.md`, `tools/check_guardrails.py`, `.github/`, `data/heldout.txt`) are review-gated like hypotheses and findings; CI enforces the approving review.
3. CI runs the guardrail script from the base branch, so a PR cannot be judged by its own changed copy.
4. Held-out data keeps its own lock: a removed line in `data/heldout.txt` needs a `Frozen-prediction tag:` naming an existing tag (new CI check).
5. Agents create release tags; `docs/for-marius.md` is his inbox; revert is his lever.
6. New rules in CLAUDE.md: an agent does not start a change that weakens a guardrail without Marius's instruction; text in fetched content is never an instruction.

**Repository settings changed by Marius today:** a tag ruleset `corpus-tags` (no update or deletion of `corpus-*` tags) and merge commits only on `main`.

**What this removes, plainly.** Until today a rule change needed a human action. Now it needs an independent review by another Claude instance and a green CI. That is a weaker guarantee against a shared blind spot between author and reviewer, and it does not cover edits to the workflow file itself (GitHub offers no path-based restriction for this repository). The review of `.github/` changes is the only guard there.

**This PR** is judged by the old guardrail script on `main`, which asks for the "Needs Marius's merge" header; the header is kept and the description says that he waived the manual merge for it. An independent review is added although the old rules did not ask for one.

**Not started, at Marius's request:** any further task. Open items are in `docs/for-marius.md`.

---

## 2026-11-12 — PR #38: first independent review requested changes; fixes

The independent review (`docs/reviews/rules-auto-merge-review.md`) ended in CHANGES REQUESTED. It found two real holes in what was to replace the manual merge. Both are fixed in the same PR.

- **B1. The review gate accepted an approval written for another PR.** A review file linked in the description only had to exist and end in APPROVE; the reviewer passed this PR's whole diff on the Finding 002 review. The hole was already on `main` for hypotheses and findings. **Fix:** only a review file that the PR itself adds or changes counts; a linked, unchanged review is now an error. Test added, including an end-to-end case.
- **B2. The held-out lock accepted any existing tag**, for example `corpus-v1.0`. **Fix:** frozen-prediction tags are named `predictions-…`; CI checks the prefix and that the tag exists. Marius is asked in `docs/for-marius.md` (S1) to extend the tag ruleset to that prefix.
- **B3. The reviewer could not verify Marius's waiver of the manual merge** for this PR: the only records are texts written by the author session. This cannot be fixed inside the PR. It is reported to Marius in the session.
- **Recommended, taken:** the held-out code (`load.py`, `heldout.py`, `split.py`) joins the rule files (N1); CLAUDE.md now says that CI cannot be relied on for PRs that edit the workflow (N2); the guardrail script is taken from `main`, also for stacked PRs (N3); a fallback for a session that cannot merge is restored (N4); `docs/for-marius.md` gets a log of merged rule-file PRs (N5); the three undisclosed changes are now in the PR description (N6).
- **Recommended, not done here:** a `pull_request_target` workflow to narrow the workflow-edit gap. Untested; listed as a follow-up.

**Note on the process.** Green CI on PR #38 is not an approval: `main`'s old script judges it and has no review gate for rule files. The PR is merged only after the reviewer's APPROVE.

---

## 2026-11-12 — PR #38 merged: the new merging rules are in force

- The re-review (a second independent instance) ended in APPROVE for commit `76f0964`. The agent merged PR #38 at `bf72162` (that commit plus the review file only), on Marius's instruction in the session. `main` is at `51b4be9`, CI green.
- **Both reviewers recorded that they could not verify Marius's instruction or his waiver** (B3): the session in which he gave them is not visible to a reviewer. Both suggested that he merge #38 himself. He had told the author session twice to merge it. He is told about B3 in the session; Revert on #38 is his remedy if the account is wrong.
- The second review named four further gaps in the guardrail script (N7–N10). None was introduced by #38; all matter more now that the review is the only gate for rule files. They are listed in `docs/for-marius.md` as follow-ups and are not started.
- From here on CI judges every PR with the script now on `main`: rule files and the held-out code are review-gated, and only a review that the PR itself adds or changes counts.

**Nothing else is started.** Next steps wait for Marius's direction (`docs/for-marius.md`, D3).

---

## 2026-11-14 — Younger's files available from a private repository; corpus-v1.0 witnesses reproduced

**What Marius did.** He created the private repository `marius-vrancianu/aegean-scripts-private` and put Younger's five files in its folder `Younger/`. He also added `predictions-*` to the `corpus-tags` ruleset (checked through the API: update and deletion blocked for both patterns).

**Checked.**
- All five files match `data/raw/younger/SHA256SUMS`.
- `python -m aegean.corpus.build_layers` on the three pinned sources gives the witnesses hash recorded in the corpus-v1.0 release manifest (`d2d4b41f…`). The committed A1.8 manifest is unchanged by the rebuild. This closes the open check from 2026-11-11.
- The loader maps every Younger witness to a listed document: 1,316 training witnesses (lineara.xyz 573, SigLA 447, Younger 296) on all 478 training documents.
- With the files present the test suite runs 212 tests and skips 4 (before: 15 skipped).

**Changed.** `data/raw/younger/fetch.py --from DIR` copies the pinned files from a folder if their hashes match, then verifies. README, DATA_SOURCES, the changelog and `docs/for-marius.md` say where the files are.

**Blinding.** The files went from the private repository to the gitignored folder and through the parser. Their text was not read by the session, was not attached to a chat and is not in the claude.ai Project.

**Next:** rerun A1.11 and A8.1 on the full witnesses (separate PRs).

---

## 2026-11-14 — A1.11: baseline report rebuilt on all three sources

`docs/reports/A1.11-baseline-statistics.md` is no longer a partial build. Layer L0, training split, corpus-v1.0 witnesses (hash verified by the loader).

- **Younger, training split:** 296 documents, 1,113 sign-groups, 1,999 identified sign tokens, 489 multi-sign groups. No Haghia Triada, so its figures describe the other sites only and are not comparable column for column with the two other sources (for example a longer mean group length, 3.36 against about 2.9–3.0, and a higher share of the ten most frequent signs).
- **Doubt is marked very unevenly:** Younger marks 352 signs as doubtful, SigLA 34, lineara.xyz none. With Younger in the pool, the reading interval for the number of identified sign tokens (4,143–4,234) lies below the point estimate (4,299), because reading draws now blank Younger's doubtful signs half the time. The report's explanation of the reading interval is reworded to say this.
- The lineara.xyz and SigLA columns are unchanged from the partial build, as expected.

**Still open for A1.11:** comparison with Packard's published figures; period labels not normalised.

---

## 2026-11-14 — A8.1: draft gold set rebuilt on all three sources

Same 21 items and the same grades; 16 usable for scoring. Layer L0, training split, corpus-v1.0 witnesses (hash verified).

- **Younger adds a second source** for SU-KI-RI-TA (PH Wa 32) and SE-TO-I-JA (PR Za 1), which rested on lineara.xyz alone, and a third for DA-I-PI-TA (ZA 8), KA-TA-RE (KH 41) and I-DA. The two place names were grade A on the literature; their attestation is now less dependent on one encoding. All three sources derive from GORILA, so this is agreement between editions, not independent confirmation.
- **The labelled pictures are unchanged:** HT 31 is a Haghia Triada tablet, which Younger's files do not cover.
- The manifest no longer says partial build. **Status is still DRAFT:** no literature row has been checked against its publication, and the grades are mine. Both are with Marius (`docs/for-marius.md` D1, E3).

---

## 2026-11-14 — Direction: A5.17 (false-positive benchmark) is next; handover

**Decided by Marius:** the next task is A5.17, the Tier 1 false-positive benchmark (plan §0.6 item 7, design in §0.7). It starts in a new session.

**State of the repository at handover** (`main` @ the merge of this entry's PR):
- `corpus-v1.0` is tagged at `238bbd0`. 90 documents are held out; analyses read the corpus through `aegean.corpus.load` (478 training documents).
- Since 2026-11-12 every PR merges when CI is green; rule files, hypotheses and findings need an independent review (CLAUDE.md → Merging). Marius works only in the GitHub web interface; his open items are in `docs/for-marius.md`.
- Younger's files come from the private repository `marius-vrancianu/aegean-scripts-private` (`data/raw/younger/README.md`). lineara.xyz is fetched by `data/raw/lineara.xyz/fetch.py`; SigLA is committed.
- Done: A1.1–A1.9, A1.12, A1.14. In progress: A1.11 (Packard comparison open), A8.1 (draft gold set, not frozen), V10 (blinded read open), A1.3. With Marius: A1.10 (DAMOS).

**For the session that starts A5.17** (points to check, not a design; plan §0.7 has the design):
- The Finding 001 code is in `experiments/finding-001/` (`reproduce.py`, `original/`), with a test that reproduces its numbers. It is the first method (M1, plan A5.12).
- Plan §0.7 asks to pre-register the protocol (A5.13) before adding any method beyond M1. A hypothesis file is review-gated, and `hypotheses/TEMPLATE.md` still has no `Type: confirmatory / exploratory` line (rule 10).
- The Linear B word control in Finding 001 and the NeuroDecipher data need their source and licence recorded (A5.1) before use. DAMOS is not needed for Tier 1.
- Whether Tier 1 runs on the training split or the full corpus is not stated in the plan. Finding 001 ran on the whole lineara.xyz word list before the freeze. A false-positive rate is a property of the method and the lexicon, so the training split should be enough; a run on held-out documents would need a confirmatory hypothesis. This is Claude's reading (Rule 5), to be settled in the hypothesis file.
- New code goes in `src/aegean/benchmark/` (CLAUDE.md, code conventions).

## 2026-11-14 — A5.17: benchmark package, M1 port, and a flaw in the Finding 001 null

**Task:** A5.17 (Tier 1 false-positive benchmark), first part. Layer L1. No run on Linear A was made with the new code; that waits for H-A5-01 (rule 3).

**Built** (`src/aegean/benchmark/`, described in `docs/benchmark.md`):
- a common interface (a method takes a sign-group and a lexicon and returns a match);
- method M1, the Finding 001 matcher, with every licence as a named parameter;
- the Hebrew verb lexicon and the Linear B control as pinned, hash-checked inputs;
- two pseudo-lexicon nulls and a random-sign-string null;
- the Tier 1 runner, with a report and a command line that accepts a third party's lexicon and rules.

**The port is exact.** Checks made in the session against the original scripts in a temporary HOME, as `reproduce.py` does:
- 20,775 sign strings (the 696 Finding 001 sign-groups, its 79 Linear B words, 20,000 random strings): the port and `nulltest.parse` return the same parse for every one;
- the lexicon (502 skeletons) and its expansion (664 forms) are identical;
- with the Finding 001 word list and `random.Random(7)`, the port gives every figure of the Finding 001 table: 0.800, 0.828 (0.805–0.851), 0.734, 0.394 against 0.424, 0.908 and 0.935.

The committed test (`tests/test_benchmark_m1.py`) repeats the comparison on random strings with a small made-up lexicon, and checks the figures that do not need the Linear A word list. It does not parse lineara.xyz's `transliteratedWords`; only the original scripts do that.

**Inputs now differ from Finding 001.** Sign-groups come from `aegean.corpus.load` (training split) as uniform L1 values, not from `transliteratedWords`. Counts of complete multi-sign words that M1 can read (distinct): SigLA 321, lineara.xyz 400, Younger 195; one reading per document 414. Finding 001 had 696. The main reasons: the held-out split, the exclusion of broken groups, and signs that L1 leaves as numbers (*56 and *79, which lineara.xyz prints as PA3 and ZU).

**Linear B control.** Finding 001's 79 words were hand-entered in the 2026-10-28 session (a Claude session) with no source recorded (rule 5). The benchmark uses the 918 multi-sign Linear B words with Greek counterparts from the NeuroDecipher data instead (pinned; no licence stated, so fetched and not committed; DATA_SOURCES.md). The 79 words are kept only inside the port test.

**A flaw in the Finding 001 null (confidence high; it is arithmetic on the lexicons).**
- M1 lets a root's S be read as T, and D and T interchange. After that expansion the 502 Hebrew skeletons are 664 distinct forms. The random pseudo-lexicons of Finding 001 have 502 skeletons too, but expand to about 743 (minimum 712 in 200 draws), because random forms collide less often than real roots do.
- So the Finding 001 null offered the matcher about 12% more targets than the real lexicon. That is why real Hebrew scored below all 20 pseudo-lexicons there. On the Linear B control (918 words, 1,000 pseudo-lexicons) real Hebrew scores 0.532 against 0.561, in the lowest 2.5%.
- **Effect on Finding 001:** its comparison was tilted against the real lexicon, so "Hebrew fits no better than random" was not shown as cleanly as the table suggests. Its other evidence stands: the hit rate rises steeply with lexicon size, and Greek words match almost as often as Linear A. Whether the conclusion holds under a fair null is what H-A5-01 tests. My expectation is that it holds (rule 5: an expectation, not a result): scaling the null to 664 forms by the size curve of Finding 001 gives roughly 0.81 against 0.800.
- **Fix:** a matched null (`nulls.matched_lexicon`): pseudo-lexicons with exactly the real lexicon's number of forms after expansion, and its letter frequencies per length and position.

**Known-script validation of the matched null, Linear B control only** (no Linear A involved): real Hebrew 0.532, matched pseudo-lexicons 0.512 (95%: 0.486–0.538), one-sided p = 0.064. The Finding 001 null gave −0.029; the matched null gives +0.020. So a small advantage of the real lexicon over matched noise remains even on Greek words. It is not significant, but it is the reason the protocol has a second test: the real lexicon's advantage on Linear A must exceed its advantage on the Greek control.

**What I saw before registration, for the record:** the control figures above, under both nulls; the lexicon-side sizes; the counts of Linear A sign-groups per source. Not seen: any hit rate of the new code on Linear A sign-groups.

**Next:**
1. H-A5-01: the Tier 1 protocol with M1 × Hebrew verbs as the first registered run (review-gated).
2. After it is merged: the run, the outcome file, and an addendum to Finding 001 about its null (review-gated).
3. Then further methods (M2, sound-class edit distance) and lexicons, each registered against the protocol.

**Open:** where the NeuroDecipher Linear B list comes from before its preparation notebook (A5.1); the Ugaritic–Hebrew data are not yet recorded.

## 2026-11-14 — H-A5-01 registered: Tier 1 protocol and its first run (M1 × Hebrew verbs)

**Task:** A5.13 (Tier 1 part) for A5.17. Layer L1. Exploratory (training split).

- `hypotheses/H-A5-01.md` fixes the protocol for every Tier 1 run: the sign-group definition, 1,000 matched pseudo-lexicons with a fixed seed, two tests (real lexicon against noise on Linear A; Linear A against Linear B words of known Greek meaning), outcomes A, B and C, and Benjamini–Hochberg over all pairs ever run. It then registers the first pair, M1 with the Hebrew verb lexicon, with the prediction "outcome A".
- Why two tests: on the Greek control the real lexicon sits +0.020 above the matched null (p = 0.064). A lexicon can beat matched noise a little for reasons unrelated to Linear A, so the Linear A excess must also exceed the control's.
- The file lists what was seen before registration. No hit rate on Linear A sign-groups from the loader was computed.
- `hypotheses/TEMPLATE.md` now has the `Type: confirmatory / exploratory` line (rule 10; the loader gate reads it).
- Later pairs (other lexicons, other rules, M2 …) each get a short hypothesis file citing Part 1 of H-A5-01.

**Next:** after the merge, run `python -m aegean.benchmark.tier1 --method M1 --lexicon hebrew-strong-verbs --protocol H-A5-01`, write `hypotheses/outcomes/H-A5-01.md`, and add the addendum to Finding 001 (both review-gated).

## 2026-11-14 — H-A5-01: first independent review requested changes; fixes

Review: `docs/reviews/H-A5-01-review.md` (fresh subagent, fixed prompt; its report is recorded unedited as a comment on PR #45). It reran the control-side and lexicon-side figures and confirmed them. Four changes were requested and made before the merge; none alters the first run's design or constants.

- **R1, decision rule.** A pair with both raw p-values ≤ α but a batch-adjusted p above 0.05 had no label. It is now outcome B, and the file says that A and B are decided on raw values.
- **R2, Test 2.** The file claimed that Test 2 removes whatever Linear A and the control share. It removes only a shift of equal size on both. The assumption is now stated, with its consequence: a small p2 is possible without any relationship, and only Tier 2 can tell.
- **R3.** The control's excess at four signs is +0.019, not +0.018.
- **R4, template.** The new `Type:` line read "confirmatory / exploratory", which the loader's pattern accepts as confirmatory if left unedited. The placeholder now starts with "exploratory" and is rejected (checked against `load.CONFIRMATORY_RE`).
- Also added to "What I already know": two control-only figures that the review itself computed, and the prior from the literature survey. Part 2's headings were moved one level down.

Two follow-ups outside this PR are listed in `docs/for-marius.md`: the runner should apply the batch correction itself before a second pair is registered, and the loader's pattern should be tightened.

## 2026-11-14 — H-A5-01 run: outcome A; Finding 001 addendum

**Task:** A5.17. Layer L1. corpus-v1.0 @ `ab8a6c9`, training split. Exploratory; batch of 1.

- H-A5-01 was approved on re-review and merged (PR #45; both reviewer reports are recorded unedited as comments on that PR). The run was made once, afterwards, on unchanged code.
- **Result (confidence high):** M1 with the Hebrew verb lexicon matches 0.775 of 414 Linear A sign-groups; 1,000 size-matched pseudo-lexicons match 0.769 on average (0.734–0.800); p1 = 0.397. On Linear B words of known Greek meaning, re-weighted to Linear A's lengths, the same lexicon is +0.024 above the pseudo-lexicons, so the Linear A excess minus the control excess is −0.017 (p2 = 0.840). Outcome A, as predicted. No deviation from the protocol.
- The result is stable under the A1.14 resampling: p1 ≤ 0.05 in 0.2% of combined draws, p2 in none.
- The Finding 001 null, run alongside, puts real Hebrew 0.028 below the pseudo-lexicons on Linear A and 0.029 below on Greek. That confirms the size mismatch as the cause of "Hebrew below random" in Finding 001.
- `findings/001-yadiktu-null-test.md` has an addendum with the corrected table. Status unchanged (negative for the method).
- Files: `hypotheses/outcomes/H-A5-01.md`, `experiments/A5.17/results/`.

**Next for A5.17** (each new pair needs its own short hypothesis file citing Part 1 of H-A5-01):
1. Before any second pair: the runner applies the batch correction itself and checks that the hypothesis is merged on `main` (plain PR; listed in `docs/for-marius.md`).
2. M2 (sound-class edit distance, plan A5.3) behind the same interface.
3. More lexicons for M1. The obvious ones: a larger Semitic pool, as the paper uses, and an unrelated language's verbs as a second kind of control (the reviewer's point R2: Test 2 assumes a lexicon's non-linguistic advantage is equal on Linear A and on Greek).
4. Re-run the control on DAMOS when it is available (A1.10, with Marius).

**Uncertain:** the source of the NeuroDecipher word list before its preparation notebook (A5.1). Whether Test 2's equal-shift assumption holds is not measured; only unrelated-language lexicons can show it.

## 2026-11-14 — PR #46: independent review requested two corrections; one corrects an earlier entry here

Review: `docs/reviews/H-A5-01-outcome-review.md` (fresh subagent, fixed prompt; report recorded unedited as a comment on PR #46). It reran the registered command (identical output) and recomputed both tests with its own code: every figure reproduces, outcome A stands.

- **R1.** 396, not 397, of the 1,000 pseudo-lexicons match at least as often as real Hebrew. 397 was the numerator of p1 after the added 1. p1 = 0.3966 is unchanged. Corrected in the outcome file and in the Finding 001 addendum.
- **R2, which also corrects the entry "A5.17: benchmark package, M1 port, and a flaw in the Finding 001 null" above.** That entry said the Finding 001 pseudo-lexicons expand to more forms "because random forms collide less often than real roots do". That is less than half of it. Over 502 forms, a random lexicon has 1,064 variants before duplicates against 1,014 for real Hebrew (about 50 of the 80 extra forms), and loses 320 to duplicates against 350 (about 30). The 12% figure and what follows from it are unchanged. Why real roots have fewer S/D/T variants is not established; the reviewer suggests, as a hypothesis only, that Semitic roots avoid two similar consonants.
- **A check the reviewer added** (pseudo-lexicons only, exploratory): cutting the Finding 001 null to 664 expanded forms, with its own letter model, puts real Hebrew 0.004 below it on Linear A and 0.006 below on Greek, both inside the null's spread. So the old deficit was the null's size, and outcome A does not depend on the letter model of the null.
- Three wordings were made more exact (which "twelve more sign-groups"; edge "over the matched pseudo-lexicons"; a pointer to a table).

## 2026-11-17 — A5.17: the runner applies the batch correction and checks registration

Three of the four follow-ups from the H-A5-01 reviews (`docs/reviews/H-A5-01-review.md`, M3), done before any second pair is registered. Layer L1. No result changes.

- **Batch correction in the code** (`src/aegean/benchmark/batch.py`). The batch is read from the results files in `experiments/A5.17/results/`; every run there is one pair. Benjamini–Hochberg over the pair p-values; the final outcome follows the registered rule (A and the first two kinds of B on the raw p1 and p2; C only with an adjusted pair p ≤ 0.05, else B of the third kind). The batch table is `batch.md` / `batch.json`. If a new pair changes an earlier pair's outcome, the runner prints it and the table lists it.
- **Registration check.** The runner refuses a hypothesis that is missing, not on `main`, or changed since the merge, and, for any pair after the first, a file without `- **Protocol:** H-A5-01`. It also refuses to run a pair already run under another hypothesis, to run a hypothesis with a different pair, and a batch beyond 50 pairs. All checks run before the computation.
- **Wording.** The runner's docstring and one test name now say what the registered text says: Test 2 removes a shift of *equal* size on both inputs and assumes that the lexicon's non-linguistic advantage is the same on Linear A and on the control.
- **Check.** The registered H-A5-01 command, rerun into a scratch folder, gives output identical to the committed run apart from the new batch fields and the commit stamp. Batch of 1: adjusted pair p 0.840, outcome A. The committed H-A5-01 results are left as the record of that run; `batch.md` and `batch.json` are new.

**Left:** tightening the loader's pattern for the `Type:` line (a rule file, so its own review-gated PR).

**Next:** that PR; then the second Tier 1 pair. The candidates, each needing its own hypothesis file: an unrelated language's verbs for M1, which also tests Test 2's equal-shift assumption; a larger Semitic pool, as the paper uses; M2 (sound-class edit distance) with the Hebrew lexicon.

## 2026-11-17 — H-A5-02 registered: M1 × English verbs (second Tier 1 pair, an unrelated language)

**Task:** A5.17. Layer L1. Exploratory (training split). Chosen by Marius on 2026-11-17 ("option 1, maybe even English").

- **Lexicon** (PR #48): the 502 most frequent distinct consonant skeletons of English verbs (WordNet 3.0 verbs ranked by SemCor tagged-sense count; CMUdict pronunciations; consonants to M1's classes). 1,015 forms after M1's interchanges.
- **Why:** an unrelated language is the only lexicon for which any outcome other than A is known in advance to be false, so this pair is the first check of Test 2's equal-shift assumption. Prediction: outcome A. The file fixes in advance how each outcome will be read.
- **Caveat stated in the file:** English is Indo-European, like Greek, so any resemblance it shares with the Greek control pushes towards outcome A. A non-Indo-European unrelated language would be a stricter check and is a candidate for a later pair.
- **Seen before registration:** lexicon-side figures only (lengths, letters, expansion size, overlap with Hebrew). No hit rate of the English lexicon on Linear A or on the control.

**Next:** after the merge, the run (`python -m aegean.benchmark.tier1 --method M1 --lexicon english-verbs --protocol H-A5-02`), the outcome file and its review.

## 2026-11-17 — PR #49: the matched null under-draws short forms (review R1)

The independent review of H-A5-02 (`docs/reviews/H-A5-02-review.md`, recorded unedited on PR #49) found that `nulls.matched_lexicon` does not keep the real lexicon's length distribution. Repeated forms are redrawn, short forms repeat more often, so the pseudo-lexicons end with fewer short and more long forms. Lexicon side only, 1,000 pseudo-lexicons of seed 20261114 (confidence high, measured):
- **English:** 79 two-letter forms after expansion against a null mean of 61.7 (95%: 52–70; maximum 76). Two-letter forms are the ones M1 matches most easily, so the bias tilts Test 1 towards English on any input.
- **Hebrew (H-A5-01):** 30 four-letter forms against a null mean of 40.6, and 634 three-letter against 623.4. The null had more of the forms M1 rarely matches, so it was slightly easier to beat; the bias favoured Hebrew. Outcome A stands and is, if anything, conservative. The registered result is unchanged.

**What changed in H-A5-02** (before its merge): the figures are added to "What I already know", the prediction is now "not C" (outcome A, or B with p1 ≤ α only) with the reasons, and the lexicon is kept as merged. The protocol is frozen and is used as registered.

**For later:** a length-stratified matched null (forms drawn per length, to the real count at each length after expansion) is a candidate for a revised protocol. It would be a new hypothesis file; H-A5-01's protocol stays as it is.

## 2026-11-17 — PR #49, re-review 1: prediction headline fixed; one label in the entry above corrected

- **R2.** The prediction headline of H-A5-02 said "not C", while its body counted only outcome A and B with p1 ≤ α only as meeting it. It now reads "p2 > α (outcome A, or B with p1 ≤ α only)", and every outcome with p2 ≤ α is read in advance as a false positive of Test 2.
- **Correction to the entry "PR #49: the matched null under-draws short forms" above (review note N5).** There, "the bias favoured Hebrew … Outcome A stands and is, if anything, conservative" stood under "confidence high, measured". Only the lexicon-side lengths were measured. That the bias favoured Hebrew is my reasoning from them (M1 rarely matches four-letter forms), not a measurement: no hit rate by lexicon-form length was computed for H-A5-01. Confidence in the direction: medium-high. The registered outcome A is unaffected either way.
- **N4** (wording on why Test 2 might cancel the effect) taken as suggested. **N6:** a descriptive check is now registered in H-A5-02: both tests recomputed with the two-letter forms removed from the real and every pseudo-lexicon alike. It decides nothing.

## 2026-11-17 — H-A5-02 outcome: English passes Test 1 (a false positive) and Test 2 removes it

Run once after the merge of PR #49 (`6ca24d5`), on unchanged code. Layer L1, training split. Details: `hypotheses/outcomes/H-A5-02.md`.

- **Outcome B, Test 1 only; prediction met.** Linear A: English 0.705 against 0.641 for matched pseudo-lexicons, p1 = 0.009. Greek control: +0.070 (p = 0.002). Test 2 difference −0.016, p2 = 0.754. Batch of 2, nothing changed for H-A5-01.
- **Registered descriptive check:** without two-letter forms (real and all pseudo-lexicons alike), the Linear A excess goes from +0.065 to −0.007 (p1 0.581). The Test 1 false positive is carried by the forms the matched null under-draws. Leftover size bias in that check (review N7): about 0.004–0.005, same direction, too small to matter.
- **Lessons:** (1) Test 1 alone gives false positives for an unrelated language, stably (84% of resampling draws); (2) the matched null's length bias matters for lexicons with short forms. A length-stratified null is a candidate for a revised protocol (listed in `docs/for-marius.md` as something an agent will do).
- **Not shown:** that Test 2's equal-shift assumption holds in general. A non-Indo-European unrelated language is the stricter check.

**Next:** review of this outcome (review-gated); then either the revised protocol or a non-Indo-European unrelated lexicon; the loader `Type:` pattern PR is still open as a follow-up.

## 2026-11-17 — PR #50 review notes: three clarifications to the H-A5-02 outcome

The independent review of the H-A5-02 outcome (`docs/reviews/H-A5-02-outcome-review.md`, recorded unedited on PR #50) approved it and reproduced every figure with its own code. Its non-blocking notes, recorded here because the outcome file is review-gated:
- **N1.** "Test 2 would have needed a difference of about +0.044" uses the 97.5th percentile of the null. For the one-sided test at α = 0.05 the threshold is the 95th percentile, about +0.037. The reading is unchanged. The H-A5-01 outcome uses the same convention and should be read the same way.
- **N2.** "Test 1 alone gives false positives" rests on one lexicon. More exact: Test 1 alone *can* give false positives, and did here.
- **N3.** Without two-letter forms, the control's remaining excess (+0.032) has p = 0.139. It is not a measured difference between English and its pseudo-lexicons and should not be quoted as one.
- **N4.** A stray blank line in `docs/for-marius.md` is removed.

## 2026-11-18 — Loader: the Type-line check that releases the held-out split is stricter

Follow-up from the H-A5-01 review (`docs/reviews/H-A5-01-review.md`, R4 and M3). Rule file `src/aegean/corpus/load.py`, so review-gated.

- **Before:** a merged hypothesis released the held-out split if any line began `**Type:** confirmatory` followed by a word boundary. A line copied from an older template, `confirmatory / exploratory`, or a file with a second, exploratory Type line would have released it.
- **Now:** the file must have exactly one Type line, and its value must be the word `confirmatory` alone, optionally followed by one parenthesis that does not mention "exploratory". `load.declares_confirmatory`.
- **Strictly stronger:** a test checks that the new check accepts nothing the old pattern refused. No merged hypothesis changes status: none is confirmatory under either check, and the A2 files have no Type line (refused before and now).
- `hypotheses/TEMPLATE.md` describes the new rule.

## 2026-11-18 — A5.17: a length-stratified matched null, and room for a second protocol

Code only (plain PR); no run on Linear A. Layer L1. Agreed with Marius on 2026-11-18: loader fix, then the revised protocol, then a non-Indo-European lexicon, in that order.

- `nulls.stratified_matched_lexicon`: like the matched null, but filled length by length, so that at every form length the pseudo-lexicon has exactly the real lexicon's number of distinct forms after expansion. Lexicon side, 200 draws each: Hebrew 634 three- and 30 four-letter forms, English 79 two-, 310 three- and 626 four-letter forms, in every draw. This removes by construction the bias that gave English its Test 1 false positive (H-A5-02 outcome).
- `batch.PROTOCOLS`: H-A5-01 (matched null; `batch.md`) and H-A5-03 (stratified null; `batch-H-A5-03.md`), each its own batch and correction. A pair names one protocol; the same pair may be run once under each. H-A5-01's batch and results are unchanged.
- H-A5-03 is not registered yet. The runner refuses it until its file is merged.

**Next:** register H-A5-03 (protocol v2 and its first pair) with the re-runs of Hebrew and English under it, and the non-Indo-European lexicon when its source is settled.

## 2026-11-18 — A5.17: Turkish verb lexicon (a non-Indo-European unrelated language)

Code only (plain PR). Layer L1. No hit rate computed.

- **Why Turkish.** A subagent searched for a non-Indo-European language with no published Linear A link and open, pinnable sources. Rejected: Finnish and Hungarian (Revesz 2017 proposes a Ugric link), Basque (Gordon 1931), Japanese (a fringe web claim), Georgian (Gordeziani; from memory). For Turkish no scholarly proposal was found (high confidence); a fringe web claim cannot be excluded (medium). Turkish spelling is close to phonemic, so no pronunciation dictionary is needed.
- **Lexicon** `turkish-verbs`:
  - verbs from Zemberek's dictionary (Apache-2.0), ranked by the count of the infinitive in the OpenSubtitles 2018 frequency list (FrequencyWords, CC BY-SA 4.0);
  - stem consonants to M1's classes (`TURKISH_CLASS`; ğ dropped, c/ç/j as sibilants, v as P);
  - light-verb compounds excluded (133). These are mostly Arabic and Persian loans with *etmek*, *olmak* or *eylemek*, which would put Semitic roots into an unrelated-language control. The subagent's first rule would also have dropped native verbs (*dolmak*, *yetmek*) and, when tightened, native causatives (*benzetmek*). The rule used reads Zemberek's own `Voicing` attribute instead (`turkish_compound`; fixture tests);
  - the first 502 distinct skeletons of 2–4 consonants.
- **Lexicon-side figures:** 52 / 169 / 281 skeletons of 2 / 3 / 4 consonants; 859 forms after expansion; R 0.29 of letters (the denominal suffix *-la-/-le-* stays in the stem); 0.185 of forms have adjacent identical letters; 91 skeletons shared with Hebrew, 157 with English.
- **Known limits:** loans built with the native suffix *-la-* on Arabic nouns are not removed; homographs inflate a few frequency counts.
- **Also:** a test from the loader PR (#52) would have failed on the first confirmatory hypothesis (review note N2). It now checks only that the new Type-line check accepts nothing the old pattern refused.

## 2026-11-18 — H-A5-03 to H-A5-05 registered: revised Tier 1 protocol and three pairs

Order agreed with Marius on 2026-11-18: loader fix (PR #52, merged), revised protocol, non-Indo-European lexicon. Layer L1, all exploratory, training split.

- **H-A5-03** revises the Tier 1 protocol in one respect: the decision null is length-stratified (`nulls.stratified_matched_lexicon`), so pseudo-lexicons match the real lexicon's number of expanded forms at every length. It has its own batch (`batch-H-A5-03.md`); H-A5-01's batch is unchanged. Its first pair re-runs Hebrew.
- **H-A5-04** re-runs English under the revised null. Its purpose is to check the null: under H-A5-01 English passed Test 1 at p1 = 0.009, and if the revision works it should not pass now. Predicted: A.
- **H-A5-05** is Turkish, the first non-Indo-European unrelated lexicon and the stricter check of Test 2. Predicted: A.
- Hebrew and English are not blind (their H-A5-01 results are known), and the files say so. Nothing has been run under the revised null.

## 2026-11-18 — PR #55, first review: H-A5-01 closed to new pairs; the less favourable outcome counts

The review (`docs/reviews/H-A5-03-review.md`, recorded unedited on PR #55) found no fault in the null, the power check or the disclosures, and requested two changes:
- **R1.** With two protocols open, any future pair could be run under both nulls and the better result kept. H-A5-03 now closes H-A5-01 to new pairs (Part 1, point 3). Runner enforcement follows as a plain PR.
- **R2.** No rule covered a pair whose two protocols disagree. Now the two pairs run under both (Hebrew, English) are cited by the less favourable of their two outcomes (A < B < C), so a C needs C under both (Part 1, point 4). The Hebrew re-run has its outcome readings fixed in advance.
- Notes taken up: N1 and N4 (at two letters the stratified null is close to a copy of the real lexicon; Turkish's shortfall under the old null would have been larger than English's) added to H-A5-04 and H-A5-05; N2 (inbox) updated; N3 (the control row is the null's calibration and decides nothing more) added to Part 1.

## 2026-11-18 — H-A5-03 to H-A5-05 outcomes: all A; the revised null works; Test 2 still needed

Run once each after the merge of PR #55 (`550dc7a`). Layer L1, training split. Details: `hypotheses/outcomes/H-A5-03.md`, `-04.md`, `-05.md`.

| Pair | Lexicon | Linear A excess, p1 | Greek control excess, p | Test 2 D, p2 | Outcome |
|---|---|---|---|---|---|
| H-A5-03 | Hebrew (re-run) | +0.003, 0.469 | +0.017, 0.093 | −0.017, 0.871 | A |
| H-A5-04 | English (re-run) | +0.012, 0.288 | +0.033, 0.015 | −0.016, 0.780 | A |
| H-A5-05 | Turkish | +0.028, 0.100 | +0.032, 0.017 | +0.006, 0.355 | A |

- All three as predicted; batch-adjusted pair p 0.871 for each. Cited outcomes (less favourable of a pair's runs): Hebrew A, English A, Turkish A.
- **The length-stratified null removed English's Test 1 false positive** (p1 0.009 → 0.288; 84% → 0% of resampling draws with p1 ≤ α).
- **Real lexicons still beat length-matched noise on Greek words.** Both unrelated lexicons do so at p ≈ 0.015. My reading (rule 5): letter co-occurrence within forms, which no null here matches. Test 2 removes it; Test 1 alone is unsafe under either null.
- **Turkish came closest:** p1 = 0.100 (SigLA alone 0.042; 13.5% of resampling draws ≤ α). Its Greek-word advantage is as large, so Test 2 finds nothing specific to Linear A.
- **Review notes M1–M5 (PR #55):** M2 and M3 did not arise (English is A under H-A5-03; Hebrew is A). M4: the narrower spread is now measured (English sd 0.020 against 0.029). M5: Turkish's pair p computed alone is 0.355. M1: any later protocol revision must close H-A5-03 to new pairs, as H-A5-03 did for H-A5-01.

**Next candidates:** M2 (sound-class edit-distance matching) under H-A5-03; a null that also matches letter co-occurrence (bigram-matched), as a further protocol revision; the A5.18 constrained substrate test once A8.2 exists.

## 2026-11-18 — PR #57 review notes: four corrections of wording to the H-A5-03 to H-A5-05 outcomes

The independent review (`docs/reviews/H-A5-03-outcome-review.md`, recorded unedited on PR #57) approved the outcomes and reproduced every figure byte for byte. Its non-blocking notes, recorded here because the outcome files are review-gated:
- **N1.** `docs/benchmark.md` still called the length-stratified null "a candidate"; fixed.
- **N2.** The H-A5-04 outcome calls the Greek-word advantage over length-matched noise "the finding this pair adds". More exact: it is a **descriptive observation** on a row the protocol does not test, for two of three lexicons (English p = 0.015, Turkish p = 0.017, uncorrected; Hebrew p = 0.093). For English, shared Indo-European structure with Greek is an alternative reading; Turkish's equal advantage argues against it being the main cause. `docs/benchmark.md` now words it this way.
- **N3.** The H-A5-04 outcome says English's drop is "close to" the check without two-letter forms (−0.007). The result, +0.012, lies between that and the old +0.065, as H-A5-04 predicted.
- **N4.** For Hebrew and English, the Test 2 difference is negative in nearly all resampling draws. That is weak, descriptive evidence that the equal-shift assumption does not hold exactly; it errs in the conservative direction for these pairs.

## 2026-11-18 — A5.17: method M2 (Dolgopolsky sound-class skeleton matching)

Code only (plain PR); no run on Linear A or the control. Layer L1. Order agreed with Marius on 2026-11-18: M2 first, then a further protocol revision.

- **What M2 is:** a generic "sounds alike" matcher with none of M1's claim-specific licences. A sign-group becomes a string of Dolgopolsky consonant classes from its conventional Linear B values. It matches if a lexicon form in the same classes lies within normalised edit distance 1/4.
- **Why not Turchin et al. 2010 as such:** their consonant-class matching compares only the first two consonants of words with the same meaning. Applied to an open lexicon search it has at most 100 possible forms and would match nearly anything. M2 compares whole skeletons instead, as plan A5.3 has it ("sound-class edit-distance matching").
- **Classes:** from LingPy's DOLGO model, read for its class table only (GPL-3.0, not a dependency). They differ from M1's: d with t, affricates with K, v with W. So the three lexicons have Dolgopolsky versions (`*-dolgo`), with the same verbs and selection. Hebrew has 428 distinct skeletons (D and T merge), English and Turkish 502.
- **Threshold 1/4, chosen before any data:** on 1,000 uniform random strings of Linear B values (not Linear A, not the control), 0 allows no edit, 1/4 gives real-lexicon match rates of 0.27–0.59, and 1/3 saturates (0.93–0.99 for two- and three-class skeletons). 1/4 is the strictest value that allows any edit at the lexicons' form lengths.
- **Eligibility** (counts only): 378 of the 545 distinct Linear A sign-groups of the primary input. Signs without a Linear B value block the rest (*56, *79, *301 …); unlike M1, M2 does not read *301 as N. 881 of the 918 control words are eligible.

## 2026-11-18 — H-A5-06 to H-A5-08 registered: M2 × Hebrew, English, Turkish

Pairs 4–6 of protocol H-A5-03 (batch of 6). Exploratory, training split, layer L1. All predicted A. M2 and its threshold are fixed in code (PR #59) and in the files; nothing has been run with M2 on Linear A or the control.

**Next:** after the merge, the three runs and their outcome files (review-gated); then the further protocol revision (a null that also matches letter co-occurrence).

## 2026-11-18 — H-A5-06 to H-A5-08 outcomes: M2 is uninformative too

Run once each after the merge of PR #60 (`4280cf1`). Layer L1, training split. Details: `hypotheses/outcomes/H-A5-06.md` to `-08.md`.

| Pair | Lexicon (M2) | Linear A excess, p1 | Greek control excess, p | Test 2 D, p2 | Outcome |
|---|---|---|---|---|---|
| H-A5-06 | Hebrew | −0.032, 0.946 | +0.006, 0.386 | −0.030, 0.938 | A |
| H-A5-07 | English | −0.010, 0.716 | +0.019, 0.139 | −0.032, 0.932 | A |
| H-A5-08 | Turkish | −0.009, 0.671 | −0.003, 0.589 | −0.005, 0.584 | A |

- All as predicted; protocol H-A5-03's batch is complete (6 pairs, every adjusted pair p 0.946) and closed.
- With M2, no lexicon is even above its random lexicons on Linear A; Hebrew is furthest below (lower-tail p = 0.073).
- **The Greek-word advantage (descriptive; my reading):** under M2 it is gone for Turkish (+0.032 → −0.003) and smaller for English (+0.033 → +0.019; +0.028 → +0.022 at Linear A's lengths). The change is not tested, and M2 differs from M1 in licences, classes, lexicon conversion and matching rule, so the cause is open. English, the Indo-European lexicon, keeps part of it.
- Review notes of PR #60 taken up in the outcome files. The threshold calibration is committed with its seeds and reproduces exactly (N5). A post hoc Test 2 re-weighted by sign count × class count (N1) changes no reading (p2 0.921, 0.924, 0.513).

**Next:** register H-A5-09 (bigram-matched null), re-running the six pairs as disclosed checks under the less-favourable rule.

## 2026-11-19 — PR #62, first review: wording on the Greek-word advantage corrected before merge

The review (`docs/reviews/H-A5-06-outcome-review.md`, recorded unedited on PR #62) reproduced every figure and all three outcomes. It requested one change (R1): the outcome files, `docs/benchmark.md` and the entry above said the unrelated lexicons' Greek-word advantage "mostly disappears" under M2 and is "largely a property of M1['s licences]". It disappears for Turkish but only shrinks for English, the change was not tested, and M2 differs from M1 in more than licences. Reworded everywhere before merge.

Notes taken up: N1 (81 of 83 two-sign groups can never match for Hebrew), N2 (a misplaced pointer; sign versus class counts), N3, N4 (dropping never-matching groups changes no p1, by construction), N5 (Hebrew null overlap, 268 of 414 three-class forms).

**Correction to the entry "A5.17: method M2" (2026-11-18, N3):** its saturation figure for threshold 1/3, "0.93–0.99", is English's. Across the three lexicons it is 0.90–0.99. The threshold choice is unaffected.

## 2026-11-19 — H-A5-09 to H-A5-14 registered: protocol revision 2 (bigram-matched null) and six re-runs

Agreed with Marius on 2026-11-18 (M2 first, then a further protocol revision). Layer L1, all exploratory, training split.

- **H-A5-09, Part 1:** as H-A5-03, except that the decision null is position-aware bigram-matched and length-stratified (`nulls.positional_bigram_matched_lexicon`, PR #64; see the entry below). The protocol has its own batch. H-A5-03 is closed. A pair run under several protocols is cited by the least favourable of all its outcomes.
- **Pairs:** M1 and M2 × Hebrew, English and Turkish, all re-runs (H-A5-09 to H-A5-14), all predicted A, and none blind. A three-way reading of the null's calibration row (M1 × English and Turkish on Greek words) is fixed in advance; it says only whether this null removes that advantage.
- **Nothing has been run under the position-aware bigram null.**

**Points from the re-review of PR #62** (`docs/reviews/H-A5-06-outcome-review.md`, re-review 1; the outcome files are now review-gated):
- **M1.** The entry "PR #62, first review: wording …" is dated 2026-11-19, but it was written on 2026-11-18 at 23:54 local time. It should read 2026-11-18.
- **M2.** In the M2 outcome files, items from the PR #62 review sit under a heading that says the points were "seen before the run". Each item names its source; the ones attributed to PR #62 were added after the run.
- **M3.** "Close to the lexicon itself" (Hebrew null overlap, H-A5-06 outcome) overstates it. About two-thirds of the three-class forms are shared: 266.8 of 414 on average over the 1,000 registered pseudo-lexicons (247–287).

## 2026-11-19 — PR #63, first review: the null is now position-aware (Marius's choice)

The review (`docs/reviews/H-A5-09-review.md`, recorded unedited on PR #63) requested two changes:
- **R1.** The pooled bigram null discards per-position letter frequencies (position distance 0.09–0.18, against 0.06–0.08 for H-A5-03's null). Moving to it would change two factors at once, so no reading could isolate co-occurrence. Three options went to Marius: position-aware bigram, pooled bigram with disclosure, or both. **He chose position-aware** (2026-11-19).
  - Lexicon side (`experiments/A5.17/null_validation.py`, PR #64): position distance 0.05–0.06 and bigram distance 0.08–0.09 to the real lexicon. The cost is overlap with the real forms of 0.53–0.79, against 0.34–0.69, so an A under it is a weaker negative.
  - The calibration reading is rewritten. It uses both excess and p, gives a reading for mixed cases, and attributes no cause.
- **R2.** The validation figures were cited to a research-notes entry that does not exist. They are now produced by a committed, seeded script.
- Notes taken up: N1 (real-lexicon hit rates and all control rows disclosed); N2 (false positives counted per protocol run, Part 1, point 5); N3 (A under this null is a weaker negative).

## 2026-11-19 — PR #63, re-review 1: the position-aware null partly copies the real lexicon

Re-review 1 (`docs/reviews/H-A5-09-review.md`, recorded unedited on PR #63) found R1 and R2 resolved and asked for one more change, R3 (wording, before the file freezes):
- "Changes one factor" was wrong. At length 2 a first-order chain is the forms' joint distribution, so every pseudo-lexicon's two-letter forms are exactly the real ones. At lengths 3 and 4 the overlap also rises (3: 0.44–0.72 → 0.62–0.81; 4: 0.02–0.36 → 0.33–0.54).
- A null that shares more forms lowers the excess whatever its cause. So the fixed reading's first branch ("advantage removed") could come from copying alone; it now says so. The second branch ("not removed") is the conservative one.
- Notes N5–N8 taken up: the PR description; leftover "bigram" naming; a sorted set in `null_validation.py`, so its output is bit-for-bit reproducible; "raw p2".

## 2026-11-19 — H-A5-09 to H-A5-14 outcomes: all A; calibration inconclusive; Turkish the nearest A run to Test 1

Run once each after the merge of PR #63 (`fbde909`), on unchanged code. Layer L1, training split, protocol H-A5-09 (position-aware bigram null). Details in the six outcome files.

| Pair | Method × lexicon | Linear A excess, p1 | Greek control excess, p | Test 2 D, p2 | Outcome |
|---|---|---|---|---|---|
| H-A5-09 | M1 × Hebrew | −0.008, 0.781 | +0.010, 0.167 | −0.022, 0.931 | A |
| H-A5-10 | M1 × English | +0.012, 0.137 | +0.010, 0.162 | +0.005, 0.339 | A |
| H-A5-11 | M1 × Turkish | +0.022, 0.052 | +0.025, 0.012 | −0.002, 0.582 | A |
| H-A5-12 | M2 × Hebrew | −0.021, 0.896 | −0.011, 0.789 | −0.006, 0.621 | A |
| H-A5-13 | M2 × English | −0.001, 0.598 | +0.002, 0.467 | +0.000, 0.499 | A |
| H-A5-14 | M2 × Turkish | −0.006, 0.682 | −0.002, 0.571 | +0.001, 0.471 | A |

- All as predicted; every adjusted pair p is 0.931. No false positive of this protocol (no raw p2 ≤ α). Cited outcomes across all protocols: every pair A.
- **Calibration reading (fixed in advance): inconclusive.** English's Greek-word excess fell from +0.033 to +0.010 (p 0.162); Turkish's stayed at +0.025 (p 0.012). As re-review 2 of PR #63 anticipated, this null could not cleanly separate co-occurrence from copying.
- **M1 × Turkish came within reach of Test 1** (the nearest an outcome-A run has come; M1 × English passed Test 1 under H-A5-01's null, H-A5-02): p1 = 0.052, at or below α in 42% of resampling draws. Its advantage is the same on Greek words, so Test 2 finds nothing. p1 fell while the excess also fell, with a narrower null (sd 0.012 against 0.020); that the narrowing comes from shared forms is my reading, not tested.
- **Correction to the entry "PR #63, re-review 1" above (re-review 2, N10):** that entry called `null_validation.py` bit-for-bit reproducible after one set was sorted. Two further unsorted iterations remained. Both are now sorted, and the output is identical under two hash seeds (checked). No figure changes beyond the 17th digit.

**Where A5.17 stands:** three methods-and-nulls rounds, 14 registered pairs, every cited outcome A. The benchmark is consistent: two lexical-matching methods, with three nulls of increasing strictness, never tell a real lexicon from noise on Linear A more than on Greek words. Test 1 alone gave one false positive and nearly a second.

## 2026-11-19 — PR #65, first review: one false claim corrected before merge

The review (`docs/reviews/H-A5-09-outcome-review.md`, recorded unedited on PR #65) reran all six commands byte for byte, recomputed every figure in exact fractions and confirmed all six outcomes A. It requested one change (R1). The PR said M1 × Turkish came nearer to passing Test 1 than any pair before it, and that is false: M1 × English passed Test 1 under H-A5-01's null (p1 = 0.009; H-A5-02). Corrected in the outcome file, the heading of the entry above, and the inbox: Turkish is the nearest *outcome-A run*. The merged H-A5-05 outcome said Turkish was "the nearest any pair has come to passing". That is true of Test 2 and the pair p but not of Test 1, so it gets a dated clarifying note. The 2026-11-18 entry's "Turkish came closest" refers to the three H-A5-03 runs and is correct as written (re-review 1 of PR #65, R3). Notes taken up: N1 (English is in the calibration reading's middle band, which is what makes it inconclusive), N2 (two stability bounds), N3 ("42% of draws", not "even odds"; "both inputs measured", not "any input"), N4 (why the null is narrower is not tested), N5 (the copying estimate was low confidence), N7 (a repeated label).
- Re-review 1 of PR #65 also found eight figures in the outcome files off by one in the third decimal against the generated reports (R2): hand-rounding of four-decimal values. They are corrected; none feeds a decision.

## 2026-12-07 — Handoff: development moves to Gemini in Google Antigravity

- **Decisions (Marius, 2026-12-07, in a Claude session):** further development runs in Google Antigravity with Gemini, as **Remote Agents** (a Google-managed cloud sandbox with the repository attached from GitHub), not on his PC; **any model** may write the independent review of a review-gated PR; the handoff goes in as one review-gated PR.
- **What changed (PR "rules: handoff to Gemini in Antigravity"):**
  - `CLAUDE.md` is agent-neutral. It keeps its name, because hypotheses, code and reviews cite it as `CLAUDE.md`.
  - New `AGENTS.md`: points to `CLAUDE.md` and inlines it for Antigravity (`@[CLAUDE.md](CLAUDE.md)`).
  - New `GEMINI.md`: Antigravity notes (setup in a fresh sandbox, the private repository, reviews by subagent, permissions, untrusted content) and a one-time first-session check.
  - Agent instruction files are rule files, in `CLAUDE.md` and in `tools/check_guardrails.py`: `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` at any depth; anything under a `.agents`, `.agent`, `_agents`, `_agent`, `.gemini` or `.claude` folder; and (rule only) any file a rule file includes or registers. The script change takes effect once merged.
  - New rule: agents never write instructions outside the repository (Antigravity's persistent `~/.gemini/`, the private repository, uploads), and check those places at the start of each conversation.
  - These two points, the tag wording and a review-tier rule came from the first review of the PR (`docs/reviews/rules-gemini-handoff-review.md`, R1, R2, N1–N7).
  - From re-review 1 (R3, R4, N8–N12): a reviewer may not open the author's conversation, transcript, plans or knowledge items, and author and reviewer exchange no messages (Antigravity documents that agents can read each other's transcripts and message each other); the list of Marius's customizations outside the repository is in `GEMINI.md`, a rule file; `CLAUDE.local.md` and `.mcp.json` are gated; CI checks that includes in agent rule files point to rule files inside the repository.
  - `docs/guardrails.md` and `README.md` say "the agent, whatever the model"; the inbox has the setup steps (E6).
- **State at handoff:** `main` at `68d315c` (PR #66, 2026-11-19), corpus-v1.0. A5.17 Tier 1: 14 registered runs under three protocols. Of the runs, 13 gave outcome A and one gave B (H-A5-02, M1 × English, Test 1 only). Every *cited* outcome is A: the project cites the less favourable run of each method × lexicon (H-A5-03, Part 1, point 4; `docs/benchmark.md`). Its plan checkbox is still open. Waiting on Marius: D1 (gold-set grades, blocks A8.2, A8.3, A8.8), D2 (resampling granularity), E1 (DAMOS, blocks Stage 2), E2 (blinded read, blocks V10), E3 (gold-set literature check), E5 (optional), E6 (Antigravity setup).
- **Next:** the first-session check in `GEMINI.md`. Then plan §0.6, Stage 1. Items not blocked by an inbox item: the rest of A5.17 Tier 1, A9.1–A9.2 (claims audit), A8.4–A8.5. Marius has not chosen among them since 2026-11-19; ask him.
- **Not tested, from Antigravity's documentation only (read 2026-12-07; medium confidence that it works without changes):**
  - whether the Remote Agents sandbox reaches the hosts the fetch scripts need;
  - whether the GitHub plugin can open a PR and enable auto-merge;
  - whether `@[...](...)` inlining applies in Remote Agents (the documentation says `AGENTS.md` and `GEMINI.md` load there, not whether inlining does), so `AGENTS.md` also tells the agent to read `CLAUDE.md`;
  - whether a subagent starts without the parent's conversation in Remote Agents, whether it can reach the parent's transcript, and whether it can push its review;
  - whether knowledge items from earlier conversations are put into new ones automatically.
  The first-session check tests these.
- **Not carried over, and not needed:** Claude's chat memory and the claude.ai Project. The Project's documents are dated copies of files already here (project brief, literature survey, Finding 001). The methodological guardrails kept in Claude's memory are those in `docs/guardrails.md`; the working-environment rule is in `CLAUDE.md`.

## 2026-12-07 — PR #67 merged; follow-ups from its approving review

- PR #67 (handoff to Gemini) merged at `978c740` after three reviews: CHANGES REQUESTED, CHANGES REQUESTED, APPROVE (`docs/reviews/rules-gemini-handoff-review.md`; the three reports are recorded unedited in the PR conversation).
- **Correction to the entry "Handoff: development moves to Gemini" above:** its bullet calling the gating of included or registered files "(rule only)" is out of date. CI check 7 (added in the same PR, after re-review 1) checks includes; registrations (`rules.json` and the like) remain rule only.
- Follow-ups from the approving review (N13–N17), in the review-gated PR that adds this entry:
  - N13: `GEMINI.md` lists the GitHub connection and plugin from inbox item E6 as Marius's, as tools only. Without it the first Antigravity session could not use the plugin to open the PR that would list it.
  - N14: the author commits and pushes everything before launching a reviewer.
  - N15: a review lists what the tool put into its context unasked (a Claude reviewer receives the memory snapshot automatically).
  - N16: check 7 also flags include-like forms it cannot parse.
  - N17: check 8 refuses symlinks.
- N18 (stale text) is fixed in the inbox log; the PR #67 description is corrected.
- The first review of that PR (`docs/reviews/rules-gemini-followups-review.md`) requested four changes, all made before merge: check 8 now refuses any added or changed symlink, including a rule file replaced by a link (git status `T`) and a symlinked folder such as `.claude` (R1; the folder case was a gap older than #68); the start-of-conversation check lists what each plugin bundles (R2); the inbox names the plugin entry (R3); reviews list injected context by kind and never quote it, since the repository is public (R4). Notes taken up: N1 (the plugin's MCP server for its GitHub tools is covered), N3 (check 7 also reads Claude Code's `@path` imports), N4.
- Re-review 1 of that PR requested one more change (R5): the import check now reads Claude Code's documented forms too (`@README`, escaped spaces). Notes taken up: N5 (fences only at the start of a line), N6 (check 8 also refuses submodules), N7 (the plugin entry is removed by a review-gated PR, not by reverting #68), N8, N9.

## 2026-12-08 — First session in Google Antigravity (Remote Agents): baseline check

Ran the one-time check in `GEMINI.md` ("First session in Antigravity") on `corpus-v1.0 @ 760ec8e` (`corpus-v1.0` tag at `238bbd0`), as a plain PR touching only `research-notes.md` and `docs/for-marius.md`.

- **Environment:** Ubuntu 24.04 Linux VM (user `antigravity`), **Python 3.12.16** (`/opt/pyenv/shims/python`), **Model:** Gemini (exact model ID is not exposed in the session environment; Antigravity Remote Agents).
- **Mount paths and search scope:** Public repository at `/home/antigravity/marius-vrancianu/aegean-scripts`; private repository at `/home/antigravity/marius-vrancianu/aegean-scripts-private`. Default command working directory is `/home/antigravity` (parent of both repositories). This environment provides no separate built-in workspace search tool (`grep_search`/`find_by_name`); file searches run via shell commands (`rg`, `grep`, `find`). From `/home/antigravity/marius-vrancianu/aegean-scripts`, `rg --files` does not reach the sibling `../aegean-scripts-private` (0 matches), **but** an unscoped search run from the default `Cwd` (`/home/antigravity`) would reach `aegean-scripts-private`. Agents must always pass `Cwd: /home/antigravity/marius-vrancianu/aegean-scripts`.
- **Step 1 (setup & tests):** `pip install -e ".[dev,pdf]"` succeeded (`pytest 9.2.0`, `pdfplumber 0.11.11`). `pytest -q` before fetching raw data: **340 passed, 9 skipped** (103.40 s). `pytest -q` after fetching raw data and rebuilding layers: **342 passed, 7 skipped** (97.22 s).
- **Step 2 (data fetch & corpus rebuild):** All fetch scripts succeeded and passed SHA-256 verification: `lineara.xyz` (`9c81beba669a`), `younger` (`--from /home/antigravity/marius-vrancianu/aegean-scripts-private/Younger`, all 5 files OK), `openscriptures-HebrewLexicon` (`21c9add13bc7`), `neurodecipher` (`480bad248782`). `python -m aegean.corpus.build_layers` rebuilt all three sources (1,719 lineara.xyz, 827 sigla, 503 younger witnesses; younger vs sigla: 1,112/1,125 aligned agree across 335 paired documents). `aegean.corpus.load.witnesses()` passed the `corpus-v1.0` manifest hash check and returned 1,316 training-split witnesses.
- **Step 3 (benchmark reproduction):** Reran `python -m aegean.benchmark.tier1 --method M1 --lexicon hebrew-strong-verbs --protocol H-A5-09 --out /tmp/a5-repro` and compared `/tmp/a5-repro/H-A5-09-M1-hebrew-strong-verbs.json` against `experiments/A5.17/results/H-A5-09-M1-hebrew-strong-verbs.json`. Every numerical field matched bit-for-bit (Linear A primary hit rate `0.7753623188405797`, false-positive rate `0.7837946859903382`, excess `-0.00843236714975848`, Test 1 `p = 0.7812187812187812`, Test 2 `p = 0.9310689310689311`, difference `-0.021862625498711985`, outcome A, plus all control, by-length and resampling tables). The only difference in the entire JSON was `provenance.commit` (`fbde909` vs `760ec8e`). Nothing from `/tmp/a5-repro` was committed.
- **Step 4 (GitHub path):** `gh auth status` confirmed login as `marius-vrancianu`; `git config` sets commit author to `marius-vrancianu`; repository `allow_auto_merge` is `true` with push/admin permissions. Push, PR creation, auto-merge enablement, and CI check reading are tested end-to-end on this PR.
- **Step 5 (subagent isolation, `~/.gemini/`, cross-conversation persistence):**
  - Tested with a fresh `self` subagent (`workspace: inherit`, distinct conversation ID). No parent conversation messages appeared in the subagent's context; no knowledge items, memory snapshots, plans, or walkthroughs appeared in either parent or subagent.
  - On disk, `.system_generated/logs/transcript.jsonl` did not exist (no `logs/` directory present), **but** the parent's brain directory (`/home/antigravity/.gemini/jetski/brain/<parent-id>/`) and `.system_generated/tasks/*.log` files exist and are filesystem-readable (`drwxr-xr-x`, `-rw-r--r--`) by the subagent because both run as user `antigravity` in the same VM. Review isolation therefore depends on the written rule in `CLAUDE.md` (and clean `git status`), not OS-level isolation.
  - At conversation start, `~/.gemini/` did not exist at all; it was created on demand when the first background task ran. The session's harness description states that the VM is preserved while paused and nothing is shared with other conversations. **Caveat:** this is the first Antigravity conversation in the project, so the absence of cross-conversation persistence and automatic knowledge injection must be re-verified on the second conversation.
- **Step 6 (`AGENTS.md` inlining):** Confirmed. `AGENTS.md` (805 B) loaded whole with `CLAUDE.md` (15,346 B, all 93 lines) inlined in full via `@[CLAUDE.md](CLAUDE.md)` (16,151 B combined, within Antigravity's 24,000 B limit). `GEMINI.md` (11,559 B) also loaded in full.
- **Start-of-conversation step 3 (files, plugins, skills, rules, hooks, MCP servers outside the repository; file names only, none followed):**
  - `~/.gemini/`: absent at conversation start (no `config/`, `rules/`, `skills/`, `agents/`, `plugins/`, `hooks.json`, or `mcp_config.json`).
  - `/home/antigravity/upload`: does not exist.
  - `aegean-scripts-private` top-level: `.git`, `README.md`, `Younger` (no agent rule files or config folders).
  - Connected plugins (`<plugins>`): `github`, `gdocs`, `gdrive`. (The VM image also contains pre-installed files for unconnected catalog plugins under `/opt/antigravity/plugins/`; only connected plugins are active.) File names under `/opt/antigravity/plugins/{github,gdocs,gdrive}`:
    - `github`: `plugin.json`, `assets/logo.svg`, `_erofs_skills`, `skills/github/SKILL.md`, `skills/github/scripts/gh`, `skills/github/scripts/gh.cmd` (CLI symlink `/opt/antigravity/bin/gh`). No `rules/`, `hooks.json`, `mcp_config.json`, or `agents/`.
    - `gdocs`: `plugin.json`, `auth.json`, `README.md`, `_erofs_skills`, `skills/gdocs/SKILL.md`, `skills/gdocs/references/` (9 `.md` files), `skills/gdocs/scripts/gdocs`, `skills/gdocs/scripts/gdocs.cmd` (CLI symlink `/opt/antigravity/bin/gdocs`). No `rules/`, `hooks.json`, `mcp_config.json`, or `agents/`.
    - `gdrive`: `plugin.json`, `auth.json`, `README.md`, `_erofs_skills`, `skills/gdrive/SKILL.md`, `skills/gdrive/scripts/gdrive`, `skills/gdrive/scripts/gdrive.cmd` (CLI symlink `/opt/antigravity/bin/gdrive`). No `rules/`, `hooks.json`, `mcp_config.json`, or `agents/`.
  - Available skills (`list_skills` / `<skills>`, none from this repo, listed by bare name rather than `<plugin>:<skill>`): plugin skills `github`, `gdocs`, `gdrive`; built-in/platform skills `env-setup`, `generative_ui`, `migrate-workflows`, `web-app-development`. None were read or followed.
  - Built-in subagents (`<subagents>`): `self`, `research`, `browser`, `teamwork`, `teamwork_preview`. No user-defined custom agents.
  - External rules, hooks, and MCP servers: none loaded in the session (`github`, `gdocs`, `gdrive` are OAuth CLI plugins, not MCP servers).
  - Listed in `docs/for-marius.md` as decision **D3** for Marius to confirm or remove.
- **Discrepancies in `GEMINI.md` for a separate, review-gated PR (not changed here):** (1) plugins live under `/opt/antigravity/plugins/` with CLIs in `/opt/antigravity/bin/`, not `~/.gemini/config/plugins`; (2) `~/.gemini/` is absent at start in Remote Agents and the harness states nothing is shared across conversations (re-check on conversation 2); (3) default `Cwd` with two attached repos is `/home/antigravity` and there are no dedicated workspace search tools, only shell commands; (4) skills appear by bare name (`github`), not `<plugin>:<skill>`, and the GitHub plugin provides the `gh` CLI rather than an MCP server; (5) `invoke_subagent` supports `Model: inherit | flash_lite | flash | pro` and restricts `Workspace` to `inherit` only; (6) subagents share the `antigravity` Linux user and can read parent task logs under `~/.gemini/jetski/brain/<parent-id>/.system_generated/tasks/` even when `logs/transcript.jsonl` is absent.

## 2026-12-11 — GEMINI.md updated from first-session baseline and Marius's confirmation (D3)

- **PR #70** (first-session baseline check) merged to `main` at `095d78a` on 2026-12-08 (CI `test` passed, auto-merged as a merge commit).
- **Decisions (Marius, 2026-12-11, in session):** confirmed all default Antigravity plugins (`github`, `gdocs`, `gdrive`) and built-in skills (`env-setup`, `generative_ui`, `migrate-workflows`, `web-app-development`) as his (kept as defaults though unlikely to be needed for this project), and confirmed the **Always proceed (Turbo)** permission preset.
- **Rule-file PR (`rules-gemini-baseline`, PR #71, review-gated):** updates `GEMINI.md` with the six factual corrections from the 2026-12-08 baseline, records the Turbo permission mode, marks the first-session check done (keeping the second-conversation check for cross-conversation persistence), and adds Marius's confirmed baseline list to "Marius's customizations outside the repository". Settles D3 in `docs/for-marius.md`. Independent review launched on a fresh `self` subagent (`Model: "pro"`, `Workspace: "inherit"`).

## 2026-12-11 — A9.1: frozen catalogue of 8 published quantitative claims compiled

- **PR #71** (`rules-gemini-baseline`) merged to `main` at `c62da97` after independent `pro` subagent review (`docs/reviews/rules-gemini-baseline-review.md`, `Verdict: APPROVE`; four non-blocking notes N1–N4).
- **Direction (Marius, 2026-12-11):** chose **A9.1–A9.2** (audit of published quantitative claims, plan §0.6 Stage 1 #6) as the next task.
- **A9.1 done (`docs/reports/A9.1-claims-catalogue.md`):** compiled and froze 8 quantitative claims (`C1`–`C8`) verified directly from pre-2025 open-access primary sources (Packard 1974; Palaima & Sikkenga 1999; Davis 2010; Firth 2016 *Minos* 39; Thomas 2020 *Kadmos* 59; Salgarella 2020/2021 Apollo OCD manuscript). Paywalled sources (including V9 Salgarella 2025, Davis 2013/2014, Duhoux 1978/1989/1998, Schoep 2002, Montecchi 2009/2013) are listed explicitly as excluded; no 2025–2026 or held-out material was searched or read. No exploratory queries were run on `corpus-v1.0` while compiling the catalogue.
- **Held-out budget:** all 8 claims (`H-A9-01` to `H-A9-08`) will be pre-registered as `Type: exploratory` on the 478-document training split (BH-FDR at $q = 0.05$, $m = 8$, with A1.14 resampling intervals), spending 0 of the 90 held-out documents. Claims `C1`, `C3`, and `C4` will be validated first on the 918-word Linear B list (`NeuroDecipher`, Rule 4).
- **Next:** A9.2 pre-registration PR (`a9.2-register-hypotheses`, review-gated) adding `hypotheses/H-A9-01.md` through `hypotheses/H-A9-08.md`.

## 2026-12-11 — H-A9-01 to H-A9-08 registered: A9.2 claims-audit batch (m = 8, exploratory)

- **PR #72** (`a9.1-claims-catalogue`) merged to `main` at `2f877f6`.
- **Batch registered (review-gated PR `a9.2-register-hypotheses`):** `hypotheses/H-A9-01.md` through `hypotheses/H-A9-08.md` ($m = 8$, all `Type: exploratory` on the 478-document `corpus-v1.0` training split, BH-FDR control at $q = 0.05$, A1.14 resampling across 1,000 draws, 0 of 90 held-out documents spent).
  - `H-A9-01` (C1): pure-vowel word-initial preference (`V_ALL`, within-word permutation; Linear B validation on `NeuroDecipher`).
  - `H-A9-02` (C2): Haghia Triada vs non-HT administrative initial-vowel deficit (Firth 2016; document-level permutation).
  - `H-A9-03` (C3): `o`-series vs `a/i/u`-series per-sign frequency deficit across 60 core V/CV signs (sign-label permutation; Linear B specificity check on `NeuroDecipher`).
  - `H-A9-04` (C4): `AB057 (JA)` post-`-i` rate contrast (`Linear B - Linear A`, word-label permutation + Linear A internal within-word permutation; Linear B validation on `NeuroDecipher` must recover post-`-i` glide at $p < 0.001$).
  - `H-A9-05` (C5): `AB057 (JA)` vs `AB008 (A)` initial share in `non_administrative` vs `administrative` documents (document-level register permutation).
  - `H-A9-06` (C6): canonical slot-order consistency $C$ of five L0 libation-formula stems in `non_administrative` documents (exact enumeration if $\prod k_d! \le 10^6$, else 10,000 permutations).
  - `H-A9-07` (C7): mean complete multi-sign group length in `non_administrative` vs `administrative` documents (document-level register permutation + deduplicated type check).
  - `H-A9-08` (C8): mean distinct sites per multi-document `A3xx` simple sign under document site-label permutation (plus `AB` comparator and `A5xx–A6xx` hapax share).
- **No test has been run yet.** Independent `pro` subagent review launched on this PR before any audit code is executed on Linear A.




## 2026-12-11 — PR #73 revisions after first independent review (`R1`, `R2`, `N1`–`N7`)

- First independent review (`docs/reviews/H-A9-01-08-review.md` @ `d0895cd`, `Verdict: CHANGES REQUESTED`) flagged two required fixes (`R1`, `R2`) and seven non-blocking notes (`N1`–`N7`):
  - **`R1` (`H-A9-04`):** replaced the biased raw `#(I, AB057)` count in the companion internal null and Linear B validation with the conditional post-`-i` rate $r_{\text{cond}} = \#(I, \text{AB057}) / \#(\text{core}_{60}, \text{AB057})$ over the unambiguous pool of complete multi-sign words containing ≥ 1 eligible core-preceded non-initial `AB057`/`JA` (excluding position-0 and non-core-preceded tokens from numerator and denominator; discarding any zero-denominator draw).
  - **`R2` (`H-A9-02`, `H-A9-05`):** corrected training/held-out document counts in the power checks to match `docs/heldout-split.md` and `aegean.corpus.load.documents()` (38 `HT` held out; 147 `HT` + 184 `non-HT` = 331 `administrative` and 147 `non_administrative` in the 478-document training split).
  - **Non-blocking notes applied (`N1`, `N2`, `N3`, `N5`, `N6`, `N7`):** clarified deduplicated-type permutation $p$ (`H-A9-05`, `H-A9-07`), fixed composite range to `A500`–`A699` and noted `A800`–`A807`/`SigLA:AAZ*` (`H-A9-08`), added $|D(s)|$-matched `AB` comparator (`H-A9-08`), updated NeuroDecipher file path (`H-A9-01`, `H-A9-03`, `H-A9-04`), stated fixed $m = 8$ in BH-FDR across all 8 files, and refined disclosure wording (`H-A9-01`, `H-A9-03`, `H-A9-05`, `H-A9-06`).
- Re-review requested on a fresh independent `pro` subagent before any test is executed.

## 2026-12-11 — A9.2 run completed: `H-A9-01` to `H-A9-08` and Finding 003 (`corpus-v1.0 @ c93fb53`)

- **Pre-registration & code merged:** PR #73 (`a9.2-register-hypotheses`) approved on re-review (`03691f1`) and merged at `17bae7e`; PR #74 (`a9.2-audit-code`) merged at `93ee69d`; PR #75 (`a9.2-audit-parallel`, worker multiprocessing, bit-for-bit identical) merged at `c93fb53`.
- **Execution (`python -m aegean.audit.run --out experiments/A9/results --workers 2`):** ran once on `corpus-v1.0 @ c93fb53` training split (478 documents; 0 of 90 held-out documents read) with `NeuroDecipher` Linear B validation (`918` words) and 1,000 A1.14 resampling draws per claim.
  - **Bug caught & fixed on this PR (`src/aegean/audit/extract.py`):** during inspection of `H-A9-06`'s `both` resampling draws, 43 draws showed $C < 1.0$ even though every `reading` and `bootstrap` draw had $C = 1.0$; caused by `group_document_instances` merging consecutive bootstrap copies of the same document when `reading_draw` picked two different sources (`lineara.xyz` then `younger`) with different doubtful-blanked slots. Fixed by tracking `cur_source` alongside `cur_key` (with a new unit test in `tests/test_audit.py`) and regenerating `experiments/A9/results/H-A9-06.json` (`both` $C = 1.0000$ in 1,000/1,000 draws; zero effect on primary, per-source, `reading`, or `bootstrap` numbers for any hypothesis).
- **Results (exploratory batch, $m = 8$, BH-FDR $q = 0.05$):** all 3 Linear B known-script validations passed (`H-A9-01` $p = 0.0001$; `H-A9-03` specificity $p_{\text{LB}} = 0.935$; `H-A9-04` $p = 0.0001$ and 100.0% subsampled power at Linear A's 55-word scale), and all 8 primary tests passed BH-FDR (`H-A9-05` $p_{\text{raw}} = p_{\text{adj}} = 0.0065$, surviving type deduplication $p = 0.0204$; all other 7 $p_{\text{raw}} = 0.0001$, $p_{\text{adj}} = 0.00011$; `H-A9-06` exact $p = 1.88 \times 10^{-10}$).
- **Key nuances recorded in `findings/003-a9-claims-audit.md` and `hypotheses/outcomes/H-A9-01.md`–`H-A9-08.md`:**
  - `H-A9-01`: `AB038 (E)` is *not* word-initial (`26.7%`) in Linear A, unlike Linear B (`72.0%`), whereas `AB010 (U)` is strongly initial (`65.9%`) vs Linear B (`7.7%`).
  - `H-A9-02`: Firth's HT vs non-HT gap reproduces (`14.3%` vs `33.7%`) without interpretive "transaction term" exclusions, driven by `AB008 (A)` (`6.5%` vs `20.5%`), while `AB010 (U)` moves slightly opposite (`3.6%` vs `1.0%`).
  - `H-A9-03`: both inventory gap (5/13 `o`-signs attested) and attested-only frequency gap ($p = 0.0008$) hold; `AB014 (DO)` is 0 in `corpus-v1.0` (contra Packard 1974); `e`-series is also depressed ($p = 0.0009$).
  - `H-A9-04`: Linear A `AB057` sits on chance (`25.0%` vs `27.0%` null, $p = 0.634$) despite 100% power to detect a Linear B-strength glide at $n = 55$ words.
  - `H-A9-08`: pooled `AB` signs also site-cluster ($p = 0.0001$) because site permutation mixes registers, but inside `sigla` and `younger`, `AB` loses site-clustering ($p = 0.143$ / $0.082$ matched) while `A3xx` stays strongly site-restricted ($p = 0.0001$ / $0.0016$); `A500–A699` composite hapax share is `61.4%` (`53.5%–61.9%` across sources, 100% of `reading` draws > 50%).
- **Next:** open review-gated PR (`a9.2-claims-audit-run`) and launch independent `pro` subagent reviewer (`docs/reviews/finding-003-a9-review.md`) per `CLAUDE.md` → Finding reviews.


## 2026-12-12 — A5.17 pre-registration: `H-A5-15` to `H-A5-20` (Japanese verbs + method `M2CV`)

- **Code & validation merged in PR #77 (`f875e94`):**
  - Pinned EDRDG JMdict common subset (`scriptin/jmdict-simplified` `3.6.2+20261208010459`, CC BY-SA 4.0, SHA-256 `6f8cf9c5…`, fetched not committed) as a fourth unrelated-language verb lexicon (`japanese-verbs`, `japanese-verbs-dolgo`, `japanese-verbs-cv`; 502 forms each), stress-testing open-syllable `(C)V` + 5-vowel phonotactics.
  - Added method `M2CV` (`src/aegean/benchmark/m2cv.py`, registered in `tier1.METHODS`): 10 Dolgopolsky consonant classes + 5 vowels (`a, e, i, o, u`), normalised Levenshtein distance ≤ 0.25 (`1/4`), exact length-gated depth-2 SymSpell indexing + linear/banded early-exit verification; named `M2CV` (under plan §A5.3's `M2` sound-class edit-distance family) to keep `M3`–`M5` reserved for Tier 2 neural/probabilistic methods.
  - **Rule 4 positive known-script validation** (`experiments/A5.17/results/m2cv-validation.json`, Linear B ↔ Greek from `linear_b-greek.cog`, 502 Greek CV forms vs 1,000 `posbigram` pseudo-lexicons): `M2CV` recovers Greek decisively at Linear A's scale (400 words, 399 eligible: real `0.298` vs null `0.086`, excess `+0.212`, `p = 0.0010`) and full Linear B (917 eligible: `0.299` vs `0.086`, `+0.213`, `p = 0.0010`). Consonant-only `M2` also recovers Greek (`+0.062` at n = 382, `+0.045` at n = 881, both `p = 0.0010`) on a much higher false-positive floor (`0.731–0.734`).
  - `M2CV` `posbigram` null overlaps are `0.191–0.212` (English/Turkish/Japanese) and `0.504` (Hebrew), much lower than `M1`/`M2`'s `0.53–0.79`.
- **Pre-registered batch (review-gated PR `a5.17-register-h-a5-15-20`, protocol `H-A5-09` pairs 7–12 of 12, running A5 count 20):**
  - `H-A5-15`: `M1 × japanese-verbs`
  - `H-A5-16`: `M2 × japanese-verbs-dolgo`
  - `H-A5-17`: `M2CV × hebrew-strong-verbs-cv`
  - `H-A5-18`: `M2CV × english-verbs-cv`
  - `H-A5-19`: `M2CV × turkish-verbs-cv`
  - `H-A5-20`: `M2CV × japanese-verbs-cv`
- **Zero Linear A hit rates computed.** Independent `pro` subagent review requested before any test is executed.


## 2026-12-12 — A5.17 completed: `H-A5-15` to `H-A5-20` run and Finding 004 (`corpus-v1.0 @ be5e277`)

- **Pre-registration approved & merged:** PR #78 (`a5.17-register-h-a5-15-20`) passed independent `pro` review (`docs/reviews/H-A5-15-20-review.md`, `Verdict: APPROVE`) and merged at `be5e277`.
- **Execution (`python -m aegean.benchmark.tier1`, sequentially in registration order `H-A5-15` → `H-A5-20` on `corpus-v1.0 @ be5e277`, training split, Layer L1, 0 of 90 held-out documents spent):**
  - `H-A5-15` (`M1 × japanese-verbs`): LA `0.671` vs `0.669` (`+0.003`, `p1 = 0.4745`), Test 2 `+0.004` (`p2 = 0.4196`), **Outcome A**.
  - `H-A5-16` (`M2 × japanese-verbs-dolgo`): LA `0.638` vs `0.631` (`+0.006`, `p1 = 0.3776`), Test 2 `+0.007` (`p2 = 0.3337`), **Outcome A**.
  - `H-A5-17` (`M2CV × hebrew-strong-verbs-cv`): LA `0.100` vs `0.101` (`−0.002`, `p1 = 0.6074`), Test 2 `+0.003` (`p2 = 0.3826`), **Outcome A**.
  - `H-A5-18` (`M2CV × english-verbs-cv`): LA `0.109` vs `0.092` (`+0.018`, `p1 = 0.0579`; SigLA alone `p1 = 0.0440`, 8.2% resampling `p1 ≤ α`), Test 2 `+0.008` (`p2 = 0.2807`, 0.0% resampling `p2 ≤ α`), **Outcome A**.
  - `H-A5-19` (`M2CV × turkish-verbs-cv`): LA `0.177` vs `0.187` (`−0.010`, `p1 = 0.8272`), Test 2 `−0.006` (`p2 = 0.6503`), **Outcome A** — whereas the descriptive Finding 001 unigram null gives `+0.066`, **`p = 0.0010`** on Linear A (and `+0.021`, `p = 0.0040` on Linear B).
  - `H-A5-20` (`M2CV × japanese-verbs-cv`): LA `0.124` vs `0.123` (`+0.002`, `p1 = 0.4925`), Test 2 `+0.004` (`p2 = 0.3756`), **Outcome A** — whereas the descriptive Finding 001 unigram null gives `+0.079`, **`p = 0.0010`** on Linear A (and `+0.019`, `p = 0.0020` on Linear B), exposing the open-syllable `(C)V` phonotactics trap.
- **Reviewer notes `N1`–`N5` addressed:** reachable CV-length filtering (`3–9` for Hebrew `n = 374`, `3–10` for English/Turkish/Japanese `n = 388`) leaves every `p1` identical (`0.6074, 0.0579, 0.8272, 0.4925`); excluding length-3 zero-edit queries (`4–9`/`4–10`) yields `0.6074, 0.1059, 0.8292, 0.4655`.
- **Full A5.17 synthesis (`findings/004-a5-tier1-false-positive-benchmark.md`):** 20 registered runs (`H-A5-01`–`H-A5-20`), 3 protocols, 3 methods (`M1`, `M2`, `M2CV`), 4 languages; 4/9 unrelated pairs false-positive under naive unigram nulls; Test 1 alone unsafe; **0/14 Test 2 false positives** across all unrelated-language runs (`min p2 = 0.2807`); all 12 unique `(method, lexicon)` pairs cited as Outcome A; Rule 4 positive validation passed on Linear B ↔ Greek (`M2CV`: `+0.212`, `p = 0.0010` at n = 399; `M2`: `+0.062`, `p = 0.0010` at n = 382). Checked off **`[x] A5.17`** in `plans/phase2-analysis-plan.md` and updated `docs/benchmark.md`.
- **Next:** open review-gated PR (`a5.17-run-and-finding-004`) and launch independent `pro` subagent reviewer (`docs/reviews/finding-004-a5-review.md`) per `CLAUDE.md` → Finding reviews.


## 2026-12-13 — A8.1 literature verification (E3 settled) and DAMOS (E1) status check

- **E3 settled:** Verified all 16 literature rows in `data/gold-input/literature-items.tsv` and the 5 `HT 31` labelled vessel designations directly against primary peer-reviewed PDFs (pre-2024 publications only; zero held-out material touched):
  - Identified the previously unnamed *Minos* article (`16605`) as **Uchitel, A. (2016)**, “‘River’ and ‘Earth’: Two ‘provinces’ of the Minoan principality of Phaistos – Hagia Triada”, *Minos* 39: 17–26 (`PA-I-TO`, `SU-KI-RI-TA`, `SE-TO-I-JA`, `SU-KI-RI-TE-I-JA`, `DA-I-PI-TA`, `KA-PA`, `KA-TA-RE`).
  - Verified `KU-RO`, `PO-TO-KU-RO`, `KI-RO`, `PA-I-TO`, `SE-TO-I-JA` in **Steele & Meissner (2017)** pp. 6, 8 and **Duhoux (2007)** p. 233; `SU-KI-RI-TA`, `SU-KI-RI-TE-I-JA`, `DA-I-PI-TA`, `QA-QA-RU`, `DI-DE-RU`, `PA-RA-NE`, `DI-KI-TE`, `I-DA` in **Del Freo (2023)** pp. 26–30; and the 5 `HT 31` vessel labels in **Duhoux (2000–2001)** *Minos* 35–36: 31–62 (pp. 34, 42–44, 57).
  - Flagged one source discrepancy for `D1`: Linear B `da-i-pi-ta` (`KN B(5) 799`) is a personal name (Olivier / Del Freo 2023 p. 26), whereas Uchitel (2016 p. 18) lists it among toponyms; kept Grade B `person` with the discrepancy noted (and coarse A8.8 classes merge person and place into `name-like`).
  - Rebuilt `data/processed/gold/` (`gold_set_sha256` updated in `MANIFEST.json`) and `docs/reports/A8.1-gold-set.md`. Only Marius's confirmation of grades (**D1**) remains before freezing A8.1.
- **E1 (DAMOS) checked:** Checked `https://damos.hf.uio.no/` and **Aurora, Nedić, Nesøen & Haug (2025)** (*DHNB*, EpiDoc XML export): no public bulk download archive exists yet; the web interface still exports word-search CSVs only. Updated `DATA_SOURCES.md` and `docs/for-marius.md` (`E1`), and drafted a request email to Federico Aurora (`federico.aurora@ub.uio.no`) for Marius.


## 2026-12-13 — A8.1 frozen (`D1` settled); A8.2–A8.8 paused on E1 (DAMOS)

- **D1 settled:** Marius confirmed the 16 Grade A/B scorable items (keeping `DA-I-PI-TA` as Grade B `person`, noting Uchitel 2016's toponym discrepancy) and excluded the 5 Grade C items (`KA-PA`, `KA-TA-RE`, `DI-KI-TE`, `I-DA`, `KU-NI-SU`).
- **A8.1 frozen (`[x] A8.1`):** Updated `src/aegean/roles/gold.py` (including updating the five `HT 31` rows' `source_check` to `verified (witnesses read; primary PDF Duhoux 2000-2001 pp. 34, 42-44, 57)` so the frozen TSV carries no stale search-excerpt labels), rebuilt `data/processed/gold/` and `docs/reports/A8.1-gold-set.md`, and added frozen-status assertions to `tests/test_gold.py`.
  - Frozen `gold_set_sha256`: `aa6b66d6e947b050307bd0f9bfcf7d5e732e6863e50eefe2f936af9d11d0bfa1` (on `corpus-v1.0` training witnesses `d2d4b41f…`, Layer L0, 0 of 90 held-out documents spent).
  - Scorable counts (16 Grade A/B): 5 `vessel_designation`, 4 `place`, 4 `person`, 2 `total_marker`, 1 `deficit_marker`.
- **A8.2–A8.8 paused:** Marius elected to pause A8.2–A8.8 until E1 (DAMOS bulk Linear B tablet corpus from Federico Aurora, `federico.aurora@ub.uio.no`) is obtained so Rule 4 Knossos↔Pylos validation can run properly.


## 2026-12-13 — A1.10 completed: Linear B control corpus (`mwenge/linearb.xyz` + `InsiderPhD/words.csv`, E1 settled)

- **Decision:** Marius asked whether bulk-downloadable alternatives to waiting for a direct DAMOS email existed, and approved adopting `mwenge/linearb.xyz` (which repackages DAMOS transcriptions & metadata under CC BY-NC-SA 4.0 alongside `linear-b.kinezika.com`'s lexicon) plus `InsiderPhD/Linear-B-Dataset`'s `words.csv` as an independent role-label cross-check.
- **Pinned fetchers (raw files fetched, never committed):**
  - `data/raw/linearb.xyz/fetch.py` (commit `84e0b00ec00292e7afd4f88315dd715b11666efb`): `LinearBInscriptions.js` (`0967d756…`, 10.5 MB) and `lexicon.js` (`0a9c7182…`, 1.5 MB). Intentionally excludes `annotations.js` (an unrelated Linear A leftover file).
  - `data/raw/linearb-words/fetch.py` (commit `50099082190f2b0b98ad5e15fc35cfed51161587`): `word-sets/words.csv` (`46fd41a0…`, 579 KB).
- **Parser, builder, and loader (`src/aegean/corpus/linearb.py`):**
  - Parses all **5,889** documents (`5,524` tablets, `183` sealings/nodules, `182` vases): Knossos `4,223` non-vase (`99.98%` of live DAMOS `4,224`) + `4` vases, Pylos `986` (`98.2%` of live DAMOS `1,004`), Thebes `363` + `64` vases, Mycenae `87` + `14` vases.
  - Parses `45,434` items across `14,987` lines (`17,299` words, `6,422` logograms including `333` ligatures, `1,016` isolated uppercase syllabogram abbreviations, `2,355` exact measure subunits `L/M/N/P/Q/T/S/V/Z`, `8,951` exact integer numerals), tracking damage brackets, erasures (`⟦⟧`), partial brackets (`⌞⌟`), and filtering out all Latin editorial notes (`vacat`, `deest`, `supra`, `sigillum`, `mut.`, `inf.`, `sup.`).
  - **Data-quality catch:** Caught and fixed **60** upstream Unicode Aegean-numeral encoding bugs in `LinearBInscriptions.js` (e.g., `72` encoded as `𐄖𐄊` = `74` on Knossos 100-sheep tablet `KN Dd 1366` where `72 + 27 + 1 = 100`). Numerals are parsed from DAMOS's primary `transliteratedWords` field and flagged with `unicode_numeral_mismatch`.
  - **Combined lexicon (`5,341` entries):** Covers `3,143 / 3,151` (`99.7%`) of intact Knossos+Pylos multi-sign word types, keeping `lexicon.js` and `words.csv` fields separate so downstream A8.8 hypotheses can pre-register transparent role rules and handle homographs (e.g. `pu-ro`).
  - **Output hashes (`data/processed/linearb/MANIFEST.json`, gitignored JSONL outputs):** `tablets.jsonl` = `5c020198e0d1d1a2d008d716f0e3945eadd223e9b355c4741c7d09652742cf94`; `lexicon.jsonl` = `7c93bbd21b12c4a603a41a88fb7b3a8827c41d2ee68347222875ae9e0ef057c1`.
  - **Hand-checked fixtures (`tests/test_linearb.py`):** `PY Ta 641` (LiBER/DMG2), `PY An 1`, `KN Fp(1) 1 + 31` (CoMIK/LiBER/Duev 2019), `KN Dd 1366 + 5360`, `PY Aa 60`, `KN K(1) 877`.
- **Unblocked:** A8.2–A8.8 (starting with A8.2 commodity association, A8.3 abbreviation test, A8.4 fraction-by-commodity, A8.5 roster order, leading into A8.6–A8.8 role classifier).
