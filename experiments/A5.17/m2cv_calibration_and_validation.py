"""Pre-registration calibration, lexicon-side null validation, and Rule 4 positive known-script validation for M2CV and Japanese (A5.17).

Touches ZERO Linear A hit rates and ZERO Linear B control hit rates for the four test lexicons
(Hebrew, English, Turkish, Japanese). Computes only:
1. Lexicon-side validation of the position-aware bigram null (`nulls.positional_bigram_matched_lexicon`,
   100 draws, seeds 0..99, plus 1,000-draw feasibility check on SEED_NULL=20261114) for the six new pairs.
2. M2CV threshold calibration on 1,000 uniform random strings of Linear B values (NOT Linear A, NOT the control).
3. Rule 4 positive known-script validation: Linear B words (400-word Linear A-scale subsample and full 918 words)
   matched against a 502-form Greek lexicon from `linear_b-greek.cog` vs 1,000 position-aware bigram pseudo-lexicons,
   for both M2CV (default max_distance=0.25) and M2 (default max_distance=0.25).
4. Eligibility counts ONLY (no hit rates) for M2CV on Linear A (training split, primary reading) and the
   Linear B control, for the power checks of H-A5-17 to H-A5-20.

Usage:
  python experiments/A5.17/m2cv_calibration_and_validation.py
Writes experiments/A5.17/results/m2cv-validation.json (generated).
"""
from __future__ import annotations

import collections
import json
import random
import statistics
import time
from pathlib import Path

from aegean.benchmark import inputs, lexicons as L, nulls, tier1
from aegean.benchmark.interface import Lexicon
from aegean.benchmark.m1 import M1
from aegean.benchmark.m2 import M2
from aegean.benchmark.m2cv import M2CV, M2CVRules, SIGN_CV
from aegean.corpus import load, resample

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "results/m2cv-validation.json"
COG_PATH = REPO / "data/raw/neurodecipher/480bad248782/linear_b-greek.cog"

GREEK_CV = {
    "α": "a", "ε": "e", "η": "e", "ι": "i", "ο": "o", "ω": "o", "υ": "u",
    "β": "P", "π": "P", "φ": "P",
    "γ": "K", "κ": "K", "χ": "K",
    "δ": "T", "τ": "T", "θ": "T",
    "σ": "S", "ς": "S", "ζ": "S",
    "λ": "R", "ρ": "R",
    "μ": "M", "ν": "N",
    "f": "W", "h": "H", "y": "J",
    "ξ": "KS", "ψ": "PS",
}
GREEK_DOLGO = {k: ("" if v in "aeiou" else v) for k, v in GREEK_CV.items()}


def position_tv(real, fake) -> float:
    def freq(forms):
        c = collections.Counter((len(f), i, ch) for f in forms for i, ch in enumerate(f))
        t = collections.Counter((len(f), i) for f in forms for i in range(len(f)))
        return c, t
    cr, tr = freq(real)
    cf, tf = freq(fake)
    total = sum(tr.values())
    out = 0.0
    for key in sorted(tr):
        n = tr[key]
        letters = sorted({k[2] for k in list(cr) + list(cf) if k[:2] == key})
        d = 0.5 * sum(abs(cr[key + (c,)] / n - (cf[key + (c,)] / tf[key] if tf[key] else 0)) for c in letters)
        out += n / total * d
    return out


def bigram_tv(real, fake) -> float:
    def freq(forms):
        c = collections.Counter(a + b for f in forms for a, b in zip(f, f[1:]))
        n = sum(c.values())
        return {k: v / n for k, v in c.items()}
    p, q = freq(real), freq(fake)
    return 0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in sorted(set(p) | set(q)))


def greek_lexicon_from_cog(mode: str, size: int, seed: int) -> Lexicon:
    table = GREEK_CV if mode == "cv" else GREEK_DOLGO
    min_len, max_len = (3, 8) if mode == "cv" else (2, 4)
    forms: set[str] = set()
    for line in COG_PATH.read_text(encoding="utf-8").splitlines()[1:]:
        if "\t" not in line:
            continue
        for w in line.split("\t")[1].split("|"):
            conv = "".join(table[c] for c in w if c in table)
            if min_len <= len(conv) <= max_len:
                forms.add(conv)
    ordered = sorted(forms)
    rng = random.Random(seed)
    chosen = frozenset(rng.sample(ordered, min(size, len(ordered))))
    return Lexicon(f"greek-cog-{mode}", chosen, "real", {
        "source": "NeuroDecipher linear_b-greek.cog column 2",
        "pool_size": len(ordered),
        "sample_size": len(chosen),
        "seed": seed,
    })


