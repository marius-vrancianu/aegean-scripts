# Independent review — `H-A9-01` to `H-A9-08` (A9.2 claims-audit batch, $m = 8$), PR #73

- **Reviewer:** Gemini (model ID not exposed; Antigravity Remote Agents), a fresh `self` subagent launched by the author session, 2026-12-11. I wrote no part of `H-A9-01`–`H-A9-08`, `docs/reports/A9.1-claims-catalogue.md`, or PR #73. Required by `CLAUDE.md` → Merging (review-gated). I was given only the PR number, the fixed review prompt (`CLAUDE.md` → Merging), the repository name, and its checkout path.
- **Independence (`CLAUDE.md` step 1):** I did not open the author's conversation or transcript, or anything a tool kept from it (plans, task lists, walkthroughs, task logs under `~/.gemini/jetski/brain/`, knowledge items, or other memory). Author and I exchanged no messages between the prompt and this report.
- **Put into my context unasked** (listed by kind, without quoting contents): Antigravity platform system/environment instructions and tool declarations; the checked-out repository's rule files (`AGENTS.md` with `CLAUDE.md` inlined, and `GEMINI.md`); the attached repository mount list (`<project_resources>`); connected plugin names (`<plugins>`) and available skill names/descriptions (`<skills>`); built-in subagent names/descriptions (`<subagents>`); my own conversation ID, artifact directory path, active workspace list, and the caller agent's ID (`<user_information>` / `<subagent_reminder>`); and current date and location (`<context>`). No memory snapshot, knowledge item, plan, walkthrough, or project document list was injected. I opened none of the caller's files or artifacts. None of this unasked context bears on the scientific or statistical evaluation of PR #73 (beyond `AGENTS.md`/`CLAUDE.md`/`GEMINI.md` specifying the review rules and the `github` skill instructions used to inspect PR #73 and push this review).
- **Reviewed:** branch `a9.2-register-hypotheses` @ `bed7676` against `origin/main` @ `2f877f6`: `hypotheses/H-A9-01.md` through `hypotheses/H-A9-08.md`, `research-notes.md` (`+15`/`-0` lines), and the PR #73 description. Checked against `docs/reports/A9.1-claims-catalogue.md`, `plans/phase2-analysis-plan.md`, `hypotheses/TEMPLATE.md`, `docs/reports/A1.11-baseline-statistics.md`, `docs/reports/A1.9-source-disagreements.md`, `docs/heldout-split.md`, `docs/inclusion-rules.md`, `docs/corpus-changelog.md`, `docs/schema.md`, `docs/layers.md`, `findings/001-yadiktu-null-test.md`, `findings/002-a2-arithmetic-corpus-v0.1.md`, `src/aegean/corpus/{baseline,layers,load,resample,schema,witnesses,build_layers,document_list,inclusion,split}.py`, and `src/aegean/benchmark/inputs.py`.
- **Rerun / verified:**
  - `pytest -q`: 342 passed, 7 skipped (97.80 s).
  - `tools/check_guardrails.py origin/main`: failed only for the missing review file before this push.
  - `aegean.corpus.load.declares_confirmatory`: confirmed `False` on all eight hypothesis files (`- **Type:** exploratory`).
  - Verified the 60 core V/CV `AB` signs against `aegean.corpus.layers.LB_VALUES` (74 unique values; excluding the exact 14 complex/diphthong signs leaves `13 + 13 + 11 + 13 + 10 = 60`), verified Unicode (`U+10600`–`U+1077F`) and SigLA sign classes (`A301`–`A372`, `A5xx–A6xx`, `A8xx`, `SigLA:*`), verified `linear_b_control()` returns 918 distinct words of length $\ge 2$ with all tokens in `LB_VALUES` and `JA` present, and verified metadata counts on `load.documents()` (478 training documents, 57 sites, 331 `administrative` [147 `HT`, 184 `non-HT`], 147 `non_administrative`) and combinatorial null space sizes.
  - Tested the `H-A9-04` companion internal null on synthetic toy words (pure synthetic i.i.d. strings, zero Linear A or Linear B data) to verify the selection/initiality bias of the raw bigram count vs conditional rate.
