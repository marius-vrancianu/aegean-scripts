# Finding 003 — Null-controlled audit of eight published quantitative claims on Linear A (A9.2)

- **Date:** 2026-12-11.
- **Status:** summary of analysis A9.2 (`H-A9-01` through `H-A9-08`, exploratory batch, $m = 8$, BH-FDR $q = 0.05$). **All 8 pre-registered claims pass** their null models and guards on the training split (0 of 90 held-out documents spent), with important nuances and caveats uncovered by the secondary diagnostics.
- **Review:** pending independent review (`docs/reviews/finding-003-a9-review.md`, required by `CLAUDE.md` → Merging).
- **Corpus:** `corpus-v1.0 @ c93fb53` (training split = 478 T1 documents across 57 sites, 1,316 witnesses across `sigla`, `lineara.xyz`, `younger`; `witnesses.jsonl` sha256 `d2d4b41f…`; held-out documents read: **0**). Known-script control: `NeuroDecipher` Linear B word list (`linear_b-greek.cog`, 918 distinct words of length ≥ 2, sha256 `0e8099cd…`).
- **Layers:** stated per claim below (`L0` for `H-A9-06`, `H-A9-07`, `H-A9-08`; `L1-stated / L0-tested` for `H-A9-01`, `H-A9-02`, `H-A9-04`, `H-A9-05`; `L1` for `H-A9-03`).

---

## Plain-language glossary (for reading the tables)
- **L0 vs L1:** `L0` uses only canonical GORILA/Bennett sign numbers (`AB008`, `A301`, `A501`…) without assuming any sound values. `L1` assigns each shared Linear A/B sign (`AB…`) its conventional Linear B syllable value (`AB008 = A`, `AB057 = JA`, `AB002 = RO`). "L1-stated / L0-tested" means the sign set being counted is chosen from Linear B values, while all counts and permutations run purely on canonical L0 sign IDs.
- **Pure vowel (`V`) vs consonant-vowel (`CV`):** Linear B is an open-syllable script where most signs spell `C+V` (like `SA`, `RA`, `TI`) and five signs spell bare vowels (`A, E, I, O, U`).
- **Post-`/i/` glide:** in Linear B (Mycenaean Greek), when a word has `-i-a-`, scribes usually insert a palatal glide sign `JA` (`i-ja`), so `JA` mostly appears right after `-i` signs (`di, ki, mi, ni, pi, qi, ri, si, ti, wi, i`).
- **Register (`administrative` vs `non_administrative`):** `administrative` = clay tablets, nodules, and roundels (331 training documents); `non_administrative` = carved stone libation vessels (`Za`), metal/clay vessels, architectural objects (147 training documents). `HT` = Haghia Triada, the largest administrative archive (147 administrative + 7 non-administrative documents in the training split).
- **`AB` vs `A3xx` vs `A500–A699`:** `AB` = signs shared with Linear B; `A3xx` (`A301`–`A399`) = Linear A-only simple signs; `A500–A699` = Linear A-only composite/ligatured signs.

---

## Summary table (A9 claims-audit batch 1, $m = 8$, BH-FDR $q = 0.05$)

All eight tests were pre-registered in PR #73 (`17bae7e`) before any test was executed on `corpus-v1.0`. Every test is `Type: exploratory` on the 478-document training split (`sigla > lineara.xyz > younger` primary reading, 10,000 permutations per test, 1,000 A1.14 resampling draws).

