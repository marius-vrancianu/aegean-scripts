"""Linear B control corpus (A1.10; plan §0.7, Rule 4).

Builds a structured, tablet-level Linear B control corpus and companion lexicon from:
  - data/raw/linearb.xyz/84e0b00ec002/LinearBInscriptions.js  (DAMOS transcriptions, CC BY-NC-SA 4.0)
  - data/raw/linearb.xyz/84e0b00ec002/lexicon.js              (linear-b.kinezika.com lexicon)
  - data/raw/linearb-words/50099082190f/words.csv             (deaditerranean / DMG2 role cross-check)
  - (optional) data/raw/neurodecipher/480bad248782/linear_b-greek.names.cog

Usage:
  python data/raw/linearb.xyz/fetch.py
  python data/raw/linearb-words/fetch.py
  python -m aegean.corpus.linearb

Writes under data/processed/linearb/:
  tablets.jsonl    (gitignored) one structured JSON object per Linear B document
  lexicon.jsonl    (gitignored) combined word-level glosses & source-explicit role flags
  MANIFEST.json    (committed)  input/output SHA-256 hashes, counts, licence notice
  README.md        (committed)  generated notice and CC BY-NC-SA 4.0 attribution
and docs/reports/A1.10-linearb-control.md (committed).

Important data-quality rule:
  In mwenge/linearb.xyz, DAMOS's ASCII transliteration (`transliteratedWords` /
  `parsedInscription`) is primary and Unicode `words` is generated from it.
  62 numerals in `words` carry an upstream Unicode-encoding bug (e.g. `72` -> 74
  on KN Dd 1366 where 72 + 27 + 1 = 100). Numerals are therefore parsed as exact
  integers from `transliteratedWords`, cross-checked against Unicode Aegean numbers,
  and flagged with `"unicode_numeral_mismatch"` when they differ.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import sys
import unicodedata as ud
from fractions import Fraction
from pathlib import Path
from typing import Iterator

REPO = Path(__file__).resolve().parents[3]
RAW_LINEARB = REPO / "data/raw/linearb.xyz/84e0b00ec002"
RAW_WORDS = REPO / "data/raw/linearb-words/50099082190f/words.csv"
RAW_ND_NAMES = REPO / "data/raw/neurodecipher/480bad248782/linear_b-greek.names.cog"
OUT_DIR = REPO / "data/processed/linearb"
TABLETS_PATH = OUT_DIR / "tablets.jsonl"
LEXICON_PATH = OUT_DIR / "lexicon.jsonl"
MANIFEST_PATH = OUT_DIR / "MANIFEST.json"
REPORT_PATH = REPO / "docs/reports/A1.10-linearb-control.md"

EXPECTED_INPUT_SHA256 = {
    "LinearBInscriptions.js": "0967d75699b814888f47e7abff3e0b40e5e3aaa2cc67983bfcc371925fa5c1cf",
    "lexicon.js": "0a9c71829dfb5c45ed0b68fbe9ef5c1e6c5e7569ec229c22b521461d063ebf6c",
    "words.csv": "46fd41a0ec20c76e8905f8bc106cfaaa47208075ea46b29252987b66a01891ce",
}

LICENCE = (
    "Transcriptions and metadata derived from DAMOS (Database of Mycenaean at Oslo, "
    "https://damos.hf.uio.no, CC BY-NC-SA 4.0) via mwenge/linearb.xyz (pinned commit 84e0b00ec002); "
    "CC BY-NC-SA 4.0 terms apply to derived corpus files. Lexicon inputs from "
    "linear-b.kinezika.com and InsiderPhD/Linear-B-Dataset (no licence stated; fetched, never committed)."
)

# Exact Aegean number codepoints (U+10107..U+10133)
AEGEAN_NUMERALS: dict[str, int] = {
    chr(0x10107 + i): ((i % 9) + 1) * (10 ** (i // 9)) for i in range(45)
}

# Exact Linear B weight & capacity subunits (Ventris & Chadwick 1973; exact Fraction ratios)
# Ratios are relative to the major unit of their system (L for weight, dry/liquid major unit for capacity).
MEASURE_INFO: dict[str, dict[str, str]] = {
    "L": {"measure_class": "weight", "ratio_to_major": str(Fraction(1, 1)), "codepoint": "U+10137"},
    "M": {"measure_class": "weight", "ratio_to_major": str(Fraction(1, 30)), "codepoint": "U+10138"},
    "N": {"measure_class": "weight", "ratio_to_major": str(Fraction(1, 120)), "codepoint": "U+10139"},
    "P": {"measure_class": "weight", "ratio_to_major": str(Fraction(1, 1440)), "codepoint": "U+1013A"},
    "Q": {"measure_class": "weight", "ratio_to_major": str(Fraction(1, 8640)), "codepoint": "U+1013B"},
    "T": {"measure_class": "dry", "ratio_to_major": str(Fraction(1, 10)), "codepoint": "U+1013C"},
    "S": {"measure_class": "liquid", "ratio_to_major": str(Fraction(1, 3)), "codepoint": "U+1013D"},
    "V": {"measure_class": "dry_or_liquid", "ratio_to_major": "1/60_dry_or_1/18_liquid", "codepoint": "U+1013E"},
    "Z": {"measure_class": "dry_or_liquid", "ratio_to_major": "1/240_dry_or_1/72_liquid", "codepoint": "U+1013F"},
}

# Full Latin ideogram names that share a Unicode syllabogram codepoint (e.g. OVIS=qi B021, BOS=mu B023)
# or lack a dedicated Unicode codepoint (GAL, GUP, JAC). These are logograms, never abbreviations.
NAMED_LOGOGRAMS = frozenset({
    "OVIS", "BOS", "CAP", "SUS", "EQU", "CERV", "CROC", "FAR", "GRA", "HORD",
    "OLIV", "OLE", "VIN", "CYP", "AROM", "KAPO", "LANA", "TELA", "TUN", "VIR",
    "MUL", "AES", "AUR", "ROTA", "BIG", "CUR", "CAPS", "ARM", "GALEA", "GAL",
    "GUP", "JAC", "LUNA", "MAL", "PYC", "KUP", "HAS", "PUG", "SAG", "ALV",
    "ARB", "CORN", "CORNU", "D", "F", "M", "N", "P", "S", "T", "V", "Z", "L", "Q",
})

# Standard Linear B syllabogram transliteration values (built dynamically from Unicode U+10000..U+1005D)
CP_TO_SIGN_ID: dict[str, str] = {}
CP_TO_SYLL_VAL: dict[str, str] = {}
SYLL_VALS_UPPER: set[str] = set()

for _cp in range(0x10000, 0x100FB):
    _ch = chr(_cp)
    _name = ud.name(_ch, "")
    if _name.startswith("LINEAR B SYLLABLE ") or _name.startswith("LINEAR B SYMBOL "):
        _parts = _name.split()
        _sid = _parts[3]  # e.g. B008, B022
        CP_TO_SIGN_ID[_ch] = _sid
        if len(_parts) == 5:
            _val = _parts[4].lower()
        else:
            _val = f"*{int(_sid[1:])}"
        CP_TO_SYLL_VAL[_ch] = _val
        SYLL_VALS_UPPER.add(_val.upper())
    elif _name.startswith("LINEAR B IDEOGRAM "):
        _parts = _name.split()
        CP_TO_SIGN_ID[_ch] = _parts[3]  # e.g. B100, B106M, B120, B201

# Unnumbered DAMOS syllabogram transliteration variants also used as abbreviations
SYLL_VALS_UPPER |= {"A2", "A3", "AU", "DWE", "DWO", "NWA", "PTE", "PU2", "RA2", "RA3", "RO2", "TA2", "TWO"}

DIVIDER_TOKENS = frozenset({"/", "//", ",", "𐄀", "𐄁"})
VACAT_TOKENS = frozenset({
    "vac.", "vacat", "vest.", "vest", "vestigia", "mut.", "mutila", "deest", "desunt",
})
OPEN_BRACKETS = frozenset({"["})
CLOSE_BRACKETS = frozenset({"]"})
ITEM_KINDS = ("word", "abbrev", "logogram", "measure", "numeral", "divider", "vacat", "marker")

# Label parser: e.g. "KN Fp(1) 1 + 31", "KN Dl(1a) 946 + fr.", "PY Ta 641", "MY Oe 106"
_LABEL_RE = re.compile(r"^([A-Z]{2,3})\s+([A-Z][a-z]?(?:\([0-9a-zA-Z]+\))?)(?=\s|$)")
_SEALING_SERIES_RE = re.compile(r"^W[a-z]?$")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_js_map(path: Path) -> list[list]:
    raw = path.read_text(encoding="utf-8")
    m = re.search(r"new Map\(\s*(\[.*\])\s*\)", raw, re.S)
    if not m:
        raise ValueError(f"Could not locate JS Map array in {path}")
    return json.loads(m.group(1))


def _has_linearb_unicode(u: str) -> bool:
    return any(0x10000 <= ord(ch) <= 0x1013F for ch in u)


def _extract_sign_ids(u: str) -> list[str]:
    return [CP_TO_SIGN_ID[ch] for ch in u if ch in CP_TO_SIGN_ID]


def _parse_site_and_support(raw_site: str, label: str) -> tuple[str, str, str, str | None, str | None, str | None]:
    """Return (site_code, site, support, series, series_base, series_prefix)."""
    is_vase = raw_site.startswith("Vases - ")
    site = raw_site.removeprefix("Vases - ").strip() if is_vase else raw_site.strip()
    lbl = label.strip()
    m = _LABEL_RE.match(lbl)
    if m:
        site_code = m.group(1)
        series = m.group(2)
        series_base = re.sub(r"\([^)]+\)$", "", series)
        series_prefix = series_base[0]
    else:
        parts = lbl.split()
        site_code = parts[0] if parts else ""
        series = None
        series_base = None
        series_prefix = None

    if is_vase or series_base == "Z":
        support = "vase"
    elif series_base and _SEALING_SERIES_RE.match(series_base):
        support = "sealing"
    else:
        support = "tablet"
    return site_code, site, support, series, series_base, series_prefix


def _parse_logogram_fields(t: str) -> tuple[str, str | None, list[str]]:
    """Decompose a logogram/ligature transliteration into (base_logogram, variant, adjuncts).

    Examples:
      "OVIS:m"     -> ("OVIS", "m", [])
      "TELA;1+TE"  -> ("TELA", "1", ["TE"])
      "OLE+PA"     -> ("OLE", None, ["PA"])
      "*212VAS+U"  -> ("*212VAS", None, ["U"])
      "GRA"        -> ("GRA", None, [])
    """
    parts = t.split("+")
    head = parts[0]
    adjuncts = [p for p in parts[1:] if p]
    variant = None
    m = re.match(r"^([^:;]+)[:;](.+)$", head)
    if m:
        base, variant = m.group(1), m.group(2)
    else:
        base = head
    return base, variant, adjuncts


def _classify_token(u: str, t: str) -> dict | None:
    """Classify a single (unicode, translit) token pair into an item dict (or None to skip)."""
    t_clean = t.strip()
    if not t_clean or t_clean == "\r":
        return None

    # 1. Dividers
    if t_clean in DIVIDER_TOKENS:
        return {"kind": "divider", "translit": t_clean, "unicode": u}

    # 2. Vacat / vestigia / lacuna words
    if t_clean.lower() in VACAT_TOKENS:
        return {"kind": "vacat", "translit": t_clean, "unicode": u}

    # 3. Exact integer numerals (primary source: DAMOS transliteratedWords)
    if re.fullmatch(r"\d+", t_clean):
        val = int(t_clean)
        flags: list[str] = []
        if u and all(ch in AEGEAN_NUMERALS for ch in u):
            u_val = sum(AEGEAN_NUMERALS[ch] for ch in u)
            if u_val != val:
                flags.append("unicode_numeral_mismatch")
        elif val > 0:
            flags.append("unicode_numeral_mismatch")
        item: dict = {
            "kind": "numeral",
            "translit": t_clean,
            "unicode": u,
            "numeral_value": val,
        }
        if flags:
            item["flags"] = flags
        return item

    # 4. Measure / weight subunits (L, M, N, P, Q, T, S, V, Z)
    if t_clean in MEASURE_INFO and (
        any(0x10137 <= ord(ch) <= 0x1013F for ch in u) or t_clean == "Q"
    ):
        info = MEASURE_INFO[t_clean]
        return {
            "kind": "measure",
            "translit": t_clean,
            "unicode": u,
            "unit": t_clean,
            "measure_class": info["measure_class"],
            "ratio_to_major": info["ratio_to_major"],
        }

    has_lb = _has_linearb_unicode(u)
    sign_ids = _extract_sign_ids(u)

    # 5. Ligatures (logogram + adjunct, e.g. TELA;1+TE, OLE+PA, *212VAS+U, OVIS+TA)
    if "+" in t_clean and (has_lb or t_clean[0].isupper() or t_clean[0] == "*"):
        base, variant, adjuncts = _parse_logogram_fields(t_clean)
        return {
            "kind": "logogram",
            "translit": t_clean,
            "unicode": u,
            "sign_ids": sign_ids,
            "base_logogram": base,
            "variant": variant,
            "adjuncts": adjuncts,
            "is_ligature": bool(adjuncts),
        }

    # 6. Ideograms with ideogram codepoint (U+10080..U+100FA) or named/numbered logogram
    has_ideo_cp = any(0x10080 <= ord(ch) <= 0x100FA for ch in u)
    if has_ideo_cp or re.fullmatch(r"\*\d{3}[A-Z]*([:;][A-Za-z0-9]+)?", t_clean):
        base, variant, adjuncts = _parse_logogram_fields(t_clean)
        return {
            "kind": "logogram",
            "translit": t_clean,
            "unicode": u,
            "sign_ids": sign_ids,
            "base_logogram": base,
            "variant": variant,
            "adjuncts": adjuncts,
            "is_ligature": bool(adjuncts),
        }

    # Named logograms that share a syllabogram codepoint or are unencoded (OVIS, BOS, CAP, SUS, CROC, FAR, GAL, GUP, JAC)
    head_name = re.split(r"[:;]", t_clean, maxsplit=1)[0]
    if head_name in NAMED_LOGOGRAMS and t_clean[0].isupper() and head_name not in MEASURE_INFO:
        base, variant, adjuncts = _parse_logogram_fields(t_clean)
        return {
            "kind": "logogram",
            "translit": t_clean,
            "unicode": u,
            "sign_ids": sign_ids,
            "base_logogram": base,
            "variant": variant,
            "adjuncts": adjuncts,
            "is_ligature": False,
        }

    # 7. Uppercase single-syllabogram abbreviation / adjunct (DA, TA, O, PA, ZE, MO, SA, NI, *56, ...)
    all_syll_cp = bool(u) and all(0x10000 <= ord(ch) <= 0x1005D for ch in u)
    if all_syll_cp and len(u) == 1 and (
        (t_clean.isupper() and t_clean in SYLL_VALS_UPPER)
        or bool(re.fullmatch(r"\*\d{2}", t_clean))
    ):
        return {
            "kind": "abbrev",
            "translit": t_clean,
            "unicode": u,
            "sign_ids": sign_ids,
        }

    # 8. Syllabic sign-group / word (contains Linear B syllabogram codepoints)
    if has_lb and all(0x10000 <= ord(ch) <= 0x1005D for ch in u):
        left_hyphen = t_clean.startswith("-")
        right_hyphen = t_clean.endswith("-")
        core = t_clean.strip("-")
        return {
            "kind": "word",
            "translit": core,
            "raw_translit": t_clean,
            "unicode": u,
            "sign_ids": sign_ids,
            "n_signs": len(sign_ids),
            "left_break": left_hyphen,
            "right_break": right_hyphen,
        }

    # 9. Check mark X or other editorial/layout markers (inf., sup., lat., sigillum, v.↓, α, β, •, ...)
    return {"kind": "marker", "translit": t_clean, "unicode": u}


def parse_record(doc_id: str, rec: dict) -> dict:
    """Parse one LinearBInscriptions.js record into a structured Linear B document dict."""
    label = (rec.get("label") or "").strip()
    raw_site = (rec.get("site") or "").strip()
    site_code, site, support, series, series_base, series_prefix = _parse_site_and_support(raw_site, label)
    scribe = (rec.get("scribe") or "").strip() or None
    findspot = (rec.get("findspot") or "").strip() or None
    context = (rec.get("context") or "").strip()
    context = None if context in ("", "-") else context

    words = rec.get("words") or []
    translits = rec.get("transliteratedWords") or []
    if len(words) != len(translits):
        raise ValueError(f"{doc_id}: words/transliteratedWords length mismatch ({len(words)} != {len(translits)})")

    lines: list[dict] = []
    cur_items: list[dict] = []
    pending_left_break = False
    in_erasure = False
    in_partial = False

    def _flush_line() -> None:
        nonlocal cur_items, pending_left_break
        if cur_items:
            lines.append({"index": len(lines), "items": cur_items})
            cur_items = []
        pending_left_break = False

    content_kinds = {"word", "abbrev", "logogram", "measure", "numeral"}

    for u, t in zip(words, translits):
        if t == "\n":
            _flush_line()
            continue
        ts = t.strip()
        if not ts or ts == "\r":
            continue
        if ts == "⟦":
            in_erasure = True
            continue
        if ts == "⟧":
            in_erasure = False
            continue
        if ts == "⌞":
            in_partial = True
            continue
        if ts == "⌟":
            in_partial = False
            continue
        if ts in OPEN_BRACKETS:
            # `[` marks damage starting after the previous content item
            if cur_items and cur_items[-1]["kind"] in content_kinds:
                cur_items[-1]["right_break"] = True
                cur_items[-1]["intact"] = False
            pending_left_break = True
            continue
        if ts in CLOSE_BRACKETS:
            # `]` marks damage ending before the next content item
            pending_left_break = True
            continue

        item = _classify_token(u, t)
        if item is None:
            continue
        if item["kind"] in content_kinds:
            lb = bool(item.get("left_break", False)) or pending_left_break
            rb = bool(item.get("right_break", False))
            item["left_break"] = lb
            item["right_break"] = rb
            item["erased"] = in_erasure
            item["partial"] = in_partial
            item["intact"] = not (lb or rb or in_erasure or in_partial)
            pending_left_break = False
        cur_items.append(item)

    _flush_line()

    return {
        "doc_id": doc_id,
        "label": label,
        "site_code": site_code,
        "site": site,
        "support": support,
        "series": series,
        "series_base": series_base,
        "series_prefix": series_prefix,
        "scribe": scribe,
        "findspot": findspot,
        "context": context,
        "lines": lines,
    }


def _extract_lex_tags(translation: str, interpretations: list[str]) -> list[str]:
    """Extract source-explicit role tags from linearb.xyz lexicon.js text (factual keyword match)."""
    tags: list[str] = []
    t = translation.lower()
    joined = (t + " " + " ".join(interpretations)).lower()
    if any(p in t for p in ("personal name", "man's name", "woman's name", "man’s name", "woman’s name", "anthroponym")):
        tags.append("person")
    if any(p in t for p in ("place name", "place-name", "toponym")):
        tags.append("place")
    if any(p in t for p in ("god’s name", "god's name", "goddess’s name", "goddess's name", "deity", "theonym")):
        tags.append("theonym")
    if "ethnic" in t:
        tags.append("ethnic")
    if not tags:
        # Fallback to interpretations when primary translation is empty (e.g. do-e-ro)
        if "anthroponym" in joined or "personal name" in joined:
            tags.append("person_interp")
        if "toponym" in joined or "place-name" in joined or "place name" in joined:
            tags.append("place_interp")
        if "theonym" in joined:
            tags.append("theonym_interp")
    return tags


def _extract_wcsv_tags(definition: str) -> list[str]:
    """Extract source-explicit role tags from InsiderPhD words.csv definitions."""
    d = definition.lower()
    tags: list[str] = []
    if "anthroponym" in d or "personal name" in d:
        tags.append("person")
    if "toponym" in d or "place-name" in d or "place name" in d:
        tags.append("place")
    if "theonym" in d:
        tags.append("theonym")
    if "ethnic" in d:
        tags.append("ethnic")
    if "occupation" in d or "title" in d:
        tags.append("title_or_occ")
    return tags


def build_lexicon(
    lexicon_js: Path = RAW_LINEARB / "lexicon.js",
    words_csv: Path = RAW_WORDS,
    nd_names_path: Path = RAW_ND_NAMES,
) -> list[dict]:
    """Combine linearb.xyz lexicon.js, InsiderPhD words.csv, and optional NeuroDecipher names."""
    lex_by_word: dict[str, dict] = {}
    for u, d in _parse_js_map(lexicon_js):
        w = (d.get("transcription") or "").strip().lower()
        if not w:
            continue
        tr = (d.get("translation") or "").strip()
        interps = [x.strip() for x in (d.get("interpretations") or []) if x and x.strip()]
        lex_by_word[w] = {
            "word": w,
            "unicode": u.strip(),
            "greek": (d.get("greek") or "").strip(),
            "lex_translation": tr,
            "lex_interpretations": interps,
            "lex_tags": _extract_lex_tags(tr, interps),
        }

    wcsv_by_word: dict[str, dict] = {}
    with words_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            w = (r.get("word") or "").strip().lower()
            if not w:
                continue
            defn = (r.get("definition") or "").strip()
            wcsv_by_word[w] = {
                "wcsv_definition": defn,
                "wcsv_tags": _extract_wcsv_tags(defn),
            }

    nd_names: set[str] = set()
    if nd_names_path.exists():
        for line in nd_names_path.read_text(encoding="utf-8").splitlines()[1:]:
            cols = line.split("\t")
            if cols and cols[0].strip():
                # Convert Unicode Linear B characters in column 0 to hyphenated transliteration
                parts = [CP_TO_SYLL_VAL[ch] for ch in cols[0].strip() if ch in CP_TO_SYLL_VAL]
                if parts:
                    nd_names.add("-".join(parts))

    all_words = sorted(set(lex_by_word) | set(wcsv_by_word))
    out: list[dict] = []
    for w in all_words:
        lx = lex_by_word.get(w, {})
        wc = wcsv_by_word.get(w, {})
        out.append({
            "word": w,
            "unicode": lx.get("unicode", ""),
            "greek": lx.get("greek", ""),
            "lex_translation": lx.get("lex_translation", ""),
            "lex_interpretations": lx.get("lex_interpretations", []),
            "lex_tags": lx.get("lex_tags", []),
            "wcsv_definition": wc.get("wcsv_definition", ""),
            "wcsv_tags": wc.get("wcsv_tags", []),
            "in_neurodecipher_names": w in nd_names,
        })
    return out


def verify_raw_inputs(
    inscriptions_js: Path = RAW_LINEARB / "LinearBInscriptions.js",
    lexicon_js: Path = RAW_LINEARB / "lexicon.js",
    words_csv: Path = RAW_WORDS,
) -> dict[str, str]:
    """Verify exact SHA-256 hashes of all three pinned inputs (hard error on mismatch)."""
    hashes: dict[str, str] = {}
    for name, path in [
        ("LinearBInscriptions.js", inscriptions_js),
        ("lexicon.js", lexicon_js),
        ("words.csv", words_csv),
    ]:
        if not path.exists():
            raise FileNotFoundError(
                f"Missing raw input {path}. Fetch it first with data/raw/linearb.xyz/fetch.py "
                "and data/raw/linearb-words/fetch.py."
            )
        got = _sha256(path)
        exp = EXPECTED_INPUT_SHA256[name]
        if got != exp:
            raise ValueError(f"HASH MISMATCH for {name}: expected {exp}, got {got}")
        hashes[name] = got
    return hashes


def render_report(manifest: dict) -> str:
    c = manifest["counts"]
    def _nv(site: str) -> int:
        sb = c["by_site_detail"].get(site, {})
        return sb.get("tablet", 0) + sb.get("sealing", 0)

    L = [
        "# A1.10 — Linear B control corpus",
        "",
        "Generated by `python -m aegean.corpus.linearb`. Do not edit. Manifest: `data/processed/linearb/MANIFEST.json`.",
        "",
        "**What this is.** Tablet-level Linear B control corpus for Rule 4 known-script validation "
        "(A8.2–A8.8, A3.4, A3.9, A4, A9.3), built from `mwenge/linearb.xyz` (DAMOS transcriptions & metadata, "
        "CC BY-NC-SA 4.0) plus `linear-b.kinezika.com` (`lexicon.js`) and `InsiderPhD/Linear-B-Dataset` "
        "(`words.csv`) for word-level glosses and role-tag cross-checks. Raw and processed JSONL files are "
        "fetched/built locally and never committed.",
        "",
        "## Corpus summary",
        "",
        f"- **Documents:** {c['documents']} total (`{c['by_support'].get('tablet', 0)}` tablets, "
        f"`{c['by_support'].get('sealing', 0)}` sealings/nodules, `{c['by_support'].get('vase', 0)}` vases).",
        f"- **Coverage vs live DAMOS non-vase counts (checked 2026-12-13):** "
        f"Knossos `{_nv('Knossos')}` / 4,224 (99.98%, plus `{c['by_site_detail']['Knossos']['vase']}` vases), "
        f"Pylos `{_nv('Pylos')}` / 1,004 (98.2%), "
        f"Thebes `{_nv('Thebes')}` / 363 (100.0%, plus `{c['by_site_detail']['Thebes']['vase']}` vases), "
        f"Mycenae `{_nv('Mycenae')}` / 87 (100.0%, plus `{c['by_site_detail']['Mycenae']['vase']}` vases).",
        f"- **Tokens parsed:** {c['items_total']} items across {c['lines_total']} lines "
        f"(`{c['by_item_kind'].get('word', 0)}` syllabic words, `{c['by_item_kind'].get('logogram', 0)}` logograms "
        f"including `{c['ligatures']}` ligatures, `{c['by_item_kind'].get('abbrev', 0)}` isolated syllabogram "
        f"abbreviations, `{c['by_item_kind'].get('measure', 0)}` measure subunits, "
        f"`{c['by_item_kind'].get('numeral', 0)}` exact integer numerals).",
        f"- **Intact multi-sign words (≥ 2 signs, no edge break/erasure/partial flag):** "
        f"Knossos `{c['knossos_intact_word_types']}` types (`{c['knossos_intact_word_tokens']}` tokens); "
        f"Pylos `{c['pylos_intact_word_types']}` types (`{c['pylos_intact_word_tokens']}` tokens).",
        f"- **Lexicon:** `{c['lexicon_entries']}` combined word entries "
        f"(coverage of intact KN+PY multi-sign word types: `{c['kn_py_lexicon_type_coverage']}`).",
        "",
        "## Site breakdown (top 10 sites)",
        "",
        "| Site | Documents | Tablets | Sealings | Vases | With scribe |",
        "|---|---|---|---|---|---|",
    ]
    for site, n in list(c["by_site"].items())[:10]:
        sb = c["by_site_detail"][site]
        L.append(f"| {site} | {n} | {sb['tablet']} | {sb['sealing']} | {sb['vase']} | {sb['with_scribe']} |")
    L += [
        "",
        "## Measure subunits (for A8.4 validation)",
        "",
        "| Unit | Class | Ratio to major | Count |",
        "|---|---|---|---|",
    ]
    for u, n in sorted(c["by_measure_unit"].items(), key=lambda kv: -kv[1]):
        info = MEASURE_INFO[u]
        L.append(f"| {u} | {info['measure_class']} | `{info['ratio_to_major']}` | {n} |")
    L += [
        "",
        "## Data-quality checks & caveats",
        "",
        f"- **Upstream Unicode numeral bug fixed:** `{c['unicode_numeral_mismatches']}` numerals in "
        "`LinearBInscriptions.js` had wrong Unicode Aegean numbers in `words` (e.g. `72` encoded as `74` "
        "on `KN Dd 1366` where `72 + 27 + 1 = 100`). Numerals are parsed from DAMOS's primary "
        "`transliteratedWords` field and flagged with `unicode_numeral_mismatch`.",
        "- **Pylos scribal hands are blank** in `linearb.xyz` (Knossos has `2,684` docs with `scribe`; Pylos has `0`). "
        "Cross-site validation (Knossos ↔ Pylos) is unaffected; any future hand-level Pylos analysis would need a "
        "direct DAMOS export.",
        "- **Homographs in lexicons:** `lexicon.js` stores one primary gloss per word (e.g. `pu-ro` is listed as "
        "`personal name`, though it is primarily the place name *Pylos*). Both `lexicon.js` and `words.csv` fields "
        "are preserved separately in `lexicon.jsonl` so A8.8 hypotheses can pre-register transparent role-mapping "
        "rules and flag disagreements.",
        "- **Excluded upstream file:** `annotations.js` in `mwenge/linearb.xyz` is a leftover Linear A file and is "
        "never fetched.",
        "- **Hand-checked fixtures:** `PY Ta 641`, `PY An 1`, `KN Fp(1) 1 + 31`, `KN Dd 1366 + 5360`, `PY Aa 60`, "
        "and `KN K(1) 877` verified against LiBER / CoMIK / published editions in `tests/test_linearb.py`.",
        "",
        f"**Output SHA-256s:** `tablets.jsonl` = `{manifest['outputs']['tablets_jsonl_sha256']}`; "
        f"`lexicon.jsonl` = `{manifest['outputs']['lexicon_jsonl_sha256']}`.",
        "",
    ]
    return "\n".join(L)


def build(
    inscriptions_js: Path = RAW_LINEARB / "LinearBInscriptions.js",
    lexicon_js: Path = RAW_LINEARB / "lexicon.js",
    words_csv: Path = RAW_WORDS,
    out_dir: Path = OUT_DIR,
    report_path: Path | None = REPORT_PATH,
    verify_inputs: bool = True,
) -> dict:
    """Build tablets.jsonl, lexicon.jsonl, MANIFEST.json, README.md, and the A1.10 report."""
    input_hashes = (
        verify_raw_inputs(inscriptions_js, lexicon_js, words_csv)
        if verify_inputs
        else {
            "LinearBInscriptions.js": _sha256(inscriptions_js),
            "lexicon.js": _sha256(lexicon_js),
            "words.csv": _sha256(words_csv),
        }
    )

    raw_docs = _parse_js_map(inscriptions_js)
    tablets = [parse_record(doc_id, rec) for doc_id, rec in raw_docs]
    tablets.sort(key=lambda d: d["doc_id"])

    lexicon = build_lexicon(lexicon_js=lexicon_js, words_csv=words_csv)
    lex_set = {e["word"] for e in lexicon}

    out_dir.mkdir(parents=True, exist_ok=True)
    t_path = out_dir / "tablets.jsonl"
    l_path = out_dir / "lexicon.jsonl"

    with t_path.open("w", encoding="utf-8") as f:
        for doc in tablets:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")
    with l_path.open("w", encoding="utf-8") as f:
        for entry in lexicon:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # Compute deterministic summary stats
    by_site = collections.Counter()
    by_support = collections.Counter()
    by_site_detail: dict[str, dict[str, int]] = collections.defaultdict(
        lambda: {"tablet": 0, "sealing": 0, "vase": 0, "with_scribe": 0}
    )
    by_kind = collections.Counter()
    by_measure = collections.Counter()
    lines_total = 0
    items_total = 0
    ligatures = 0
    num_mismatches = 0
    kn_intact = collections.Counter()
    py_intact = collections.Counter()

    for doc in tablets:
        site = doc["site"]
        sup = doc["support"]
        by_site[site] += 1
        by_support[sup] += 1
        by_site_detail[site][sup] += 1
        if doc["scribe"]:
            by_site_detail[site]["with_scribe"] += 1
        lines_total += len(doc["lines"])
        for ln in doc["lines"]:
            for it in ln["items"]:
                items_total += 1
                k = it["kind"]
                by_kind[k] += 1
                if k == "logogram" and it.get("is_ligature"):
                    ligatures += 1
                elif k == "measure":
                    by_measure[it["unit"]] += 1
                elif k == "numeral" and "unicode_numeral_mismatch" in it.get("flags", ()):
                    num_mismatches += 1
                elif k == "word" and it.get("intact") and it.get("n_signs", 0) >= 2:
                    if site == "Knossos":
                        kn_intact[it["translit"]] += 1
                    elif site == "Pylos":
                        py_intact[it["translit"]] += 1

    kn_py_types = set(kn_intact) | set(py_intact)
    covered = sum(1 for w in kn_py_types if w in lex_set)
    cov_str = f"{covered}/{len(kn_py_types)} ({covered / max(1, len(kn_py_types)):.1%})"

    manifest = {
        "task": "A1.10",
        "source_commit_linearb_xyz": "84e0b00ec00292e7afd4f88315dd715b11666efb",
        "source_commit_linearb_words": "50099082190f2b0b98ad5e15fc35cfed51161587",
        "inputs_sha256": input_hashes,
        "outputs": {
            "tablets_jsonl_sha256": _sha256(t_path),
            "lexicon_jsonl_sha256": _sha256(l_path),
        },
        "counts": {
            "documents": len(tablets),
            "lines_total": lines_total,
            "items_total": items_total,
            "by_support": dict(by_support.most_common()),
            "by_site": dict(by_site.most_common()),
            "by_site_detail": {s: by_site_detail[s] for s, _ in by_site.most_common()},
            "by_item_kind": dict(by_kind.most_common()),
            "ligatures": ligatures,
            "by_measure_unit": dict(by_measure.most_common()),
            "unicode_numeral_mismatches": num_mismatches,
            "knossos_intact_word_types": len(kn_intact),
            "knossos_intact_word_tokens": sum(kn_intact.values()),
            "pylos_intact_word_types": len(py_intact),
            "pylos_intact_word_tokens": sum(py_intact.values()),
            "lexicon_entries": len(lexicon),
            "kn_py_lexicon_type_coverage": cov_str,
        },
        "licence": LICENCE,
    }

    (out_dir / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "README.md").write_text(
        "# Linear B control corpus (A1.10)\n\n"
        "Generated by `python -m aegean.corpus.linearb`; never edit by hand. "
        "Report: `docs/reports/A1.10-linearb-control.md`.\n\n"
        "`tablets.jsonl` and `lexicon.jsonl` are gitignored and rebuilt locally from pinned fetchers "
        "(`data/raw/linearb.xyz/fetch.py` and `data/raw/linearb-words/fetch.py`).\n\n"
        f"**Licence: CC BY-NC-SA 4.0.** {LICENCE}\n",
        encoding="utf-8",
    )
    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(render_report(manifest), encoding="utf-8")
    return manifest


def load_tablets(
    path: Path = TABLETS_PATH,
    manifest_path: Path = MANIFEST_PATH,
    sites: set[str] | None = None,
    supports: set[str] | None = None,
    verify_hash: bool = True,
) -> list[dict]:
    """Load parsed Linear B documents, verifying against MANIFEST.json by default."""
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run `python -m aegean.corpus.linearb` first.")
    if verify_hash:
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        got = _sha256(path)
        exp = m["outputs"]["tablets_jsonl_sha256"]
        if got != exp:
            raise ValueError(f"HASH MISMATCH for {path}: expected {exp}, got {got}")
    out: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            doc = json.loads(line)
            if sites is not None and doc["site"] not in sites:
                continue
            if supports is not None and doc["support"] not in supports:
                continue
            out.append(doc)
    return out


def load_lexicon(
    path: Path = LEXICON_PATH,
    manifest_path: Path = MANIFEST_PATH,
    verify_hash: bool = True,
) -> dict[str, dict]:
    """Load the Linear B role lexicon keyed by lowercase transliteration."""
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run `python -m aegean.corpus.linearb` first.")
    if verify_hash:
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        got = _sha256(path)
        exp = m["outputs"]["lexicon_jsonl_sha256"]
        if got != exp:
            raise ValueError(f"HASH MISMATCH for {path}: expected {exp}, got {got}")
    out: dict[str, dict] = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            entry = json.loads(line)
            out[entry["word"]] = entry
    return out


def iter_intact_words(docs: list[dict], min_signs: int = 2) -> Iterator[tuple[dict, dict, dict]]:
    """Yield (doc, line, item) for every intact syllabic word with at least `min_signs` signs."""
    for doc in docs:
        for ln in doc["lines"]:
            for it in ln["items"]:
                if it["kind"] == "word" and it.get("intact") and it.get("n_signs", 0) >= min_signs:
                    yield doc, ln, it


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-verify-inputs", action="store_true")
    args = ap.parse_args(argv)
    m = build(verify_inputs=not args.no_verify_inputs)
    print(json.dumps({
        "documents": m["counts"]["documents"],
        "knossos": m["counts"]["by_site"].get("Knossos", 0),
        "pylos": m["counts"]["by_site"].get("Pylos", 0),
        "lexicon_entries": m["counts"]["lexicon_entries"],
        "unicode_numeral_mismatches": m["counts"]["unicode_numeral_mismatches"],
        "tablets_sha256": m["outputs"]["tablets_jsonl_sha256"][:12],
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
