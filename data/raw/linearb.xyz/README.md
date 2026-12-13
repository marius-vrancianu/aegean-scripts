# linearb.xyz (Linear B control corpus, A1.10)

Pinned snapshot of `LinearBInscriptions.js` and `lexicon.js` from https://github.com/mwenge/linearb.xyz (commit `84e0b00ec00292e7afd4f88315dd715b11666efb`, 2026-02-19).

- **Transcriptions & metadata:** sourced upstream from **DAMOS** (Database of Mycenaean at Oslo, https://damos.hf.uio.no, **CC BY-NC-SA 4.0**). Contains 5,889 documents (4,223 Knossos, 986 Pylos, 363 Thebes, 87 Mycenae, plus smaller sites and vases — 99.2% of DAMOS's live Knossos+Pylos count).
- **Lexicon:** sourced upstream from https://linear-b.kinezika.com/lexicon.html (5,499 entries; no licence stated).
- **Licence:** the upstream GitHub repo states no licence, and DAMOS content is CC BY-NC-SA 4.0. Files are fetched locally via `python data/raw/linearb.xyz/fetch.py` and never committed; any outputs derived from the transcriptions carry CC BY-NC-SA 4.0 attribution to DAMOS.
- **Excluded file:** `annotations.js` in the upstream repository is an unrelated Linear A file copied from `lineara.xyz` and is never fetched.
- **Known upstream bug (caught 2026-12-13):** 62 numerals in `words` (Unicode Aegean numbers) differ from the primary DAMOS ASCII numerals in `transliteratedWords`/`parsedInscription` (e.g., `72` encoded as `𐄖𐄊` = 74 on `KN Dd 1366` where `72 + 27 + 1 = 100`). `aegean.corpus.linearb` parses numerals from `transliteratedWords` and flags those 62 mismatches.
