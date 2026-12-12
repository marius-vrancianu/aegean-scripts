# Review of PR #78: A5.17 pre-registration of H-A5-15 to H-A5-20 (Japanese verbs and method M2CV)

- **PR:** #78 (`a5.17-register-h-a5-15-20` @ `a989745`, targeting `main` @ `f875e94`)
- **Reviewing agent:** Gemini (model ID not exposed; Antigravity Remote Agents)
- **Reviewer independence:** I did not write PR #78. I did not open the author's conversation, transcript, task logs, plans, walkthroughs, knowledge items, or other memory, and I exchanged no messages with the author between receiving the review prompt and writing this review.
- **Unasked context injected by the tool:** Only standard platform and environment context was present in this session, listed by kind without quoting contents: platform system and execution-environment instructions, subagent messaging/artifact/preview/communication rules, tool declarations, checked-out repository rule files (`AGENTS.md` with `CLAUDE.md` inlined, and `GEMINI.md`), attached repository mount list, connected plugin names and built-in skill/subagent names and descriptions, own conversation/artifact/workspace IDs and caller agent ID, and current date/location. This review conversation underwent an automatic context-window compaction mid-review and resumed from its own progress summary; no memory snapshot, knowledge item, plan, walkthrough, or project document list was injected, and none of the unasked context alters any repository rule or bears on the technical evaluation below.
- **Blinding confirmation:** Zero Linear A hit rates and zero Linear B control hit rates were computed for `M2CV` or for any Japanese verb lexicon during this review; all code checks inspected lexicon construction, null calibration/validation (`experiments/A5.17/m2cv_calibration_and_validation.py`), synthetic `tier1.run` mechanics, eligibility counts, and batch-registration dry-runs only. Held-out material (`data/heldout.txt`, `KN Zg 57`/`58`, `aegean-scripts-private/Younger/`, excluded publications) was not read.

## Scope and checks run

PR #78 adds six exploratory hypothesis files (`hypotheses/H-A5-15.md` to `hypotheses/H-A5-20.md`, +259 lines total) and appends one entry to `research-notes.md` (+17/-0 lines), pinning the implementation merged in PR #77 (`f875e94`). CI run `48962671251` failed solely because this review file did not yet exist.

Checks executed directly against `a989745`:
- **Test suite (`pytest -q`):** `410 passed, 4 skipped in 131.23s`. The 4 skipped tests are `tests/test_arithmetic_parse.py:80`, `:89`, `:96` and `tests/test_corpus_lineara.py:34` (requiring `python -m aegean.corpus.build`). Subset `pytest -q tests/test_benchmark_*.py tests/test_guardrails.py`: `161 passed in 34.78s`.
- **Calibration and Rule 4 reproduction (`experiments/A5.17/m2cv_calibration_and_validation.py`):** Rerun to `/tmp/m2cv-val-check.json` (`257.52s`) produced an exact match against committed `experiments/A5.17/results/m2cv-validation.json` (excluding timing fields). Synthetic `tier1.run(M2CV(), ...)` + report generation passed cleanly.
- **Lexicon conversion and eligibility verification:**
  - `jmdict_native_verbs`: all `1,674` entries convert with `0` errors across `m1`, `dolgo`, and `cv`.
  - `hebrew_verb_cv_forms`: `594` clean `CV_CLASSES` forms.
  - `linear_b-greek.cog`: column 2 has `{}` unmapped characters under `GREEK_CV`.
  - Eligible query counts (no hit rates computed): `M1` `414/545` LA / `902/918` LB; `M2` `378/545` LA / `881/918` LB; `M2CV` `402/545` LA / `917/918` LB (`('E', 'O')` is the sole excluded LB word).
- **Batch dry-run in temporary scratch clone:** `batch.check_registered`, `batch.admit`, and `batch.apply` admit `H-A5-15`–`H-A5-20` under `H-A5-09` as pairs 7–12 of 12 with distinct `pair_key`s (`596b1c644a2f45eb`, `48d01b64a25ee773`, `87376eb743c79893`, `72bb5e1e0107be5a`, `cda30bb95ab4a456`, `9ac78b13d5d9ad7d`), while keeping `H-A5-01` and `H-A5-03` closed. `load.declares_confirmatory` evaluates to `False` on all 6 files.

## Hypothesis review checks (`CLAUDE.md`)

