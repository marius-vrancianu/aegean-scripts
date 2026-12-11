"""Unit tests for the A9.2 claims-audit package (aegean.audit).

All statistical engines are verified on synthetic fixtures (zero Linear A
corpus queries inside unit tests) against naive reference implementations,
exact enumerations, and seed-reproducibility checks.
"""
from __future__ import annotations

import itertools
import math
import random

import pytest

from aegean.audit.claims import (
    _dedup_rate_perm_test,
    _fast_internal_glide_p_upper,
    _slot1_prefix_suffix_table,
    _test_ja_vs_a_dedup,
    _test_register_length_dedup,
    extract_glide_pool,
    match_slots_in_group,
    eval_cross_script_glide,
    eval_internal_glide_rate,
    eval_ja_vs_a_register,
    eval_o_series_weakness,
    eval_register_word_length,
    eval_site_restriction,
    eval_slot_order_sequences,
    eval_vowel_initial_words,
)
from aegean.audit.constants import (
    BATCH_IDS,
    CORE_60_BY_VOWEL,
    CORE_60_SIGNS,
    CORE_AIU_SIGNS,
    CORE_I_SIGNS,
    CORE_O_SIGNS,
    SIGN_A,
    SIGN_JA,
    V_ALL,
    is_a3xx,
    is_a5_a6xx,
    is_a8xx,
    is_ab,
    is_sigla_aaz,
    linear_b_word_to_ab,
)
from aegean.audit.extract import group_document_instances
from aegean.audit.run import check_registered_batch, decide_verdict, evaluate_batch
from aegean.audit.stats import bh_adjust, exact_slot_order_pvalue, poisson_binomial_upper_p
from aegean.benchmark.batch import bh_adjust as bench_bh_adjust


# ---- constants & sign classes ------------------------------------------------

def test_core_60_sign_sets_and_class_matchers():
    assert len(CORE_60_SIGNS) == 60
    assert {v: len(s) for v, s in CORE_60_BY_VOWEL.items()} == {
        "a": 13, "e": 13, "i": 11, "o": 13, "u": 10,
    }
    assert V_ALL.issubset(CORE_60_SIGNS)
    assert linear_b_word_to_ab(("JA", "SA", "SA", "RA", "ME")) == (
        "AB057", "AB031", "AB031", "AB060", "AB013",
    )
    assert is_a3xx("A301") and is_a3xx("A371") and not is_a3xx("AB008") and not is_a3xx("A400")
    assert is_ab("AB008") and is_ab("AB131") and not is_ab("A301")
    assert is_a5_a6xx("A501") and is_a5_a6xx("A600") and is_a5_a6xx("A664") and not is_a5_a6xx("A701")
    assert is_a8xx("A805") and not is_a8xx("A605")
    assert is_sigla_aaz("SigLA:AAZ1000") and not is_sigla_aaz("SigLA:ABS1")


# ---- statistical utilities ---------------------------------------------------

def test_bh_adjust_matches_benchmark_implementation():
    pvals = [0.001, 0.04, 0.015, 1.0, 0.002, 0.25, 0.03, 0.50]
    assert bh_adjust(pvals) == pytest.approx(bench_bh_adjust(pvals))
    # Fixed m=8: guarding one test at p=1.0 keeps rank-1 threshold at 0.05/8 = 0.00625
    adj = bh_adjust([0.006, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0])
    assert adj[0] == pytest.approx(0.006 * 8)
    assert adj[0] <= 0.05
    adj_fail = bh_adjust([0.007, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0])
    assert adj_fail[0] > 0.05


def test_poisson_binomial_matches_brute_force():
    probs = [0.2, 0.5, 0.25, 0.3333333, 0.75, 0.1]
    for obs in range(len(probs) + 2):
        exact_bf = 0.0
        for bits in itertools.product((0, 1), repeat=len(probs)):
            if sum(bits) >= obs:
                p = 1.0
                for b, pr in zip(bits, probs):
                    p *= pr if b else (1.0 - pr)
                exact_bf += p
        assert poisson_binomial_upper_p(probs, obs) == pytest.approx(exact_bf, abs=1e-12)


