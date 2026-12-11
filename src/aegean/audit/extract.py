"""Corpus extraction helpers for the A9.2 claims audit.

Reads Linear A witnesses solely through aegean.corpus.load (training split)
and aegean.corpus.baseline.groups(), and Linear B control words through
aegean.benchmark.inputs.linear_b_control().
"""
from __future__ import annotations

from dataclasses import dataclass

from aegean.audit.constants import linear_b_word_to_ab
from aegean.benchmark import inputs as bench_inputs
from aegean.corpus import baseline
from aegean.corpus.schema import base_id


@dataclass(frozen=True)
class ExtractedGroup:
    """One extracted sign-group (fraction signs removed)."""
    doc_key: str
    tokens: tuple[str | None, ...]
    left_intact: bool
    right_intact: bool

    @property
    def length(self) -> int:
        return len(self.tokens)

    @property
    def all_identified(self) -> bool:
        return None not in self.tokens

    @property
    def is_complete(self) -> bool:
        return self.left_intact and self.right_intact and self.all_identified


def group_document_instances(ws: list[dict]) -> list[tuple[str, list[dict]]]:
    """Split a witness list into per-document instances, preserving bootstrap duplicates.

    In primary readings, per-source slices, and reading draws, every doc_key appears
    once and this yields one (doc_key, witnesses) pair per document.
    In A1.14 bootstrap draws, the same doc_key can be sampled multiple times
    (possibly consecutively); tracking seen witness identifiers within the current
    contiguous block separates repeated draws of the same document without merging
    their witnesses together.
    """
    instances: list[tuple[str, list[dict]]] = []
    cur_key: str | None = None
    cur_source: str | None = None
    cur_ws: list[dict] = []
    cur_seen: set[tuple[str, str | None, str | None]] = set()
    for w in ws:
        key = w["doc_key"]
        src = w.get("source", "")
        sig = (src, w.get("side"), w.get("source_id"))
        if key != cur_key or src != cur_source or sig in cur_seen:
            if cur_key is not None:
                instances.append((cur_key, cur_ws))
            cur_key = key
            cur_source = src
            cur_ws = [w]
            cur_seen = {sig}
        else:
            cur_ws.append(w)
            cur_seen.add(sig)
    if cur_key is not None:
        instances.append((cur_key, cur_ws))
    return instances


def extract_groups(ws: list[dict]) -> list[ExtractedGroup]:
    """Extract all sign-groups from witnesses using aegean.corpus.baseline.groups()."""
    out: list[ExtractedGroup] = []
    for w, it, toks in baseline.groups(ws):
        ids = tuple(base_id(t["sign_id"]) if t.get("sign_id") else None for t in toks)
        left = baseline._edge_intact(it, toks[0], "left")
        right = baseline._edge_intact(it, toks[-1], "right")
        out.append(ExtractedGroup(doc_key=w["doc_key"], tokens=ids, left_intact=left, right_intact=right))
    return out


def complete_multi_sign_words(ws: list[dict]) -> list[tuple[str, ...]]:
    """All complete multi-sign groups (len >= 2, both edges intact, all tokens identified)."""
    out: list[tuple[str, ...]] = []
    for g in extract_groups(ws):
        if g.length >= 2 and g.is_complete:
            out.append(g.tokens)  # type: ignore[arg-type]
    return out


def left_intact_multi_sign_groups(ws: list[dict]) -> list[ExtractedGroup]:
    """All multi-sign groups (len >= 2) with intact left edge and identified initial token."""
    return [
        g for g in extract_groups(ws)
        if g.length >= 2 and g.left_intact and g.tokens[0] is not None
    ]


def linear_b_ab_words() -> tuple[list[tuple[str, ...]], dict]:
    """Load NeuroDecipher Linear B control words (length >= 2) mapped to canonical AB IDs."""
    lb_words, meta = bench_inputs.linear_b_control()
    ab_words = [linear_b_word_to_ab(w) for w in lb_words]
    return ab_words, meta