- **Deliberately not done:** I computed **no** test statistics, hit rates, frequencies, or p-values on Linear A witnesses (`corpus-v1.0`) and **no** Linear B validation statistics (`H-A9-01`, `H-A9-03`, `H-A9-04`) so that no results leak before pre-registration is merged. I read no held-out material (`data/heldout.txt` split entries, KN Zg 57/58, excluded publications, or `aegean-scripts-private/Younger/`).

## Summary

The batch design is thorough and well structured: all eight hypotheses trace cleanly to the frozen `A9.1` catalogue, commit to `Type: exploratory` on the 478-document training split (spending 0 of 90 held-out documents), control multiplicity via Benjamini–Hochberg FDR at $q = 0.05$ ($m = 8$), include explicit seeds and `A1.14` resampling, specify Rule 4 Linear B validations where applicable, and honestly disclose prior literature and `A1.11`/`Finding 001` figures.

However, **two required changes** must be fixed before merge, while the hypothesis files are still mutable:

1. **`R1` (`H-A9-04`, line 35):** The companion internal null contradicts itself and commits both `p_glide,LA` (part of the formal decision rule) and the mandatory Rule 4 Linear B validation (`p_glide,LB < 0.001`) to a biased raw bigram count `#(I, AB057)` instead of the conditional post-`-i` rate.
2. **`R2` (`H-A9-02`, line 46; `H-A9-05`, line 44):** Both power checks state inaccurate training/held-out document counts relative to `docs/heldout-split.md`, `docs/reports/A1.11-baseline-statistics.md`, and `load.documents()` already on `main`.

Seven non-blocking notes (`N1`–`N7`) are also recorded below.

---

## Required changes

### `R1` — Fix the contradictory and biased companion internal null in `hypotheses/H-A9-04.md` (line 35)
*Confidence: high (mathematical derivation; verified on synthetic toy words).*

`H-A9-04.md` line 35 reads:

> independently permute the sign order within every eligible Linear A word containing `AB057` (preserving exact word lengths and sign multisets; $R = 10{,}000$, seed `2026121104`), recomputing the share of non-initial `AB057` preceded by a sign in $I$ (excluding permutations where `AB057` lands at position 0 when computing the conditional rate, and equivalently testing the raw count of `(I, AB057)` adjacent bigrams, which has a fixed denominator across all permutations — the raw count of `(I, AB057)` bigrams is used as the exact internal permutation statistic!).

Three issues sit in this sentence, and because `p_glide,LA` enters the formal decision rule (lines 44–46) and `p_glide,LB < 0.001` is the mandatory Rule 4 validation criterion (lines 38–39, 43), it cannot be left ambiguous or biased in an immutable file:

1. **False equivalence and non-constant denominator:** Across uniform within-word permutations, `AB057` can permute into or out of position 0, and non-core signs (e.g. `A301`) can permute into or out of position $k-1$. Consequently, the conditional denominator `#(core_60, AB057)` (eligible non-initial `AB057` tokens preceded by one of the 60 core signs) is **not** constant across permutations, and the raw count `#(I, AB057)` is **not** equivalent to the conditional rate `#(I, AB057) / #(core_60, AB057)`.
2. **Ambiguous word pool:** Line 32 specifies words containing $\ge 1$ eligible non-initial `AB057`, whereas line 35 writes "every eligible Linear A word containing `AB057`" (which also includes words where `AB057` occurs only at position 0, such as `JA-SA-SA-RA-ME`).
3. **Bias in raw `#(I, AB057)` under either pool:**
   - If the pool is words with $\ge 1$ eligible non-initial `AB057` (line 32), unrestricted within-word permutation suffers from **selection bias**: 100% of selected words have non-initial `AB057` in the observed data, whereas in permutations `AB057` lands at position 0 in $\sim 1/L$ of words (where it has no predecessor), systematically deflating the null expectation of `#(I, AB057)` and creating spurious post-`-i` enrichment. On a synthetic test of 178 i.i.d. 3-sign words with zero glide preference (`P(I)=0.2, P(C)=0.6, P(JA)=0.2`, filtered to non-initial `JA`), raw `#(I, JA)` gave `obs = 39` vs `null_mean = 32.26` ($p = 0.054$), whereas the conditional rate `#(I, JA) / #(core, JA)` gave `obs = 0.1931` vs `null_mean = 0.2016` ($p = 0.651$).
   - Conversely, if the pool includes all complete `AB057`-bearing words (including `JA-`-initial words), `AB057`'s strong word-initial preference (`A1.11`: 43/109 unbroken tokens in `lineara.xyz`) depresses observed `#(I, AB057)` relative to null even when there is no post-`-i` avoidance (synthetic test with 50% initial `JA` and no glide preference: raw `obs = 27` vs `null_mean = 32.58`, $p_{\text{upper}} = 0.933$).