1. **Null model:** **PASS.**
   - All six registrations use `nulls.positional_bigram_matched_lexicon` (`K = 1,000`, `SEED_NULL = 20261114`), preserving lexicon size, length histogram, positional marginals, and bigram transitions. Preconditions hold: `M1.expand` preserves skeleton length, and `M2` / `M2CV` use identity expansion.
   - Lexicon-side `posbigram` null validation (100 draws, seeds `0..99`) and registered-stream spot checks (`SEED_NULL = 20261114`, first 100 draws) match all values reported in the hypotheses:
     - `japanese-verbs` (`M1`, `502 -> 945`): overlap `0.5871` (`2: 1.0`, `3: 0.7317`, `4: 0.4494`), `position_tv = 0.0628`, `bigram_tv = 0.0901` (stream `ov = 0.5842`, `posTV = 0.0621`, `biTV = 0.0916`).
     - `japanese-verbs-dolgo` (`M2`, `502`): overlap `0.5665` (`2: 1.0`, `3: 0.6836`, `4: 0.3946`), `position_tv = 0.0592`, `bigram_tv = 0.0811` (stream `ov = 0.5661`, `posTV = 0.0607`, `biTV = 0.0818`).
     - `hebrew-strong-verbs-cv` (`M2CV`, `594`): overlap `0.5043` (`3: 0.7167`, `4: 0.3632`, `5: 0.5327`, `6: 0.156`, `7: 0.158`), `position_tv = 0.0595`, `bigram_tv = 0.0737` (stream `ov = 0.5062`, `posTV = 0.0581`, `biTV = 0.0719`).
     - `english-verbs-cv` (`M2CV`, `502`): overlap `0.2116` (`3: 0.4868`, `4: 0.3134`, `5: 0.1215`, `6: 0.0583`, `7: 0.0648`, `8: 0.047`), `position_tv = 0.1146`, `bigram_tv = 0.0798` (stream `ov = 0.2100`, `posTV = 0.1170`, `biTV = 0.0790`).
     - `turkish-verbs-cv` (`M2CV`, `502`): overlap `0.201` (`3: 0.6381`, `4: 0.2118`, `5: 0.0996`, `6: 0.0501`, `7: 0.0298`, `8: 0.0222`), `position_tv = 0.1062`, `bigram_tv = 0.0805` (stream `ov = 0.2000`, `posTV = 0.1054`, `biTV = 0.0799`).
     - `japanese-verbs-cv` (`M2CV`, `502`): overlap `0.1911` (`3: 1.0`, `4: 0.5945`, `5: 0.3438`, `6: 0.1523`, `7: 0.089`, `8: 0.0345`), `position_tv = 0.0731`, `bigram_tv = 0.0617` (stream `ov = 0.1909`, `posTV = 0.0737`, `biTV = 0.0610`).
   - Direct comparison of `posbigram` vs `stratified` (20 draws) confirms the elevated `position_tv` on `english-verbs-cv` (`0.115` vs `0.123`) and `turkish-verbs-cv` (`0.106` vs `0.113`) is finite-sample dispersion across 15 CV-class symbols and 6 length bins rather than a sampler defect. The `1.000` length-3 overlap for `japanese-verbs-cv` stems from just 8 length-3 forms (`['Juu', 'Kau', 'Sou', 'Suu', 'aRu', 'iRu', 'oSu', 'uKu']`) in a capacity-8 chain and is explicitly disclosed in `H-A5-20.md`.
   - `M2CV` parameter calibration on 1,000 uniform random Linear B strings (`seed = 20261212`) supports `theta = 0.25` (`hebrew = 0.041/0.042`, `english = 0.058/0.055`, `turkish = 0.081/0.078`, `japanese = 0.066/0.066`), and Rule 4 positive validation on Linear B ↔ Greek passes cleanly for both `M2CV` (`greek-cog-cv`, `502/1005`, LB-400 `n = 399`: `0.2982` vs `0.0862` [`0.0627–0.1103`], excess `+0.2121`, `p = 0.001`; LB-all `n = 917`: `0.2988` vs `0.0857` [`0.0687–0.1025`], excess `+0.2131`, `p = 0.001`) and `M2` (`greek-cog-dolgo`, `497`, LB-400 `n = 382`: `0.7932` vs `0.7309` [`0.7068–0.7539`], excess `+0.0623`, `p = 0.001`; LB-all `n = 881`: `0.7787` vs `0.7339`, excess `+0.0448`, `p = 0.001`).

