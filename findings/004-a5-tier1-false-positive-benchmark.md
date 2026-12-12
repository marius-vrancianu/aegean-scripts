# Finding 004 — Tier 1 False-Positive Benchmark for Lexical Matching on Linear A (A5.17)

- **Date:** 2026-12-12
- **Task:** A5.17 (Tier 1 false-positive benchmark; main goal, part 1 of `CLAUDE.md` / `plans/phase2-analysis-plan.md` §0.6–0.7)
- **Layer:** **L1** (all Linear A sign-groups read in conventional Linear B homomorph values; every result is conditional on those values holding for Linear A)
- **Type:** **exploratory** (training split only: 478 documents of `corpus-v1.0`; **0 of 90 held-out documents read**; Benjamini–Hochberg FDR control at $q = 0.05$ within each protocol batch)
- **Corpus & commits:** `corpus-v1.0` training split across `ab8a6c9` (`H-A5-01`), `6ca24d5` (`H-A5-02`), `550dc7a` (`H-A5-03`–`H-A5-05`), `4280cf1` (`H-A5-06`–`H-A5-08`), `fbde909` (`H-A5-09`–`H-A5-14`), and **`be5e277`** (`H-A5-15`–`H-A5-20`, code merged in PR #77 @ `f875e94`, hypotheses merged in PR #78 @ `be5e277`)
- **Registered hypotheses & outcomes:** `hypotheses/H-A5-01.md` through `hypotheses/H-A5-20.md` (20 registered Tier 1 runs across 3 protocols: `H-A5-01` [2 pairs, closed], `H-A5-03` [6 pairs, closed], `H-A5-09` [12 pairs, open]); outcomes in `hypotheses/outcomes/H-A5-01.md`–`H-A5-20.md`; machine-generated results in `experiments/A5.17/results/`.
- **Confidence:** **High** for the benchmark's empirical false-positive rates, Test 1 failure modes, Test 2 specificity, and Rule 4 positive validation on Linear B ↔ Greek (reproduced from deterministic code, pinned raw inputs, and 1,000-draw A1.14 reading/bootstrap resampling). **Not a negative proof about Minoan's language family:** all runs are conditional on Layer L1 values and 502–594 verb lemmas.

---

## 1. Plain-language summary

When someone claims that Linear A is Hebrew, Greek, Luwian, Hurrian, or any other language by matching Linear A spellings against a dictionary, two questions must be answered *before* taking the claim seriously:

1. **How often does that matching method find a language that is not there?**
2. **Can the method actually recover a language that *is* there (Mycenaean Greek in Linear B) at Linear A's tiny corpus size (~400 distinct words)?**

Across **20 pre-registered tests** (`H-A5-01` to `H-A5-20`) spanning **3 lexical-matching methods**, **4 languages** (Hebrew plus three unrelated specificity controls: English, Turkish, and Japanese), and **3 progressively stricter random-lexicon null models**, we establish five main results:

1. **Consonant-only matching hits 64%–78% of Linear A against *any* language — even English, Turkish, or Japanese.** A permissive root matcher modeled on a published Semitic claim (`M1`, ported from Finding 001) matches **77.5%** of Linear A sign-groups against Hebrew verbs, **70.5%** against English, **65.7%** against Turkish, and **67.1%** against Japanese. Even a strict Dolgopolsky consonant matcher with zero affix or unwritten-radical licences (`M2`) matches **63.8%–73.5%** of Linear A against English, Turkish, and Japanese. Raw match counts without a null model are meaningless.
2. **Retaining vowels (`M2CV`) cuts the false-positive floor by 4×–7× while boosting true-match sensitivity by 3.4×–4.7×.** Extending `M2` to keep the 5 syllabary vowels (`a, e, i, o, u`) alongside Dolgopolsky's 10 consonant classes (`M2CV`, normalised edit distance ≤ 0.25) lowers Linear A baseline hit rates to **9.2%–18.7%** and lowers `posbigram` null overlap to **0.191–0.212** for non-templatic languages. On a known positive pair (**Linear B ↔ Greek**, `CLAUDE.md` Rule 4, 400 words = Linear A's scale, 502 Greek CV forms, $K = 1{,}000$ `posbigram` nulls), `M2CV` recovers Greek decisively at **`0.298` vs `0.086`** (**excess `+0.212`, `p = 0.0010`**), compared with `+0.062` (`0.793` vs `0.731`, `p = 0.0010`) for consonant-only `M2`.
3. **Naive random-lexicon nulls fail catastrophically — exposing the syllabary phonotactics trap.** Under the unigram null (`Finding 001 null`, descriptive), **4 of 9 unrelated-language pairs** look "statistically significant" on Linear A at $p \le 0.014$, three at the absolute floor of 1,000 draws (**`p = 0.0010`**): `M1 × English` (`+0.090`, `p = 0.0010`), `M1 × Turkish` (`+0.064`, `p = 0.0140`), `M2CV × Turkish` (`+0.066`, `p = 0.0010`), and **`M2CV × Japanese` (`+0.079`, `p = 0.0010` — nearly 3× the unigram null rate)**. Because Japanese is an open-syllable `(C)V` 5-vowel language like the Aegean syllabaries, a naive unigram null generates unpronounceable `CCC`/`VVV` strings and falsely makes Japanese look related to Linear A (and to Linear B!). Matching adjacent-symbol transitions (`H-A5-09` position-aware bigram null) eliminates those false positives completely (`M2CV × Japanese`: `+0.002`, `p1 = 0.4925`; `M2CV × Turkish`: `−0.010`, `p1 = 0.8272`).
4. **Test 1 (Linear A vs random lexicons alone) is never safe by itself.** Even under stronger nulls, Test 1 alone fired on `M1 × English` under `H-A5-01` (`p1 = 0.0090`), beat length-stratified noise on the Greek control for `M1 × English` and `M1 × Turkish` under `H-A5-03` (`p = 0.015`, `p = 0.017`), and hovered right on the boundary under `H-A5-09` for `M1 × Turkish` (`p1 = 0.0519`, $\le 0.05$ in 42.1% of resampling draws) and `M2CV × English` (`p1 = 0.0579`; `p1 = 0.0440` on SigLA alone; $\le 0.05$ in 8.2% of resampling draws).
5. **Test 2 (the length-standardised Linear B Greek control) achieves 0 false positives across all 20 registered runs.** Every single run (`H-A5-01`–`H-A5-20`) fails Test 2 (`min p2 = 0.2807`; 0/14 unrelated-language runs and 0/6 Hebrew runs pass Test 2; all 12 unique `(method, lexicon)` pairs are cited as **Outcome A**). No method detects a lexical excess for Hebrew, English, Turkish, or Japanese on Linear A above matched noise and the Greek control.