| Hypothesis | Published claim (primary source) | Layer | Primary statistic (observed vs null) | Raw $p$ | BH $p_{\text{adj}}$ | Linear B check | A1.14 `both` 95% interval | Verdict |
|---|---|---|---|---:|---:|---|---|---|
| [`H-A9-01`](../hypotheses/outcomes/H-A9-01.md) | Pure vowels prefer word-initial position (Packard 1974, pp. 80–81) | L1-stated / L0-tested | Excess $T = +0.3620$ (`65.6%` vs `29.4%` exp.) | 0.0001 | 0.00011 | **PASS** ($T=+0.299, p=0.0001$) | $[+0.303, +0.410]$ | **supported** |
| [`H-A9-02`](../hypotheses/outcomes/H-A9-02.md) | Initial-vowel words rarer at `HT` than non-`HT` admin (Firth 2016, pp. 391–394) | L1-stated / L0-tested | $T = +0.1933$ (`33.7%` vs `14.3%` types) | 0.0001 | 0.00011 | n/a | $[+0.129, +0.258]$ | **supported** |
| [`H-A9-03`](../hypotheses/outcomes/H-A9-03.md) | `o`-series weaker than `a/i/u` across 60 core signs (Packard 1974; Davis 2010) | L1 | $T = +62.57$ tok/sign (`70.6` vs `8.1`) | 0.0001 | 0.00011 | **PASS** ($T=-20.2, p=0.935$) | $[+54.0, +68.8]$ | **supported** |
| [`H-A9-04`](../hypotheses/outcomes/H-A9-04.md) | `AB057 (JA)` lacks Linear B's post-`-i` glide rule (Packard 1974, pp. 103–104) | L1-stated / L0-tested | $T = r_{\text{LB}} - r_{\text{LA}} = +0.3730$ (`62.3%` vs `25.0%`; LA internal $p = 0.634$) | 0.0001 | 0.00011 | **PASS** ($r_{\text{LB}}=62.3\%, p=0.0001$) | $[+0.246, +0.483]$ | **supported** |
| [`H-A9-05`](../hypotheses/outcomes/H-A9-05.md) | `JA-` concentrates in non-admin texts relative to `A-` (Packard 1974; Thomas 2020) | L1-stated / L0-tested | $T = +0.2068$ (`40.0%` vs `19.3%`) | 0.0065 | 0.00650 | n/a | $[+0.089, +0.366]$ | **supported** |
| [`H-A9-06`](../hypotheses/outcomes/H-A9-06.md) | Libation-formula stems follow fixed slot order `1<3<4<5<6` (Thomas 2020; Davis 2013) | L0 | $C = 1.0000$ (`43/43` pairs, 11 docs, 7 sites) | 0.0001* | 0.00011 | n/a | $C = 1.000$ in 1,000/1,000 draws | **supported** |
| [`H-A9-07`](../hypotheses/outcomes/H-A9-07.md) | Non-admin sign-groups longer than admin (Salgarella 2020/21; Thomas 2020) | L0 | $T = +1.213$ signs (`4.09` vs `2.87`) | 0.0001 | 0.00011 | n/a | $[+0.873, +1.474]$ | **supported** |
| [`H-A9-08`](../hypotheses/outcomes/H-A9-08.md) | `A3xx` simple signs site-restricted beyond frequency (Salgarella 2020/21, p. 4) | L0 | $\bar{S} = 3.000$ vs `4.492` null (`-33.2%`, 25 signs) | 0.0001 | 0.00011 | n/a | `reading` $[2.69, 3.05]$ | **supported** |

*\*`H-A9-06` exact Mahonian permutation probability over $|\Omega| = 5{,}308{,}416{,}000$ configurations is $p_{\text{exact}} = 1.88 \times 10^{-10}$.*

---

## Key findings and nuances (what the audit confirmed, refined, and bounded)

### 1. All three Linear B known-script validations passed decisively (Rule 4)
*Confidence: high (`NeuroDecipher`, 918 words).*
- **`H-A9-01`:** Linear B pure vowels show $+29.9$ pp excess word-initiality (`55.6%` vs `25.8%`, $p = 0.0001$, exact $p = 1.50 \times 10^{-60}$).
- **`H-A9-03`:** Linear B does *not* show an `o`-series deficit — Mycenaean Greek has all 13 `o`-signs attested and the `o`-column is actually its *highest* mean-frequency vowel column ($\bar{c}_o = 69.8$ vs $\bar{c}_{a,i,u} = 49.7$, $p_{\text{LB}} = 0.935$).
- **`H-A9-04`:** Linear B `JA` strongly follows `-i` signs (`76/122 = 62.3%` vs `34.1%` null, $p = 0.0001$; `{JA, JE, JO}` combined: `64.0%`, $p = 0.0001$). Crucially, when Linear B is randomly subsampled down to Linear A's exact size (**55 words**), the within-word conditional-rate test detects Linear B's glide rule with **100.0% power** (`1,000/1,000` subsamples hit $p \le 0.05$ and `1,000/1,000` hit $p \le 0.01$).