2. **Power check:** **PASS.**
   - With `K = 1,000`, the minimum attainable permutation p-value is `1 / 1001 ≈ 0.0010` (`0.000999`).
   - In `batch-H-A5-09` of `m = 12` pairs (where pairs 1–6 already have `p >= 0.3387`), Benjamini–Hochberg rejection at `q = 0.05` requires rank-1 raw `p <= 0.05 / 12 = 0.00417` (`<= 4/1001 = 0.003996`), well within attainable resolution (`1/1001`); e.g., rank `k = 3` at `p_raw = 4/1001 = 0.003996` gives `adj = 0.047952 <= 0.05`, while `k = 4` at `5/1001 = 0.004995` gives `adj = 0.059940 > 0.05`.
   - Under `M2CV`, Linear B ↔ Greek achieves `p = 0.0010` (`+0.212` excess) at `n = 399`, matching Linear A's eligible sample (`n = 402`).

3. **Decision rule and batch count:** **PASS.**
   - Protocol `H-A5-09` Part 1 (`q = 0.05`, `alpha = 0.05`, cap `50`), registered as pairs 7–12 of `m = 12` in `batch-H-A5-09` (`H-A5-09`–`H-A5-20`), bringing the running A5 count to `20`.
   - All six hypotheses are exploratory (`0` held-out documents), none re-runs an earlier pair, and outcome criteria properly treat raw `p2 <= 0.05` on the five unrelated-language pairs (`H-A5-15`, `H-A5-16`, `H-A5-18`–`H-A5-20`) as protocol false positives (`H-A5-09` Part 1 point 5), while `H-A5-17` pre-registers `C` (FDR-corrected Semitic excess) as Tier-2 qualification to be evaluated alongside the three unrelated CV pairs.

4. **"What I already know" completeness:** **PASS.**
   - All prior outcomes (`H-A5-01`–`H-A5-14`), exact lexicon counts and length distributions, `posbigram` null metrics, `M2CV` threshold calibrations, Rule 4 Linear B ↔ Greek validations, `M1`/`M2`/`M2CV` eligible counts (`414`/`378`/`402` LA; `902`/`881`/`917` LB), and the prototype 50-draw Japanese CV preview on a 400-word Linear B subsample are completely and accurately disclosed.

## Non-blocking notes for outcome reporting

- **N1 (`M2CV` unreachable tail lengths and exact-match length-3 bin):** At `theta = 0.25`, `28/402` LA (`103/917` LB) queries of CV length `>= 10` cannot match `hebrew-strong-verbs-cv` (`max_form_len = 7`), and `14/402` LA (`45/917` LB) queries of CV length `>= 11` cannot match `english`/`turkish`/`japanese-verbs-cv` (`max_form_len = 8`), while `22/402` LA (`22/917` LB) length-3 CV queries permit `0` edits (`floor(0.25 * 3) = 0`). Outcome files should include descriptive hit rates restricted to reachable CV lengths (`3–9` for Hebrew CV; `3–10` for English/Turkish/Japanese CV).
- **N2 (LA vs LB CV length balance under `M2CV`):** Unlike `M2` (`H-A5-06-review.md` `N1`), `M2CV` mean CV length per sign-count bin is balanced between LA (`{2: 3.81, 3: 5.75, 4: 7.5, 5: 10.15}`) and LB (`{2: 3.83, 3: 5.59, 4: 7.34, 5: 9.75}`).
- **N3 (`hebrew-strong-verbs-cv` lexicon size `594` vs `502`):** Test 1 and Test 2 remain size-fair per pair against size-matched nulls, but descriptive cross-language raw hit-rate comparisons under `M2CV` should note `594` vs `502` forms.
- **N4 (`permissiveness` and `H-A5-03` row):** `M2CV` intentionally leaves `skeletons()` unimplemented, so `tier1.permissiveness` returns `None`. Outcome files should preserve `weaker negative` caveats (`0.504`–`0.587` null overlap for `H-A5-15`–`H-A5-17` vs `0.191`–`0.212` for `H-A5-18`–`H-A5-20`) and note that `H-A5-09` Part 1's `H-A5-03` control comparison does not apply to these six pairs.
- **N5 (Japanese CV suffix concentration):** All `502/502` `japanese-verbs-cv` dictionary forms end in `-u`, though ascending JMdict ID order yields a well-mixed initial-symbol distribution (`K 116, S 71, M 61, H 45, T 40, N 31, J 30, o 30, a 22, i 19, u 18, P 10, W 8, e 1`).

Verdict: APPROVE