def test_exact_slot_order_dp_matches_brute_force():
    ks = [2, 3, 4]  # |Omega| = 2 * 6 * 24 = 288
    dist_bf: dict[int, int] = {}
    all_perms = [list(itertools.permutations(range(k))) for k in ks]
    for combo in itertools.product(*all_perms):
        conc = sum(
            1 for perm in combo for i in range(len(perm)) for j in range(i + 1, len(perm)) if perm[i] < perm[j]
        )
        dist_bf[conc] = dist_bf.get(conc, 0) + 1
    total_bf = sum(dist_bf.values())
    assert total_bf == 288
    for obs in range(12):
        ext_bf = sum(m for c, m in dist_bf.items() if c >= obs)
        ext_dp, total_dp, p_dp = exact_slot_order_pvalue(ks, obs)
        assert total_dp == total_bf
        assert ext_dp == ext_bf
        assert p_dp == pytest.approx(ext_bf / total_bf)


# ---- H-A9-01 -----------------------------------------------------------------

def test_h_a9_01_vowel_initial_signal_and_exact_consistency():
    # Strong word-initial pure-vowel signal
    words = [("AB008", "AB031", "AB060")] * 20 + [("AB028", "AB077", "AB006", "AB059")] * 15
    r1 = eval_vowel_initial_words(words, V_ALL, seed=42, n_perm=2000)
    r2 = eval_vowel_initial_words(words, V_ALL, seed=42, n_perm=2000)
    assert r1 == r2  # deterministic
    assert r1["obs_rate"] == pytest.approx(1.0)
    expected_rate = (20 / 3 + 15 / 4) / 35
    assert r1["expected_rate"] == pytest.approx(expected_rate)
    assert r1["T"] == pytest.approx(1.0 - expected_rate)
    assert r1["p"] == pytest.approx(1 / 2001)
    assert r1["p_exact"] < 1e-10

    # Mixed synthetic words: MC p approximates exact Poisson-binomial p
    mixed = [
        ("AB008", "AB031", "AB060"),
        ("AB031", "AB008", "AB060"),
        ("AB028", "AB008", "AB077", "AB006"),
        ("AB077", "AB060", "AB028"),
        ("AB010", "AB031"),
        ("AB031", "AB010"),
    ] * 4
    rm = eval_vowel_initial_words(mixed, V_ALL, seed=99, n_perm=5000)
    assert abs(rm["p"] - rm["p_exact"]) < 0.03


# ---- H-A9-02 -----------------------------------------------------------------

def test_h_a9_02_bitmask_matches_naive_set_deduplication():
    doc_groups = [
        (True, [("AB031", "AB060"), ("AB031", "AB060"), ("AB008", "AB077")]),
        (True, [("AB031", "AB060"), ("AB059", "AB006")]),
        (True, [("AB077", "AB006"), ("AB060", "AB031")]),
        (False, [("AB008", "AB031"), ("AB028", "AB060"), ("AB008", "AB031")]),
        (False, [("AB010", "AB006"), ("AB038", "AB059")]),
        (False, [("AB061", "AB077"), ("AB008", "AB031")]),
    ]
    res = _dedup_rate_perm_test(doc_groups, V_ALL, seed=123, n_perm=500)
    # Naive check
    ht_types = {g for f, grps in doc_groups if f for g in grps}
    nh_types = {g for f, grps in doc_groups if not f for g in grps}
    r_ht_naive = sum(1 for g in ht_types if g[0] in V_ALL) / len(ht_types)
    r_nh_naive = sum(1 for g in nh_types if g[0] in V_ALL) / len(nh_types)
    assert res["n_types_ht"] == len(ht_types)
    assert res["n_types_non_ht"] == len(nh_types)
    assert res["r_ht"] == pytest.approx(r_ht_naive)
    assert res["r_non_ht"] == pytest.approx(r_nh_naive)
    assert res["T"] == pytest.approx(r_nh_naive - r_ht_naive)
    assert res["T"] > 0.5