---

## 2. Methods, lexicons, and protocols tested

### 2.1 Methods (`src/aegean/benchmark/`)
All three methods are pure functions of `(sign-group, lexicon)` operating at Layer L1 (conventional Linear B homomorph values; signs without a Linear B value such as `*301` or `*56` make a sign-group ineligible):

| Method | Code | Alphabet & matching rule | Claim-specific licences | Eligible LA / LB |
|---|---|---|---|---|
| **M1** | `m1.py` | 11 consonant classes (`D,H,J,K,M,N,P,R,S,T,W`), exact match after expansion | 12 prefixes, 16 suffixes (≤ 221 segmentations), pure vowel = `H` or `∅`, unwritten weak radicals `H/W/J`, doubled-sign collapse, lexicon `D↔T`, `S→T` | 414 / 902 |
| **M2** | `m2.py` | 10 Dolgopolsky consonant classes (`P,T,S,K,M,N,R,W,J,H`), normalised Levenshtein distance ≤ 0.25 (`1/4`), min 2 classes | None (0 prefixes/suffixes, 0 lexicon interchanges, vowels dropped except `A2→H`) | 378 / 881 |
| **M2CV** | `m2cv.py` | 10 Dolgopolsky consonants + 5 vowels (`a,e,i,o,u`), normalised Levenshtein distance ≤ 0.25 (`1/4`), min 3 CV symbols | None (0 prefixes/suffixes, 0 lexicon interchanges; vowels retained, `A2→Ha`, `A3→ai`, `AU→au`) | 402 / 917 |