def main() -> None:
    t0 = time.perf_counter()
    out: dict = {}

    # 1. Lexicon-side null validation (100 draws, seeds 0..99, plus 1000-draw SEED_NULL feasibility)
    print("=== 1. Lexicon-side posbigram null validation (100 draws, seeds 0..99) ===")
    new_pairs = [
        (M1(), "japanese-verbs"),
        (M2(), "japanese-verbs-dolgo"),
        (M2CV(), "hebrew-strong-verbs-cv"),
        (M2CV(), "english-verbs-cv"),
        (M2CV(), "turkish-verbs-cv"),
        (M2CV(), "japanese-verbs-cv"),
    ]
    null_rows = []
    for method, name in new_pairs:
        real = L.REGISTRY[name]()
        prepared = method.prepare(real)
        lens = dict(sorted(collections.Counter(len(f) for f in prepared).items()))
        rows = []
        by_len_ov: dict[int, list[float]] = collections.defaultdict(list)
        for i in range(100):
            fake = nulls.positional_bigram_matched_lexicon(real, method, random.Random(i))
            fp = method.prepare(fake)
            rows.append((len(fp & prepared) / len(prepared),
                         position_tv(real.forms, fake.forms), bigram_tv(real.forms, fake.forms)))
            for ln, cnt in lens.items():
                r_ln = {f for f in prepared if len(f) == ln}
                f_ln = {f for f in fp if len(f) == ln}
                by_len_ov[ln].append(len(r_ln & f_ln) / cnt)
        # Verify 1000-draw registered stream succeeds cleanly (lexicon side only)
        t_s = time.perf_counter()
        _ = tier1.matched_lexicons(real, method, 1000, tier1.SEED_NULL, "posbigram")
        draw_1000_s = round(time.perf_counter() - t_s, 2)
        row = {
            "method": method.name,
            "lexicon": name,
            "forms": len(real),
            "forms_after_expansion": len(prepared),
            "lengths": {str(k): v for k, v in lens.items()},
            "overlap": round(statistics.fmean(r[0] for r in rows), 4),
            "overlap_by_length": {str(k): round(statistics.fmean(v), 4) for k, v in sorted(by_len_ov.items())},
            "position_tv": round(statistics.fmean(r[1] for r in rows), 4),
            "bigram_tv": round(statistics.fmean(r[2] for r in rows), 4),
            "draw_1000_sec": draw_1000_s,
        }
        null_rows.append(row)
        print(f"  {method.name:4s} {name:24s} n={len(real)} exp={len(prepared)} ov={row['overlap']:.3f} "
              f"posTV={row['position_tv']:.3f} biTV={row['bigram_tv']:.3f} (1000 draws: {draw_1000_s}s)")
    out["null_validation"] = null_rows

    # 2. M2CV threshold calibration on 1,000 uniform random strings of Linear B values
    print("\n=== 2. M2CV threshold calibration on 1,000 uniform random Linear B strings ===")
    cal_rng = random.Random(20261212)
    signs = sorted(SIGN_CV)
    # Match M2 calibration design: 1,000 uniform random Linear B sign strings (lengths 2..5 uniform)
    rand_groups = [tuple(cal_rng.choice(signs) for _ in range(cal_rng.choice((2, 3, 4, 5)))) for _ in range(1000)]
    cv_lexicons = {name: L.REGISTRY[name]() for name in (
        "hebrew-strong-verbs-cv", "english-verbs-cv", "turkish-verbs-cv", "japanese-verbs-cv"
    )}
    cal_rows = []
    for theta in (0.0, 0.20, 0.25, 1 / 3):
        m = M2CV(M2CVRules(max_distance=theta))
        entry = {"max_distance": round(theta, 4), "lexicons": {}}
        t_th = time.perf_counter()
        for name, real in cv_lexicons.items():
            real_rate = tier1.hit_rate(m, rand_groups, m.prepare(real))
            nulls_20 = tier1.matched_lexicons(real, m, 20, 20261212, "posbigram")
            null_rates = [tier1.hit_rate(m, rand_groups, m.prepare(nl)) for nl in nulls_20]
            entry["lexicons"][name] = {
                "real_rate": round(real_rate, 4),
                "null_mean": round(statistics.fmean(null_rates), 4),
            }
        entry["sec"] = round(time.perf_counter() - t_th, 2)
        cal_rows.append(entry)
        summary = " | ".join(f"{k.split('-')[0]}={v['real_rate']:.3f}/{v['null_mean']:.3f}" for k, v in entry["lexicons"].items())
        print(f"  theta={theta:.4f} ({entry['sec']}s): {summary}")
    out["calibration_random_strings"] = {
        "n_strings": 1000, "lengths": [2, 3, 4, 5], "seed": 20261212, "n_null": 20, "rows": cal_rows
    }

    # 3. Rule 4 positive known-script validation: Linear B <-> Greek (400-word Linear A scale & full 918 words)
    print("\n=== 3. Rule 4 positive known-script validation: Linear B <-> Greek (K=1,000 posbigram null) ===")
    lb_all, _ = inputs.linear_b_control()
    sub_rng = random.Random(20261212)
    lb_400 = sorted(sub_rng.sample(lb_all, 400))
    val_rows = []
    for method, mode in ((M2CV(), "cv"), (M2(), "dolgo")):
        greek = greek_lexicon_from_cog(mode, size=502, seed=20261212)
        t_v = time.perf_counter()
        null_1000 = tier1.matched_lexicons(greek, method, 1000, 20261213, "posbigram")
        tbl = tier1.HitTable(method, lb_all, greek, null_1000)
        res_400 = tbl.compare(lb_400)
        res_all = tbl.compare(lb_all)
        dt = round(time.perf_counter() - t_v, 2)
        vrow = {
            "method": method.name,
            "lexicon": greek.name,
            "lexicon_forms": len(greek),
            "lexicon_pool": greek.meta["pool_size"],
            "n_null": 1000,
            "seed_null": 20261213,
            "sec": dt,
            "linear_b_400": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res_400.items()},
            "linear_b_all": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res_all.items()},
        }
        val_rows.append(vrow)
        print(f"  {method.name:4s} ({dt}s) | LB(400, n_el={res_400['n']}): real={res_400['real']:.3f} "
              f"null={res_400['false_positive_rate']:.3f} excess={res_400['excess']:+.3f} p={res_400['p']:.4f}")
        print(f"       | LB(all, n_el={res_all['n']}): real={res_all['real']:.3f} "
              f"null={res_all['false_positive_rate']:.3f} excess={res_all['excess']:+.3f} p={res_all['p']:.4f}")
    out["rule4_positive_validation"] = val_rows

    # 4. Eligibility counts ONLY (zero hit rates!) for M2CV on Linear A primary and Linear B control
    print("\n=== 4. M2CV eligibility counts ONLY (no hit rates) ===")
    m2cv = M2CV()
    corpus = resample.group(load.witnesses())
    primary = resample.primary_reading(corpus, tier1.SOURCE_ORDER)
    la_groups = inputs.unique([g for _, g in inputs.linear_a_groups(primary)])
    la_el = [g for g in la_groups if m2cv.eligible(g)]
    lb_el = [g for g in lb_all if m2cv.eligible(g)]
    la_sk_lens = dict(sorted(collections.Counter(len(m2cv.skeleton(g)) for g in la_el).items()))
    lb_sk_lens = dict(sorted(collections.Counter(len(m2cv.skeleton(g)) for g in lb_el).items()))
    out["eligibility_m2cv"] = {
        "linear_a_primary_distinct": len(la_groups),
        "linear_a_primary_eligible": len(la_el),
        "linear_a_skeleton_lengths": {str(k): v for k, v in la_sk_lens.items()},
        "linear_b_control_distinct": len(lb_all),
        "linear_b_control_eligible": len(lb_el),
        "linear_b_skeleton_lengths": {str(k): v for k, v in lb_sk_lens.items()},
    }
    print(f"  Linear A primary: {len(la_el)} / {len(la_groups)} eligible; CV lengths: {la_sk_lens}")
    print(f"  Linear B control: {len(lb_el)} / {len(lb_all)} eligible; CV lengths: {lb_sk_lens}")

    out["total_sec"] = round(time.perf_counter() - t0, 2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nWrote {OUT} in {out['total_sec']}s")


if __name__ == "__main__":
    main()
