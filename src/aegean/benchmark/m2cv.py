"""Method M2CV: full consonant+vowel sound-class matching with Dolgopolsky consonants and five vowels (plan A5.3 / A5.17).

Extends M2 (`aegean.benchmark.m2`) by retaining vowels alongside Dolgopolsky's ten consonant classes,
representing the family of proposals that compare full syllabary spellings (consonants and vowels)
against full-word lexicons without claim-specific affix menus or unwritten-radical licences.

1. A sign-group is read in conventional Linear B values (L1) and becomes a string in a 15-symbol
   sound-class alphabet (`SIGN_CV`):
   - 10 Dolgopolsky consonant classes (uppercase: P, T, S, K, M, N, R, W, J, H), identical to M2;
   - 5 vowel classes (lowercase: a, e, i, o, u), from the conventional Linear B vowel values.
   A sign with no Linear B value (*301, *56 ...) makes the group not eligible.
2. A lexicon form is a string in the same 15-symbol alphabet, converted from the language's own
   sounds by a `*-cv` loader in `aegean.benchmark.lexicons`.
3. A sign-group matches if some lexicon form is within normalised edit distance `max_distance` of
   it: Levenshtein distance divided by the longer length. The threshold is fixed in `M2CVRules`
   (default 0.25, matching M2) and in the hypothesis that runs M2CV.

Exact fast matching uses a SymSpell deletion index (depth <= 2, indexing each form at depth d only
when d <= theta * (len(form) + d), with linear-time d <= 1 and banded early-exit Levenshtein
verification) plus a length-filtered exact scan whenever allowed edit distance exceeds 2.
"""
from __future__ import annotations

import collections
from dataclasses import asdict, dataclass
from functools import lru_cache
from typing import Any

from aegean.benchmark.interface import Match, Method, SignGroup
from aegean.benchmark.m2 import DOLGO_CLASSES, SIGN_DOLGO, levenshtein

VOWEL_CLASSES = "aeiou"
CV_CLASSES = DOLGO_CLASSES + VOWEL_CLASSES

_CV_CONS = {
    "": "", "D": "T", "J": "J", "K": "K", "M": "M", "N": "N", "P": "P",
    "Q": "K", "R": "R", "S": "S", "T": "T", "W": "W", "Z": "S",
}
SIGN_CV: dict[str, str] = {}
for _v in ("A", "E", "I", "O", "U"):
    for _c, _cls in _CV_CONS.items():
        SIGN_CV[_c + _v] = _cls + _v.lower()
SIGN_CV.update({
    "A2": "Ha", "A3": "ai", "AU": "au",
    "DWE": "TWe", "DWO": "TWo", "NWA": "NWa", "PTE": "PTe",
    "PU2": "Pu", "RA2": "RJa", "RA3": "Rai", "RO2": "RJo",
    "SWA": "SWa", "SWI": "SWi", "TA2": "TJa", "TWE": "TWe", "TWO": "TWo",
})
assert set(SIGN_CV) == set(SIGN_DOLGO), "SIGN_CV and SIGN_DOLGO must cover the exact same sign values"


@dataclass(frozen=True)
class M2CVRules:
    """Every free parameter of M2CV."""
    # Normalised Levenshtein distance allowed. 0.25 (1/4) matches M2Rules.max_distance; calibrated on
    # uniform random Linear B strings and validated on Linear B -> Greek before any run on Linear A.
    max_distance: float = 0.25
    min_skeleton: int = 3   # minimum CV-class string length (e.g. V-CV = 3, CV-CV = 4)
    min_group: int = 2      # minimum number of Linear B signs

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


