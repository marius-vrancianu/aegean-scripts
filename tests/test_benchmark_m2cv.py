"""Method M2CV (Dolgopolsky consonants + 5 vowels) and Japanese verb lexicons (A5.17).

Expected conversions checked by hand against the class tables in `m2cv.py` and `lexicons.py`.
"""
import random

import pytest

from aegean.benchmark import lexicons, nulls
from aegean.benchmark.interface import DOF_ITEMS, Lexicon, normalise
from aegean.benchmark.m2 import SIGN_DOLGO, levenshtein
from aegean.benchmark.m2cv import CV_CLASSES, M2CV, M2CVRules, SIGN_CV, levenshtein_at_most
from aegean.corpus.layers import LB_VALUES


def test_levenshtein_at_most_matches_exact():
    rng = random.Random(20261212)
    alpha = "PTKaio"
    for _ in range(1000):
        a = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 9)))
        b = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 9)))
        d = levenshtein(a, b)
        for k in (0, 1, 2, 3):
            assert levenshtein_at_most(a, b, k) == (d <= k), (a, b, k, d)


def test_every_unicode_linear_b_value_has_a_cv_class():
    assert set(LB_VALUES.values()) <= set(SIGN_CV)
    assert set(SIGN_CV) == set(SIGN_DOLGO)
    for val in SIGN_CV.values():
        assert set(val) <= set(CV_CLASSES)


@pytest.mark.parametrize("group, want", [
    ("KU-RO", "KuRo"),
    ("DA-RE", "TaRe"),
    ("QE-TO", "KeTo"),
    ("ZA-KA", "SaKa"),
    ("A-TA-NA", "aTaNa"),
    ("A2-KA", "HaKa"),
    ("DWE-NWA-PTE", "TWeNWaPTe"),
    ("TA2-RA2-RO2-RA3", "TJaRJaRJoRai"),
    ("PU2-A3-AU", "Puaiau"),
])
def test_skeleton(group, want):
    assert M2CV().skeleton(normalise(group)) == want


def test_eligibility():
    m = M2CV()
    assert m.eligible(normalise("KU-RO"))
    assert m.eligible(normalise("A-KA"))                # length 3 CV ("aKa")
    assert not m.eligible(normalise("*301-NA"))         # no Linear B value
    assert not m.eligible(normalise("A-I"))             # length 2 CV (< min_skeleton 3)
    assert not m.eligible(normalise("KA"))              # one sign (< min_group 2)


def test_threshold_quarter():
    m = M2CV()  # max_distance = 0.25
    lex = m.prepare(Lexicon("x", frozenset({"KuRo", "aTa", "TaPeRuKa"})))
    assert m.hits([normalise("KU-RO")], lex) == [True]                     # exact KuRo (0/4)
    assert m.hits([normalise("KU-RA")], lex) == [True]                     # KuRa vs KuRo (1/4 <= 0.25)
    assert m.hits([normalise("A-KA")], lex) == [False]                     # aKa vs aTa (1/3 > 0.25)
    assert m.hits([normalise("DA-PE-RU-KA")], lex) == [True]               # exact TaPeRuKa (0/8)
    assert m.hits([normalise("DA-PI-RA-KA")], lex) == [True]               # TaPiRaKa vs TaPeRuKa (2/8 <= 0.25)
    assert m.hits([normalise("DA-PI-RA-KU")], lex) == [False]              # TaPiRaKu vs TaPeRuKa (3/8 > 0.25)
    assert m.match(normalise("KU-RA"), lex).form == "KuRo"


@pytest.mark.parametrize("theta", [0.0, 0.20, 0.25, 1 / 3])
def test_hits_exact_equivalence_to_match(theta):
    """SymSpell deletion index + long-query fallback in hits() must match brute-force match() on every case."""
    rng = random.Random(20261212)
    signs = sorted(SIGN_CV)
    groups = [
        tuple(rng.choice(signs) for _ in range(n))
        for n in (2, 3, 4, 5, 6, 7)
        for _ in range(15)
    ]
    groups.append(("*301", "NA"))
    alphabet = "PTSKMNRWJHaeiou"
    forms = frozenset(
        "".join(rng.choice(alphabet) for _ in range(rng.choice((3, 4, 5, 6, 7, 8, 9, 10))))
        for _ in range(120)
    )
    # Also inject exact and near-exact perturbations of real queries to ensure hits happen at all lengths.
    m = M2CV(M2CVRules(max_distance=theta))
    extras = set()
    for g in groups[:20]:
        sk = m.skeleton(g)
        if sk and len(sk) >= 3:
            extras.add(sk)
            extras.add(sk[:-1] + ("a" if sk[-1] != "a" else "e"))
            if len(sk) >= 6:
                extras.add("P" + sk[1:-1] + "o")
    prepared = m.prepare(Lexicon("syn", forms | frozenset(extras)))
    got = m.hits(groups, prepared)
    want = [m.match(g, prepared) is not None for g in groups]
    assert got == want


