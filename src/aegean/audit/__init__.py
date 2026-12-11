"""Audit of published quantitative claims on Linear A (A9.2; H-A9-01 to H-A9-08).

All eight tests are exploratory on the training split of corpus-v1.0
(aegean.corpus.load), with Benjamini-Hochberg FDR control at q = 0.05 (m = 8),
Linear B known-script validation (H-A9-01, H-A9-03, H-A9-04 via NeuroDecipher),
per-source breakdowns, and A1.14 resampling intervals.
"""
from aegean.audit.constants import BATCH_IDS, CORE_60_BY_VOWEL, CORE_60_SIGNS, SEEDS, V_AIU, V_ALL

__all__ = [
    "BATCH_IDS",
    "CORE_60_BY_VOWEL",
    "CORE_60_SIGNS",
    "SEEDS",
    "V_AIU",
    "V_ALL",
]