# ---- H-A9-03 -----------------------------------------------------------------

def test_h_a9_03_o_series_weakness_signal_and_null():
    counts_deficit = {s: (50 if s in CORE_AIU_SIGNS else (20 if s not in CORE_O_SIGNS else 0)) for s in CORE_60_SIGNS}
    res = eval_o_series_weakness(counts_deficit, seed=7, n_perm=1000)
    assert res["mean_aiu"] == pytest.approx(50.0)
    assert res["mean_o"] == pytest.approx(0.0)
    assert res["T"] == pytest.approx(50.0)
    assert res["p"] == pytest.approx(1 / 1001)

    counts_flat = {s: 10 for s in CORE_60_SIGNS}
    res_flat = eval_o_series_weakness(counts_flat, seed=7, n_perm=500)
    assert res_flat["T"] == pytest.approx(0.0)
    assert res_flat["p"] == pytest.approx(1.0)


# ---- H-A9-04 (R1 unbiasedness check) -----------------------------------------

def test_h_a9_04_conditional_rate_unbiased_on_iid_words():
    # Generate i.i.d. 3-sign words with 1 JA placed uniformly at random and other signs
    # drawn i.i.d. with P(I)=0.25, P(other_core)=0.75 (zero glide preference).
    rng = random.Random(2026)
    i_sign = "AB028"
    c_sign = "AB031"
    ja = SIGN_JA
    words = []
    for _ in range(1000):
        w = [ja] + [i_sign if rng.random() < 0.25 else c_sign for _ in range(2)]
        rng.shuffle(w)
        words.append(tuple(w))
    pool, _, _ = extract_glide_pool(words, frozenset({ja}))
    res = eval_internal_glide_rate(pool, frozenset({ja}), seed=2026, n_perm=1000)
    # Conditional rate r_cond must have null_mean near 0.25 (unbiased!) and non-extreme p
    assert abs(res["null_mean"] - 0.25) < 0.03
    assert abs(res["r_cond"] - res["null_mean"]) < 0.05
    assert res["p_upper"] > 0.05


def test_h_a9_04_glide_detection_cross_script_and_fast_equivalence():
    # Linear B-like words: JA almost always follows an -i sign
    lb_words = [("AB028", SIGN_JA, "AB031")] * 25 + [("AB031", "AB041", SIGN_JA)] * 15 + [("AB031", SIGN_JA, "AB028")] * 5
    # Linear A-like words: JA rarely follows an -i sign
    la_words = [("AB031", SIGN_JA, "AB060")] * 20 + [("AB059", SIGN_JA, "AB006")] * 10 + [("AB028", SIGN_JA, "AB031")] * 5

    lb_pool, lb_pairs, _ = extract_glide_pool(lb_words)
    la_pool, la_pairs, _ = extract_glide_pool(la_words)

    lb_int = eval_internal_glide_rate(lb_pool, frozenset({SIGN_JA}), seed=11, n_perm=2000)
    assert lb_int["r_cond"] == pytest.approx(40 / 45)
    assert lb_int["p_upper"] < 0.001

    cross = eval_cross_script_glide(la_pairs, lb_pairs, seed=11, n_perm=2000)
    assert cross["T"] == pytest.approx(40 / 45 - 5 / 35)
    assert cross["p"] < 0.001

    # Fast equivalent vs literal shuffle on a mixed pool (including a multi-JA word)
    mixed_pool = lb_pool[:10] + [("AB028", SIGN_JA, "AB031", SIGN_JA)] * 3 + la_pool[:10]
    slow = eval_internal_glide_rate(mixed_pool, frozenset({SIGN_JA}), seed=55, n_perm=3000)
    fast_p = _fast_internal_glide_p_upper(mixed_pool, frozenset({SIGN_JA}), random.Random(55), 3000)
    assert abs(slow["p_upper"] - fast_p) < 0.03