def test_null_compatibility_and_degrees_of_freedom():
    m = M2CV()
    real = Lexicon("r", frozenset({
        "KuRo", "KuRa", "TaPe", "TaPa", "PaSa", "PaSi",
        "TaPeRu", "TaPaRu", "KaTaPa", "KaTaPe", "MiRu", "MiRa",
    }))
    assert m.prepare(real) == real.forms
    fake_s = nulls.stratified_matched_lexicon(real, m, random.Random(7))
    fake_p = nulls.positional_bigram_matched_lexicon(real, m, random.Random(7))
    assert sorted(map(len, fake_s.forms)) == sorted(map(len, real.forms))
    assert sorted(map(len, fake_p.forms)) == sorted(map(len, real.forms))
    dof = m.degrees_of_freedom()
    assert set(DOF_ITEMS) <= set(dof)
    assert dof["edit_distance"]["max_normalised"] == 0.25
    assert dof["affix_menus"] == {"prefixes": 0, "suffixes": 0}


@pytest.mark.parametrize("kana, m1, dolgo, cv", [
    ("たべる", "TPR", "TPR", "TaPeRu"),          # regular CV
    ("あるく", "RK", "RK", "aRuKu"),              # vowel-initial
    ("ふむ", "PM", "PM", "PuMu"),                 # ふ -> P/Pu
    ("まつ", "MS", "MK", "MaKu"),                 # つ affricate: S in M1, K in Dolgo/CV
    ("ちる", "SR", "KR", "KiRu"),                 # ち affricate: S in M1, K in Dolgo/CV
    ("だす", "DS", "TS", "TaSu"),                 # だ: D in M1, T in Dolgo/CV
    ("くっつく", "KSK", "KKK", "KuKuKu"),         # っ dropped
    ("よむ", "JM", "JM", "JoMu"),                 # よ -> J/Jo
    ("しぬ", "SN", "SN", "SiNu"),
    ("しゃがむ", "SKM", "SKM", "SaKaMu"),         # sibilant yōon: no J glide
    ("ちゃく", "SK", "KK", "KaKu"),               # affricate yōon: no J glide
    ("きゃく", "KJK", "KJK", "KJaKu"),            # palatal yōon: C + J + V
    ("とぶ", "TP", "TP", "ToPu"),
    ("かんじる", "KNSR", "KNSR", "KaNSiRu"),      # ん -> N (no vowel)
])
def test_japanese_form_conversions(kana, m1, dolgo, cv):
    assert lexicons.japanese_form(kana, mode="m1") == m1
    assert lexicons.japanese_form(kana, mode="dolgo") == dolgo
    assert lexicons.japanese_form(kana, mode="cv") == cv


@pytest.mark.parametrize("word, want", [
    ("אָבַד", "HaPaT"),        # qamats + patah
    ("בּוּז", "PuS"),          # shuruq (ו + dagesh -> u)
    ("בּוֹא", "PoH"),          # holam male (ו + holam -> o)
    ("צִוָּה", "SiWaH"),       # consonantal vav with dagesh + qamats -> Wa
    ("אַבְרֵךְ", "HaPReK"),    # sheva dropped, tsere -> e
])
def test_hebrew_cv_form_conversions(word, want):
    assert lexicons.hebrew_cv_form(word) == want


@pytest.mark.parametrize("verb, want", [
    ("gelmek", "KeR"),
    ("çekmek", "KeK"),
    ("vermek", "WeR"),
    ("öğrenmek", "oReN"),     # ğ dropped, ö -> o
    ("konuşmak", "KoNuS"),
])
def test_turkish_cv_form_conversions(verb, want):
    assert lexicons.turkish_cv_form(verb) == want


@pytest.mark.parametrize("phones, want", [
    (["W", "AO", "K"], "WoK"),
    (["T", "EY", "K"], "TeiK"),
    (["JH", "AH", "JH"], "KaK"),
    (["T", "ER", "N"], "TeRN"),
    (["F", "AY", "N", "D"], "PaiNT"),
])
def test_english_cv_conversions(phones, want):
    assert lexicons.english_skeleton(phones, lexicons.ENGLISH_CV) == want


needs_all = pytest.mark.skipif(
    not (lexicons.HEBREW_XML.exists() and lexicons.CMUDICT.exists() and lexicons.WORDNET_ZIP.exists()
         and lexicons.ZEMBEREK_DICT.exists() and lexicons.TR_FREQ.exists() and lexicons.JMDICT_ZIP.exists()),
    reason="lexicon sources not fetched",
)


@needs_all
def test_japanese_and_cv_lexicons_load():
    jp_m1 = lexicons.REGISTRY["japanese-verbs"]()
    jp_m2 = lexicons.REGISTRY["japanese-verbs-dolgo"]()
    assert len(jp_m1) == 502 and len(jp_m2) == 502
    assert "D" not in "".join(jp_m2.forms)

    h_cv = lexicons.REGISTRY["hebrew-strong-verbs-cv"]()
    e_cv = lexicons.REGISTRY["english-verbs-cv"]()
    t_cv = lexicons.REGISTRY["turkish-verbs-cv"]()
    j_cv = lexicons.REGISTRY["japanese-verbs-cv"]()
    assert len(h_cv) > 400
    assert (len(e_cv), len(t_cv), len(j_cv)) == (502, 502, 502)
    for lex in (h_cv, e_cv, t_cv, j_cv):
        assert all(3 <= len(f) <= 8 for f in lex.forms)
        assert set("".join(lex.forms)) <= set(CV_CLASSES)