### 2. Strong structural & orthographic confirmations at L0 (`H-A9-06`, `H-A9-07`, `H-A9-08`)
*Confidence: high (pure L0 counts, robust across editions and A1.14 resampling).*
- **Libation-formula slot order (`H-A9-06`):** Across all 11 eligible `non_administrative` training documents from 7 sanctuaries (`IO, KO, PK, PS, SY, TL, VRY`), every single one of the **43** attested within-document slot pairs appears in strict canonical order (`C = 1.0000`, exact $p = 1.88 \times 10^{-10}$), with 0 repeats and `8/8` (`100%`) Slot-1 (`I-*301`) initiality. `lineara.xyz` and `younger` give identical counts (`sigla` has only 1 eligible vessel, `PS Za 2`), and `C = 1.0000` holds in **1,000/1,000** `reading`, `bootstrap`, and `both` resampling draws. **Guardrail:** fixed L0 stem order does *not* prove VSO syntax or that `I-*301` is a verb.
- **Register word length (`H-A9-07`):** Complete multi-sign groups average **4.09 signs** in `non_administrative` texts vs **2.87 signs** in `administrative` texts ($+1.21$ signs, $p = 0.0001$), with words of length $\ge 5$ being **6.3×** more frequent (`33.5%` vs `5.3%`). Crucially, the effect **survives full type deduplication** (`3.99` vs `3.05` across 140 vs 414 distinct types, $+0.94$ signs, $p = 0.0001$) and holds independently in all three editions (`lineara.xyz`, `sigla`, `younger`, all $p = 0.0001$). **Guardrail:** this does not separate longer morphological words (Thomas 2020) from sparser word-divider placement on stone vessels (`A8.10`, open).
- **`A3xx` site restriction and `A500–A699` composite hapaxes (`H-A9-08`):** Multi-document `A3xx` signs ($n = 25$) occur at **3.00 sites** on average vs **4.49** expected under site-blind dispersion (`-33.2%`, $p = 0.0001$; `9/25 = 36.0%` occur at a single site; removing ubiquitous `A301` and `A302` sharpens this to `2.26` vs `3.93`, `-42.5%`).
  - **Key nuance uncovered by the `AB` comparator:** in the pooled 478-document corpus, multi-document `AB` signs *also* cluster below site-blind null (all 72 `AB`: `10.89` vs `12.93`, $p = 0.0002$; 41 doc-freq-matched `AB`: `6.05` vs `7.90`, $p = 0.0001$) because site permutation mixes administrative archives with cultic sanctuaries. However, within the two more register-homogeneous single-source slices (`sigla`, mostly admin; `younger`, non-HT), **`AB` loses statistical site-clustering** (`sigla`: matched $p = 0.143$, all $p = 0.409$; `younger`: matched $p = 0.082$, all $p = 0.246$), whereas **`A3xx` stays strongly site-restricted in every source** (`sigla` $p = 0.0001$, `younger` $p = 0.0016$, `lineara.xyz` $p = 0.0001$). Only `2.4%` (`1/41`) of doc-freq-matched `AB` signs are single-site vs `36.0%` (`9/25`) of multi-doc `A3xx`.
  - **Composite-sign hapax share (`A500–A699`):** **`61.4%`** (`86/140`) occur once in the primary reading (`69.3%` in one document), exceeding 50% in every single source (`lineara.xyz` `53.5%`, `sigla` `61.9%`, `younger` `55.6%`) and in **100%** of 1,000 `reading` draws (`95% interval 54.5%–61.7%`). (`A800–A807`: `3/3` hapaxes in primary, `4/5` in `lineara.xyz`; `SigLA:AAZ*`: `0` tokens in training.)