# ---- H-A9-05 -----------------------------------------------------------------

def test_h_a9_05_register_and_dedup_match_naive():
    doc_recs = [
        (True, [(SIGN_JA, "AB031", "AB060"), (SIGN_JA, "AB031", "AB060")]),
        (True, [(SIGN_JA, "AB059", "AB028"), (SIGN_A, "AB059", "AB028")]),
        (True, [(SIGN_JA, "AB007", "AB067")]),
        (False, [(SIGN_A, "AB031", "AB060"), (SIGN_A, "AB077", "AB006")]),
        (False, [(SIGN_A, "AB060", "AB031"), (SIGN_A, "AB059", "AB006")]),
        (False, []),  # empty doc still participates in register permutation
    ]
    res = eval_ja_vs_a_register(doc_recs, seed=17, n_perm=500)
    assert res["s_non_admin"] == pytest.approx(4 / 5)
    assert res["s_admin"] == pytest.approx(0.0)
    assert res["T"] == pytest.approx(0.8)

    ded = _test_ja_vs_a_dedup(doc_recs, seed=17, n_perm=500)
    # Non-admin distinct: 3 JA types, 1 A type -> 0.75; admin distinct: 0 JA, 4 A -> 0.0
    assert ded["non_admin_ja_types"] == 3
    assert ded["non_admin_a_types"] == 1
    assert ded["admin_ja_types"] == 0
    assert ded["admin_a_types"] == 4
    assert ded["T"] == pytest.approx(0.75)


# ---- H-A9-06 -----------------------------------------------------------------

def test_h_a9_06_slot_matching_prefix_suffix_and_exact_vs_mc():
    # Two slots inside one undivided sign-group + 5-sign Slot 4 variant
    undivided = ("AB008", "AB059", "AB028", "A301", "AB054", "AB057", "AB031", "AB031", "AB060")
    assert match_slots_in_group(undivided) == [(2, 1), (6, 3)]
    slot4_long = ("AB010", "AB006", "AB026", "AB077", "AB006", "AB037")
    assert match_slots_in_group(slot4_long) == [(0, 4)]
    slot4_short = ("AB010", "AB006", "AB077", "AB006", "AB041")
    assert match_slots_in_group(slot4_short) == [(0, 4)]

    # Prefix-suffix table
    s1_groups = [
        ("AB008", "AB059", "AB028", "A301", "AB054", "AB057"),  # a_ta_with_wa_ja
        ("AB059", "AB006", "AB028", "A301", "AB010", "AB037"),  # ta_na_without_wa_ja
        ("AB057", "AB059", "AB028", "A301", "AB010", "AB057"),  # other_without_wa_ja
    ]
    tbl = _slot1_prefix_suffix_table(s1_groups)
    assert tbl["a_ta_with_wa_ja"] == 1
    assert tbl["ta_na_without_wa_ja"] == 1
    assert tbl["other_without_wa_ja"] == 1

    # Exact mode (omega <= 1e6)
    seqs = [[1, 3, 4], [1, 3, 5, 6], [1, 4, 5], [3, 4, 6]]  # omega = 6*24*6*6 = 5184
    res_ex = eval_slot_order_sequences(seqs, seed=6, n_perm=1000)
    assert res_ex["method"] == "exact"
    assert res_ex["C"] == pytest.approx(1.0)
    assert res_ex["omega"] == 5184
    assert res_ex["p"] == pytest.approx(1 / 5184)

    # Monte Carlo mode (omega > exact_limit)
    res_mc = eval_slot_order_sequences(seqs, seed=6, n_perm=1000, exact_limit=100)
    assert res_mc["method"] == "monte_carlo"
    assert res_mc["p_exact_dp"] == pytest.approx(1 / 5184)


# ---- H-A9-07 -----------------------------------------------------------------