def levenshtein_at_most(a: str, b: str, k: int) -> bool:
    """Exact check whether Levenshtein distance between `a` and `b` is <= `k`."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > k:
        return False
    if k <= 0:
        return False
    if k == 1:
        if la == lb:
            for i in range(la):
                if a[i] != b[i]:
                    return a[i + 1:] == b[i + 1:]
            return True
        if la < lb:
            a, b, la, lb = b, a, lb, la
        for i in range(lb):
            if a[i] != b[i]:
                return a[i + 1:] == b[i:]
        return True
    # Banded Levenshtein DP with early row-minimum exit.
    inf = k + 1
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, 1):
        j_lo = max(1, i - k)
        j_hi = min(lb, i + k)
        cur = [inf] * (lb + 1)
        if j_lo == 1:
            cur[0] = i
        row_min = cur[0]
        for j in range(j_lo, j_hi + 1):
            cost = prev[j - 1] + (0 if ca == b[j - 1] else 1)
            v = prev[j] + 1
            if v < cost:
                cost = v
            v = cur[j - 1] + 1
            if v < cost:
                cost = v
            cur[j] = cost
            if cost < row_min:
                row_min = cost
        if row_min > k:
            return False
        prev = cur
    return prev[lb] <= k


@lru_cache(maxsize=None)
def _deletions_exact(s: str, depth: int) -> tuple[str, ...]:
    """Distinct strings obtained by deleting up to `depth` characters from `s`."""
    out = {s}
    frontier = {s}
    for _ in range(depth):
        nxt = set()
        for x in frontier:
            if len(x) <= 1:
                continue
            for i in range(len(x)):
                nxt.add(x[:i] + x[i + 1:])
        nxt -= out
        out |= nxt
        frontier = nxt
    return tuple(out)


def _max_allowed_edits(qlen: int, max_form_len: int, theta: float) -> int:
    """Upper bound on Levenshtein distance d for any match between a string of length qlen
    and a lexicon form of length <= max_form_len under d <= theta * max(qlen, flen).
    """
    if theta <= 0:
        return 0
    upper_flen = min(max_form_len, int(qlen / (1.0 - theta) + 1e-12))
    return int(theta * max(qlen, upper_flen) + 1e-12)


class _DeletionIndex:
    """Exact SymSpell deletion index up to depth 2 for a prepared lexicon.

    A lexicon form `f` of length `fl` can match a query at edit distance `d` only if
    `d <= theta * (fl + d)`. Indexing `f` at depth `d` only when this holds keeps the
    depth-2 table restricted to longer forms (for theta = 0.25, fl >= 6) with small buckets.
    """

    def __init__(self, prepared: frozenset[str], theta: float, max_depth: int = 2) -> None:
        self.by_len: dict[int, list[str]] = collections.defaultdict(list)
        self.max_len = 0
        self.index_d1: dict[str, list[str]] = collections.defaultdict(list)
        self.index_d2: dict[str, list[str]] = collections.defaultdict(list)
        for f in prepared:
            fl = len(f)
            if fl > self.max_len:
                self.max_len = fl
            self.by_len[fl].append(f)
            if max_depth >= 1 and 1 <= theta * (fl + 1) + 1e-12:
                for d in _deletions_exact(f, 1):
                    self.index_d1[d].append(f)
            if max_depth >= 2 and 2 <= theta * (fl + 2) + 1e-12:
                for d in _deletions_exact(f, 2):
                    self.index_d2[d].append(f)


class M2CV(Method):
    """Dolgopolsky consonant + 5-vowel sound-class matching behind the benchmark interface."""

    name = "M2CV"
    layer = "L1"

    def __init__(self, rules: M2CVRules | None = None) -> None:
        self.rules = rules or M2CVRules()
        if not 0 <= self.rules.max_distance < 1:
            raise ValueError("max_distance must be in [0, 1)")
        self._sk_cache: dict[SignGroup, str | None] = {}

    def skeleton(self, group: SignGroup) -> str | None:
        """The group's CV sound-class string, or None if a sign has no Linear B value."""
        if group in self._sk_cache:
            return self._sk_cache[group]
        out = []
        for s in group:
            c = SIGN_CV.get(s.upper())
            if c is None:
                self._sk_cache[group] = None
                return None
            out.append(c)
        res = "".join(out)
        self._sk_cache[group] = res
        return res

    def eligible(self, group: SignGroup) -> bool:
        sk = self.skeleton(group)
        return len(group) >= self.rules.min_group and sk is not None and len(sk) >= self.rules.min_skeleton

    def allowed(self, a: str, b: str) -> bool:
        k = int(self.rules.max_distance * max(len(a), len(b)) + 1e-12)
        return levenshtein_at_most(a, b, k)

    def match(self, group: SignGroup, prepared: frozenset[str]) -> Match | None:
        if not self.eligible(group):
            return None
        sk = self.skeleton(group)
        assert sk is not None
        theta = self.rules.max_distance
        best = None
        for f in prepared:
            k = int(theta * max(len(sk), len(f)) + 1e-12)
            if abs(len(f) - len(sk)) > k:
                continue
            d = levenshtein(sk, f)
            if d <= k:
                if best is None or (d, f) < best:
                    best = (d, f)
        return None if best is None else Match(group, best[1], {"skeleton": sk, "distance": best[0]})

    def _matches_any(self, sk: str, idx: _DeletionIndex, prepared: frozenset[str]) -> bool:
        if sk in prepared:
            return True
        theta = self.rules.max_distance
        if theta == 0:
            return False
        qlen = len(sk)
        dmax = _max_allowed_edits(qlen, idx.max_len, theta)
        if dmax == 0:
            return False
        # Distance <= 1 via index_d1 (fast linear check).
        seen1: set[str] = set()
        for qd in _deletions_exact(sk, 1):
            for f in idx.index_d1.get(qd, ()):
                if f in seen1:
                    continue
                seen1.add(f)
                fl = len(f)
                if abs(fl - qlen) <= 1 and 1 <= theta * max(qlen, fl) + 1e-12:
                    if levenshtein_at_most(sk, f, 1):
                        return True
        if dmax == 1:
            return False
        # Distance == 2 via index_d2 (only forms with 2 <= theta * (fl + 2)).
        if dmax == 2:
            seen2: set[str] = set()
            for qd in _deletions_exact(sk, 2):
                for f in idx.index_d2.get(qd, ()):
                    if f in seen2:
                        continue
                    seen2.add(f)
                    fl = len(f)
                    if abs(fl - qlen) <= 2 and 2 <= theta * max(qlen, fl) + 1e-12:
                        if levenshtein_at_most(sk, f, 2):
                            return True
            return False
        # Exact length-filtered scan for long queries where allowed edits exceed 2.
        lo, hi = max(1, qlen - dmax), qlen + dmax
        for fl in range(lo, hi + 1):
            k = int(theta * max(qlen, fl) + 1e-12)
            if abs(fl - qlen) > k:
                continue
            for f in idx.by_len.get(fl, ()):
                if levenshtein_at_most(sk, f, k):
                    return True
        return False

    def hits(self, groups: list[SignGroup], prepared: frozenset[str]) -> list[bool]:
        theta = self.rules.max_distance
        if theta == 0:
            return [self.eligible(g) and (self.skeleton(g) in prepared) for g in groups]
        max_qlen = max((len(sk) for g in groups if (sk := self.skeleton(g)) is not None), default=0)
        max_flen = max((len(f) for f in prepared), default=0)
        max_d = _max_allowed_edits(max_qlen, max_flen, theta)
        idx = _DeletionIndex(prepared, theta, max_depth=min(2, max_d))
        return [
            self.eligible(g) and self._matches_any(self.skeleton(g), idx, prepared)  # type: ignore[arg-type]
            for g in groups
        ]

    def degrees_of_freedom(self) -> dict[str, Any]:
        return {
            "sign_value_mergers": {
                "classes": "Dolgopolsky (10 consonant classes) + 5 vowels (a, e, i, o, u)",
                "merged": "voicing; place within consonant class; t/d; affricates with velars; v with w; r with l "
                          "(also Linear B r); vowel length/quality projected to 5 vowels",
            },
            "vowel_signs": {"readings_per_sign": 1, "note": "retained as vowel classes (a, e, i, o, u); a2 is Ha, a3 is ai, au is au"},
            "unwritten_radicals": {"note": "none, except through the edit distance"},
            "doubled_signs": {"collapse": False},
            "affix_menus": {"prefixes": 0, "suffixes": 0},
            "edit_distance": {"max_normalised": self.rules.max_distance},
            "languages_pooled": {"count": 1, "note": "set by the lexicon passed in, not by the method"},
        }