### 3. Strong orthographic/phonological signals conditional on Linear B homomorph sets (`H-A9-01`, `H-A9-02`, `H-A9-03`, `H-A9-04`)
*Confidence: high for the L0 sign-set patterns; moderate/conditional for L1 phonological interpretations.*
- **Pure-vowel initiality (`H-A9-01`):** `65.6%` (`168/256`) vs `29.4%` expected ($T = +0.3620$, exact $p = 8.27 \times 10^{-39}$; 0.0% of 1,000 A1.14 draws flip sign or fail $p \le 0.05$). **Disagreement/refinement vs Linear B:** while `AB008 (A)` (`89.2%`), `AB010 (U)` (`65.9%`), and `AB028 (I)` (`45.7%`) strongly prefer word-initial position, **`AB038 (E)` does not** (`4/15 = 26.7%`, vs `72.0%` in Linear B), and Linear A `AB010 (U)` is strongly initial (`65.9%`) where Linear B `U` is overwhelmingly non-initial (`7.7%`, due to Greek `-au/-eu/-ou` diphthongs).
- **Haghia Triada initial-vowel deficit (`H-A9-02`):** `14.3%` (`44/307` distinct types) at `HT` vs `33.7%` (`69/205`) at non-`HT` administrative sites ($+19.3$ pp, $p = 0.0001$), matching Firth (2016, Tables 14 & 16: `15%` vs `36%`; overall free-vowel token share `7.02%` vs `14.32%` vs Firth's `7.84%` vs `15.63%`) **even without Firth's subjective exclusion of "transaction terms"**. Driven primarily by `AB008 (A)` (`6.5%` vs `20.5%`, $p = 0.0001$), with `AB010 (U)` moving slightly in the opposite direction (`3.6%` HT vs `1.0%` non-HT). Holds in both `lineara.xyz` and `sigla` and when restricted strictly to tablets (`14.9%` vs `34.8%`, $p = 0.0001$).
- **`o`-series weakness (`H-A9-03`, Layer L1):** Across the 60 core V/CV signs, `a/i/u` average **70.65** tokens/sign vs **8.08** for `o` ($T = +62.57$, $p = 0.0001$; vowel shares `a` `40.8%`, `i` `25.1%`, `u` `16.5%`, `e` `14.0%`, `o` `3.6%`). Crucially, the deficit is **both** an inventory gap (**only 5 of 13** `o`-signs attested in primary reading; 6 in `younger`) **and** a frequency gap among attested signs (`70.65` vs `21.00`, attested-only $p = 0.0008$), with `AB002 (RO)` carrying `64/105 = 61.0%` of all `o`-tokens (confirming Davis 2010, p. 53). **Specific disagreement with Packard (1974, p. 113):** `AB014 (DO)` has **0** tokens in GORILA-aligned `corpus-v1.0` (Packard's pre-GORILA `DO` identification is not sustained). Packard's secondary remark on `e`-series weakness is also supported ($70.65$ vs $31.38$, $p = 0.0009$).
- **Absence of Linear B's post-`/i/` glide rule on `AB057 (JA)` (`H-A9-04`):** Linear A non-initial `AB057` follows `-i` signs only **`14/56 = 25.0%`** of the time — dead-center on its within-word chance baseline (`27.0%`, $p_{\text{glide,LA}} = 0.634$, two-sided $p = 0.808$) and **37.3 pp below** Linear B's `62.3%` ($p = 0.0001$, holding across all three editions: `lineara.xyz` `24.6%`, `sigla` `25.7%`, `younger` `25.9%`, and all-groups including broken edges `26.9%`). Because Linear B validation detects the glide in **100.0%** of 55-word subsamples, this is strong positive evidence that `AB057` in Linear A did not behave like Linear B's automatic post-`/i/` glide, confirming Packard (1974, pp. 103–104).

### 4. Real but more modest register contrast for `JA-` vs `A-` (`H-A9-05`)
*Confidence: moderate-to-high (passes BH-FDR and deduplication, but weakest p-value in the batch and underpowered in `sigla` alone).*
- Among left-intact multi-sign groups starting with `AB057 (JA)` or `AB008 (A)`, the `JA-` share is **`40.0%`** (`28/70`) in `non_administrative` documents vs **`19.3%`** (`17/88`) in `administrative` documents ($T = +0.2068$, $p_{\text{raw}} = p_{\text{adj}} = 0.0065$, rank 8 of 8 in BH-FDR).
- **Survives deduplication:** distinct types give `38.9%` (`21/54`) vs `21.1%` (`16/76`, $T = +0.1784$, $p = 0.0204$), and both `lineara.xyz` ($p = 0.0032$, dedup $p = 0.0184$) and `younger` ($p = 0.0174$, dedup $p = 0.0401$) confirm it independently (`sigla` has only 23 non-admin docs: $T = +0.254$, $p = 0.097$).
- **Shared-stem alternation is tiny in absolute count:** only **2** exact stems of length ≥ 2 (`SA-SA-RA` and `WA-PI`) alternate between `A-` and `JA-` in the training split, though `2` is the maximum overlap across all 2,080 initial-sign pairs (mean `0.012`).

---

## Circularity check (`CLAUDE.md` → Finding reviews)
1. **No data-source or value-converted-field circularity:** Every Linear A count reads canonical L0 sign IDs (`aegean.corpus.load.witnesses()`) built from `SigLA`, `lineara.xyz` codepoints, and `Younger`; `lineara.xyz`'s value-converted fields were never read.
2. **Non-independence from prior scholarship (disclosed, exploratory):** Because `C1`–`C8` were originally formulated by Packard, Firth, Davis, Thomas, and Salgarella on overlapping Linear A corpora (chiefly GORILA), all eight tests are registered as **`Type: exploratory`** on the 478-document training split rather than claiming blind confirmatory discovery. Their scientific value is (a) formalizing each verbal or uncalibrated claim against an explicit chance baseline (within-word, document-level, sign-label, or site-label permutation), (b) validating the methods on Linear B where applicable (Rule 4), (c) checking whether effects survive type deduplication and source disagreements across `sigla`, `lineara.xyz`, and `younger`, and (d) separating genuine structural signals from interpretive leaps.
3. **Homomorphy circularity (`H-A9-01`–`H-A9-05`):** Grouping signs by Linear B values (`V_ALL`, `o`-series, `-i`-series, `JA`/`A`) assumes Linear B homomorphy–homophony only when interpreting the pattern phonologically; the L0 statistical patterns themselves (`AB008/AB010/AB028` initiality, `HT` vs `non-HT` initial-sign contrast, `AB057` non-post-`I` behaviour) are objective properties of the canonical sign IDs. Notice `H-A9-03` (`o`-series) and `H-A9-01` (`AB038 = E`) actually reveal *departures* from Linear B, confirming the tests are not trivially circular.

---

## Hypothesis accounting (A9)
| ID | Registered (PR #73) | Run | Layer | Raw $p$ | BH $p_{\text{adj}}$ | Outcome |
|---|---|---|---|---:|---:|---|
| `H-A9-01` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L1-stated / L0-tested | 0.0001 | 0.00011 | supported |
| `H-A9-02` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L1-stated / L0-tested | 0.0001 | 0.00011 | supported |
| `H-A9-03` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L1 | 0.0001 | 0.00011 | supported |
| `H-A9-04` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L1-stated / L0-tested | 0.0001 | 0.00011 | supported |
| `H-A9-05` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L1-stated / L0-tested | 0.0065 | 0.00650 | supported |
| `H-A9-06` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L0 | 0.0001 ($1.88 \times 10^{-10}$ exact) | 0.00011 | supported |
| `H-A9-07` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L0 | 0.0001 | 0.00011 | supported |
| `H-A9-08` | 2026-12-11 (`17bae7e`) | 2026-12-11 | L0 | 0.0001 | 0.00011 | supported |

Running total of A9 hypotheses registered: **8** (8 supported, 0 not supported, 0 inconclusive). Held-out documents spent: **0 of 90**.

---

## Limitations & next steps
1. **Training split only (`exploratory`):** None of these 8 tests touched the 90-document held-out split (`data/heldout.txt`). If Marius later wishes to confirm the most borderline or debated patterns (`H-A9-02`, `H-A9-05`, `H-A9-08`) out-of-sample, they can be pre-registered as targeted confirmatory tests without spending held-out power on already-overwhelming L0 facts like `H-A9-01` or `H-A9-06`.
2. **Site-vs-language confounding (`A9.3`):** Both `H-A9-02` (`HT` vs `non-HT` initial vowels) and `H-A9-08` (`A3xx` site restriction) show strong inter-site variation across Linear A archives. Whether that variation exceeds same-language inter-site variation (Knossos vs Pylos in Linear B) belongs to Stage 2 task **A9.3** (blocked on DAMOS bulk access, open item E1).
3. **Word-divider conventions (`A8.10`):** `H-A9-07` establishes longer orthographic sign-groups in non-administrative inscriptions; testing how much reflects word boundaries vs sparser divider marks waits on `A8.10`.
4. **Excluded paywalled sources (`A9.1` §2):** Claims appearing only in paywalled monographs (e.g. Salgarella 2025, V9; Schoep 2002; Montecchi 2009/2013) were not included in this batch.

---

## Reproduce
```bash
python data/raw/lineara.xyz/fetch.py
python data/raw/younger/fetch.py --from /path/to/aegean-scripts-private/Younger
python data/raw/neurodecipher/fetch.py
python -m aegean.corpus.build_layers
python -m aegean.audit.run --out /tmp/a9-repro --workers 2
```
Compare `/tmp/a9-repro/batch.json` and `/tmp/a9-repro/H-A9-01.json`..`H-A9-08.json` against `experiments/A9/results/` (every test uses fixed seeds `2026121101`–`2026121108` and reproduces bit-for-bit apart from `provenance.git_commit`).
