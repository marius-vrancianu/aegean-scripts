"""Frozen constants and canonical L0/L1 sign sets for the A9.2 claims audit.

Definitions match docs/reports/A9.1-claims-catalogue.md §3 and hypotheses/H-A9-01.md
through hypotheses/H-A9-08.md.
"""
from __future__ import annotations

import re

from aegean.corpus.layers import LB_VALUES

SOURCES: tuple[str, ...] = ("lineara.xyz", "sigla", "younger")
SOURCE_ORDER: tuple[str, ...] = ("sigla", "lineara.xyz", "younger")

BATCH_IDS: tuple[str, ...] = (
    "H-A9-01",
    "H-A9-02",
    "H-A9-03",
    "H-A9-04",
    "H-A9-05",
    "H-A9-06",
    "H-A9-07",
    "H-A9-08",
)

SEEDS: dict[str, int] = {
    "H-A9-01": 2026121101,
    "H-A9-02": 2026121102,
    "H-A9-03": 2026121103,
    "H-A9-04": 2026121104,
    "H-A9-05": 2026121105,
    "H-A9-06": 2026121106,
    "H-A9-07": 2026121107,
    "H-A9-08": 2026121108,
}

N_PERM: int = 10_000
N_RESAMPLE: int = 1_000
Q_FDR: float = 0.05

# Pure-vowel signs (L0 base IDs)
V_ALL: frozenset[str] = frozenset({"AB008", "AB038", "AB028", "AB061", "AB010"})
V_AIU: frozenset[str] = frozenset({"AB008", "AB028", "AB010"})
V_ORDER: tuple[str, ...] = ("AB008", "AB038", "AB028", "AB061", "AB010")

# 60 core V/CV AB syllabograms by Linear B vowel column (A9.1 §3)
CORE_60_BY_VOWEL: dict[str, frozenset[str]] = {
    "a": frozenset({
        "AB008", "AB001", "AB057", "AB077", "AB080", "AB006", "AB003",
        "AB016", "AB060", "AB031", "AB059", "AB054", "AB017",
    }),
    "e": frozenset({
        "AB038", "AB045", "AB046", "AB044", "AB013", "AB024", "AB072",
        "AB078", "AB027", "AB009", "AB004", "AB075", "AB074",
    }),
    "i": frozenset({
        "AB028", "AB007", "AB067", "AB073", "AB030", "AB039", "AB021",
        "AB053", "AB041", "AB037", "AB040",
    }),
    "o": frozenset({
        "AB061", "AB014", "AB036", "AB070", "AB015", "AB052", "AB011",
        "AB032", "AB002", "AB012", "AB005", "AB042", "AB020",
    }),
    "u": frozenset({
        "AB010", "AB051", "AB065", "AB081", "AB023", "AB055", "AB050",
        "AB026", "AB058", "AB069",
    }),
}

VOWEL_ORDER: tuple[str, ...] = ("a", "e", "i", "o", "u")
CORE_60_VOWEL: dict[str, str] = {
    sid: v for v, sids in CORE_60_BY_VOWEL.items() for sid in sids
}
CORE_60_SIGNS: frozenset[str] = frozenset(CORE_60_VOWEL)
CORE_60_SORTED: tuple[str, ...] = tuple(sorted(CORE_60_SIGNS))
CORE_I_SIGNS: frozenset[str] = CORE_60_BY_VOWEL["i"]
CORE_AIU_SIGNS: frozenset[str] = (
    CORE_60_BY_VOWEL["a"] | CORE_60_BY_VOWEL["i"] | CORE_60_BY_VOWEL["u"]
)
CORE_O_SIGNS: frozenset[str] = CORE_60_BY_VOWEL["o"]
CORE_E_SIGNS: frozenset[str] = CORE_60_BY_VOWEL["e"]

# Verify consistency with Unicode Linear B values at import time
assert len(CORE_60_SIGNS) == 60
assert {v: len(s) for v, s in CORE_60_BY_VOWEL.items()} == {
    "a": 13, "e": 13, "i": 11, "o": 13, "u": 10,
}
for _sid, _v in CORE_60_VOWEL.items():
    assert _sid in LB_VALUES and LB_VALUES[_sid].lower().endswith(_v), (_sid, _v, LB_VALUES.get(_sid))

# Reverse map: Linear B Unicode syllable value -> canonical AB base sign ID
LB_VALUE_TO_AB: dict[str, str] = {val.upper(): ab for ab, val in LB_VALUES.items()}

# H-A9-04 / H-A9-05 specific signs
SIGN_A: str = "AB008"
SIGN_JA: str = "AB057"
SIGN_JE: str = "AB046"
SIGN_JO: str = "AB036"
J_SERIES_SIGNS: frozenset[str] = frozenset({SIGN_JA, SIGN_JE, SIGN_JO})

# H-A9-06 libation formula L0 stem signatures (slot number -> tuple of valid contiguous tuples)
LIBATION_SLOTS: dict[int, tuple[tuple[str, ...], ...]] = {
    1: (("AB028", "A301"),),
    3: (("AB031", "AB031", "AB060"),),
    4: (
        ("AB010", "AB006", "AB077", "AB006"),
        ("AB010", "AB006", "AB026", "AB077", "AB006"),
    ),
    5: (("AB028", "AB039", "AB006"),),
    6: (("AB041", "AB026"),),
}
SLOT_PREFIX_ATA: tuple[str, ...] = ("AB008", "AB059")
SLOT_PREFIX_TANA: tuple[str, ...] = ("AB059", "AB006")
SLOT_SUFFIX_WAJA: tuple[str, ...] = ("AB054", "AB057")

# H-A9-08 sign class matchers
_RE_A3XX = re.compile(r"^A3\d\d$")
_RE_AB = re.compile(r"^AB\d+$")
_RE_A5_A6XX = re.compile(r"^A[56]\d\d$")
_RE_A8XX = re.compile(r"^A8\d\d$")


def is_a3xx(sid: str | None) -> bool:
    return bool(sid) and bool(_RE_A3XX.match(sid))


def is_ab(sid: str | None) -> bool:
    return bool(sid) and bool(_RE_AB.match(sid))


def is_a5_a6xx(sid: str | None) -> bool:
    return bool(sid) and bool(_RE_A5_A6XX.match(sid))


def is_a8xx(sid: str | None) -> bool:
    return bool(sid) and bool(_RE_A8XX.match(sid))


def is_sigla_aaz(sid: str | None) -> bool:
    return bool(sid) and sid.startswith("SigLA:AAZ")


def linear_b_word_to_ab(word: tuple[str, ...]) -> tuple[str, ...]:
    """Map a NeuroDecipher Linear B word of L1 syllable names to canonical AB IDs.

    Valueless signs like '*18' are mapped to 'AB018' (not in CORE_60_SIGNS).
    """
    out: list[str] = []
    for tok in word:
        up = tok.upper()
        if up in LB_VALUE_TO_AB:
            out.append(LB_VALUE_TO_AB[up])
        elif up.startswith("*") and up[1:].isdigit():
            out.append(f"AB{int(up[1:]):03d}")
        else:
            out.append(up)
    return tuple(out)