**Requested fix in `hypotheses/H-A9-04.md`:**
1. State unambiguously which set of complete multi-sign words is permuted in the companion internal test (e.g. all complete multi-sign words containing $\ge 1$ `AB057`, or all containing $\ge 1$ eligible core-preceded non-initial `AB057`).
2. Define the internal permutation statistic for both `p_glide,LA` (lines 25, 35) and Linear B validation `p_glide,LB` (lines 38–39) as the **conditional post-`-i` rate**
   $$r_{\text{cond}} = \frac{\#(I, \text{AB057})}{\#(\text{core}_{60}, \text{AB057})}$$
   recomputed on each within-word permutation (excluding position-0 and non-core-preceded `AB057` occurrences from both numerator and denominator; discarding/skipping only if a full-corpus draw ever had denominator 0), and remove the erroneous claim that raw `#(I, AB057)` is equivalent and has a fixed denominator.

### `R2` — Correct inaccurate document counts in the power checks of `H-A9-02.md` (line 46) and `H-A9-05.md` (line 44)
*Confidence: high (checked against `docs/heldout-split.md`, `docs/reports/A1.11-baseline-statistics.md`, and `aegean.corpus.load.documents()`).*

1. **`H-A9-02.md` line 46** writes: `T1 contains 194 HT documents (28 held out -> ~166 HT in training) and ~200+ non-HT administrative documents in training.`
   - Per `docs/heldout-split.md` (lines 41–44, 57), **38** `HT` documents are held out (28 tablets + 5 nodules + 4 roundels + 1 clay vessel), not 28. In `load.documents()`, the 478-document training split has **154** `HT` documents (**147** `administrative` + 7 `non_administrative`) and **184** `non-HT` `administrative` documents (consistent with `A1.11` lines 207 & 216: `326 - 151 = 175` in `lineara.xyz`).
2. **`H-A9-05.md` line 44** writes: `Across the 478 training-split documents (~80–120 non_administrative and ~360–400 administrative)`.
   - `A1.11` lines 207–208 already report `326` `administrative` and `146` `non_administrative` documents in `lineara.xyz` alone (`load.documents()` has **331** `administrative` and **147** `non_administrative`).

The power conclusions are stronger with the true counts ($\binom{331}{147} \approx 10^{97}$ for `H-A9-02`, $\binom{478}{147} \approx 10^{127}$ for `H-A9-05`), so this does not alter design or thresholds, but the factual numbers in these immutable files should match `main`.

---

## The four required checks (`CLAUDE.md` → Merging)

### 1. Null model
- **`H-A9-01`:** Within-word sign-order permutation over complete multi-sign groups ($R = 10{,}000$, seed `2026121101`). Sound: preserves exact word length $L$ and sign multiset; $N_V$ and $\frac{1}{N_V}\sum_{k \in V} \frac{1}{L_k}$ are permutation-invariant, and the expectation identity $\mathbb{E}_{\text{null}}[\sum_{k \in V}\mathbb{I}(\text{pos}(k)=0)] = \sum_{k \in V}\frac{1}{L_k}$ holds even when a word contains multiple `V_ALL` tokens. Restricting the primary test to complete words (`baseline._edge_intact` on both edges and all tokens identified) correctly removes right-edge truncation bias from the $1/L_k$ expectation. Validated on `NeuroDecipher` Linear B ($p < 0.001$).
- **`H-A9-02`:** Document-level `HT` vs `non-HT` label permutation across eligible `administrative` documents ($R = 10{,}000$, seed `2026121102`), preserving exact group document counts and within-document clustering, with within-group deduplication recomputed per permutation. Validated against the schema: `docs[doc_key]["register"] == "administrative"` and `docs[doc_key]["site"] == "HT"` come from `load.documents()`, avoiding `lineara.xyz`'s Arkhanes site-label error (`A1.9`). Also note that `Younger` has no `HT` documents, so `Younger` is appropriately excluded from the single-source contrast while participating normally in `A1.14` `reading` draws on non-HT documents.
- **`H-A9-03`:** Vowel-column label permutation across the 60 core V/CV `AB` signs ($R = 10{,}000$, seed `2026121103`). Sound: keeps exact Zipfian per-sign token counts and column sizes (`13, 13, 11, 13, 10`) fixed, avoiding the anti-conservatism of pooled-token chi-square tests. Verified all 60 sign IDs against `aegean.corpus.layers.LB_VALUES` (74 unique signs; the remaining 14 are the exact 14 complex/diphthong signs excluded in `A9.1` §3). Using `l1_of` / Unicode Linear B avoids SigLA's `AB072 = ko` error (`docs/layers.md`). Specificity check on Linear B (`p_LB > 0.05`) is sensible for a 5-vowel control.
- **`H-A9-04`:** Primary cross-script word-label permutation ($R = 10{,}000$, seed `2026121104`) on words containing $\ge 1$ eligible core-preceded non-initial `JA`, preserving word-level clustering, is sound. Companion internal null requires **`R1`** before merge.
- **`H-A9-05`:** Document-level register permutation across all 478 training documents ($R = 10{,}000$, seed `2026121105`), keeping document counts $(n_{JA,d}, n_{A,d})$ intact and discarding any degenerate zero-denominator draw (expected 0). Sound; see `N1` on the deduplicated type diagnostic's `p`-value.
- **`H-A9-06`:** Within-document attested-slot permutation ($|\Omega| = \prod_d k_d!$; exact enumeration if $|\Omega| \le 10^6$, else $R = 10{,}000$, seed `2026121106`), exact analogue of `H-A2-07` with $\mathbb{E}_{\text{null}}[C] = 0.50$. All five L0 stem signatures (`I-*301`, `SA-SA-RA`, `U-NA-(RU-)KA-NA`, `I-PI-NA`, `SI-RU`) and Secondary diagnostic #3 stems (`A-TA-`, `TA-NA-`, `-WA-JA`) verified exact against `LB_VALUES`. Verified that no two of the five slots share compatible start/end boundary IDs, so matches inside an undivided sign-group cannot overlap, making starting-token ordering well-defined. Multi-side canonical order matches `corpus-v1.0` sorting in `build_layers.py` / `resample.py`.
- **`H-A9-07`:** Document-level register permutation across eligible documents ($R = 10{,}000$, seed `2026121107`), preserving document counts and within-document length correlation. Sound; see `N1` and `N4`.
- **`H-A9-08`:** Document-level `site` permutation across all 478 training documents and 57 sites ($R = 10{,}000$, seed `2026121108`), conditioning on exact document frequencies $|D(s)|$, per-site document counts, and within-document sign co-occurrence, and appropriately restricting the primary test to multi-document `A3xx` signs ($d(s) \ge 2$). Sound; see `N2`, `N3`, `N4`.

### 2. Power check
- Across all eight hypotheses, the BH-FDR batch size is $m = 8$ at $q = 0.05$, giving strictest rank-1 threshold $\alpha_1 = 0.05 / 8 = 0.00625$.
- All Monte Carlo tests use $R = 10{,}000$ with Phipson–Smyth $p = (1 + \#\{\text{extreme}\}) / (R + 1)$, giving minimum attainable $p = 1/10{,}001 \approx 0.00010 \ll 0.00625$.
- `H-A9-06` correctly applies exact enumeration when $|\Omega| \le 10^6$ and explicitly guards low-power cases ($\sum_d \binom{k_d}{2} < 10$ or $1/|\Omega| > 0.00625 \implies$ `inconclusive`).
- Combinatorial space checks verified: `H-A9-03` has $\frac{60!}{34!\,13!\,13!} \approx 4.6 \times 10^{22}$ (and $\binom{45}{6} = 8.15 \times 10^6$ for attested-only); `H-A9-05` has $\log_{10}|\Omega| = 126.7$; `H-A9-08` has $\log_{10}|\Omega| = 506.5$.
- Subject to **`R2`** (correcting the document counts quoted in `H-A9-02` and `H-A9-05`), all power checks pass.

### 3. Decision rule and batch count
- Batch declaration is identical across all eight files: `A9 claims-audit batch 1 = {H-A9-01, ..., H-A9-08} (m = 8). Running count of A9 hypotheses registered: 8.`
- All eight declare `- **Type:** exploratory` (spending 0 of 90 held-out documents; `load.declares_confirmatory` returns `False` for all eight).
- Decision rules (`Supported` / `Not supported` / `Inconclusive`) are mutually exclusive and exhaustive in every file (after fixing `R1` for `H-A9-04`). See `N6` regarding keeping $m = 8$ fixed in BH if any individual hypothesis triggers an `inconclusive` guard.

### 4. "What I already know that could bias this"
- Checked against `A1.11`, `A1.9`, `A8.1`, `A9.1`, `Finding 001`, `Finding 002`, and `docs/literature-survey-2026-10.md`.
- Every prior repository figure relevant to the batch (`A1.11` top-20 positional counts for `AB008`, `AB028`, `AB057`; `Finding 001`'s 80.5% `a/i/u` share; `AB002 (RO)` in top 25; overall mean word lengths across the three sources; total distinct/hapax sign counts; `A1.9` composite encoding differences; the six-slot libation formula and example sigla from the survey) is honestly disclosed alongside published primary-source figures (`Packard 1974`, `Firth 2016`, `Thomas 2020`, `Salgarella 2020/2021`). Minor omissions that are non-blocking are noted in `N7`.

---

## Non-blocking notes

- **`N1` (`H-A9-05` line 25 / line 42; `H-A9-07` line 25 / line 43):** Both decision rules refer to a threshold `p > 0.05` for the secondary deduplicated type check, while item 1 under `Test` describes computing the difference over distinct types without explicitly stating the permutation procedure for its `p`. Clarify in item 1 (or in `src/aegean/audit/`) that the deduplicated type check's `p` uses the exact same document-level register permutation, recomputing distinct sign-groups per register on each draw (just as in `H-A9-02`).
- **`N2` (`H-A9-08` lines 19–20, composite sign classes):** `A600` exists in both Unicode (`U+10703`) and SigLA (`(*180+{*31}) || B`) and matches "`A5` or `A6` followed by two digits", whereas `(A501–A699)` excludes `A600` (so `A500–A699` matches the regex better). Also note for the secondary composite hapax diagnostic that SigLA's `SigLA:AAZ1000` and `SigLA:AAZ1001` are unnamed composites (not abstract signs) and Unicode has `A800–A807` (`A1.9` notes `A805` vs `A605`).
- **`N3` (`H-A9-08` line 31, `AB` comparator):** Because `AB` signs have higher average document frequencies $|D(s)|$ than `A3xx` signs, reporting both all multi-document `AB` signs and an `AB` subset matched to `A3xx`'s $|D(s)|$ range (using the same site-permutation test) will sharpen the secondary comparison.
- **`N4` (`H-A9-05`, `H-A9-07`, `H-A9-08` and `A1.14` resampling):**
  - In `H-A9-05` and `H-A9-07`, `sigla` covers only 23 `non_administrative` documents vs 310 `administrative` (`A1.11`), so `primary_reading` (`sigla > lineara.xyz > younger`) uses `sigla` mainly for `administrative` and `lineara.xyz` mainly for `non_administrative`. The within-source tables (`lineara.xyz` alone and `younger` alone) are therefore critical checks on register differences.
  - In `H-A9-08`, `A1.14` bootstrap draws with replacement (`bootstrap` and `both`) pull distinct-site counts $S(s)$ downward for low-frequency signs just as they bias distinct-type counts low (`A1.11`), so `reading` draws give the cleaner sensitivity check for $S(s)$ and `A5xx–A6xx` hapax shares.
  - In `H-A9-01` (line 44), clarify in `src/aegean/audit/` how `failing raw p <= 0.05` across 1,000 `A1.14` draws is evaluated (e.g. a smaller inner permutation count or normal/exact approximation inside each `A1.14` draw if `1,000 × 10,000` is slow, or fast vectorized permutations).
- **`N5` (`H-A9-01` line 36; `H-A9-03` line 35; `H-A9-04` line 15):** The NeuroDecipher file path in the repo is `data/raw/neurodecipher/480bad248782/linear_b-greek.cog` (`aegean.benchmark.inputs.linear_b_control()`), rather than `data/raw/neurodecipher/linear_b-greek.cog`. Worth fixing while editing for `R1`/`R2`.
- **`N6` (BH batch denominator under `inconclusive`):** In `src/aegean/audit/` and `findings/003-a9-claims-audit.md`, keep $m = 8$ fixed when applying BH-FDR (assigning $p = 1.0$ to any test returning `inconclusive` from a guard) so an excluded test cannot relax the significance threshold for the others.
- **`N7` (Minor disclosure/wording details in `What I already know`):**
  - `H-A9-01` line 49: `AB010 (U)` is absent from the top-20 positional table, though it appears at rank 24 (59 tokens) in `lineara.xyz`'s top-25 overall frequency table (`A1.11` line 83).
  - `H-A9-03` line 49: `AB002 (RO)` is rank 22 in `lineara.xyz` (70 tokens) and rank 18 in `sigla` (67 tokens), and absent from the top 25 in `younger`.
  - `H-A9-05` line 47: `A1.11` also lists initial `AB057 (JA)` in `sigla` (23) and `younger` (40), and initial `AB008 (A)` in `younger` (83).
  - `H-A9-06` line 56 vs line 53: lists 15 example inscriptions while calling them `~12` in line 56 and `~15` in line 53.

---

## Assessment

Seven of the eight registrations (`H-A9-01`, `H-A9-02`, `H-A9-03`, `H-A9-05`, `H-A9-06`, `H-A9-07`, `H-A9-08`) are sound in design and ready once the minor power-check document counts in `H-A9-02` and `H-A9-05` (`R2`) are corrected. `H-A9-04` requires a targeted fix (`R1`) to its companion internal permutation statistic before the files become immutable on merge. A re-review will need to verify only `R1`, `R2`, and that no unrelated changes were introduced.

Verdict: CHANGES REQUESTED

---

## Re-review, 2026-12-11

- **Reviewer:** Gemini (model ID not exposed; Antigravity Remote Agents), a fresh `self` subagent launched by the author session, 2026-12-11. I wrote neither `H-A9-01`–`H-A9-08`, `docs/reports/A9.1-claims-catalogue.md`, the revision commit `e459bb1`, nor the first review above. I was given only PR #73, the fixed review prompt (`CLAUDE.md` → Merging), the repository name, and its checkout path.
- **Independence (`CLAUDE.md` step 1):** I did not open the author's conversation or transcript, or anything a tool kept from it (plans, task lists, walkthroughs, task logs under `~/.gemini/jetski/brain/`, knowledge items, or other memory). Author and I exchanged no messages between the prompt and this report.
- **Put into my context unasked** (listed by kind, without quoting contents): Antigravity platform system, environment, and tool instructions; the repository's rule files (`AGENTS.md` with `CLAUDE.md` inlined, and `GEMINI.md`); the attached repository mount list (`<project_resources>`); connected plugin names (`<plugins>`) and available skill names/descriptions (`<skills>`); built-in subagent names/descriptions (`<subagents>`); my own conversation ID, artifact path, active workspace list, and the caller agent's ID (`<user_information>` / `<subagent_reminder>`); and current date and location (`<context>`). No memory snapshot, knowledge item, plan, walkthrough, or project document list was injected. I opened none of the caller's files or artifacts (`find ~/.gemini -maxdepth 3` listed directory names down to `brain/<id>` only). None of this unasked context bears on the scientific or statistical evaluation of PR #73 (beyond `AGENTS.md`/`CLAUDE.md`/`GEMINI.md` specifying the review rules and the `github` skill instructions used to inspect PR #73 and push this re-review).
- **Reviewed:** branch `a9.2-register-hypotheses` @ `e459bb1` (verified equal to `FETCH_HEAD`) against `origin/main` @ `2f877f6`, and the revision diff `bed7676..e459bb1` across all eight hypothesis files and `research-notes.md`. Confirmed `git diff d0895cd..e459bb1 -- docs/reviews/H-A9-01-08-review.md` is empty (first review untouched).
- **Rerun / verified (`e459bb1`):**
  - `pytest -q` (Python `3.12.16`): `342 passed, 7 skipped` (96.23 s).
  - `tools/check_guardrails.py origin/main` with PR #73 body (before adding this re-review): failed only on `docs/reviews/H-A9-01-08-review.md: CHANGES REQUESTED`. Will re-verify `guardrails OK` after writing this re-review.
  - `git ls-files -s`: 0 symlinks (`120000`) or submodules (`160000`); `research-notes.md` diff against `origin/main` is strictly append-only (`+22`/`-0` lines).
  - Independently re-verified `aegean.corpus.load.declares_confirmatory` (`False` on all 8 files), `aegean.corpus.layers.LB_VALUES` (74 signs = 60 core V/CV signs `{a:13, e:13, i:11, o:13, u:10}` + 14 excluded complex signs), `aegean.corpus.load.documents()` metadata (`478` training documents across `57` sites: `331` `administrative` [`147` `HT` + `184` `non-HT`] and `147` `non_administrative` [`7` `HT` + `140` `non-HT`]), `data/heldout.txt` (`90` split entries, `38` `HT` keys matching `docs/heldout-split.md`), `aegean.benchmark.inputs.linear_b_control()` (`918` words at `data/raw/neurodecipher/480bad248782/linear_b-greek.cog`, `JA` present), Unicode Linear A sign ranges (`A301`–`A371`, `A501`–`A664` including `A600`, `A800`–`A807`), `H-A9-06` stem signatures against `LB_VALUES` with zero cross-slot overlap, and exact combinatorial counts (`C(331,147) ≈ 2.4e97`, `C(478,147) ≈ 5.1e126`, `60!/(34!13!13!) ≈ 7.3e23`, `C(45,6) = 8,145,060`).
  - Synthetic toy checks on the revised `H-A9-04` companion internal null (`r_cond` over complete words containing ≥ 1 core-preceded non-initial `JA`, pure synthetic strings with zero real Linear A or Linear B data): confirmed well-calibrated Type I error for `p_glide,LA <= 0.05` across realistic `P(JA)=0.03` with/without non-core signs (`fp = 0.015–0.025`, `mean p = 0.489–0.502`) and when `I` prefers position 0 (`fp = 0.013`).
- **Deliberately not done:** I computed **no** test statistics, frequencies, hit rates, or p-values on Linear A witnesses (`corpus-v1.0`) or Linear B validation data (`H-A9-01`, `H-A9-03`, `H-A9-04`), and read no held-out material (`KN Zg 57/58`, held-out split documents, excluded publications, or `aegean-scripts-private/Younger/`).

### Verification of required changes and non-blocking notes

| Item | Status | Verification |
|---|---|---|
| **`R1`** (`H-A9-04` companion internal null) | **Fixed** (confidence: high) | `H-A9-04.md` lines 25–27, 37–39, and 42 now unambiguously restrict the internal pool to complete multi-sign Linear A words containing ≥ 1 eligible core-preceded non-initial `AB057`, define the test statistic for both `p_glide,LA` and Linear B validation `p_glide,LB` as the conditional post-`-i` rate $r_{\text{cond}} = \#(I, \text{AB057}) / \#(\text{core}_{60}, \text{AB057})$ (excluding position-0 and non-core-preceded occurrences from numerator and denominator and discarding zero-denominator draws), and drop the false raw-bigram equivalence claim. |
| **`R2`** (`H-A9-02`, `H-A9-05` power counts) | **Fixed** (confidence: high) | `H-A9-02.md` line 46 and `H-A9-05.md` line 44 now state exact counts verified against `docs/heldout-split.md`, `docs/reports/A1.11-baseline-statistics.md`, `data/heldout.txt`, and `load.documents()`: `38` `HT` held out (`28 + 5 + 4 + 1`); `478` training documents comprising `154` `HT` (`147` `administrative` + `7` `non_administrative`) and `184` `non-HT` `administrative` (`331` `administrative`, `147` `non_administrative`; $\binom{331}{147} \approx 10^{97}$ and $\binom{478}{147} \approx 5 \times 10^{126}$). |
| **`N1`** (`H-A9-05`, `H-A9-07` deduplicated `p`) | **Applied** (confidence: high) | Item 1 under `Test` in both files now specifies the exact document-level register permutation recomputing distinct eligible sign-groups per register on each draw ($R = 10{,}000$, seeds `2026121105` / `2026121107`). |
| **`N2`** (`H-A9-08` composite ranges) | **Applied** (confidence: high) | Updated to `A500`–`A699` (including `A600`), explicitly excluding `A800`–`A807` and `SigLA:*` (including `SigLA:AAZ1000`/`AAZ1001`) while noting them in the secondary composite diagnostic. |
| **`N3`** (`H-A9-08` `AB` comparator) | **Applied** (confidence: high) | Secondary diagnostic 2 now specifies both (a) all multi-document `AB` signs and (b) multi-document `AB` signs with $|D(s)| \in [2, \max_{s \in \mathcal{A}_{\ge 2}} |D(s)|]$. |
| **`N5`** (`NeuroDecipher` path) | **Applied** (confidence: high) | `H-A9-01`, `H-A9-03`, and `H-A9-04` now point to `data/raw/neurodecipher/480bad248782/linear_b-greek.cog` via `aegean.benchmark.inputs.linear_b_control()`. |
| **`N6`** (fixed BH $m = 8$) | **Applied** (confidence: high) | All eight `Decision rule` sections now state that $m = 8$ remains fixed even if any test triggers an `inconclusive` guard (assigning $p = 1.0$ to guarded tests). |
| **`N7`** (disclosure wording) | **Applied** (confidence: high) | `H-A9-01` notes `AB010 (U)` rank 24 (59 tokens) in `lineara.xyz`; `H-A9-03` distinguishes `AB002 (RO)` ranks across `lineara.xyz`, `sigla`, and `younger`; `H-A9-05` adds `sigla` and `younger` initial counts for `AB008` and `AB057`; `H-A9-06` matches "15 example inscriptions". |
| **`N4`** (operational implementation guidance) | **Deferred to `src/aegean/audit/`** (non-blocking) | No hypothesis file edit needed; remains guidance for the upcoming `src/aegean/audit/` implementation PR (source-specific checks in `H-A9-05`/`H-A9-07`, `reading`-draw priority for type counts in `H-A9-08`, and permutation throughput in `H-A9-01`). |

### Four required checks (`CLAUDE.md` → Merging) on final commit `e459bb1`

1. **Null model:** All eight null models preserve the relevant clustering/conditioning unit (within-word sign multisets in `H-A9-01`/`H-A9-04` internal; document-level labels in `H-A9-02`/`H-A9-05`/`H-A9-07`/`H-A9-08`; sign-column sizes and Zipfian token counts in `H-A9-03`; cross-script word labels in `H-A9-04` primary; within-document attested slot sets in `H-A9-06`) with explicit seeds (`2026121101`–`2026121108`) and Rule 4 Linear B validations where applicable (`H-A9-01`, `H-A9-03`, `H-A9-04`).
2. **Power check:** BH-FDR $q = 0.05$ over $m = 8$ gives $\alpha_1 = 0.00625$. All Monte Carlo tests use $R = 10{,}000$ (minimum $p = 1/10{,}001 \approx 0.00010 \ll 0.00625$); `H-A9-06` uses exact enumeration for $|\Omega| \le 10^6$ and guards $\sum_d \binom{k_d}{2} < 10$ or $1/|\Omega| > 0.00625$ as `inconclusive`. All stated document and combinatorial counts match `main`.
3. **Decision rule and batch count:** Consistent batch declaration (`m = 8`, running A9 count `8`), fixed BH denominator `m = 8` (`p = 1.0` for any guarded test), mutually exclusive and exhaustive outcome rules, and `Type: exploratory` across all eight files (0 of 90 held-out documents spent).
4. **"What I already know that could bias this":** Complete and candid disclosures matching `A1.11`, `A1.9`, `Finding 001`, `docs/literature-survey-2026-10.md`, and the six verified primary sources in `A9.1`.

### Assessment

`R1`, `R2`, and six of the seven non-blocking notes (`N1`–`N3`, `N5`–`N7`) are cleanly resolved in `e459bb1` with no unintended edits anywhere in `hypotheses/` or `research-notes.md`. All eight pre-registrations are statistically sound, well-powered, and ready to freeze on `main`.

Verdict: APPROVE

