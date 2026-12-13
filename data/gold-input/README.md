# Gold-set input (A8.1)

`literature-items.tsv` is the hand-written input to `python -m aegean.roles.gold`: sign-groups whose function is taken from the literature, not from this corpus. It is edited by hand; the output in `data/processed/gold/` is generated from it and from the witnesses.

Columns: the sign-group in conventional transliteration (L1, used only to find its L0 sign IDs through the uniform value table, `docs/layers.md`); role; referent; grade; the survey's confidence; sources; how the source was checked; a note.

Grades (proposed by Claude, confirmed by Marius on 2026-12-13; `docs/for-marius.md` D1 settled):
- **A**: the survey rates it near-certain or high, and the Linear B spelling is identical (place names) or the function is checked by arithmetic (KU-RO).
- **B**: medium to medium-high, or a name whose Linear B spelling differs, or a derived form.
- **C**: low, contested or resting on one search excerpt. Listed for the record; not used for scoring.

**Source check and freeze status.** All 16 rows were verified directly against primary peer-reviewed PDFs on 2026-12-13 (E3 settled: Uchitel 2016 *Minos* 39: 17–26, Steele & Meissner 2017, Del Freo 2023, and Duhoux 2007), and the grades were confirmed by Marius on 2026-12-13 (D1 settled). The A8.1 gold set is now frozen (`data/processed/gold/MANIFEST.json`); do not edit `literature-items.tsv` without reopening A8.1.