def test_h_a9_07_length_and_dedup_bitmask_match_naive():
    doc_words = [
        (True, [("A", "B", "C", "D", "E"), ("A", "B", "C", "D", "E"), ("A", "B", "C", "D")]),
        (True, [("X", "Y", "Z", "W", "V", "U")]),
        (False, [("A", "B"), ("C", "D"), ("A", "B")]),
        (False, [("E", "F", "G"), ("H", "I")]),
    ]
    lens = [(f, [len(w) for w in ws]) for f, ws in doc_words]
    res = eval_register_word_length(lens, seed=21, n_perm=500)
    assert res["mean_non_admin"] == pytest.approx((5 + 5 + 4 + 6) / 4)
    assert res["mean_admin"] == pytest.approx((2 + 2 + 2 + 3 + 2) / 5)

    ded = _test_register_length_dedup(doc_words, seed=21, n_perm=500)
    na_u = {w for f, ws in doc_words if f for w in ws}
    ad_u = {w for f, ws in doc_words if not f for w in ws}
    assert ded["n_types_non_admin"] == len(na_u)
    assert ded["n_types_admin"] == len(ad_u)
    assert ded["mean_non_admin"] == pytest.approx(sum(len(w) for w in na_u) / len(na_u))
    assert ded["mean_admin"] == pytest.approx(sum(len(w) for w in ad_u) / len(ad_u))


# ---- H-A9-08 -----------------------------------------------------------------

def test_h_a9_08_site_restriction_matches_naive():
    # 12 docs across 4 sites (3 docs per site); signs concentrated strictly within single sites
    doc_sites = ["HT", "HT", "HT", "KH", "KH", "KH", "ZA", "ZA", "ZA", "PK", "PK", "PK"]
    sign_docs = {
        "A301": [0, 1, 2],      # 1 site (HT)
        "A302": [3, 4, 5],      # 1 site (KH)
        "A303": [6, 7],         # 1 site (ZA)
        "A304": [9, 10, 11],    # 1 site (PK)
        "A305": [0, 1],         # 1 site (HT)
        "A399": [0],            # 1 doc -> excluded from multi-doc primary test
    }
    res = eval_site_restriction(doc_sites, sign_docs, seed=88, n_perm=2000)
    assert res["n_multi_signs"] == 5
    assert res["T"] == pytest.approx(1.0)
    assert res["null_mean"] > 2.0
    assert res["p"] < 0.005


# ---- document instance grouping (bootstrap duplicate safety) -----------------

def test_group_document_instances_separates_consecutive_bootstrap_copies():
    w_a1 = {"doc_key": "HT 1", "source": "sigla", "side": "a", "source_id": "HT1a"}
    w_b1 = {"doc_key": "HT 1", "source": "sigla", "side": "b", "source_id": "HT1b"}
    w_alt = {"doc_key": "HT 1", "source": "lineara.xyz", "side": "a", "source_id": "HT1"}
    w_c1 = {"doc_key": "KH 5", "source": "sigla", "side": "a", "source_id": "KH5a"}
    # Consecutive same-source AND cross-source copies of HT 1 as produced by bootstrap/both
    ws = [w_a1, w_b1, w_a1, w_b1, w_alt, w_c1]
    inst = group_document_instances(ws)
    assert len(inst) == 4
    assert [(k, len(v)) for k, v in inst] == [("HT 1", 2), ("HT 1", 2), ("HT 1", 1), ("KH 5", 1)]


# ---- batch BH-FDR & decision rules & registration check ----------------------

