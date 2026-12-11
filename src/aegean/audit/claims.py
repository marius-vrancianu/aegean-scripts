"""Implementations of the eight pre-registered A9.2 audit tests (H-A9-01 to H-A9-08).

Each claim provides:
- Pure statistical test functions (callable on synthetic fixtures in unit tests
  and on Linear B controls where applicable), and
- Full corpus runners (`run_h_a9_01` .. `run_h_a9_08`) computing the primary
  reading result, per-source breakdowns, secondary diagnostics, Linear B
  validation (for H-A9-01, H-A9-03, H-A9-04), and A1.14 resampling intervals.
"""
from __future__ import annotations

import collections
import math
import random
from typing import Any

from aegean.audit.constants import (
    CORE_60_BY_VOWEL,
    CORE_60_SIGNS,
    CORE_60_SORTED,
    CORE_60_VOWEL,
    CORE_AIU_SIGNS,
    CORE_E_SIGNS,
    CORE_I_SIGNS,
    CORE_O_SIGNS,
    J_SERIES_SIGNS,
    LIBATION_SLOTS,
    N_PERM,
    N_RESAMPLE,
    SEEDS,
    SIGN_A,
    SIGN_JA,
    SLOT_PREFIX_ATA,
    SLOT_PREFIX_TANA,
    SLOT_SUFFIX_WAJA,
    SOURCE_ORDER,
    SOURCES,
    V_AIU,
    V_ALL,
    V_ORDER,
    VOWEL_ORDER,
    is_a3xx,
    is_a5_a6xx,
    is_a8xx,
    is_ab,
    is_sigla_aaz,
)
from aegean.audit.extract import (
    complete_multi_sign_words,
    extract_groups,
    group_document_instances,
    left_intact_multi_sign_groups,
)
from aegean.audit.stats import (
    exact_slot_order_pvalue,
    mc_pvalue_lower,
    mc_pvalue_two_sided,
    mc_pvalue_upper,
    poisson_binomial_upper_p,
)
from aegean.corpus import baseline, resample
from aegean.corpus.schema import base_id


def _split_by_source(witnesses: list[dict]) -> dict[str, list[dict]]:
    by_src: dict[str, list[dict]] = collections.defaultdict(list)
    for w in witnesses:
        by_src[w["source"]].append(w)
    return dict(by_src)


def _site_stratum(docs: dict[str, dict]):
    def site(key: str) -> str:
        return docs[key]["site"]
    site.__name__ = "site (document list)"
    return site


# =============================================================================
# H-A9-01: Pure-vowel word-initial preference
# =============================================================================