*Philological note:* Dolgopolsky (1986) sound classes (compiled in LingPy's DOLGO model, List 2012) group consonants that commonly interchange across related languages (for instance merging voicing `p/b`, `t/d`, `k/g`, and liquids `r/l`, the latter already merged in Linear B's `r`-series). `M2CV` retains the five syllabary vowels (`a, e, i, o, u`) so that full-word proposals (e.g., Indo-European, Anatolian, Hurrian, Uralic, or vocalized Semitic) are tested without stripping vowel information. `M2CV` is named under plan §A5.3's `M2` sound-class edit-distance family so `M3`–`M5` remain reserved for Tier 2 neural and probabilistic methods.

### 2.2 Lexicons (`src/aegean/benchmark/lexicons.py`, `DATA_SOURCES.md`)
- **Hebrew (`hebrew-strong-verbs`, `*-dolgo`, `*-cv`):** verb lemmas (Hebrew and Biblical Aramaic) from `openscriptures/HebrewLexicon` `HebrewStrong.xml` (CC BY 4.0, SHA-256 `a628f4f8…`); 502 M1 skeletons (664 expanded), 428 Dolgopolsky skeletons, 594 vocalized CV forms (length 3–7; shuruq `וּ→u`, holam male `וֹ→o`, sheva/cantillation dropped). Target of prior Semitic proposals (Finding 001; Gordon 1966; Rendsburg 1982).
- **English (`english-verbs`, `*-dolgo`, `*-cv`; unrelated control):** single-word verbs from Princeton WordNet 3.0 `index.verb` ranked by SemCor tagged-sense count + first CMUdict ARPAbet pronunciation; 502 forms each (M1 expands to 1,015; CV length 3–8).
- **Turkish (`turkish-verbs`, `*-dolgo`, `*-cv`; unrelated control):** Zemberek-NLP infinitive verbs excluding light-verb compounds (`etmek`/`olmak`/`eylemek`), ranked by OpenSubtitles 2018 infinitive count, stem without `-mak`/`-mek`; 502 forms each (M1 expands to 859; CV length 3–8).
- **Japanese (`japanese-verbs`, `*-dolgo`, `*-cv`; unrelated East Asian open-syllable control):** EDRDG JMdict common subset (`scriptin/jmdict-simplified` `3.6.2+20261208010459`, CC BY-SA 4.0, SHA-256 `6f8cf9c5…`), single-word native verbs (`v1`/`v5*`/`vk`, excluding `exp` and `vs`), first common pure-Hiragana reading sorted deterministically by ascending JMdict ID; 502 forms each (M1 expands to 945; CV length 3–8). Selected specifically because Japanese has zero prehistoric Mediterranean contact while sharing the Aegean syllabaries' open-syllable `(C)V` structure and 5-vowel inventory.