def test_evaluate_batch_fixed_m_and_verdict_rules():
    mock = {
        "H-A9-01": {"layer": "L1-stated / L0-tested", "guard_ok": True, "primary": {"T": 0.25, "p": 0.0001}},
        "H-A9-02": {"layer": "L1-stated / L0-tested", "guard_ok": True, "primary": {"T": 0.15, "p": 0.002}},
        "H-A9-03": {"layer": "L1", "guard_ok": False, "guard_reason": "LB fail", "primary": {"T": 20.0, "p": 0.0001}},
        "H-A9-04": {
            "layer": "L1-stated / L0-tested", "guard_ok": True,
            "primary": {"T": 0.35, "p": 0.003},
            "companion_internal": {"p_upper": 0.60},
        },
        "H-A9-05": {"layer": "L1-stated / L0-tested", "guard_ok": True, "primary": {"T": -0.05, "p": 0.80}},
        "H-A9-06": {"layer": "L0", "guard_ok": True, "primary": {"C": 0.82, "p": 0.001}},
        "H-A9-07": {"layer": "L0", "guard_ok": True, "primary": {"T": 0.8, "p": 0.04}},
        "H-A9-08": {"layer": "L0", "guard_ok": True, "primary": {"T": 1.8, "null_mean": 2.9, "p": 0.0005}},
    }
    rows = {r["hypothesis"]: r for r in evaluate_batch(mock)}
    assert len(rows) == 8
    # Guarded H-A9-03 gets p_for_bh=1.0 and inconclusive verdict
    assert rows["H-A9-03"]["p_for_bh"] == 1.0
    assert rows["H-A9-03"]["verdict"] == "inconclusive"
    # H-A9-06 has C=0.82 in [0.75, 0.90) with p_adj <= 0.05 -> inconclusive
    assert rows["H-A9-06"]["verdict"] == "inconclusive"
    # H-A9-04 has T>0, p_adj<=0.05, p_glide_LA>0.05 -> supported
    assert rows["H-A9-04"]["verdict"] == "supported"
    # H-A9-08 lower-tail T < null_mean with p_adj <= 0.05 -> supported
    assert rows["H-A9-08"]["verdict"] == "supported"
    # H-A9-05 negative T -> not_supported
    assert rows["H-A9-05"]["verdict"] == "not_supported"
    # H-A9-04 flips to not_supported if internal p_glide_LA <= 0.05
    assert decide_verdict("H-A9-04", {**mock["H-A9-04"], "companion_internal": {"p_upper": 0.02}}, 0.01) == "not_supported"
    # H-A9-04 is inconclusive if T > 0 and p_glide_LA > 0.05 but p_adj > 0.05
    assert decide_verdict("H-A9-04", mock["H-A9-04"], 0.12) == "inconclusive"


def test_registered_batch_matches_main():
    # Verifies CLAUDE.md rule 3: H-A9-01..H-A9-08 are merged on main and unmodified
    check_registered_batch()
    assert len(BATCH_IDS) == 8


@pytest.mark.skipif(
    not __import__("aegean.benchmark.inputs", fromlist=["ND_COG"]).ND_COG.exists(),
    reason="NeuroDecipher Linear B control not fetched",
)
def test_linear_b_known_script_validations_pass():
    """CLAUDE.md Rule 4: verify H-A9-01, H-A9-03, H-A9-04 pass on NeuroDecipher Linear B."""
    from aegean.audit.claims import core_60_counts_from_words
    from aegean.audit.constants import SEEDS
    from aegean.audit.extract import linear_b_ab_words

    lb_words, _ = linear_b_ab_words()
    assert len(lb_words) == 918

    # H-A9-01: Linear B pure vowels strongly prefer word-initial position (T > 0, p < 0.001)
    r01 = eval_vowel_initial_words(lb_words, V_ALL, seed=SEEDS["H-A9-01"], n_perm=10_000)
    assert r01["T"] > 0
    assert r01["p"] < 0.001

    # H-A9-03: Linear B does NOT show o-series deficit (specificity: p > 0.05)
    r03 = eval_o_series_weakness(core_60_counts_from_words(lb_words), seed=SEEDS["H-A9-03"], n_perm=10_000)
    assert r03["p"] > 0.05

    # H-A9-04: Linear B JA strongly follows -i signs (p_upper < 0.001)
    lb_pool, _, _ = extract_glide_pool(lb_words, frozenset({SIGN_JA}))
    r04 = eval_internal_glide_rate(lb_pool, frozenset({SIGN_JA}), seed=SEEDS["H-A9-04"], n_perm=10_000)
    assert r04["p_upper"] < 0.001
