"""Statistical utilities for the A9.2 claims audit.

Provides Benjamini-Hochberg FDR adjustment (fixed batch size m), Phipson-Smyth
Monte Carlo p-values, exact Poisson-binomial upper-tail p-values (for H-A9-01
exact cross-checks and fast A1.14 resampling diagnostics), and exact Mahonian
convolution (for H-A9-06 exact permutation enumeration).
"""
from __future__ import annotations

import itertools
import math

TIE_TOL: float = 1e-12


def bh_adjust(pvalues: list[float]) -> list[float]:
    """Benjamini-Hochberg step-up adjusted p-values in the original input order.

    Keeps m = len(pvalues) fixed (consistent with aegean.benchmark.batch.bh_adjust).
    """
    m = len(pvalues)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvalues[i])
    adj = [0.0] * m
    running = 1.0
    for rank, i in reversed(list(enumerate(order, 1))):
        running = min(running, pvalues[i] * m / rank)
        adj[i] = running
    return adj


def mc_pvalue_upper(obs: float, nulls: list[float], tol: float = TIE_TOL) -> float:
    """Phipson-Smyth one-sided upper Monte Carlo p-value: (1 + #{null >= obs}) / (R + 1)."""
    if not nulls:
        return math.nan
    extreme = sum(1 for x in nulls if x >= obs - tol)
    return (1 + extreme) / (len(nulls) + 1)


def mc_pvalue_lower(obs: float, nulls: list[float], tol: float = TIE_TOL) -> float:
    """Phipson-Smyth one-sided lower Monte Carlo p-value: (1 + #{null <= obs}) / (R + 1)."""
    if not nulls:
        return math.nan
    extreme = sum(1 for x in nulls if x <= obs + tol)
    return (1 + extreme) / (len(nulls) + 1)


def mc_pvalue_two_sided(obs: float, nulls: list[float], tol: float = TIE_TOL) -> tuple[float, float, float]:
    """Return (p_upper, p_lower, p_two_sided) with p_two_sided = min(1, 2 * min(p_upper, p_lower))."""
    pu = mc_pvalue_upper(obs, nulls, tol=tol)
    pl = mc_pvalue_lower(obs, nulls, tol=tol)
    if math.isnan(pu) or math.isnan(pl):
        return (math.nan, math.nan, math.nan)
    return (pu, pl, min(1.0, 2.0 * min(pu, pl)))


def poisson_binomial_upper_p(probs: list[float], observed_count: int) -> float:
    """Exact P(sum_i Bernoulli(p_i) >= observed_count) via dynamic programming."""
    if observed_count <= 0:
        return 1.0
    n = len(probs)
    if observed_count > n:
        return 0.0
    dp = [0.0] * (n + 1)
    dp[0] = 1.0
    for idx, p in enumerate(probs):
        q = 1.0 - p
        # Update from high to low in place
        for k in range(idx + 1, 0, -1):
            dp[k] = dp[k] * q + dp[k - 1] * p
        dp[0] *= q
    return min(1.0, max(0.0, sum(dp[observed_count:])))


_MAHONIAN_CACHE: dict[int, dict[int, int]] = {}


def mahonian_counts(k: int) -> dict[int, int]:
    """Exact count of permutations of {1..k} having c concordant pairs (a < b and p[a] < p[b]).

    Sum of values equals k!. Computed once per k by exact enumeration for small k
    and dynamic programming for larger k.
    """
    if k in _MAHONIAN_CACHE:
        return _MAHONIAN_CACHE[k]
    if k < 0:
        raise ValueError(f"k must be >= 0, got {k}")
    if k <= 1:
        res = {0: 1}
    elif k <= 7:
        counts: dict[int, int] = {}
        for perm in itertools.permutations(range(k)):
            c = sum(1 for a in range(k) for b in range(a + 1, k) if perm[a] < perm[b])
            counts[c] = counts.get(c, 0) + 1
        res = counts
    else:
        prev = mahonian_counts(k - 1)
        counts = {}
        for c_prev, mult in prev.items():
            for add in range(k):
                c_new = c_prev + add
                counts[c_new] = counts.get(c_new, 0) + mult
        res = counts
    _MAHONIAN_CACHE[k] = res
    return res


def exact_slot_order_pvalue(ks: list[int], observed_concordant: int) -> tuple[int, int, float]:
    """Exact (extreme_configs, total_configs, p_value) for within-document slot permutations.

    Given per-document slot counts `ks`, computes the exact number of configurations
    in Omega (|Omega| = prod k_d!) whose total concordant pairs >= observed_concordant.
    """
    dist: dict[int, int] = {0: 1}
    total = 1
    for k in ks:
        total *= math.factorial(k)
        mk = mahonian_counts(k)
        nxt: dict[int, int] = {}
        for c1, m1 in dist.items():
            for c2, m2 in mk.items():
                key = c1 + c2
                nxt[key] = nxt.get(key, 0) + m1 * m2
        dist = nxt
    extreme = sum(mult for c, mult in dist.items() if c >= observed_concordant)
    return extreme, total, extreme / total