### 2.3 Protocol progression and two-test decision rule
Every Tier 1 run (`python -m aegean.benchmark.tier1`, $K = 1{,}000$ matched pseudo-lexicons, `SEED_NULL = 20261114`, $\alpha = 0.05$, BH-FDR at $q = 0.05$ over each protocol's batch) evaluates two tests on the primary Linear A training input (one reading per document in order SigLA, lineara.xyz, Younger; 545 distinct sign-groups before method eligibility) and the Linear B control (`NeuroDecipher` `linear_b-greek.cog`, 918 words of known Greek meaning):

- **Test 1 (`p1`):** one-sided permutation p-value comparing the real lexicon's hit rate on Linear A against $K = 1{,}000$ matched pseudo-lexicons.
- **Test 2 (`p2`):** one-sided leave-one-out permutation p-value comparing `(excess on Linear A) − (excess on the Linear B Greek control, directly standardised to Linear A's sign-length bins 2, 3, 4, 5+)`.
- **Outcomes (`aegean.benchmark.batch`):** **A** (`p1 > 0.05` and `p2 > 0.05`); **B** (only one test $\le 0.05$, or both $\le 0.05$ but BH-adjusted pair $p > 0.05$); **C** (`p1 ≤ 0.05`, `p2 ≤ 0.05`, and BH-adjusted pair $p \le 0.05$). Pairs run under multiple protocols are cited by their least favourable outcome (`A < B < C`; `H-A5-09` Part 1, point 4), while false positives are counted per protocol run (raw `p2 ≤ 0.05` on an unrelated language; `H-A5-09` Part 1, point 5).

| Protocol | Status | Decision null (`nulls.py`) | Why revised | Pairs |
|---|---|---|---|---|
| **H-A5-01** | Closed | `matched_lexicon` (positional unigram, matched total expanded count) | Under-drew short forms due to deduplication redraws (`English` len-2: 61.7 null vs 79 real), causing a Test 1 false positive (`p1 = 0.009`) | 2 (`H-A5-01`–`02`) |
| **H-A5-03** | Closed | `stratified_matched_lexicon` (exact expanded count per form length + positional unigram) | Fixed length bias, but unrelated `M1 × English` / `Turkish` still beat noise on Greek words (`+0.033`/`+0.032`, `p ≈ 0.015`) | 6 (`H-A5-03`–`08`) |
| **H-A5-09** | Open (12/50) | `positional_bigram_matched_lexicon` (exact expanded count per length + length-and-position-conditioned first-order Markov chain) | Preserves positional marginals AND adjacent-symbol transitions (`C↔V` alternation); lower overlap (`0.19–0.21`) for `M2CV` non-templatic lexicons than `M1`/`M2` (`0.53–0.79`) | 12 (`H-A5-09`–`20`) |

---

## 3. Rule 4 positive known-script validation (Linear B ↔ Greek)

Before running `M2CV` on Linear A, `experiments/A5.17/m2cv_calibration_and_validation.py` (`experiments/A5.17/results/m2cv-validation.json`, PR #77 @ `f875e94`, independently reproduced in `docs/reviews/H-A5-15-20-review.md`) validated both `M2CV` and `M2` on **Linear B ↔ Greek** (`linear_b-greek.cog`), using a 502-form Greek CV lexicon (497 forms for Dolgopolsky `M2`, seed `20261212`) against $K = 1{,}000$ `H-A5-09` position-aware bigram pseudo-lexicons (seed `20261213`):

| Method | Linear B input | Eligible $n$ | Greek real rate | `posbigram` null mean (95%) | Excess | $p$ |
|---|---|---:|---:|---:|---:|---:|
| **M2CV** (`θ = 0.25`) | **400-word subsample (Linear A scale)** | **399** | **0.298** | **0.086** (0.063–0.110) | **+0.212** | **0.0010** |
| **M2CV** (`θ = 0.25`) | Full `linear_b-greek.cog` | 917 | 0.299 | 0.086 (0.069–0.103) | +0.213 | 0.0010 |
| **M2** (`θ = 0.25`) | 400-word subsample (Linear A scale) | 382 | 0.793 | 0.731 (0.707–0.754) | +0.062 | 0.0010 |
| **M2** (`θ = 0.25`) | Full `linear_b-greek.cog` | 881 | 0.779 | 0.734 (0.716–0.750) | +0.045 | 0.0010 |

Both `M2` and `M2CV` pass `CLAUDE.md` Rule 4 decisively at Linear A's exact scale (`p = 1/1001`, 0 of 1,000 pseudo-lexicons reached the real Greek hit rate). Critically, **retaining vowels (`M2CV`) improves signal-to-noise excess by 3.4× at Linear A's scale (`+0.212` vs `+0.062`) and 4.7× on the full dataset (`+0.213` vs `+0.045`) while cutting the false-positive floor by 8.5× (`0.086` vs `0.734`)**. This proves that `M2CV`'s null results on Linear A below are not caused by lack of sensitivity at $n \approx 400$ words.

---

## 4. Complete results across all 20 registered Tier 1 runs

All values below are read directly from `experiments/A5.17/results/*.json` (`corpus-v1.0`, training split, Layer L1). `F001` is the descriptive Finding 001 unigram null on Linear A; `Resamp p1 / p2` is the share of 1,000 combined A1.14 reading + document-bootstrap draws with $p \le 0.05$.

| Hyp | Protocol | Method | Lexicon | LA real / null (excess) | `p1` | LB real / null (excess) | T2 diff | `p2` | F001 excess (`p`) | Resamp `p1`/`p2`≤α | Outcome |
|---|---|---|---|---|---:|---|---:|---:|---|---:|---|
| H-A5-01 | H-A5-01 | M1 | Hebrew | 0.775 / 0.769 (+0.006) | 0.3966 | 0.532 / 0.512 (+0.020) | −0.017 | 0.8402 | −0.028 (0.962) | 0.002 / 0.000 | A |
| H-A5-02 | H-A5-01 | M1 | English* | 0.705 / 0.641 (+0.065) | **0.0090** | 0.490 / 0.420 (+0.070) | −0.016 | 0.7542 | **+0.090 (0.001)** | 0.840 / 0.000 | **B (T1 only)** |
| H-A5-03 | H-A5-03 | M1 | Hebrew | 0.775 / 0.773 (+0.003) | 0.4685 | 0.532 / 0.515 (+0.017) | −0.017 | 0.8711 | −0.028 (0.962) | 0.000 / 0.000 | A |
| H-A5-04 | H-A5-03 | M1 | English* | 0.705 / 0.693 (+0.012) | 0.2877 | 0.490 / 0.457 (**+0.033**) | −0.016 | 0.7802 | **+0.090 (0.001)** | 0.000 / 0.000 | A |
| H-A5-05 | H-A5-03 | M1 | Turkish* | 0.657 / 0.629 (+0.028) | 0.0999 | 0.412 / 0.380 (**+0.032**) | +0.006 | 0.3546 | **+0.064 (0.014)** | 0.135 / 0.002 | A |
| H-A5-06 | H-A5-03 | M2 | Hebrew | 0.320 / 0.352 (−0.032) | 0.9461 | 0.353 / 0.347 (+0.006) | −0.030 | 0.9381 | −0.042 (0.970) | 0.000 / 0.000 | A |
| H-A5-07 | H-A5-03 | M2 | English* | 0.735 / 0.745 (−0.010) | 0.7163 | 0.724 / 0.705 (+0.019) | −0.032 | 0.9321 | +0.028 (0.164) | 0.000 / 0.000 | A |
| H-A5-08 | H-A5-03 | M2 | Turkish* | 0.717 / 0.725 (−0.008) | 0.6713 | 0.624 / 0.627 (−0.003) | −0.005 | 0.5844 | +0.011 (0.392) | 0.000 / 0.000 | A |
| H-A5-09 | H-A5-09 | M1 | Hebrew | 0.775 / 0.784 (−0.008) | 0.7812 | 0.532 / 0.522 (+0.010) | −0.022 | 0.9311 | −0.028 (0.962) | 0.000 / 0.000 | A |
| H-A5-10 | H-A5-09 | M1 | English* | 0.705 / 0.693 (+0.012) | 0.1369 | 0.490 / 0.480 (+0.010) | +0.005 | 0.3387 | **+0.090 (0.001)** | 0.004 / 0.000 | A |
| H-A5-11 | H-A5-09 | M1 | Turkish* | 0.657 / 0.635 (+0.022) | **0.0519** | 0.412 / 0.387 (**+0.025**) | −0.002 | 0.5824 | **+0.064 (0.014)** | 0.421 / 0.000 | A |
| H-A5-12 | H-A5-09 | M2 | Hebrew | 0.320 / 0.341 (−0.021) | 0.8961 | 0.353 / 0.364 (−0.011) | −0.006 | 0.6214 | −0.042 (0.970) | 0.000 / 0.000 | A |
| H-A5-13 | H-A5-09 | M2 | English* | 0.735 / 0.736 (−0.001) | 0.5984 | 0.724 / 0.722 (+0.002) | +0.000 | 0.4985 | +0.028 (0.164) | 0.000 / 0.000 | A |
| H-A5-14 | H-A5-09 | M2 | Turkish* | 0.717 / 0.722 (−0.006) | 0.6823 | 0.624 / 0.626 (−0.002) | +0.001 | 0.4705 | +0.011 (0.392) | 0.000 / 0.000 | A |
| H-A5-15 | H-A5-09 | M1 | Japanese* | 0.671 / 0.669 (+0.003) | 0.4745 | 0.447 / 0.443 (+0.004) | +0.004 | 0.4196 | +0.033 (0.145) | 0.000 / 0.000 | A |
| H-A5-16 | H-A5-09 | M2 | Japanese* | 0.638 / 0.631 (+0.006) | 0.3776 | 0.504 / 0.510 (−0.006) | +0.007 | 0.3337 | −0.020 (0.758) | 0.004 / 0.008 | A |
| H-A5-17 | H-A5-09 | M2CV | Hebrew | 0.100 / 0.101 (−0.002) | 0.6074 | 0.023 / 0.026 (−0.004) | +0.003 | 0.3826 | −0.010 (0.805) | 0.000 / 0.000 | A |
| H-A5-18 | H-A5-09 | M2CV | English* | 0.109 / 0.092 (+0.018) | **0.0579** | 0.049 / 0.044 (+0.005) | +0.008 | 0.2807 | −0.000 (0.524) | 0.082 / 0.000 | A |
| H-A5-19 | H-A5-09 | M2CV | Turkish* | 0.177 / 0.187 (−0.010) | 0.8272 | 0.060 / 0.064 (−0.004) | −0.006 | 0.6503 | **+0.066 (0.001)** | 0.000 / 0.000 | A |
| H-A5-20 | H-A5-09 | M2CV | Japanese* | 0.124 / 0.123 (+0.002) | 0.4925 | 0.036 / 0.038 (−0.002) | +0.004 | 0.3756 | **+0.079 (0.001)** | 0.000 / 0.001 | A |

`*` = unrelated-language specificity control. Cited outcome across all 12 unique `(method, lexicon)` pairs (least favourable across protocols, `H-A5-09` Part 1, point 4): **all 12 are Outcome A**. BH-adjusted pair $p$ in the final 12-pair `H-A5-09` batch (`batch-H-A5-09.md`): **0.9098–0.9311**.

---

## 5. Key methodological findings

### 5.1 False-positive tally by null model and test (exploratory synthesis)
Counting unrelated-language pairs that cross $\alpha = 0.05$ across the 9 unique `(method, unrelated-language)` pairs (`M1`, `M2`, `M2CV` × `{English, Turkish, Japanese}`):

| Evaluation rule | Unrelated pairs tested | False positives ($p \le 0.05$) | Pairs failing |
|---|---:|---:|---|
| **Naive unigram null (`Finding 001`, Linear A only)** | 9 | **4 / 9 (44%)** | `M1 × English` (`p = 0.001`), `M1 × Turkish` (`p = 0.014`), `M2CV × Turkish` (`p = 0.001`), `M2CV × Japanese` (`p = 0.001`) |
| **H-A5-01 Test 1** (unstratified positional unigram) | 1 | **1 / 1** | `M1 × English` (`p1 = 0.009`) |
| **H-A5-03 Test 1** (length-stratified positional unigram, Linear A) | 4 | 0 / 4 | *(but **2 / 4** false positives on the Greek control: `M1 × English` `p = 0.015`, `M1 × Turkish` `p = 0.017`)* |
| **H-A5-09 Test 1** (position-aware bigram, Linear A) | 9 | 0 / 9 | *(borderline: `M1 × Turkish` `p1 = 0.0519` [42.1% resampling ≤ α]; `M2CV × English` `p1 = 0.0579` [SigLA alone `0.044`, 8.2% resampling ≤ α])* |
| **Test 2 (Linear A minus length-standardised Greek control, any protocol)** | **14 runs (9 unique)** | **0 / 14 (0%)** | **None** (`min p2 = 0.2807`; max resampling `p2 ≤ 0.05` share = `0.008`) |

### 5.2 The syllabary phonotactics trap (`H-A5-19` and `H-A5-20`, descriptive)
The sharpest methodological lesson of A5.17 comes from comparing the Finding 001 unigram null against `H-A5-09`'s position-aware bigram null under `M2CV`:
- Under the unigram null, **Japanese CV verbs match Linear A at 0.124 vs 0.045 (`+0.079`, `p = 0.0010`)** and **Turkish CV verbs match Linear A at 0.177 vs 0.111 (`+0.066`, `p = 0.0010`)**. Both ALSO beat the unigram null on Linear B (`+0.019`, `p = 0.0020` for Japanese; `+0.021`, `p = 0.0040` for Turkish).
- Why? Aegean syllabary words written in CV signs naturally alternate consonants and vowels (`CV-CV-CV`). A unigram CV pseudo-lexicon draws consonants and vowels independently, producing unpronounceable consonant/vowel clusters (`KKP`, `aaio`) that rarely fall within edit distance `0.25` of a syllabary string. Real Japanese (strict `(C)V`) and Turkish (strong `CV(C)` alternation) obey the syllabary's phonotactic template, creating a massive spurious signal against unigram noise.
- Switching to `H-A5-09`'s position-aware bigram null preserves `C↔V` transitions and collapses both spurious excesses to zero (`Japanese`: `+0.002`, `p1 = 0.4925`; `Turkish`: `−0.010`, `p1 = 0.8272`), **without** incurring high overlap (`0.191` and `0.201`) and **without** killing true-match power (`Linear B ↔ Greek`: `+0.212`, `p = 0.0010`).

*Implication for decipherment proposals:* Any full-word lexical claim on Linear A (or any syllabary) that compares its hit rate only against shuffled-letter or unigram random lexicons — without both a bigram/phonotactic null AND a known-script control like Linear B — is structurally vulnerable to generating $p \le 0.001$ false positives on completely unrelated open-syllable languages such as Japanese.

### 5.3 Reachable-length sensitivity and overlap caveats (descriptive, addressing PR #78 review notes `N1`–`N5`)
- **Unreachable long queries under `M2CV` (`N1`):** Because `hebrew-strong-verbs-cv` has max length 7 and the other three CV lexicons have max length 8, 28/402 Linear A queries (CV length ≥ 10) cannot match Hebrew and 14/402 (CV length ≥ 11) cannot match English/Turkish/Japanese at `theta = 0.25`. Restricting Linear A to reachable CV lengths (`3–9`, $n = 374$ for Hebrew; `3–10`, $n = 388$ for English/Turkish/Japanese) leaves every `p1` identical (`0.6074`, `0.0579`, `0.8272`, `0.4925`); additionally excluding length-3 queries where `floor(0.25 × 3) = 0` edits are allowed (`4–9`/`4–10`) yields `p1 = 0.6074, 0.1059, 0.8292, 0.4655`.
- **Null overlap trade-off (`N4`):** Under `H-A5-09`'s `posbigram` null, consonant-only `M1`/`M2` lexicons have high form overlap (`0.53–0.79`, with length-2 overlap `1.000`), making `M1`/`M2` Outcome A under `H-A5-09` a weaker negative than under `H-A5-03` (`0.34–0.69`). For `M2CV`, non-templatic lexicons have low overlap (`0.191–0.212`), making Outcome A a high-power negative; templatic Hebrew CV sits in between (`0.504`, driven by `CaCaC` length-5 roots).
- **Lexicon size (`N3`):** `hebrew-strong-verbs-cv` keeps all 594 distinct vocalized Strong's forms vs 502 (`ENGLISH_SIZE`) for English/Turkish/Japanese CV; every Test 1 and Test 2 comparison is size-matched to its own lexicon, so no decision is affected.

---

## 6. Circularity check (`CLAUDE.md` → Finding reviews)

1. **Conventional Linear B values (Layer L1):** All 20 runs rely on Unicode Linear B homomorph values applied to Linear A (`aegean.corpus.layers.LB_VALUES`). As emphasized by Steele & Meissner (2017), Duhoux (1998), and Salgarella (2020), transfer of Linear B values to Linear A is a mainstream working hypothesis with known uncertainties (e.g., `o`-series rarity, `A9` Finding 003). Because our results are negative (Outcome A for every language) and comparative (Linear A vs Linear B control), L1 uncertainty cannot create a false positive here, though it remains a condition on interpreting any L1 negative result.
2. **Independence of unrelated-language lexicons:** English (WordNet 3.0 + CMUdict), Turkish (Zemberek + OpenSubtitles), and Japanese (JMdict) have zero editorial or philological link to Linear A, GORILA, SigLA, or Younger.
3. **Rule 4 Greek validation (`linear_b-greek.cog`):** Linear B's decipherment (Ventris & Chadwick 1953) was built on Greek, so `linear_b-greek.cog` pairs Linear B spellings with their deciphered Greek words. Using it to verify that `M2` and `M2CV` recover a known language at $n = 400$ words (`CLAUDE.md` Rule 4) is non-circular for testing *method sensitivity*, provided it is never cited as independent evidence for decipherment.

---

## 7. Literature context

- **Finding 001 (`findings/001-yadiktu-null-test.md`) and Semitic claims (di Mino 2026; Gordon 1966; Rendsburg 1982):** Finding 001 showed that di Mino's Semitic root-matching licences matched Linear A no better than random lexicons; its addendum noted that the original unigram null was not size-matched after expansion. A5.17 generalizes Finding 001 across 3 nulls, 3 methods (`M1`, `M2`, `M2CV`), and 4 languages, confirming Outcome A for Hebrew across all 6 registered Hebrew runs (`H-A5-01`, `H-A5-03`, `H-A5-06`, `H-A5-09`, `H-A5-12`, `H-A5-17`: three under `M1`, two under `M2`, one under `M2CV`), including with vowels retained (`M2CV`: `0.100` vs `0.101`, `p1 = 0.6074`, `p2 = 0.3826`).
- **Sound-class matching (Dolgopolsky 1986; List 2012 LingPy DOLGO/SCA):** `M2` and `M2CV` operationalize standard historical-linguistic sound-class alignment without ad hoc decipherment licences. Our Rule 4 validation confirms that Dolgopolsky + 5-vowel matching (`M2CV`) has strong positive power on a real syllabary-to-language pair at Linear A's corpus size (`+21.2 pp` on Linear B ↔ Greek), while our Tier 1 benchmark shows that naive unigram nulls still fail catastrophically on full-word CV matching unless paired with bigram nulls and a known-script control.
- **Computational decipherment benchmarks (Luo, Cao & Barzilay 2019; Luo et al. 2021):** `NeuroDecipher` supplies our Linear B control (`linear_b-greek.cog`, 918 words) until DAMOS bulk exports are available (plan A1.10). Tier 1 establishes the mandatory false-positive gate (`docs/guardrails.md` items 1–4) that any future Tier 2 neural/probabilistic method (`M3`–`M5`) or third-party claim (`python -m aegean.benchmark.tier1 --lexicon-file ... --rules ...`) must pass before any positive match is taken seriously.

---

## 8. Limits and next steps

- **Layer L1 only:** Conditional on Linear B homomorph values holding for Linear A.
- **Verb lexicons of 502–594 forms:** Fixed verb-lemma lexicons ensure cross-language comparability; third-party claims using mixed parts of speech or larger vocabularies can be run directly through `tier1.py` (`--lexicon-file`, `--rules`) after pre-registering a hypothesis under `H-A5-09` (38 of 50 batch slots remain open).
- **Control provenance:** The Linear B control comes from `NeuroDecipher` (`linear_b-greek.cog`, no licence stated; fetched not committed). When DAMOS bulk exports become available (A1.10), the control should be cross-checked against DAMOS.
- **Tier 1 measures specificity, not language identification:** Outcome A shows that `M1`, `M2`, and `M2CV` cannot separate Hebrew, English, Turkish, or Japanese from matched noise + Greek control on Linear A. It does not prove Minoan is unrelated to any language family.
- **Next:** A5.17 is complete. The second main goal of `CLAUDE.md` is **A8.8 (functional role classifier on L0, independent of sound values)**, alongside optional Tier 2 degradation/power curves (A5.11–A5.14) if desired.

---

## 9. Reproducibility

From a fresh checkout at `corpus-v1.0 @ be5e277` (or later on `main`):

```bash
pip install -e ".[dev,pdf]"
python data/raw/lineara.xyz/fetch.py
python data/raw/younger/fetch.py --from /path/to/aegean-scripts-private/Younger
python data/raw/openscriptures-HebrewLexicon/fetch.py
python data/raw/neurodecipher/fetch.py
python data/raw/wordnet/fetch.py
python data/raw/cmudict/fetch.py
python data/raw/zemberek/fetch.py
python data/raw/frequencywords/fetch.py
python data/raw/jmdict/fetch.py
python -m aegean.corpus.build_layers

# Rule 4 positive validation + M2CV calibration + lexicon-side posbigram validation:
python experiments/A5.17/m2cv_calibration_and_validation.py

# Example Tier 1 runs (pairs 7–12 of protocol H-A5-09):
python -m aegean.benchmark.tier1 --method M1   --lexicon japanese-verbs         --protocol H-A5-15
python -m aegean.benchmark.tier1 --method M2   --lexicon japanese-verbs-dolgo   --protocol H-A5-16
python -m aegean.benchmark.tier1 --method M2CV --lexicon hebrew-strong-verbs-cv --protocol H-A5-17
python -m aegean.benchmark.tier1 --method M2CV --lexicon english-verbs-cv       --protocol H-A5-18
python -m aegean.benchmark.tier1 --method M2CV --lexicon turkish-verbs-cv       --protocol H-A5-19
python -m aegean.benchmark.tier1 --method M2CV --lexicon japanese-verbs-cv      --protocol H-A5-20
```