def eval_vowel_initial_words(
    words: list[tuple[str | None, ...]],
    vowel_set: frozenset[str] = V_ALL,
    *,
    seed: int = SEEDS["H-A9-01"],
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """Within-word sign-order permutation test for word-initial excess of vowel_set."""
    eligible = [w for w in words if len(w) >= 2]
    n_v = 0
    init_obs = 0
    expected_init = 0.0
    active: list[tuple[tuple[str | None, ...], int]] = []
    probs: list[float] = []
    per_sign_total: collections.Counter[str] = collections.Counter()
    per_sign_init: collections.Counter[str] = collections.Counter()

    for w in eligible:
        L = len(w)
        v_w = 0
        for idx, tok in enumerate(w):
            if tok in vowel_set:
                v_w += 1
                per_sign_total[tok] += 1  # type: ignore[index]
                if idx == 0:
                    init_obs += 1
                    per_sign_init[tok] += 1  # type: ignore[index]
        if v_w > 0:
            n_v += v_w
            p_w = v_w / L
            expected_init += p_w
            active.append((w, L))
            probs.append(p_w)

    if n_v == 0:
        return {
            "n_words": len(eligible),
            "n_words_with_vowel": 0,
            "n_v": 0,
            "init_obs": 0,
            "obs_rate": math.nan,
            "expected_rate": math.nan,
            "T": math.nan,
            "p": math.nan,
            "p_exact": math.nan,
            "null_mean": math.nan,
            "per_sign": {},
        }

    obs_rate = init_obs / n_v
    exp_rate = expected_init / n_v
    T_obs = obs_rate - exp_rate

    rng = random.Random(seed)
    extreme = 0
    null_init_sum = 0
    for _ in range(n_perm):
        init_null = 0
        for w, L in active:
            if w[rng.randrange(L)] in vowel_set:
                init_null += 1
        null_init_sum += init_null
        if init_null >= init_obs:
            extreme += 1

    p_mc = (1 + extreme) / (n_perm + 1)
    p_exact = poisson_binomial_upper_p(probs, init_obs)
    null_mean_T = (null_init_sum / n_perm - expected_init) / n_v

    per_sign = {}
    for sid in V_ORDER:
        if sid in vowel_set:
            tot = per_sign_total[sid]
            ini = per_sign_init[sid]
            per_sign[sid] = {
                "initial": ini,
                "total": tot,
                "rate": ini / tot if tot else math.nan,
            }

    return {
        "n_words": len(eligible),
        "n_words_with_vowel": len(active),
        "n_v": n_v,
        "init_obs": init_obs,
        "obs_rate": obs_rate,
        "expected_rate": exp_rate,
        "T": T_obs,
        "p": p_mc,
        "p_exact": p_exact,
        "null_mean": null_mean_T,
        "n_perm": n_perm,
        "seed": seed,
        "per_sign": per_sign,
    }


def _vowel_initial_scalar_and_exact_p(ws: list[dict], vowel_set: frozenset[str] = V_ALL) -> dict[str, float]:
    words = complete_multi_sign_words(ws)
    n_v = 0
    init_obs = 0
    expected_init = 0.0
    probs: list[float] = []
    for w in words:
        L = len(w)
        v_w = sum(1 for tok in w if tok in vowel_set)
        if v_w > 0:
            n_v += v_w
            if w[0] in vowel_set:
                init_obs += 1
            p_w = v_w / L
            expected_init += p_w
            probs.append(p_w)
    if n_v == 0:
        return {"T": math.nan, "p_exact": math.nan, "n_v": 0.0}
    T = (init_obs - expected_init) / n_v
    p_exact = poisson_binomial_upper_p(probs, init_obs)
    return {"T": T, "p_exact": p_exact, "n_v": float(n_v)}


def run_h_a9_01(
    witnesses: list[dict],
    docs: dict[str, dict],
    lb_words: list[tuple[str, ...]],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-01"],
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    # Rule 4: Linear B validation
    lb_res = eval_vowel_initial_words(lb_words, V_ALL, seed=seed, n_perm=n_perm)
    lb_passed = (not math.isnan(lb_res["T"])) and lb_res["T"] > 0 and lb_res["p"] < 0.001

    # Primary reading
    prim_words = complete_multi_sign_words(primary_ws)
    primary = eval_vowel_initial_words(prim_words, V_ALL, seed=seed, n_perm=n_perm)

    # Secondary diagnostics
    sec_aiu = eval_vowel_initial_words(prim_words, V_AIU, seed=seed, n_perm=n_perm)
    left_intact_words = [g.tokens for g in left_intact_multi_sign_groups(primary_ws)]
    sec_left_intact = eval_vowel_initial_words(left_intact_words, V_ALL, seed=seed, n_perm=n_perm)

    # Per-source
    per_source = {}
    for src in SOURCES:
        if src in by_src:
            per_source[src] = eval_vowel_initial_words(
                complete_multi_sign_words(by_src[src]), V_ALL, seed=seed, n_perm=n_perm
            )

    # A1.14 resampling (capture draw-level sign flips and exact p > 0.05 rates)
    draw_log: list[dict[str, float]] = []

    def _stat(ws: list[dict]) -> dict[str, float]:
        r = _vowel_initial_scalar_and_exact_p(ws, V_ALL)
        draw_log.append(r)
        return r

    resamp = resample.run(
        _stat, corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs)
    )
    # draw_log order: [estimate] + reading[n] + bootstrap[n] + both[n]
    slices = {
        "reading": draw_log[1 : 1 + n_resample],
        "bootstrap": draw_log[1 + n_resample : 1 + 2 * n_resample],
        "both": draw_log[1 + 2 * n_resample : 1 + 3 * n_resample],
    }
    robustness = {}
    for mode, rows in slices.items():
        valid = [r for r in rows if not math.isnan(r["T"])]
        n_val = len(valid)
        robustness[mode] = {
            "n_valid": n_val,
            "frac_nonpositive_T": sum(1 for r in valid if r["T"] <= 0) / n_val if n_val else math.nan,
            "frac_p_gt_005": sum(1 for r in valid if r["p_exact"] > 0.05) / n_val if n_val else math.nan,
        }

    guard_ok = lb_passed and primary["n_v"] >= 20
    guard_reason = None
    if not lb_passed:
        guard_reason = "Linear B validation failed"
    elif primary["n_v"] < 20:
        guard_reason = f"insufficient N_V ({primary['n_v']} < 20)"

    return {
        "hypothesis": "H-A9-01",
        "layer": "L1-stated / L0-tested",
        "seed": seed,
        "n_perm": n_perm,
        "linear_b_validation": {**lb_res, "passed": lb_passed, "criterion": "T > 0 and p < 0.001"},
        "guard_ok": guard_ok,
        "guard_reason": guard_reason,
        "primary": primary,
        "secondary": {
            "v_aiu": sec_aiu,
            "left_intact_all": sec_left_intact,
        },
        "per_source": per_source,
        "resampling": resamp,
        "resampling_robustness": robustness,
    }


# =============================================================================
# H-A9-02: Haghia Triada vs non-HT administrative initial-vowel deficit
# =============================================================================

def _dedup_rate_perm_test(
    doc_groups: list[tuple[bool, list[tuple[str | None, ...]]]],
    vowel_set: frozenset[str],
    *,
    seed: int,
    n_perm: int,
) -> dict[str, Any]:
    """Document-level binary-label permutation test for deduplicated initial-vowel rate difference.

    `doc_groups` is a list of `(is_target_low, [sign_group_tuples])`, where
    `is_target_low == True` is `HT` and `False` is `non-HT`, testing
    `T = r_non_HT - r_HT` (one-sided upper).
    """
    n_docs = len(doc_groups)
    n_low = sum(1 for flag, _ in doc_groups if flag)
    n_high = n_docs - n_low
    if n_low == 0 or n_high == 0:
        return {
            "n_docs_ht": n_low, "n_docs_non_ht": n_high,
            "n_types_ht": 0, "n_types_non_ht": 0,
            "r_ht": math.nan, "r_non_ht": math.nan, "T": math.nan,
            "p": math.nan, "null_mean": math.nan,
        }

    # Map every unique sign-group tuple to an integer bit position
    vocab: dict[tuple[str | None, ...], int] = {}
    doc_all_masks: list[int] = []
    doc_v_masks: list[int] = []
    for _, grps in doc_groups:
        m_all = 0
        m_v = 0
        for g in grps:
            idx = vocab.get(g)
            if idx is None:
                idx = len(vocab)
                vocab[g] = idx
            bit = 1 << idx
            m_all |= bit
            if g[0] in vowel_set:
                m_v |= bit
        doc_all_masks.append(m_all)
        doc_v_masks.append(m_v)

    def _eval_mask_partition(ht_indices: list[int], non_ht_indices: list[int]) -> tuple[int, int, int, int, float]:
        ht_all = ht_v = nh_all = nh_v = 0
        for i in ht_indices:
            ht_all |= doc_all_masks[i]
            ht_v |= doc_v_masks[i]
        for i in non_ht_indices:
            nh_all |= doc_all_masks[i]
            nh_v |= doc_v_masks[i]
        c_ht_all = ht_all.bit_count()
        c_ht_v = ht_v.bit_count()
        c_nh_all = nh_all.bit_count()
        c_nh_v = nh_v.bit_count()
        t_val = (c_nh_v / c_nh_all) - (c_ht_v / c_ht_all)
        return c_ht_v, c_ht_all, c_nh_v, c_nh_all, t_val

    ht_idx = [i for i, (flag, _) in enumerate(doc_groups) if flag]
    nh_idx = [i for i, (flag, _) in enumerate(doc_groups) if not flag]
    ht_v_obs, ht_all_obs, nh_v_obs, nh_all_obs, T_obs = _eval_mask_partition(ht_idx, nh_idx)

    rng = random.Random(seed)
    order = list(range(n_docs))
    nulls: list[float] = []
    for _ in range(n_perm):
        rng.shuffle(order)
        _, _, _, _, t_null = _eval_mask_partition(order[:n_low], order[n_low:])
        nulls.append(t_null)

    return {
        "n_docs_ht": n_low,
        "n_docs_non_ht": n_high,
        "n_types_ht": ht_all_obs,
        "n_types_ht_v": ht_v_obs,
        "n_types_non_ht": nh_all_obs,
        "n_types_non_ht_v": nh_v_obs,
        "r_ht": ht_v_obs / ht_all_obs,
        "r_non_ht": nh_v_obs / nh_all_obs,
        "T": T_obs,
        "p": mc_pvalue_upper(T_obs, nulls),
        "null_mean": sum(nulls) / len(nulls),
        "n_perm": n_perm,
        "seed": seed,
    }


def _token_rate_perm_test(
    doc_counts: list[tuple[bool, int, int]],
    *,
    seed: int,
    n_perm: int,
) -> dict[str, Any]:
    """Document-level binary permutation test for pooled rate difference (False - True)."""
    n_docs = len(doc_counts)
    n_low = sum(1 for flag, _, _ in doc_counts if flag)
    n_high = n_docs - n_low
    if n_low == 0 or n_high == 0:
        return {"T": math.nan, "p": math.nan, "r_ht": math.nan, "r_non_ht": math.nan}

    nums = [num for _, num, _ in doc_counts]
    dens = [den for _, _, den in doc_counts]
    tot_num = sum(nums)
    tot_den = sum(dens)

    ht_num = sum(num for flag, num, _ in doc_counts if flag)
    ht_den = sum(den for flag, _, den in doc_counts if flag)
    nh_num = tot_num - ht_num
    nh_den = tot_den - ht_den
    if ht_den == 0 or nh_den == 0:
        return {"T": math.nan, "p": math.nan, "r_ht": math.nan, "r_non_ht": math.nan}

    r_ht = ht_num / ht_den
    r_nh = nh_num / nh_den
    T_obs = r_nh - r_ht

    rng = random.Random(seed)
    order = list(range(n_docs))
    nulls: list[float] = []
    discarded = 0
    while len(nulls) < n_perm:
        rng.shuffle(order)
        h_n = sum(nums[i] for i in order[:n_low])
        h_d = sum(dens[i] for i in order[:n_low])
        nh_d = tot_den - h_d
        if h_d == 0 or nh_d == 0:
            discarded += 1
            continue
        nulls.append((tot_num - h_n) / nh_d - h_n / h_d)

    return {
        "n_docs_ht": n_low,
        "n_docs_non_ht": n_high,
        "ht_num": ht_num,
        "ht_den": ht_den,
        "non_ht_num": nh_num,
        "non_ht_den": nh_den,
        "r_ht": r_ht,
        "r_non_ht": r_nh,
        "T": T_obs,
        "p": mc_pvalue_upper(T_obs, nulls),
        "null_mean": sum(nulls) / len(nulls),
        "discarded_zero_denom": discarded,
    }


def _h_a9_02_doc_groups(
    ws: list[dict],
    docs: dict[str, dict],
    *,
    tablet_only: bool = False,
) -> list[tuple[bool, list[tuple[str | None, ...]]]]:
    out: list[tuple[bool, list[tuple[str | None, ...]]]] = []
    for doc_key, doc_ws in group_document_instances(ws):
        meta = docs[doc_key]
        if meta["register"] != "administrative":
            continue
        if tablet_only and meta["support"] != "tablet":
            continue
        grps = [g.tokens for g in left_intact_multi_sign_groups(doc_ws)]
        if grps:
            out.append((meta["site"] == "HT", grps))
    return out


def _h_a9_02_point(ws: list[dict], docs: dict[str, dict]) -> dict[str, float]:
    doc_grps = _h_a9_02_doc_groups(ws, docs)
    ht_set: set[tuple[str | None, ...]] = set()
    nh_set: set[tuple[str | None, ...]] = set()
    for is_ht, grps in doc_grps:
        if is_ht:
            ht_set.update(grps)
        else:
            nh_set.update(grps)
    if not ht_set or not nh_set:
        return {"T": math.nan, "r_ht": math.nan, "r_non_ht": math.nan}
    r_ht = sum(1 for g in ht_set if g[0] in V_ALL) / len(ht_set)
    r_nh = sum(1 for g in nh_set if g[0] in V_ALL) / len(nh_set)
    return {"T": r_nh - r_ht, "r_ht": r_ht, "r_non_ht": r_nh}


def run_h_a9_02(
    witnesses: list[dict],
    docs: dict[str, dict],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-02"],
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    doc_grps = _h_a9_02_doc_groups(primary_ws, docs)
    primary = _dedup_rate_perm_test(doc_grps, V_ALL, seed=seed, n_perm=n_perm)

    # Secondary 1: token-weighted initial V_ALL
    tok_counts = [
        (is_ht, sum(1 for g in grps if g[0] in V_ALL), len(grps))
        for is_ht, grps in doc_grps
    ]
    sec_tok_init = _token_rate_perm_test(tok_counts, seed=seed, n_perm=n_perm)

    # Secondary 2: overall free-vowel token share across all identified tokens in multi-sign groups (Firth Table 14)
    free_vowel_doc_counts: list[tuple[bool, int, int]] = []
    for doc_key, doc_ws in group_document_instances(primary_ws):
        meta = docs[doc_key]
        if meta["register"] != "administrative":
            continue
        v_toks = 0
        all_toks = 0
        for g in extract_groups(doc_ws):
            if g.length < 2:
                continue
            for tok in g.tokens:
                if tok is not None:
                    all_toks += 1
                    if tok in V_ALL:
                        v_toks += 1
        if all_toks > 0:
            free_vowel_doc_counts.append((meta["site"] == "HT", v_toks, all_toks))
    sec_free_vowel = _token_rate_perm_test(free_vowel_doc_counts, seed=seed, n_perm=n_perm)

    # Secondary 3: AB008 (A) alone and each individual vowel
    sec_per_vowel: dict[str, Any] = {}
    for sid in V_ORDER:
        vset = frozenset({sid})
        if sid == SIGN_A:
            sec_per_vowel[sid] = {
                "dedup": _dedup_rate_perm_test(doc_grps, vset, seed=seed, n_perm=n_perm),
                "token": _token_rate_perm_test(
                    [(is_ht, sum(1 for g in grps if g[0] == sid), len(grps)) for is_ht, grps in doc_grps],
                    seed=seed, n_perm=n_perm,
                ),
            }
        else:
            ht_set = {g for is_ht, grps in doc_grps if is_ht for g in grps}
            nh_set = {g for is_ht, grps in doc_grps if not is_ht for g in grps}
            ht_v = sum(1 for g in ht_set if g[0] == sid)
            nh_v = sum(1 for g in nh_set if g[0] == sid)
            sec_per_vowel[sid] = {
                "ht_types": ht_v,
                "ht_rate": ht_v / len(ht_set) if ht_set else math.nan,
                "non_ht_types": nh_v,
                "non_ht_rate": nh_v / len(nh_set) if nh_set else math.nan,
            }

    # Secondary 4: tablet-only sensitivity check
    sec_tablet = _dedup_rate_perm_test(
        _h_a9_02_doc_groups(primary_ws, docs, tablet_only=True), V_ALL, seed=seed, n_perm=n_perm
    )

    # Per-source (Younger has no HT documents)
    per_source: dict[str, Any] = {}
    for src in SOURCES:
        if src not in by_src:
            continue
        if src == "younger":
            per_source[src] = {"skipped": True, "reason": "Younger has no Haghia Triada (HT) documents"}
        else:
            per_source[src] = _dedup_rate_perm_test(
                _h_a9_02_doc_groups(by_src[src], docs), V_ALL, seed=seed, n_perm=n_perm
            )

    resamp = resample.run(
        lambda ws: _h_a9_02_point(ws, docs),
        corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs),
    )

    guard_ok = (
        primary["n_docs_ht"] >= 15
        and primary["n_docs_non_ht"] >= 15
        and primary["n_types_ht"] >= 30
        and primary["n_types_non_ht"] >= 30
    )
    guard_reason = None if guard_ok else (
        f"insufficient data (docs HT={primary['n_docs_ht']}, non-HT={primary['n_docs_non_ht']}; "
        f"types HT={primary['n_types_ht']}, non-HT={primary['n_types_non_ht']})"
    )

    return {
        "hypothesis": "H-A9-02",
        "layer": "L1-stated / L0-tested",
        "seed": seed,
        "n_perm": n_perm,
        "guard_ok": guard_ok,
        "guard_reason": guard_reason,
        "primary": primary,
        "secondary": {
            "token_weighted_initial": sec_tok_init,
            "overall_free_vowel_share": sec_free_vowel,
            "per_vowel": sec_per_vowel,
            "tablet_only": sec_tablet,
        },
        "per_source": per_source,
        "resampling": resamp,
    }


# =============================================================================
# H-A9-03: Weakness of the o-series relative to a/i/u across 60 core V/CV signs
# =============================================================================

def core_60_counts_from_words(words: list[tuple[str | None, ...]]) -> dict[str, int]:
    """Count all identified tokens in multi-sign words belonging to the 60 core V/CV AB signs."""
    counts = {sid: 0 for sid in CORE_60_SORTED}
    for w in words:
        if len(w) < 2:
            continue
        for tok in w:
            if tok in counts:
                counts[tok] += 1
    return counts


def eval_o_series_weakness(
    counts: dict[str, int],
    *,
    seed: int = SEEDS["H-A9-03"],
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """60-sign vowel-column permutation test for mean(a/i/u) - mean(o) (and diagnostics)."""
    vals_aiu = [counts.get(s, 0) for s in sorted(CORE_AIU_SIGNS)]
    vals_o = [counts.get(s, 0) for s in sorted(CORE_O_SIGNS)]
    vals_e = [counts.get(s, 0) for s in sorted(CORE_E_SIGNS)]
    all_vals = vals_aiu + vals_o + vals_e  # 34 + 13 + 13 = 60

    n_aiu, n_o, n_e = len(vals_aiu), len(vals_o), len(vals_e)
    mean_aiu = sum(vals_aiu) / n_aiu
    mean_o = sum(vals_o) / n_o
    mean_e = sum(vals_e) / n_e
    T_obs = mean_aiu - mean_o
    T_e_obs = mean_aiu - mean_e

    # Exact integer comparisons: 13 * sum_aiu - 34 * sum_o (since n_o == n_e == 13)
    scaled_o_obs = n_o * sum(vals_aiu) - n_aiu * sum(vals_o)
    scaled_e_obs = n_e * sum(vals_aiu) - n_aiu * sum(vals_e)

    rng = random.Random(seed)
    buf = list(all_vals)
    extreme_o = 0
    extreme_e = 0
    null_o_sum = 0.0
    null_e_sum = 0.0
    for _ in range(n_perm):
        rng.shuffle(buf)
        s_aiu = sum(buf[:n_aiu])
        s_o = sum(buf[n_aiu : n_aiu + n_o])
        s_e = sum(buf[n_aiu + n_o :])
        sc_o = n_o * s_aiu - n_aiu * s_o
        sc_e = n_e * s_aiu - n_aiu * s_e
        if sc_o >= scaled_o_obs:
            extreme_o += 1
        if sc_e >= scaled_e_obs:
            extreme_e += 1
        null_o_sum += s_aiu / n_aiu - s_o / n_o
        null_e_sum += s_aiu / n_aiu - s_e / n_e

    p_o = (1 + extreme_o) / (n_perm + 1)
    p_e = (1 + extreme_e) / (n_perm + 1)

    # Secondary 1: attested-only sensitivity test
    att_aiu = [c for c in vals_aiu if c >= 1]
    att_o = [c for c in vals_o if c >= 1]
    att_e = [c for c in vals_e if c >= 1]
    if att_aiu and att_o:
        att_all = att_aiu + att_o + att_e
        na, no = len(att_aiu), len(att_o)
        T_att_obs = sum(att_aiu) / na - sum(att_o) / no
        sc_att_obs = no * sum(att_aiu) - na * sum(att_o)
        rng_att = random.Random(seed + 1000)
        abuf = list(att_all)
        ext_att = 0
        for _ in range(n_perm):
            rng_att.shuffle(abuf)
            sa = sum(abuf[:na])
            so = sum(abuf[na : na + no])
            if no * sa - na * so >= sc_att_obs:
                ext_att += 1
        att_res = {
            "n_attested_total": len(att_all),
            "n_attested_aiu": na,
            "n_attested_o": no,
            "n_attested_e": len(att_e),
            "mean_aiu": sum(att_aiu) / na,
            "mean_o": sum(att_o) / no,
            "T": T_att_obs,
            "p": (1 + ext_att) / (n_perm + 1),
        }
    else:
        att_res = {"n_attested_total": len(att_aiu) + len(att_o) + len(att_e), "T": math.nan, "p": math.nan}

    # Vowel column totals & shares
    total_tokens = sum(all_vals)
    col_totals = {v: sum(counts.get(s, 0) for s in CORE_60_BY_VOWEL[v]) for v in VOWEL_ORDER}
    col_shares = {v: col_totals[v] / total_tokens if total_tokens else math.nan for v in VOWEL_ORDER}
    o_per_sign = {s: counts.get(s, 0) for s in sorted(CORE_O_SIGNS)}
    o_without_ro = sum(v for k, v in o_per_sign.items() if k != "AB002")

    return {
        "total_core_tokens": total_tokens,
        "mean_aiu": mean_aiu,
        "mean_o": mean_o,
        "mean_e": mean_e,
        "T": T_obs,
        "p": p_o,
        "null_mean": null_o_sum / n_perm,
        "n_perm": n_perm,
        "seed": seed,
        "e_series": {
            "T_aiu_minus_e": T_e_obs,
            "p": p_e,
            "null_mean": null_e_sum / n_perm,
        },
        "attested_only": att_res,
        "o_per_sign": o_per_sign,
        "o_attested_count": sum(1 for v in o_per_sign.values() if v >= 1),
        "o_total_excluding_RO": o_without_ro,
        "vowel_column_totals": col_totals,
        "vowel_column_shares": col_shares,
    }


def _h_a9_03_point(ws: list[dict]) -> dict[str, float]:
    words = [g.tokens for g in extract_groups(ws) if g.length >= 2]
    c = core_60_counts_from_words(words)
    m_aiu = sum(c[s] for s in CORE_AIU_SIGNS) / len(CORE_AIU_SIGNS)
    m_o = sum(c[s] for s in CORE_O_SIGNS) / len(CORE_O_SIGNS)
    m_e = sum(c[s] for s in CORE_E_SIGNS) / len(CORE_E_SIGNS)
    tot = sum(c.values())
    o_share = sum(c[s] for s in CORE_O_SIGNS) / tot if tot else math.nan
    return {"T": m_aiu - m_o, "T_e": m_aiu - m_e, "o_share": o_share}


def run_h_a9_03(
    witnesses: list[dict],
    docs: dict[str, dict],
    lb_words: list[tuple[str, ...]],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-03"],
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    # Rule 4: Linear B specificity check (must NOT show o-deficit: p_LB > 0.05)
    lb_counts = core_60_counts_from_words(lb_words)
    lb_res = eval_o_series_weakness(lb_counts, seed=seed, n_perm=n_perm)
    lb_passed = (not math.isnan(lb_res["p"])) and lb_res["p"] > 0.05

    prim_words = [g.tokens for g in extract_groups(primary_ws) if g.length >= 2]
    primary = eval_o_series_weakness(core_60_counts_from_words(prim_words), seed=seed, n_perm=n_perm)

    per_source = {}
    for src in SOURCES:
        if src in by_src:
            sw = [g.tokens for g in extract_groups(by_src[src]) if g.length >= 2]
            per_source[src] = eval_o_series_weakness(core_60_counts_from_words(sw), seed=seed, n_perm=n_perm)

    resamp = resample.run(
        _h_a9_03_point, corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs)
    )

    return {
        "hypothesis": "H-A9-03",
        "layer": "L1",
        "seed": seed,
        "n_perm": n_perm,
        "linear_b_validation": {**lb_res, "passed": lb_passed, "criterion": "p_LB > 0.05 (specificity)"},
        "guard_ok": lb_passed,
        "guard_reason": None if lb_passed else f"Linear B specificity check failed (p_LB={lb_res['p']:.4f})",
        "primary": primary,
        "per_source": per_source,
        "resampling": resamp,
    }


# =============================================================================
# H-A9-04: AB057 (JA) lacks Linear B's post-/i/ glide behaviour
# =============================================================================

def extract_glide_pool(
    words: list[tuple[str | None, ...]],
    target_signs: frozenset[str] = frozenset({SIGN_JA}),
) -> tuple[list[tuple[str | None, ...]], list[tuple[int, int]], dict[str, int]]:
    """Return (pool_words, per_word_(n_i, n_core), vowel_preceding_counts).

    `pool_words` contains every word of length >= 2 having >= 1 non-initial occurrence
    of a sign in `target_signs` immediately preceded by a sign in CORE_60_SIGNS.
    """
    pool_words: list[tuple[str | None, ...]] = []
    word_pairs: list[tuple[int, int]] = []
    vowel_counts = {v: 0 for v in VOWEL_ORDER}

    for w in words:
        if len(w) < 2:
            continue
        wi = 0
        wc = 0
        for k in range(1, len(w)):
            if w[k] in target_signs and w[k - 1] in CORE_60_SIGNS:
                wc += 1
                prev_v = CORE_60_VOWEL[w[k - 1]]  # type: ignore[index]
                vowel_counts[prev_v] += 1
                if prev_v == "i":
                    wi += 1
        if wc > 0:
            pool_words.append(w)
            word_pairs.append((wi, wc))
    return pool_words, word_pairs, vowel_counts


def eval_internal_glide_rate(
    pool_words: list[tuple[str | None, ...]],
    target_signs: frozenset[str] = frozenset({SIGN_JA}),
    *,
    seed: int = SEEDS["H-A9-04"],
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """Within-word sign-order permutation test for conditional post-i rate r_cond = #(I, target) / #(core_60, target)."""
    num_obs = 0
    den_obs = 0
    vowel_counts = {v: 0 for v in VOWEL_ORDER}
    for w in pool_words:
        for k in range(1, len(w)):
            if w[k] in target_signs and w[k - 1] in CORE_60_SIGNS:
                den_obs += 1
                pv = CORE_60_VOWEL[w[k - 1]]  # type: ignore[index]
                vowel_counts[pv] += 1
                if pv == "i":
                    num_obs += 1

    if den_obs == 0:
        return {
            "n_words": len(pool_words),
            "n_i": 0,
            "n_core": 0,
            "r_cond": math.nan,
            "p_upper": math.nan,
            "p_lower": math.nan,
            "p_two_sided": math.nan,
            "null_mean": math.nan,
            "discarded_zero_denom": 0,
            "preceding_vowels": vowel_counts,
        }

    r_obs = num_obs / den_obs
    rng = random.Random(seed)
    work = [list(w) for w in pool_words]

    ext_upper = 0
    ext_lower = 0
    null_sum = 0.0
    valid = 0
    discarded = 0
    while valid < n_perm:
        num = 0
        den = 0
        for buf in work:
            rng.shuffle(buf)
            for k in range(1, len(buf)):
                if buf[k] in target_signs and buf[k - 1] in CORE_60_SIGNS:
                    den += 1
                    if buf[k - 1] in CORE_I_SIGNS:
                        num += 1
        if den == 0:
            discarded += 1
            continue
        valid += 1
        null_sum += num / den
        # Exact integer cross-multiplication: num/den >= num_obs/den_obs
        lhs = num * den_obs
        rhs = num_obs * den
        if lhs >= rhs:
            ext_upper += 1
        if lhs <= rhs:
            ext_lower += 1

    p_upper = (1 + ext_upper) / (n_perm + 1)
    p_lower = (1 + ext_lower) / (n_perm + 1)
    p_2s = min(1.0, 2.0 * min(p_upper, p_lower))

    return {
        "n_words": len(pool_words),
        "n_i": num_obs,
        "n_core": den_obs,
        "r_cond": r_obs,
        "p_upper": p_upper,
        "p_lower": p_lower,
        "p_two_sided": p_2s,
        "null_mean": null_sum / n_perm,
        "discarded_zero_denom": discarded,
        "preceding_vowels": vowel_counts,
        "n_perm": n_perm,
        "seed": seed,
    }


def _fast_internal_glide_p_upper(
    pool_words: list[tuple[str | None, ...]],
    target_signs: frozenset[str],
    rng: random.Random,
    n_perm: int,
) -> float:
    """Fast exact equivalent of eval_internal_glide_rate for subsampled Linear B power checks.

    For words containing exactly one target sign, choosing its permuted position u in 0..L-1
    and (if u > 0) a uniformly random other sign as predecessor is distributionally identical
    to shuffling the full word. Words with >= 2 target signs use literal rng.shuffle.
    """
    num_obs = 0
    den_obs = 0
    singles: list[tuple[int, int, int]] = []  # (L, n_i_other, n_core_other)
    multis: list[list[str | None]] = []

    for w in pool_words:
        for k in range(1, len(w)):
            if w[k] in target_signs and w[k - 1] in CORE_60_SIGNS:
                den_obs += 1
                if w[k - 1] in CORE_I_SIGNS:
                    num_obs += 1
        t_count = sum(1 for tok in w if tok in target_signs)
        if t_count == 1:
            others = [tok for tok in w if tok not in target_signs]
            n_i_other = sum(1 for tok in others if tok in CORE_I_SIGNS)
            n_c_other = sum(1 for tok in others if tok in CORE_60_SIGNS)
            singles.append((len(w), n_i_other, n_c_other))
        else:
            multis.append(list(w))

    if den_obs == 0:
        return math.nan

    ext = 0
    valid = 0
    while valid < n_perm:
        num = 0
        den = 0
        for L, ni_o, nc_o in singles:
            if rng.randrange(L) > 0:
                pick = rng.randrange(L - 1)
                if pick < nc_o:
                    den += 1
                    if pick < ni_o:
                        num += 1
        for buf in multis:
            rng.shuffle(buf)
            for k in range(1, len(buf)):
                if buf[k] in target_signs and buf[k - 1] in CORE_60_SIGNS:
                    den += 1
                    if buf[k - 1] in CORE_I_SIGNS:
                        num += 1
        if den == 0:
            continue
        valid += 1
        if num * den_obs >= num_obs * den:
            ext += 1
    return (1 + ext) / (n_perm + 1)


def eval_cross_script_glide(
    la_pairs: list[tuple[int, int]],
    lb_pairs: list[tuple[int, int]],
    *,
    seed: int = SEEDS["H-A9-04"],
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """Cross-script word-label permutation test for T = r_LB - r_LA."""
    n_lb_words = len(lb_pairs)
    n_la_words = len(la_pairs)
    lb_i = sum(a for a, _ in lb_pairs)
    lb_c = sum(b for _, b in lb_pairs)
    la_i = sum(a for a, _ in la_pairs)
    la_c = sum(b for _, b in la_pairs)
    if lb_c == 0 or la_c == 0:
        return {
            "n_lb_words": n_lb_words, "n_la_words": n_la_words,
            "lb_i": lb_i, "lb_core": lb_c, "la_i": la_i, "la_core": la_c,
            "r_lb": math.nan, "r_la": math.nan, "T": math.nan,
            "p": math.nan, "null_mean": math.nan,
        }

    r_lb = lb_i / lb_c
    r_la = la_i / la_c
    T_obs = r_lb - r_la

    pooled = list(lb_pairs) + list(la_pairs)
    tot_i = lb_i + la_i
    tot_c = lb_c + la_c
    rng = random.Random(seed)
    nulls: list[float] = []
    for _ in range(n_perm):
        rng.shuffle(pooled)
        bi = 0
        bc = 0
        for a, b in pooled[:n_lb_words]:
            bi += a
            bc += b
        nulls.append(bi / bc - (tot_i - bi) / (tot_c - bc))

    return {
        "n_lb_words": n_lb_words,
        "n_la_words": n_la_words,
        "lb_i": lb_i,
        "lb_core": lb_c,
        "la_i": la_i,
        "la_core": la_c,
        "r_lb": r_lb,
        "r_la": r_la,
        "T": T_obs,
        "p": mc_pvalue_upper(T_obs, nulls),
        "null_mean": sum(nulls) / len(nulls),
        "n_perm": n_perm,
        "seed": seed,
    }


def run_h_a9_04(
    witnesses: list[dict],
    docs: dict[str, dict],
    lb_words: list[tuple[str, ...]],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-04"],
    power_subsamples: int = 1_000,
    power_inner_perm: int = 1_000,
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    ja_only = frozenset({SIGN_JA})
    lb_pool, lb_pairs, _ = extract_glide_pool(lb_words, ja_only)

    # Rule 4: Linear B internal validation (must pass p_glide_LB < 0.001)
    lb_internal = eval_internal_glide_rate(lb_pool, ja_only, seed=seed, n_perm=n_perm)
    lb_passed = (not math.isnan(lb_internal["p_upper"])) and lb_internal["p_upper"] < 0.001

    # Linear A primary reading
    la_words = complete_multi_sign_words(primary_ws)
    la_pool, la_pairs, _ = extract_glide_pool(la_words, ja_only)
    primary_cross = eval_cross_script_glide(la_pairs, lb_pairs, seed=seed, n_perm=n_perm)
    primary_internal = eval_internal_glide_rate(la_pool, ja_only, seed=seed, n_perm=n_perm)

    # Secondary 1: all (including broken-edge) multi-sign groups
    all_la_words = [g.tokens for g in extract_groups(primary_ws) if g.length >= 2]
    all_la_pool, all_la_pairs, _ = extract_glide_pool(all_la_words, ja_only)
    sec_all_groups = {
        "cross_script": eval_cross_script_glide(all_la_pairs, lb_pairs, seed=seed, n_perm=n_perm),
        "internal": eval_internal_glide_rate(all_la_pool, ja_only, seed=seed, n_perm=n_perm),
    }

    # Secondary 2: subsampled Linear B power check matched to Linear A word pool size
    n_match = min(len(la_pool), len(lb_pool))
    if n_match > 0 and power_subsamples > 0:
        rng_pow = random.Random(seed + 4000)
        hits_005 = 0
        hits_001 = 0
        for _ in range(power_subsamples):
            sub = rng_pow.sample(lb_pool, n_match)
            p_sub = _fast_internal_glide_p_upper(sub, ja_only, rng_pow, power_inner_perm)
            if p_sub <= 0.05:
                hits_005 += 1
            if p_sub <= 0.01:
                hits_001 += 1
        sec_lb_power = {
            "matched_words": n_match,
            "subsamples": power_subsamples,
            "inner_perm": power_inner_perm,
            "power_p_le_005": hits_005 / power_subsamples,
            "power_p_le_001": hits_001 / power_subsamples,
        }
    else:
        sec_lb_power = {"matched_words": n_match, "power_p_le_005": math.nan}

    # Secondary 3: Linear B {JA, JE, JO} combined
    lb_j_pool, _, _ = extract_glide_pool(lb_words, J_SERIES_SIGNS)
    sec_lb_j_series = eval_internal_glide_rate(lb_j_pool, J_SERIES_SIGNS, seed=seed, n_perm=n_perm)

    # Per-source
    per_source = {}
    for src in SOURCES:
        if src in by_src:
            sw = complete_multi_sign_words(by_src[src])
            sp, spairs, _ = extract_glide_pool(sw, ja_only)
            per_source[src] = {
                "cross_script": eval_cross_script_glide(spairs, lb_pairs, seed=seed, n_perm=n_perm),
                "internal": eval_internal_glide_rate(sp, ja_only, seed=seed, n_perm=n_perm),
            }

    r_lb_fixed = primary_cross["r_lb"]

    def _resamp_stat(ws: list[dict]) -> dict[str, float]:
        _, pairs, _ = extract_glide_pool(complete_multi_sign_words(ws), ja_only)
        ni = sum(a for a, _ in pairs)
        nc = sum(b for _, b in pairs)
        if nc == 0:
            return {"r_la": math.nan, "T": math.nan, "n_la_core": 0.0}
        r_la = ni / nc
        return {"r_la": r_la, "T": r_lb_fixed - r_la, "n_la_core": float(nc)}

    resamp = resample.run(
        _resamp_stat, corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs)
    )

    guard_ok = lb_passed and primary_cross["la_core"] >= 15
    guard_reason = None
    if not lb_passed:
        guard_reason = f"Linear B validation failed (p_glide_LB={lb_internal['p_upper']:.4g})"
    elif primary_cross["la_core"] < 15:
        guard_reason = f"insufficient eligible non-initial AB057 tokens ({primary_cross['la_core']} < 15)"

    return {
        "hypothesis": "H-A9-04",
        "layer": "L1-stated / L0-tested",
        "seed": seed,
        "n_perm": n_perm,
        "linear_b_validation": {**lb_internal, "passed": lb_passed, "criterion": "p_glide_LB < 0.001"},
        "guard_ok": guard_ok,
        "guard_reason": guard_reason,
        "primary": primary_cross,
        "companion_internal": primary_internal,
        "secondary": {
            "all_multi_sign_groups": sec_all_groups,
            "linear_b_subsampled_power": sec_lb_power,
            "linear_b_j_series_combined": sec_lb_j_series,
        },
        "per_source": per_source,
        "resampling": resamp,
    }


# =============================================================================
# H-A9-05: JA- vs A- initial concentration in non_administrative vs administrative
# =============================================================================

def eval_ja_vs_a_register(
    doc_records: list[tuple[bool, list[tuple[str | None, ...]]]],
    *,
    seed: int = SEEDS["H-A9-05"],
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """Document-level register permutation test for JA/(JA+A) share (non_admin - admin).

    `doc_records` includes EVERY document in the corpus/source slice, with
    `(is_non_admin, [eligible JA/A-initial left-intact multi-sign tuples])`.
    """
    n_docs = len(doc_records)
    n_nonadmin = sum(1 for flag, _ in doc_records if flag)
    n_admin = n_docs - n_nonadmin
    if n_nonadmin == 0 or n_admin == 0:
        return {"T": math.nan, "p": math.nan, "n_docs_non_admin": n_nonadmin, "n_docs_admin": n_admin}

    doc_ja = [sum(1 for g in grps if g[0] == SIGN_JA) for _, grps in doc_records]
    doc_a = [sum(1 for g in grps if g[0] == SIGN_A) for _, grps in doc_records]
    tot_ja = sum(doc_ja)
    tot_a = sum(doc_a)

    na_ja = sum(doc_ja[i] for i, (f, _) in enumerate(doc_records) if f)
    na_a = sum(doc_a[i] for i, (f, _) in enumerate(doc_records) if f)
    ad_ja = tot_ja - na_ja
    ad_a = tot_a - na_a

    na_den = na_ja + na_a
    ad_den = ad_ja + ad_a
    if na_den == 0 or ad_den == 0:
        return {
            "n_docs_non_admin": n_nonadmin, "n_docs_admin": n_admin,
            "non_admin_ja": na_ja, "non_admin_a": na_a,
            "admin_ja": ad_ja, "admin_a": ad_a,
            "s_non_admin": math.nan, "s_admin": math.nan, "T": math.nan, "p": math.nan,
        }

    s_na = na_ja / na_den
    s_ad = ad_ja / ad_den
    T_obs = s_na - s_ad

    rng = random.Random(seed)
    order = list(range(n_docs))
    nulls: list[float] = []
    discarded = 0
    while len(nulls) < n_perm:
        rng.shuffle(order)
        x_ja = 0
        x_a = 0
        for i in order[:n_nonadmin]:
            x_ja += doc_ja[i]
            x_a += doc_a[i]
        d_na = x_ja + x_a
        d_ad = (tot_ja - x_ja) + (tot_a - x_a)
        if d_na == 0 or d_ad == 0:
            discarded += 1
            continue
        nulls.append(x_ja / d_na - (tot_ja - x_ja) / d_ad)

    return {
        "n_docs_non_admin": n_nonadmin,
        "n_docs_admin": n_admin,
        "non_admin_ja": na_ja,
        "non_admin_a": na_a,
        "admin_ja": ad_ja,
        "admin_a": ad_a,
        "s_non_admin": s_na,
        "s_admin": s_ad,
        "T": T_obs,
        "p": mc_pvalue_upper(T_obs, nulls),
        "null_mean": sum(nulls) / len(nulls),
        "discarded_zero_denom": discarded,
        "n_perm": n_perm,
        "seed": seed,
    }


def _test_ja_vs_a_dedup(
    doc_records: list[tuple[bool, list[tuple[str | None, ...]]]],
    *,
    seed: int,
    n_perm: int,
) -> dict[str, Any]:
    """Deduplicated type-level check for H-A9-05 using exact document-level register permutation (N1)."""
    n_docs = len(doc_records)
    n_nonadmin = sum(1 for flag, _ in doc_records if flag)
    if n_nonadmin == 0 or n_nonadmin == n_docs:
        return {"T": math.nan, "p": math.nan}

    ja_vocab: dict[tuple[str | None, ...], int] = {}
    a_vocab: dict[tuple[str | None, ...], int] = {}
    doc_ja_mask: list[int] = []
    doc_a_mask: list[int] = []
    for _, grps in doc_records:
        mj = 0
        ma = 0
        for g in grps:
            if g[0] == SIGN_JA:
                idx = ja_vocab.setdefault(g, len(ja_vocab))
                mj |= 1 << idx
            elif g[0] == SIGN_A:
                idx = a_vocab.setdefault(g, len(a_vocab))
                ma |= 1 << idx
        doc_ja_mask.append(mj)
        doc_a_mask.append(ma)

    def _eval(na_idx: list[int], ad_idx: list[int]) -> tuple[int, int, int, int, float | None]:
        na_j = na_a = ad_j = ad_a = 0
        for i in na_idx:
            na_j |= doc_ja_mask[i]
            na_a |= doc_a_mask[i]
        for i in ad_idx:
            ad_j |= doc_ja_mask[i]
            ad_a |= doc_a_mask[i]
        cj_na, ca_na = na_j.bit_count(), na_a.bit_count()
        cj_ad, ca_ad = ad_j.bit_count(), ad_a.bit_count()
        if cj_na + ca_na == 0 or cj_ad + ca_ad == 0:
            return cj_na, ca_na, cj_ad, ca_ad, None
        return cj_na, ca_na, cj_ad, ca_ad, cj_na / (cj_na + ca_na) - cj_ad / (cj_ad + ca_ad)

    na_obs = [i for i, (f, _) in enumerate(doc_records) if f]
    ad_obs = [i for i, (f, _) in enumerate(doc_records) if not f]
    cj_na, ca_na, cj_ad, ca_ad, T_obs = _eval(na_obs, ad_obs)
    if T_obs is None:
        return {"T": math.nan, "p": math.nan}

    rng = random.Random(seed)
    order = list(range(n_docs))
    nulls: list[float] = []
    discarded = 0
    while len(nulls) < n_perm:
        rng.shuffle(order)
        _, _, _, _, t_val = _eval(order[:n_nonadmin], order[n_nonadmin:])
        if t_val is None:
            discarded += 1
            continue
        nulls.append(t_val)

    return {
        "non_admin_ja_types": cj_na,
        "non_admin_a_types": ca_na,
        "admin_ja_types": cj_ad,
        "admin_a_types": ca_ad,
        "s_non_admin": cj_na / (cj_na + ca_na),
        "s_admin": cj_ad / (cj_ad + ca_ad),
        "T": T_obs,
        "p": mc_pvalue_upper(T_obs, nulls),
        "null_mean": sum(nulls) / len(nulls),
        "discarded_zero_denom": discarded,
    }


def _h_a9_05_doc_records(
    ws: list[dict], docs: dict[str, dict]
) -> list[tuple[bool, list[tuple[str | None, ...]]]]:
    out: list[tuple[bool, list[tuple[str | None, ...]]]] = []
    for doc_key, doc_ws in group_document_instances(ws):
        is_na = docs[doc_key]["register"] == "non_administrative"
        grps = [
            g.tokens for g in left_intact_multi_sign_groups(doc_ws)
            if g.tokens[0] in (SIGN_JA, SIGN_A)
        ]
        out.append((is_na, grps))
    return out


def _h_a9_05_point(ws: list[dict], docs: dict[str, dict]) -> dict[str, float]:
    na_ja = na_a = ad_ja = ad_a = 0
    for is_na, grps in _h_a9_05_doc_records(ws, docs):
        for g in grps:
            if is_na:
                if g[0] == SIGN_JA:
                    na_ja += 1
                else:
                    na_a += 1
            else:
                if g[0] == SIGN_JA:
                    ad_ja += 1
                else:
                    ad_a += 1
    if na_ja + na_a == 0 or ad_ja + ad_a == 0:
        return {"T": math.nan, "s_non_admin": math.nan, "s_admin": math.nan}
    s_na = na_ja / (na_ja + na_a)
    s_ad = ad_ja / (ad_ja + ad_a)
    return {"T": s_na - s_ad, "s_non_admin": s_na, "s_admin": s_ad}


def _shared_stem_alternation(ws: list[dict]) -> dict[str, Any]:
    """Count distinct identified tails of length >= 2 shared by initial AB008 and AB057 vs other pairs."""
    stems_by_init: dict[str, set[tuple[str, ...]]] = collections.defaultdict(set)
    for g in left_intact_multi_sign_groups(ws):
        if g.length >= 3 and None not in g.tokens[1:]:
            stems_by_init[g.tokens[0]].add(g.tokens[1:])  # type: ignore[index, arg-type]

    a_stems = stems_by_init.get(SIGN_A, set())
    ja_stems = stems_by_init.get(SIGN_JA, set())
    shared = sorted(a_stems & ja_stems)

    # Compare against all unordered pairs of distinct initial signs attested with >= 1 stem
    init_signs = sorted(stems_by_init)
    pair_overlaps: list[int] = []
    for i in range(len(init_signs)):
        si = stems_by_init[init_signs[i]]
        for j in range(i + 1, len(init_signs)):
            pair_overlaps.append(len(si & stems_by_init[init_signs[j]]))
    obs = len(shared)
    n_pairs = len(pair_overlaps)
    ge_count = sum(1 for x in pair_overlaps if x >= obs)
    return {
        "a_stems": len(a_stems),
        "ja_stems": len(ja_stems),
        "shared_count": obs,
        "shared_stems": [list(s) for s in shared],
        "all_initial_sign_pairs": n_pairs,
        "pairs_with_overlap_ge_obs": ge_count,
        "mean_pair_overlap": sum(pair_overlaps) / n_pairs if n_pairs else 0.0,
        "max_pair_overlap": max(pair_overlaps) if pair_overlaps else 0,
    }


def run_h_a9_05(
    witnesses: list[dict],
    docs: dict[str, dict],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-05"],
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    doc_recs = _h_a9_05_doc_records(primary_ws, docs)
    primary = eval_ja_vs_a_register(doc_recs, seed=seed, n_perm=n_perm)

    # Secondary 1: deduplicated type check
    sec_dedup = _test_ja_vs_a_dedup(doc_recs, seed=seed, n_perm=n_perm)

    # Secondary 2: overall JA- and A- rates among all left-intact multi-sign groups per register
    reg_totals = {
        "non_administrative": {"total": 0, "ja": 0, "a": 0},
        "administrative": {"total": 0, "ja": 0, "a": 0},
    }
    for doc_key, doc_ws in group_document_instances(primary_ws):
        reg = docs[doc_key]["register"]
        for g in left_intact_multi_sign_groups(doc_ws):
            reg_totals[reg]["total"] += 1
            if g.tokens[0] == SIGN_JA:
                reg_totals[reg]["ja"] += 1
            elif g.tokens[0] == SIGN_A:
                reg_totals[reg]["a"] += 1
    sec_overall_rates = {
        reg: {
            **d,
            "ja_rate": d["ja"] / d["total"] if d["total"] else math.nan,
            "a_rate": d["a"] / d["total"] if d["total"] else math.nan,
        }
        for reg, d in reg_totals.items()
    }

    # Secondary 3: shared-stem alternation count
    sec_stems = _shared_stem_alternation(primary_ws)

    # Per-source
    per_source = {}
    for src in SOURCES:
        if src in by_src:
            s_recs = _h_a9_05_doc_records(by_src[src], docs)
            per_source[src] = {
                "primary": eval_ja_vs_a_register(s_recs, seed=seed, n_perm=n_perm),
                "dedup": _test_ja_vs_a_dedup(s_recs, seed=seed, n_perm=n_perm),
            }

    resamp = resample.run(
        lambda ws: _h_a9_05_point(ws, docs),
        corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs),
    )

    na_tot = primary.get("non_admin_ja", 0) + primary.get("non_admin_a", 0)
    ad_tot = primary.get("admin_ja", 0) + primary.get("admin_a", 0)
    guard_ok = na_tot >= 10 and ad_tot >= 10
    guard_reason = None if guard_ok else f"insufficient eligible groups (non_admin={na_tot}, admin={ad_tot})"

    return {
        "hypothesis": "H-A9-05",
        "layer": "L1-stated / L0-tested",
        "seed": seed,
        "n_perm": n_perm,
        "guard_ok": guard_ok,
        "guard_reason": guard_reason,
        "primary": primary,
        "secondary": {
            "dedup_types": sec_dedup,
            "overall_rates_by_register": sec_overall_rates,
            "shared_stem_alternation": sec_stems,
        },
        "per_source": per_source,
        "resampling": resamp,
    }


# =============================================================================
# H-A9-06: Fixed canonical slot order of recurring stems in the libation formula
# =============================================================================

def match_slots_in_group(tokens: tuple[str | None, ...]) -> list[tuple[int, int]]:
    """Return list of (start_index, slot_id) matched inside one sign-group, in reading order."""
    hits: list[tuple[int, int]] = []
    n = len(tokens)
    for pos in range(n):
        for slot_id, patterns in LIBATION_SLOTS.items():
            for pat in patterns:
                m = len(pat)
                if pos + m <= n and tokens[pos : pos + m] == pat:
                    hits.append((pos, slot_id))
                    break
    hits.sort(key=lambda x: (x[0], x[1]))
    return hits


def _doc_slot_sequence(doc_ws: list[dict]) -> tuple[list[int], int, list[tuple[str | None, ...]]]:
    """Extract ordered distinct slot IDs (first occurrence), repeat count, and Slot-1 sign-groups."""
    seen: set[int] = set()
    seq: list[int] = []
    repeats = 0
    slot1_groups: list[tuple[str | None, ...]] = []
    for g in extract_groups(doc_ws):
        hits = match_slots_in_group(g.tokens)
        has_slot1 = False
        for _, sid in hits:
            if sid == 1:
                has_slot1 = True
            if sid in seen:
                repeats += 1
            else:
                seen.add(sid)
                seq.append(sid)
        if has_slot1:
            slot1_groups.append(g.tokens)
    return seq, repeats, slot1_groups


def eval_slot_order_sequences(
    doc_sequences: list[list[int]],
    *,
    seed: int = SEEDS["H-A9-06"],
    n_perm: int = N_PERM,
    exact_limit: int = 1_000_000,
) -> dict[str, Any]:
    """Within-document slot-order permutation test for canonical order consistency C."""
    eligible = [seq for seq in doc_sequences if len(seq) >= 2]
    ks = [len(seq) for seq in eligible]
    total_pairs = sum(k * (k - 1) // 2 for k in ks)
    concordant = sum(
        1 for seq in eligible for a in range(len(seq)) for b in range(a + 1, len(seq)) if seq[a] < seq[b]
    )
    if total_pairs == 0:
        return {
            "n_docs": 0, "total_pairs": 0, "concordant_pairs": 0,
            "C": math.nan, "omega": 1, "min_attainable_p": 1.0,
            "method": "none", "p": math.nan, "p_exact_dp": math.nan,
        }

    C_obs = concordant / total_pairs
    ext_dp, omega, p_exact = exact_slot_order_pvalue(ks, concordant)

    if omega <= exact_limit:
        p_val = p_exact
        method = "exact"
    else:
        rng = random.Random(seed)
        bufs = [list(seq) for seq in eligible]
        extreme = 0
        for _ in range(n_perm):
            c_null = 0
            for b in bufs:
                rng.shuffle(b)
                m = len(b)
                for i in range(m):
                    bi = b[i]
                    for j in range(i + 1, m):
                        if bi < b[j]:
                            c_null += 1
            if c_null >= concordant:
                extreme += 1
        p_val = (1 + extreme) / (n_perm + 1)
        method = "monte_carlo"

    return {
        "n_docs": len(eligible),
        "total_pairs": total_pairs,
        "concordant_pairs": concordant,
        "C": C_obs,
        "omega": omega,
        "min_attainable_p": 1.0 / omega,
        "method": method,
        "p": p_val,
        "p_exact_dp": p_exact,
        "extreme_configs_exact": ext_dp,
        "n_perm": n_perm if method == "monte_carlo" else None,
        "seed": seed,
    }


def _slot1_prefix_suffix_table(slot1_groups: list[tuple[str | None, ...]]) -> dict[str, Any]:
    counts = {
        "a_ta_with_wa_ja": 0,
        "a_ta_without_wa_ja": 0,
        "ta_na_with_wa_ja": 0,
        "ta_na_without_wa_ja": 0,
        "other_with_wa_ja": 0,
        "other_without_wa_ja": 0,
    }
    for toks in slot1_groups:
        # Locate first ("AB028", "A301")
        idx = next(i for i in range(len(toks) - 1) if toks[i : i + 2] == ("AB028", "A301"))
        pre = toks[:idx]
        post = toks[idx + 2 :]
        if len(pre) >= 2 and pre[-2:] == SLOT_PREFIX_ATA:
            pref = "a_ta"
        elif len(pre) >= 2 and pre[-2:] == SLOT_PREFIX_TANA:
            pref = "ta_na"
        else:
            pref = "other"
        has_waja = any(post[j : j + 2] == SLOT_SUFFIX_WAJA for j in range(len(post) - 1))
        counts[f"{pref}_{'with' if has_waja else 'without'}_wa_ja"] += 1
    return {"total_slot1_groups": len(slot1_groups), **counts}


def _analyze_libation_ws(
    ws: list[dict], docs: dict[str, dict], *, seed: int, n_perm: int
) -> dict[str, Any]:
    doc_details: list[dict[str, Any]] = []
    seqs: list[list[int]] = []
    all_slot1_groups: list[tuple[str | None, ...]] = []
    total_repeats = 0
    first_half_only = 0
    second_half_only = 0
    both_halves = 0

    for doc_key, doc_ws in group_document_instances(ws):
        meta = docs[doc_key]
        if meta["register"] != "non_administrative":
            continue
        seq, reps, s1_grps = _doc_slot_sequence(doc_ws)
        all_slot1_groups.extend(s1_grps)
        if not seq:
            continue
        s_set = set(seq)
        has_first = bool(s_set & {1, 3})
        has_second = bool(s_set & {4, 5, 6})
        if has_first and has_second:
            both_halves += 1
        elif has_first:
            first_half_only += 1
        elif has_second:
            second_half_only += 1
        if len(seq) >= 2:
            seqs.append(seq)
            total_repeats += reps
            doc_details.append({"doc_key": doc_key, "site": meta["site"], "slots": seq, "repeats": reps})

    res = eval_slot_order_sequences(seqs, seed=seed, n_perm=n_perm)
    slot1_docs = [d for d in doc_details if 1 in d["slots"]]
    slot1_first = sum(1 for d in slot1_docs if d["slots"][0] == 1)

    return {
        "primary": {**res, "repeat_slot_occurrences": total_repeats},
        "secondary": {
            "slot1_initiality": {
                "eligible_docs_with_slot1": len(slot1_docs),
                "slot1_first": slot1_first,
                "rate": slot1_first / len(slot1_docs) if slot1_docs else math.nan,
            },
            "half_independence": {
                "first_half_only_1_3": first_half_only,
                "second_half_only_4_5_6": second_half_only,
                "both_halves": both_halves,
            },
            "slot1_prefix_suffix": _slot1_prefix_suffix_table(all_slot1_groups),
            "site_spread": {
                "sites": sorted({d["site"] for d in doc_details}),
                "n_sites": len({d["site"] for d in doc_details}),
                "documents": doc_details,
            },
        },
    }


def _h_a9_06_point(ws: list[dict], docs: dict[str, dict]) -> dict[str, float]:
    seqs: list[list[int]] = []
    for doc_key, doc_ws in group_document_instances(ws):
        if docs[doc_key]["register"] != "non_administrative":
            continue
        seq, _, _ = _doc_slot_sequence(doc_ws)
        if len(seq) >= 2:
            seqs.append(seq)
    ks = [len(s) for s in seqs]
    tot = sum(k * (k - 1) // 2 for k in ks)
    if tot == 0:
        return {"C": math.nan, "p_exact": math.nan, "n_pairs": 0.0, "n_docs": 0.0}
    conc = sum(1 for s in seqs for a in range(len(s)) for b in range(a + 1, len(s)) if s[a] < s[b])
    _, _, p_ex = exact_slot_order_pvalue(ks, conc)
    return {"C": conc / tot, "p_exact": p_ex, "n_pairs": float(tot), "n_docs": float(len(seqs))}


def run_h_a9_06(
    witnesses: list[dict],
    docs: dict[str, dict],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-06"],
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    prim_full = _analyze_libation_ws(primary_ws, docs, seed=seed, n_perm=n_perm)
    primary = prim_full["primary"]

    per_source = {}
    for src in SOURCES:
        if src in by_src:
            per_source[src] = _analyze_libation_ws(by_src[src], docs, seed=seed, n_perm=n_perm)

    resamp = resample.run(
        lambda ws: _h_a9_06_point(ws, docs),
        corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs),
    )

    guard_ok = primary["total_pairs"] >= 10 and primary["min_attainable_p"] <= 0.00625
    guard_reason = None
    if primary["total_pairs"] < 10:
        guard_reason = f"insufficient pairs ({primary['total_pairs']} < 10)"
    elif primary["min_attainable_p"] > 0.00625:
        guard_reason = f"insufficient power (1/|Omega| = {primary['min_attainable_p']:.4g} > 0.00625)"

    return {
        "hypothesis": "H-A9-06",
        "layer": "L0",
        "seed": seed,
        "n_perm": n_perm,
        "guard_ok": guard_ok,
        "guard_reason": guard_reason,
        "primary": primary,
        "secondary": prim_full["secondary"],
        "per_source": per_source,
        "resampling": resamp,
    }


# =============================================================================
# H-A9-07: Non-administrative inscriptions have longer sign-groups
# =============================================================================

def eval_register_word_length(
    doc_lengths: list[tuple[bool, list[int]]],
    *,
    seed: int = SEEDS["H-A9-07"],
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """Document-level register permutation test for mean length (non_admin - admin)."""
    eligible = [(f, ls) for f, ls in doc_lengths if ls]
    n_docs = len(eligible)
    n_na = sum(1 for f, _ in eligible if f)
    n_ad = n_docs - n_na
    if n_na == 0 or n_ad == 0:
        return {"T": math.nan, "p": math.nan, "n_docs_non_admin": n_na, "n_docs_admin": n_ad}

    doc_sum = [sum(ls) for _, ls in eligible]
    doc_cnt = [len(ls) for _, ls in eligible]
    tot_sum = sum(doc_sum)
    tot_cnt = sum(doc_cnt)

    na_sum = sum(doc_sum[i] for i, (f, _) in enumerate(eligible) if f)
    na_cnt = sum(doc_cnt[i] for i, (f, _) in enumerate(eligible) if f)
    ad_sum = tot_sum - na_sum
    ad_cnt = tot_cnt - na_cnt

    mean_na = na_sum / na_cnt
    mean_ad = ad_sum / ad_cnt
    T_obs = mean_na - mean_ad

    rng = random.Random(seed)
    order = list(range(n_docs))
    nulls: list[float] = []
    for _ in range(n_perm):
        rng.shuffle(order)
        s = 0
        c = 0
        for i in order[:n_na]:
            s += doc_sum[i]
            c += doc_cnt[i]
        nulls.append(s / c - (tot_sum - s) / (tot_cnt - c))

    return {
        "n_docs_non_admin": n_na,
        "n_docs_admin": n_ad,
        "n_groups_non_admin": na_cnt,
        "n_groups_admin": ad_cnt,
        "mean_non_admin": mean_na,
        "mean_admin": mean_ad,
        "T": T_obs,
        "p": mc_pvalue_upper(T_obs, nulls),
        "null_mean": sum(nulls) / len(nulls),
        "n_perm": n_perm,
        "seed": seed,
    }


def _test_register_length_dedup(
    doc_words: list[tuple[bool, list[tuple[str, ...]]]],
    *,
    seed: int,
    n_perm: int,
) -> dict[str, Any]:
    """Deduplicated type-level mean length difference + document-level register permutation p (N1)."""
    eligible = [(f, ws) for f, ws in doc_words if ws]
    n_docs = len(eligible)
    n_na = sum(1 for f, _ in eligible if f)
    if n_na == 0 or n_na == n_docs:
        return {"T": math.nan, "p": math.nan}

    # Group unique words by their length L into bitmasks for exact O(L_distinct) union counts
    vocab_by_len: dict[int, dict[tuple[str, ...], int]] = collections.defaultdict(dict)
    for _, ws in eligible:
        for w in ws:
            v = vocab_by_len[len(w)]
            if w not in v:
                v[w] = len(v)
    lengths = sorted(vocab_by_len)
    doc_masks: list[list[int]] = []
    for _, ws in eligible:
        m_by_l = {L: 0 for L in lengths}
        for w in ws:
            L = len(w)
            m_by_l[L] |= 1 << vocab_by_len[L][w]
        doc_masks.append([m_by_l[L] for L in lengths])

    n_lens = len(lengths)

    def _eval(na_idx: list[int], ad_idx: list[int]) -> tuple[int, float, int, float, float]:
        na_m = [0] * n_lens
        ad_m = [0] * n_lens
        for i in na_idx:
            dm = doc_masks[i]
            for j in range(n_lens):
                na_m[j] |= dm[j]
        for i in ad_idx:
            dm = doc_masks[i]
            for j in range(n_lens):
                ad_m[j] |= dm[j]
        na_cnt = na_sum = ad_cnt = ad_sum = 0
        for j, L in enumerate(lengths):
            c1 = na_m[j].bit_count()
            c2 = ad_m[j].bit_count()
            na_cnt += c1
            na_sum += L * c1
            ad_cnt += c2
            ad_sum += L * c2
        m_na = na_sum / na_cnt
        m_ad = ad_sum / ad_cnt
        return na_cnt, m_na, ad_cnt, m_ad, m_na - m_ad

    na_obs = [i for i, (f, _) in enumerate(eligible) if f]
    ad_obs = [i for i, (f, _) in enumerate(eligible) if not f]
    na_cnt, m_na, ad_cnt, m_ad, T_obs = _eval(na_obs, ad_obs)

    rng = random.Random(seed)
    order = list(range(n_docs))
    nulls: list[float] = []
    for _ in range(n_perm):
        rng.shuffle(order)
        _, _, _, _, t_val = _eval(order[:n_na], order[n_na:])
        nulls.append(t_val)

    return {
        "n_types_non_admin": na_cnt,
        "n_types_admin": ad_cnt,
        "mean_non_admin": m_na,
        "mean_admin": m_ad,
        "T": T_obs,
        "p": mc_pvalue_upper(T_obs, nulls),
        "null_mean": sum(nulls) / len(nulls),
    }


def _h_a9_07_doc_words(
    ws: list[dict], docs: dict[str, dict], *, complete_only: bool = True
) -> list[tuple[bool, list[tuple[str | None, ...]]]]:
    out: list[tuple[bool, list[tuple[str | None, ...]]]] = []
    for doc_key, doc_ws in group_document_instances(ws):
        is_na = docs[doc_key]["register"] == "non_administrative"
        if complete_only:
            grps: list[tuple[str | None, ...]] = list(complete_multi_sign_words(doc_ws))
        else:
            grps = [g.tokens for g in extract_groups(doc_ws) if g.length >= 2]
        if grps:
            out.append((is_na, grps))
    return out


def _h_a9_07_point(ws: list[dict], docs: dict[str, dict]) -> dict[str, float]:
    na_sum = na_cnt = ad_sum = ad_cnt = 0
    for is_na, grps in _h_a9_07_doc_words(ws, docs, complete_only=True):
        s = sum(len(g) for g in grps)
        c = len(grps)
        if is_na:
            na_sum += s
            na_cnt += c
        else:
            ad_sum += s
            ad_cnt += c
    if na_cnt == 0 or ad_cnt == 0:
        return {"T": math.nan, "mean_non_admin": math.nan, "mean_admin": math.nan}
    m_na = na_sum / na_cnt
    m_ad = ad_sum / ad_cnt
    return {"T": m_na - m_ad, "mean_non_admin": m_na, "mean_admin": m_ad}


def run_h_a9_07(
    witnesses: list[dict],
    docs: dict[str, dict],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-07"],
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    doc_words = _h_a9_07_doc_words(primary_ws, docs, complete_only=True)
    doc_lens = [(f, [len(w) for w in ws]) for f, ws in doc_words]
    primary = eval_register_word_length(doc_lens, seed=seed, n_perm=n_perm)

    # Secondary 1: deduplicated type-level check
    sec_dedup = _test_register_length_dedup(doc_words, seed=seed, n_perm=n_perm)  # type: ignore[arg-type]

    # Secondary 2: share of long words (len >= 5)
    long_counts = [
        (not f, sum(1 for L in ls if L >= 5), len(ls))  # _token_rate_perm_test computes False - True
        for f, ls in doc_lens
    ]
    sec_long_raw = _token_rate_perm_test(long_counts, seed=seed, n_perm=n_perm)
    sec_long = {
        "non_admin_long": sec_long_raw.get("non_ht_num"),
        "non_admin_total": sec_long_raw.get("non_ht_den"),
        "admin_long": sec_long_raw.get("ht_num"),
        "admin_total": sec_long_raw.get("ht_den"),
        "rate_non_admin": sec_long_raw.get("r_non_ht"),
        "rate_admin": sec_long_raw.get("r_ht"),
        "T": sec_long_raw.get("T"),
        "p": sec_long_raw.get("p"),
    }

    # Secondary 3: document-mean length (equal weight per eligible document)
    doc_means = [(f, sum(ls) / len(ls)) for f, ls in doc_lens]
    n_docs = len(doc_means)
    n_na = sum(1 for f, _ in doc_means if f)
    tot_m = sum(m for _, m in doc_means)
    na_m = sum(m for f, m in doc_means if f)
    T_dm = na_m / n_na - (tot_m - na_m) / (n_docs - n_na)
    rng_dm = random.Random(seed)
    vals_dm = [m for _, m in doc_means]
    nulls_dm: list[float] = []
    for _ in range(n_perm):
        rng_dm.shuffle(vals_dm)
        s = sum(vals_dm[:n_na])
        nulls_dm.append(s / n_na - (tot_m - s) / (n_docs - n_na))
    sec_doc_mean = {
        "mean_non_admin": na_m / n_na,
        "mean_admin": (tot_m - na_m) / (n_docs - n_na),
        "T": T_dm,
        "p": mc_pvalue_upper(T_dm, nulls_dm),
    }

    # Secondary 4: all multi-sign groups (including edge-broken)
    all_doc_lens = [(f, [len(w) for w in ws]) for f, ws in _h_a9_07_doc_words(primary_ws, docs, complete_only=False)]
    sec_all_multi = eval_register_word_length(all_doc_lens, seed=seed, n_perm=n_perm)

    # Per-source
    per_source = {}
    for src in SOURCES:
        if src in by_src:
            sw = _h_a9_07_doc_words(by_src[src], docs, complete_only=True)
            per_source[src] = {
                "primary": eval_register_word_length(
                    [(f, [len(w) for w in wlist]) for f, wlist in sw], seed=seed, n_perm=n_perm
                ),
                "dedup": _test_register_length_dedup(sw, seed=seed, n_perm=n_perm),  # type: ignore[arg-type]
            }

    resamp = resample.run(
        lambda ws: _h_a9_07_point(ws, docs),
        corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs),
    )

    guard_ok = (
        primary["n_docs_non_admin"] >= 15
        and primary["n_docs_admin"] >= 15
        and primary["n_groups_non_admin"] >= 30
        and primary["n_groups_admin"] >= 30
    )
    guard_reason = None if guard_ok else (
        f"insufficient data (docs non_admin={primary['n_docs_non_admin']}, admin={primary['n_docs_admin']}; "
        f"groups non_admin={primary['n_groups_non_admin']}, admin={primary['n_groups_admin']})"
    )

    return {
        "hypothesis": "H-A9-07",
        "layer": "L0",
        "seed": seed,
        "n_perm": n_perm,
        "guard_ok": guard_ok,
        "guard_reason": guard_reason,
        "primary": primary,
        "secondary": {
            "dedup_types": sec_dedup,
            "long_word_share_ge5": sec_long,
            "document_mean_length": sec_doc_mean,
            "all_multi_sign_groups": sec_all_multi,
        },
        "per_source": per_source,
        "resampling": resamp,
    }


# =============================================================================
# H-A9-08: Linear A-only simple signs (A3xx) site-restriction & A500-A699 hapaxes
# =============================================================================

def eval_site_restriction(
    doc_sites: list[str],
    sign_doc_indices: dict[str, list[int]],
    *,
    seed: int = SEEDS["H-A9-08"],
    n_perm: int = N_PERM,
) -> dict[str, Any]:
    """Document-level site-label permutation test for mean distinct sites per multi-document sign.

    Tests one-sided lower tail: T_null <= T_obs (smaller mean sites = stronger site restriction).
    """
    multi_signs = {s: idxs for s, idxs in sign_doc_indices.items() if len(idxs) >= 2}
    n_signs = len(multi_signs)
    if n_signs == 0 or not doc_sites:
        return {
            "n_multi_signs": 0,
            "T": math.nan,
            "null_mean": math.nan,
            "p": math.nan,
            "single_site_multi_count": 0,
            "single_site_multi_share": math.nan,
        }

    unique_sites = sorted(set(doc_sites))
    site_to_bit = {site: 1 << i for i, site in enumerate(unique_sites)}
    doc_bits = [site_to_bit[s] for s in doc_sites]
    sign_lists = [multi_signs[s] for s in sorted(multi_signs)]

    obs_counts: list[int] = []
    for idxs in sign_lists:
        m = 0
        for d in idxs:
            m |= doc_bits[d]
        obs_counts.append(m.bit_count())
    sum_obs = sum(obs_counts)
    T_obs = sum_obs / n_signs

    rng = random.Random(seed)
    perm_bits = list(doc_bits)
    extreme = 0
    null_sum_total = 0
    for _ in range(n_perm):
        rng.shuffle(perm_bits)
        s_tot = 0
        for idxs in sign_lists:
            m = 0
            for d in idxs:
                m |= perm_bits[d]
            s_tot += m.bit_count()
        null_sum_total += s_tot
        if s_tot <= sum_obs:
            extreme += 1

    p_lower = (1 + extreme) / (n_perm + 1)
    null_mean = (null_sum_total / n_perm) / n_signs
    single_site_multi = sum(1 for c in obs_counts if c == 1)

    return {
        "n_multi_signs": n_signs,
        "n_docs_universe": len(doc_sites),
        "n_sites_universe": len(unique_sites),
        "max_doc_freq": max(len(idxs) for idxs in sign_lists),
        "mean_doc_freq": sum(len(idxs) for idxs in sign_lists) / n_signs,
        "T": T_obs,
        "null_mean": null_mean,
        "deficit": null_mean - T_obs,
        "p": p_lower,
        "single_site_multi_count": single_site_multi,
        "single_site_multi_share": single_site_multi / n_signs,
        "n_perm": n_perm,
        "seed": seed,
    }


def _collect_sign_doc_tables(
    ws: list[dict], docs: dict[str, dict]
) -> tuple[list[str], dict[str, list[int]], collections.Counter[str]]:
    """Build document site list, sign -> sorted unique doc indices, and sign token counts."""
    doc_keys = sorted({w["doc_key"] for w in ws})
    key_to_idx = {k: i for i, k in enumerate(doc_keys)}
    doc_sites = [docs[k]["site"] for k in doc_keys]

    sign_docs: dict[str, set[int]] = collections.defaultdict(set)
    tok_counts: collections.Counter[str] = collections.Counter()
    for w, _, toks in baseline.groups(ws):
        d_idx = key_to_idx[w["doc_key"]]
        for t in toks:
            sid = base_id(t["sign_id"]) if t.get("sign_id") else None
            if sid:
                sign_docs[sid].add(d_idx)
                tok_counts[sid] += 1

    return doc_sites, {s: sorted(ds) for s, ds in sign_docs.items()}, tok_counts


def _composite_hapax_summary(
    sign_docs: dict[str, list[int]], tok_counts: collections.Counter[str]
) -> dict[str, Any]:
    a56 = [s for s in sorted(tok_counts) if is_a5_a6xx(s)]
    a8 = [s for s in sorted(tok_counts) if is_a8xx(s)]
    aaz = [s for s in sorted(tok_counts) if is_sigla_aaz(s)]

    def _stats(sids: list[str]) -> dict[str, Any]:
        n = len(sids)
        hapax_tok = sum(1 for s in sids if tok_counts[s] == 1)
        single_doc = sum(1 for s in sids if len(sign_docs[s]) == 1)
        return {
            "distinct_signs": n,
            "hapax_token_count": hapax_tok,
            "hapax_token_share": hapax_tok / n if n else math.nan,
            "single_doc_count": single_doc,
            "single_doc_share": single_doc / n if n else math.nan,
        }

    return {
        "A500_A699": _stats(a56),
        "A800_A807": _stats(a8),
        "SigLA_AAZ": _stats(aaz),
    }


def _h_a9_08_analyze_ws(
    ws: list[dict], docs: dict[str, dict], *, seed: int, n_perm: int
) -> dict[str, Any]:
    doc_sites, sign_docs, tok_counts = _collect_sign_doc_tables(ws, docs)

    a3_all = {s: idxs for s, idxs in sign_docs.items() if is_a3xx(s)}
    ab_all = {s: idxs for s, idxs in sign_docs.items() if is_ab(s)}

    primary = eval_site_restriction(doc_sites, a3_all, seed=seed, n_perm=n_perm)

    # Secondary 1: raw single-site share of all attested A3xx vs AB
    def _raw_single_site(sdict: dict[str, list[int]]) -> dict[str, Any]:
        n = len(sdict)
        one = sum(1 for idxs in sdict.values() if len({doc_sites[d] for d in idxs}) == 1)
        return {"distinct_signs": n, "single_site_count": one, "single_site_share": one / n if n else math.nan}

    # Secondary 2: AB comparator (all multi-doc AB + |D(s)|-range matched AB per N3)
    ab_comp_all = eval_site_restriction(doc_sites, ab_all, seed=seed, n_perm=n_perm)
    max_d_a3 = primary.get("max_doc_freq", 0)
    ab_matched = {s: idxs for s, idxs in ab_all.items() if 2 <= len(idxs) <= max_d_a3}
    ab_comp_matched = eval_site_restriction(doc_sites, ab_matched, seed=seed, n_perm=n_perm)

    # Secondary 3: composite hapax share
    comp_hapax = _composite_hapax_summary(sign_docs, tok_counts)

    # Secondary 4: excluding A301 and A302
    a3_no_301_302 = {s: idxs for s, idxs in a3_all.items() if s not in ("A301", "A302")}
    a3_excl = eval_site_restriction(doc_sites, a3_no_301_302, seed=seed, n_perm=n_perm)

    return {
        "primary": primary,
        "secondary": {
            "raw_single_site_a3xx": _raw_single_site(a3_all),
            "raw_single_site_ab": _raw_single_site(ab_all),
            "ab_comparator_all": ab_comp_all,
            "ab_comparator_matched_docfreq": ab_comp_matched,
            "composite_hapax": comp_hapax,
            "a3xx_excluding_A301_A302": a3_excl,
        },
    }


def _h_a9_08_point(ws: list[dict], docs: dict[str, dict]) -> dict[str, float]:
    doc_sites, sign_docs, tok_counts = _collect_sign_doc_tables(ws, docs)
    a3_multi = {s: idxs for s, idxs in sign_docs.items() if is_a3xx(s) and len(idxs) >= 2}
    if a3_multi:
        mean_sites = sum(len({doc_sites[d] for d in idxs}) for idxs in a3_multi.values()) / len(a3_multi)
    else:
        mean_sites = math.nan
    a56 = [s for s in tok_counts if is_a5_a6xx(s)]
    hapax_share = sum(1 for s in a56 if tok_counts[s] == 1) / len(a56) if a56 else math.nan
    return {
        "T": mean_sites,
        "n_a3xx_multi": float(len(a3_multi)),
        "a500_a699_hapax_share": hapax_share,
    }


def run_h_a9_08(
    witnesses: list[dict],
    docs: dict[str, dict],
    *,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    seed: int = SEEDS["H-A9-08"],
) -> dict[str, Any]:
    corpus = resample.group(witnesses)
    primary_ws = resample.primary_reading(corpus, SOURCE_ORDER)
    by_src = _split_by_source(witnesses)

    prim_full = _h_a9_08_analyze_ws(primary_ws, docs, seed=seed, n_perm=n_perm)
    primary = prim_full["primary"]

    per_source = {}
    for src in SOURCES:
        if src in by_src:
            per_source[src] = _h_a9_08_analyze_ws(by_src[src], docs, seed=seed, n_perm=n_perm)

    resamp = resample.run(
        lambda ws: _h_a9_08_point(ws, docs),
        corpus, source_order=SOURCE_ORDER, seed=seed, n=n_resample, stratum=_site_stratum(docs),
    )

    guard_ok = primary["n_multi_signs"] >= 5
    guard_reason = None if guard_ok else f"insufficient multi-document A3xx signs ({primary['n_multi_signs']} < 5)"

    return {
        "hypothesis": "H-A9-08",
        "layer": "L0",
        "seed": seed,
        "n_perm": n_perm,
        "guard_ok": guard_ok,
        "guard_reason": guard_reason,
        "primary": primary,
        "secondary": prim_full["secondary"],
        "per_source": per_source,
        "resampling": resamp,
    }
