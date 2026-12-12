"""Real lexicons, converted to the forms a method compares against.

Each loader records its source, version and conversion in `Lexicon.meta`.
How a dictionary becomes comparison forms is part of the claim under test:
a different conversion is a different lexicon and gets a different name.

Lexicons so far
- `hebrew-strong-verbs`: verb lemmas of Strong's Hebrew dictionary
  (openscriptures HebrewLexicon, CC BY 4.0; DATA_SOURCES.md), as consonant-class
  skeletons for M1. This is the Finding 001 lexicon.
- a plain file of forms, one per line (`from_file`), for third-party claims.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from aegean.benchmark.interface import Lexicon

REPO = Path(__file__).resolve().parents[3]
HEBREW_COMMIT = "21c9add13bc727d3a951361778e97e3ff7afd1ce"
HEBREW_SHA256 = "a628f4f89f8bdaf2483fd3faf1abc8653cc6717758dfc9f24beb7571d9bdd0c4"
HEBREW_XML = REPO / f"data/raw/openscriptures-HebrewLexicon/{HEBREW_COMMIT[:12]}/HebrewStrong.xml"

# Hebrew letter -> M1 consonant class (final forms included). From Finding 001's nulltest.py.
HEBREW_CLASS = {
    "א": "H", "ה": "H", "ח": "H", "ע": "H",
    "ב": "P", "פ": "P", "ף": "P",
    "ג": "K", "כ": "K", "ך": "K", "ק": "K",
    "ד": "D", "ט": "T", "ת": "T",
    "צ": "S", "ץ": "S", "ז": "S", "ס": "S", "ש": "S",
    "ל": "R", "ר": "R",
    "מ": "M", "ם": "M", "נ": "N", "ן": "N",
    "ו": "W", "י": "J",
}
_VERB = re.compile(r'<w pos="v"[^>]*xml:lang="(heb|arc)">([^<]+)</w>')
_POINTS = re.compile(r"[֑-ׇ]")  # cantillation marks and vowel points


def hebrew_verb_skeletons(xml: str, min_len: int = 2, max_len: int = 4, classes: dict | None = None) -> frozenset[str]:
    """Consonant-class skeletons of the verb lemmas (Hebrew and Biblical Aramaic) in HebrewStrong.xml."""
    out = set()
    for m in _VERB.finditer(xml):
        word = _POINTS.sub("", m.group(2))
        sk = "".join((classes or HEBREW_CLASS).get(c, "") for c in word)
        if min_len <= len(sk) <= max_len:
            out.add(sk)
    return frozenset(out)


def hebrew_strong_verbs(path: Path = HEBREW_XML, verify_hash: bool = True) -> Lexicon:
    if not path.exists():
        raise FileNotFoundError(f"{path} is not fetched; run python data/raw/openscriptures-HebrewLexicon/fetch.py")
    data = path.read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if verify_hash and got != HEBREW_SHA256:
        raise RuntimeError(f"HASH MISMATCH for {path}: {got}, expected {HEBREW_SHA256}")
    return Lexicon("hebrew-strong-verbs", hebrew_verb_skeletons(data.decode("utf-8")), "real",
                   {"source": "openscriptures/HebrewLexicon HebrewStrong.xml", "commit": HEBREW_COMMIT,
                    "sha256": got, "licence": "CC BY 4.0",
                    "conversion": "verb lemmas (heb, arc); points removed; letters to M1 classes; length 2-4"})


def from_file(path: Path, name: str | None = None) -> Lexicon:
    """A lexicon from a text file: one form per line; blank lines and lines starting with # are skipped."""
    path = Path(path)
    data = path.read_bytes()
    forms = frozenset(l.strip().upper() for l in data.decode("utf-8").splitlines()
                      if l.strip() and not l.lstrip().startswith("#"))
    return Lexicon(name or path.stem, forms, "real", {"source": str(path), "sha256": hashlib.sha256(data).hexdigest()})


REGISTRY = {"hebrew-strong-verbs": hebrew_strong_verbs}


# ---- English verbs (an unrelated-language lexicon for M1; H-A5-02) ----------------------------

CMUDICT_COMMIT = "74790861f652b15e4ac49015a90074ad62a27690"
CMUDICT_SHA256 = "81917843c7f44ce2b094ac63873c2c7a4cf802040792c455ba3ca406891c3d22"
CMUDICT = REPO / f"data/raw/cmudict/{CMUDICT_COMMIT[:12]}/cmudict.dict"
WORDNET_COMMIT = "550b6625bcef1f2abff2ff770a5a0d272c9c6b2a"
WORDNET_SHA256 = "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
WORDNET_ZIP = REPO / f"data/raw/wordnet/{WORDNET_COMMIT[:12]}/wordnet.zip"
ENGLISH_SIZE = 502  # the number of skeletons in hebrew-strong-verbs

# ARPAbet consonant (and r-coloured vowel) -> M1 class, by the classes HEBREW_CLASS uses:
# P labial stops and fricatives (Hebrew bet/pe are b~v, p~f), K velar stops, T and D as Hebrew tav and dalet
# (including their fricative values th and dh), S every sibilant and affricate (Hebrew zayin, samekh,
# tsade, shin), R liquids, M, N nasals, H the glottal fricative, W, J (y). Vowels are dropped.
ENGLISH_CLASS = {
    "P": "P", "B": "P", "F": "P", "V": "P",
    "K": "K", "G": "K",
    "T": "T", "TH": "T", "D": "D", "DH": "D",
    "S": "S", "Z": "S", "SH": "S", "ZH": "S", "CH": "S", "JH": "S",
    "R": "R", "L": "R", "ER": "R",
    "M": "M", "N": "N", "NG": "N",
    "HH": "H", "W": "W", "Y": "J",
}


def cmudict_first(text: str) -> dict[str, list[str]]:
    """Each word's first pronunciation (the entry without "(2)", "(3)" ...), as ARPAbet phones without stress."""
    out: dict[str, list[str]] = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith(";;;"):
            continue
        parts = line.split("#", 1)[0].split()
        word, phones = parts[0], parts[1:]
        if "(" in word:
            continue
        out.setdefault(word, [re.sub(r"\d", "", p) for p in phones])
    return out


def english_skeleton(phones: list[str], classes: dict | None = None) -> str:
    return "".join((classes or ENGLISH_CLASS).get(p, "") for p in phones)


def wordnet_verbs(index_verb: str) -> list[tuple[str, int]]:
    """(lemma, tagged sense count) for every single-word, purely alphabetic verb lemma in WordNet's index.verb.

    Line format (WordNet 3.0, wndb(5)): lemma pos synset_cnt p_cnt [ptr_symbol...] sense_cnt tagsense_cnt offsets.
    The tagged sense count is how often the lemma's senses were tagged in the SemCor corpus: a frequency proxy.
    """
    out = []
    for line in index_verb.splitlines():
        if not line or line.startswith(" "):
            continue
        f = line.split()
        lemma, p_cnt = f[0], int(f[3])
        tagsense = int(f[4 + p_cnt + 1])
        if lemma.isalpha() and lemma.isascii():
            out.append((lemma, tagsense))
    return out


def english_verb_skeletons(index_verb: str, cmudict_text: str, size: int = ENGLISH_SIZE, classes: dict | None = None,
                           min_len: int = 2, max_len: int = 4) -> tuple[frozenset[str], dict]:
    """The first `size` distinct skeletons of English verbs, most frequent verbs first.

    Verbs are ranked by tagged sense count (descending), ties alphabetically; a verb without a CMUdict entry,
    or whose skeleton is shorter than min_len or longer than max_len, is skipped.
    """
    pron = cmudict_first(cmudict_text)
    ranked = sorted(wordnet_verbs(index_verb), key=lambda x: (-x[1], x[0]))
    forms: list[str] = []
    seen: set[str] = set()
    skipped = {"no_pronunciation": 0, "length": 0, "duplicate": 0}
    last = None
    for lemma, count in ranked:
        if len(forms) == size:
            break
        if lemma not in pron:
            skipped["no_pronunciation"] += 1
            continue
        sk = english_skeleton(pron[lemma], classes)
        if not min_len <= len(sk) <= max_len:
            skipped["length"] += 1
            continue
        if sk in seen:
            skipped["duplicate"] += 1
            continue
        seen.add(sk)
        forms.append(sk)
        last = (lemma, count)
    if len(forms) < size:
        raise ValueError(f"only {len(forms)} distinct skeletons, {size} wanted")
    return frozenset(forms), {"verbs_ranked": len(ranked), "last_verb_taken": last, "skipped": skipped}


def english_verbs(cmudict: Path = CMUDICT, wordnet_zip: Path = WORDNET_ZIP, verify_hash: bool = True) -> Lexicon:
    import zipfile
    for path, want, script in ((cmudict, CMUDICT_SHA256, "cmudict"), (wordnet_zip, WORDNET_SHA256, "wordnet")):
        if not path.exists():
            raise FileNotFoundError(f"{path} is not fetched; run python data/raw/{script}/fetch.py")
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if verify_hash and got != want:
            raise RuntimeError(f"HASH MISMATCH for {path}: {got}, expected {want}")
    with zipfile.ZipFile(wordnet_zip) as z:
        index_verb = z.read("wordnet/index.verb").decode("utf-8")
    forms, info = english_verb_skeletons(index_verb, cmudict.read_text(encoding="utf-8"))
    return Lexicon("english-verbs", forms, "real", {
        "source": "Princeton WordNet 3.0 index.verb (nltk_data) + CMU Pronouncing Dictionary",
        "wordnet_commit": WORDNET_COMMIT, "cmudict_commit": CMUDICT_COMMIT,
        "sha256": hashlib.sha256((WORDNET_SHA256 + CMUDICT_SHA256).encode()).hexdigest(),
        "licence": "WordNet 3.0 licence; CMUdict BSD-style",
        "conversion": "single-word verbs by SemCor tagged-sense count; first CMUdict pronunciation; consonants "
                      "to M1 classes (ENGLISH_CLASS); length 2-4; first 502 distinct skeletons",
        **info})


REGISTRY["english-verbs"] = english_verbs


# ---- Turkish verbs (a non-Indo-European unrelated-language lexicon for M1) ---------------------

ZEMBEREK_COMMIT = "fd8c674927f0c86dc4c09429e6dbc4f6f4abd924"
ZEMBEREK_SHA256 = "7eec0b78ca39c243e665bb1001eaaa6bda3a8dc86773e736d3a21fc9eb1c4c23"
ZEMBEREK_DICT = REPO / f"data/raw/zemberek/{ZEMBEREK_COMMIT[:12]}/master-dictionary.dict"
FREQWORDS_COMMIT = "525f9b560de45753a5ea01069454e72e9aa541c6"
FREQWORDS_SHA256 = "62fed3d295a3250920f8a151f597cb28208633b6ff6e7bff90faed51ee86a9a5"
TR_FREQ = REPO / f"data/raw/frequencywords/{FREQWORDS_COMMIT[:12]}/tr_full.txt"

TR_VOWELS = "aeıioöuüâîû"
# Turkish letter -> M1 class, by the groupings HEBREW_CLASS and ENGLISH_CLASS use. Turkish spelling is close to
# phonemic. c is /dʒ/ and ç /tʃ/ (affricates -> S, as English JH and CH); j is /ʒ/; ğ (yumuşak g) is silent or
# lengthens the preceding vowel in standard Turkish and is dropped; y is /j/; v -> P as in English.
TURKISH_CLASS = {
    "b": "P", "p": "P", "f": "P", "v": "P",
    "k": "K", "g": "K", "q": "K",
    "t": "T", "d": "D",
    "s": "S", "z": "S", "ş": "S", "c": "S", "ç": "S", "j": "S",
    "l": "R", "r": "R",
    "m": "M", "n": "N", "h": "H", "y": "J", "w": "W",
    "ğ": "",
}
_TR_LINE = re.compile(r"^([a-zçğıöşüâîû]+m[ae]k)(?:\s+\[(.*)\])?\s*$")


def zemberek_verbs(text: str) -> dict[str, str]:
    """{infinitive: attribute text} for every verb entry of Zemberek's master dictionary.

    A verb is an entry in the infinitive (-mak/-mek) whose part-of-speech tag, if any, is Verb; entries in -mak
    tagged as nouns, adjectives or adverbs (ahmak "fool") are not verbs.
    """
    out = {}
    for line in text.splitlines():
        m = _TR_LINE.match(line)
        if not m:
            continue
        pos = re.findall(r"P:(\w+)", m.group(2) or "")
        if pos and pos != ["Verb"]:
            continue
        out[m.group(1)] = m.group(2) or ""
    return out


def turkish_compound(verb: str, entries: dict[str, str]) -> bool:
    """Whether a verb is a light-verb compound with etmek, olmak or eylemek (mostly Arabic and Persian loans).

    - X-etmek with X non-empty and Zemberek's Voicing attribute (from etmek's own t~d alternation): affetmek,
      hissetmek, kaybetmek. Native causatives in -t- (benzetmek, öğretmek) do not carry it.
    - X-olmak with X non-empty, ending in a consonant and containing a vowel: kaybolmak, mahvolmak. Native
      dolmak, solmak, yolmak have no vowel before -olmak.
    - X-eylemek whose X-etmek is such a compound: affeylemek, sabreylemek.
    """
    def voiced_etmek(v: str) -> bool:
        a = entries.get(v, "")
        return v.endswith("etmek") and len(v) > 5 and "Voicing" in a.replace("NoVoicing", "")
    if verb.endswith("etmek"):
        return voiced_etmek(verb)
    if verb.endswith("olmak") and len(verb) > 5:
        x = verb[:-5]
        return x[-1] not in TR_VOWELS and any(c in TR_VOWELS for c in x)
    if verb.endswith("eylemek") and len(verb) > 7:
        return voiced_etmek(verb[:-7] + "etmek")
    return False


def turkish_skeleton(verb: str, classes: dict | None = None) -> str:
    """The consonant skeleton of a verb's stem (the infinitive without -mak/-mek)."""
    stem = verb[:-3]
    out = []
    for c in stem:
        if c in TR_VOWELS:
            continue
        table = classes or TURKISH_CLASS
        if c not in table:
            raise ValueError(f"no class for {c!r} in {verb!r}")
        out.append(table[c])
    return "".join(out)


def word_counts(text: str) -> dict[str, int]:
    """FrequencyWords format: one "word count" pair per line."""
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].isdigit():
            out.setdefault(parts[0], int(parts[1]))
    return out


def turkish_verb_skeletons(dictionary: str, frequencies: str, size: int = ENGLISH_SIZE, classes: dict | None = None,
                           min_len: int = 2, max_len: int = 4) -> tuple[frozenset[str], dict]:
    """The first `size` distinct skeletons of Turkish verbs, most frequent infinitives first.

    Verbs are ranked by the count of the infinitive in the frequency list (descending), ties alphabetically;
    light-verb compounds (`turkish_compound`) are excluded; skeletons outside min_len..max_len are skipped.
    """
    entries = zemberek_verbs(dictionary)
    counts = word_counts(frequencies)
    compounds = sorted(v for v in entries if turkish_compound(v, entries))
    ranked = sorted((v for v in entries if v not in set(compounds)), key=lambda v: (-counts.get(v, 0), v))
    forms: list[str] = []
    seen: set[str] = set()
    skipped = {"length": 0, "duplicate": 0}
    last = None
    for v in ranked:
        if len(forms) == size:
            break
        sk = turkish_skeleton(v, classes)
        if not min_len <= len(sk) <= max_len:
            skipped["length"] += 1
            continue
        if sk in seen:
            skipped["duplicate"] += 1
            continue
        seen.add(sk)
        forms.append(sk)
        last = (v, counts.get(v, 0))
    if len(forms) < size:
        raise ValueError(f"only {len(forms)} distinct skeletons, {size} wanted")
    return frozenset(forms), {"verbs": len(entries), "compounds_excluded": len(compounds),
                              "verbs_ranked": len(ranked), "last_verb_taken": last, "skipped": skipped}


def turkish_verbs(dictionary: Path = ZEMBEREK_DICT, frequencies: Path = TR_FREQ, verify_hash: bool = True) -> Lexicon:
    for path, want, script in ((dictionary, ZEMBEREK_SHA256, "zemberek"), (frequencies, FREQWORDS_SHA256, "frequencywords")):
        if not path.exists():
            raise FileNotFoundError(f"{path} is not fetched; run python data/raw/{script}/fetch.py")
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if verify_hash and got != want:
            raise RuntimeError(f"HASH MISMATCH for {path}: {got}, expected {want}")
    forms, info = turkish_verb_skeletons(dictionary.read_text(encoding="utf-8"), frequencies.read_text(encoding="utf-8"))
    return Lexicon("turkish-verbs", forms, "real", {
        "source": "Zemberek-NLP master-dictionary.dict + FrequencyWords tr_full (OpenSubtitles 2018)",
        "zemberek_commit": ZEMBEREK_COMMIT, "frequencywords_commit": FREQWORDS_COMMIT,
        "sha256": hashlib.sha256((ZEMBEREK_SHA256 + FREQWORDS_SHA256).encode()).hexdigest(),
        "licence": "Zemberek Apache-2.0; FrequencyWords content CC BY-SA 4.0",
        "conversion": "infinitive verbs; light-verb compounds (etmek/olmak/eylemek) excluded; ranked by infinitive "
                      "count; stem consonants to M1 classes (TURKISH_CLASS; ğ dropped); length 2-4; first 502 "
                      "distinct skeletons",
        **info})


REGISTRY["turkish-verbs"] = turkish_verbs


# ---- Dolgopolsky-class versions, for method M2 ---------------------------------------------------
# Same verbs, same selection; consonants to Dolgopolsky's classes (aegean.benchmark.m2, after LingPy's DOLGO
# model). Differences from the M1 classes: d with t (T), affricates with velars (K), v with w (W).

# Hebrew letters: as HEBREW_CLASS except dalet -> T. Tsade (Biblical ṣ, an emphatic sibilant) stays S.
HEBREW_DOLGO = {c: ("T" if k == "D" else k) for c, k in HEBREW_CLASS.items()}
ENGLISH_DOLGO = {
    "P": "P", "B": "P", "F": "P", "V": "W", "W": "W",
    "K": "K", "G": "K", "CH": "K", "JH": "K",
    "T": "T", "D": "T", "TH": "T", "DH": "T",
    "S": "S", "Z": "S", "SH": "S", "ZH": "S",
    "R": "R", "L": "R", "ER": "R",
    "M": "M", "N": "N", "NG": "N", "HH": "H", "Y": "J",
}
TURKISH_DOLGO = {
    "b": "P", "p": "P", "f": "P", "v": "W", "w": "W",
    "k": "K", "g": "K", "q": "K", "c": "K", "ç": "K",
    "t": "T", "d": "T",
    "s": "S", "z": "S", "ş": "S", "j": "S",
    "l": "R", "r": "R", "m": "M", "n": "N", "h": "H", "y": "J",
    "ğ": "",
}
DOLGO_NOTE = "Dolgopolsky classes (aegean.benchmark.m2): d with t, affricates with K, v with W"


def _dolgo(lex: Lexicon, name: str, forms: frozenset[str], info: dict | None = None) -> Lexicon:
    meta = {k: v for k, v in lex.meta.items() if k not in ("conversion", "last_verb_taken", "skipped")}
    return Lexicon(name, forms, "real", {**meta, **(info or {}), "classes": DOLGO_NOTE,
                                         "conversion": lex.meta.get("conversion", "") + "; " + DOLGO_NOTE})


def hebrew_strong_verbs_dolgo(path: Path = HEBREW_XML) -> Lexicon:
    base = hebrew_strong_verbs(path)
    forms = hebrew_verb_skeletons(path.read_text(encoding="utf-8"), classes=HEBREW_DOLGO)
    return _dolgo(base, "hebrew-strong-verbs-dolgo", forms)


def english_verbs_dolgo(cmudict: Path = CMUDICT, wordnet_zip: Path = WORDNET_ZIP) -> Lexicon:
    import zipfile
    base = english_verbs(cmudict, wordnet_zip)
    with zipfile.ZipFile(wordnet_zip) as z:
        index_verb = z.read("wordnet/index.verb").decode("utf-8")
    forms, info = english_verb_skeletons(index_verb, cmudict.read_text(encoding="utf-8"), classes=ENGLISH_DOLGO)
    return _dolgo(base, "english-verbs-dolgo", forms, info)


def turkish_verbs_dolgo(dictionary: Path = ZEMBEREK_DICT, frequencies: Path = TR_FREQ) -> Lexicon:
    base = turkish_verbs(dictionary, frequencies)
    forms, info = turkish_verb_skeletons(dictionary.read_text(encoding="utf-8"), frequencies.read_text(encoding="utf-8"),
                                         classes=TURKISH_DOLGO)
    return _dolgo(base, "turkish-verbs-dolgo", forms, info)


REGISTRY.update({"hebrew-strong-verbs-dolgo": hebrew_strong_verbs_dolgo, "english-verbs-dolgo": english_verbs_dolgo,
                 "turkish-verbs-dolgo": turkish_verbs_dolgo})


# ---- Japanese verbs (an East Asian open-syllable unrelated-language lexicon; A5.17) --------------

JMDICT_RELEASE = "3.6.2+20261208010459"
JMDICT_FILE = f"jmdict-eng-common-{JMDICT_RELEASE}.json.zip"
JMDICT_SHA256 = "6f8cf9c5a04edc5f9f15d2a9f858cdd7fd2d7634c40820549dce8565ce579569"
JMDICT_ZIP = REPO / f"data/raw/jmdict/{JMDICT_RELEASE}/{JMDICT_FILE}"

_HIRA_ONLY = re.compile(r"^[ぁ-ゖ]+$")

# Hiragana -> (consonant_M1, consonant_Dolgo, vowel) for standard modern Japanese pronunciation.
# Notes:
# - ふ [ɸu] -> P in both M1 and Dolgo (bilabial fricative, matching Dolgopolsky P = p, b, f, ɸ, β).
# - ち [tɕi], つ [tsɯ], ぢ, づ -> affricates: S in M1 (matching ENGLISH_CLASS/TURKISH_CLASS), K in Dolgo.
# - ざ/じ/ず/ぜ/ぞ -> S in both M1 and Dolgo; だ/で/ど -> D in M1, T in Dolgo.
# - っ (sokuon, geminate marker) -> ("", "", ""); ん (moraic nasal) -> ("N", "N", "").
# - Yōon digraphs (き/ぎ/し/じ/ち/ぢ/に/ひ/び/ぴ/み/り + ゃ/ゅ/ょ) are handled before single kana.
_HIRA_MAP: dict[str, tuple[str, str, str]] = {
    "あ": ("", "", "a"), "い": ("", "", "i"), "う": ("", "", "u"), "え": ("", "", "e"), "お": ("", "", "o"),
    "か": ("K", "K", "a"), "き": ("K", "K", "i"), "く": ("K", "K", "u"), "け": ("K", "K", "e"), "こ": ("K", "K", "o"),
    "が": ("K", "K", "a"), "ぎ": ("K", "K", "i"), "ぐ": ("K", "K", "u"), "げ": ("K", "K", "e"), "ご": ("K", "K", "o"),
    "さ": ("S", "S", "a"), "し": ("S", "S", "i"), "す": ("S", "S", "u"), "せ": ("S", "S", "e"), "そ": ("S", "S", "o"),
    "ざ": ("S", "S", "a"), "じ": ("S", "S", "i"), "ず": ("S", "S", "u"), "ぜ": ("S", "S", "e"), "ぞ": ("S", "S", "o"),
    "た": ("T", "T", "a"), "ち": ("S", "K", "i"), "つ": ("S", "K", "u"), "て": ("T", "T", "e"), "と": ("T", "T", "o"),
    "だ": ("D", "T", "a"), "ぢ": ("S", "K", "i"), "づ": ("S", "K", "u"), "で": ("D", "T", "e"), "ど": ("D", "T", "o"),
    "な": ("N", "N", "a"), "に": ("N", "N", "i"), "ぬ": ("N", "N", "u"), "ね": ("N", "N", "e"), "の": ("N", "N", "o"),
    "は": ("H", "H", "a"), "ひ": ("H", "H", "i"), "ふ": ("P", "P", "u"), "へ": ("H", "H", "e"), "ほ": ("H", "H", "o"),
    "ば": ("P", "P", "a"), "び": ("P", "P", "i"), "ぶ": ("P", "P", "u"), "べ": ("P", "P", "e"), "ぼ": ("P", "P", "o"),
    "ぱ": ("P", "P", "a"), "ぴ": ("P", "P", "i"), "ぷ": ("P", "P", "u"), "ぺ": ("P", "P", "e"), "ぽ": ("P", "P", "o"),
    "ま": ("M", "M", "a"), "み": ("M", "M", "i"), "む": ("M", "M", "u"), "め": ("M", "M", "e"), "も": ("M", "M", "o"),
    "や": ("J", "J", "a"), "ゆ": ("J", "J", "u"), "よ": ("J", "J", "o"),
    "ら": ("R", "R", "a"), "り": ("R", "R", "i"), "る": ("R", "R", "u"), "れ": ("R", "R", "e"), "ろ": ("R", "R", "o"),
    "わ": ("W", "W", "a"), "を": ("", "", "o"),
    "ん": ("N", "N", ""), "っ": ("", "", ""),
}
_YOON_VOWEL = {"ゃ": "a", "ゅ": "u", "ょ": "o"}
# Sibilant/affricate bases (し/じ/ち/ぢ) merge palatalization into a single alveolo-palatal consonant;
# all other palatalized bases (き/ぎ/に/ひ/び/ぴ/み/り) yield C + J + V (like Linear B RA2 -> RJa).
_YOON_NO_GLIDE = {"し", "じ", "ち", "ぢ"}


def japanese_form(kana: str, *, mode: str = "m1") -> str:
    """Convert a Hiragana string to M1 consonants ('m1'), Dolgopolsky consonants ('dolgo'), or CV classes ('cv')."""
    if mode not in ("m1", "dolgo", "cv"):
        raise ValueError(f"unknown mode: {mode!r}")
    out: list[str] = []
    i = 0
    n = len(kana)
    while i < n:
        ch = kana[i]
        if ch not in _HIRA_MAP:
            raise ValueError(f"unmapped Hiragana character {ch!r} in {kana!r}")
        c_m1, c_dolgo, vow = _HIRA_MAP[ch]
        cons = c_m1 if mode == "m1" else c_dolgo
        if i + 1 < n and kana[i + 1] in _YOON_VOWEL:
            yv = _YOON_VOWEL[kana[i + 1]]
            glide = "" if ch in _YOON_NO_GLIDE else "J"
            out.append(cons + glide + (yv if mode == "cv" else ""))
            i += 2
        else:
            out.append(cons + (vow if mode == "cv" else ""))
            i += 1
    return "".join(out)


def jmdict_native_verbs(jmdict_data: dict) -> list[tuple[int, str]]:
    """Deterministic list of (entry_id, common_hiragana_reading) for single-word native Japanese verbs.

    Keeps entries whose senses carry a native verb part-of-speech tag (`v1`, `v5*`, or `vk`), excluding
    expressions (`exp`) and Sino-Japanese/loan `suru` verbal nouns (`vs`), sorted by ascending JMdict entry ID.
    """
    out: list[tuple[int, str]] = []
    for w in sorted(jmdict_data["words"], key=lambda x: int(x["id"])):
        pos = {p for s in w["sense"] for p in s.get("partOfSpeech", [])}
        if not any(p == "v1" or p.startswith("v5") or p == "vk" for p in pos):
            continue
        if "exp" in pos or "vs" in pos:
            continue
        cands = [k["text"] for k in w["kana"] if k.get("common") and _HIRA_ONLY.match(k["text"])]
        if cands:
            out.append((int(w["id"]), cands[0]))
    return out


def japanese_verb_forms(jmdict_data: dict, *, mode: str = "m1", size: int = ENGLISH_SIZE,
                        min_len: int = 2, max_len: int = 4) -> tuple[frozenset[str], dict]:
    """First `size` distinct Japanese verb forms (by ascending JMdict entry ID) in length range [min_len, max_len]."""
    verbs = jmdict_native_verbs(jmdict_data)
    forms: list[str] = []
    seen: set[str] = set()
    skipped = {"length": 0, "duplicate": 0}
    last = None
    for entry_id, reading in verbs:
        if len(forms) == size:
            break
        form = japanese_form(reading, mode=mode)
        if not min_len <= len(form) <= max_len:
            skipped["length"] += 1
            continue
        if form in seen:
            skipped["duplicate"] += 1
            continue
        seen.add(form)
        forms.append(form)
        last = (reading, entry_id)
    if len(forms) < size:
        raise ValueError(f"only {len(forms)} distinct forms, {size} wanted")
    return frozenset(forms), {"verbs_ranked": len(verbs), "last_verb_taken": last, "skipped": skipped}


def _load_jmdict(path: Path = JMDICT_ZIP, verify_hash: bool = True) -> tuple[dict, str]:
    import json
    import zipfile
    if not path.exists():
        raise FileNotFoundError(f"{path} is not fetched; run python data/raw/jmdict/fetch.py")
    data = path.read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if verify_hash and got != JMDICT_SHA256:
        raise RuntimeError(f"HASH MISMATCH for {path}: {got}, expected {JMDICT_SHA256}")
    with zipfile.ZipFile(path) as z:
        payload = json.loads(z.read(z.namelist()[0]).decode("utf-8"))
    return payload, got


def japanese_verbs(path: Path = JMDICT_ZIP, verify_hash: bool = True) -> Lexicon:
    payload, got = _load_jmdict(path, verify_hash)
    forms, info = japanese_verb_forms(payload, mode="m1", size=ENGLISH_SIZE, min_len=2, max_len=4)
    return Lexicon("japanese-verbs", forms, "real", {
        "source": f"EDRDG JMdict common subset (scriptin/jmdict-simplified {JMDICT_RELEASE})",
        "release": JMDICT_RELEASE, "sha256": got, "licence": "CC BY-SA 4.0",
        "conversion": "native verbs (v1/v5*/vk, excl. exp/vs); first common Hiragana reading; sorted by ascending "
                      "JMdict ID; consonants to M1 classes (っ dropped, ふ->P, ち/つ->S, だ/で/ど->D); length 2-4; "
                      "first 502 distinct skeletons",
        **info,
    })


def japanese_verbs_dolgo(path: Path = JMDICT_ZIP, verify_hash: bool = True) -> Lexicon:
    payload, got = _load_jmdict(path, verify_hash)
    forms, info = japanese_verb_forms(payload, mode="dolgo", size=ENGLISH_SIZE, min_len=2, max_len=4)
    return Lexicon("japanese-verbs-dolgo", forms, "real", {
        "source": f"EDRDG JMdict common subset (scriptin/jmdict-simplified {JMDICT_RELEASE})",
        "release": JMDICT_RELEASE, "sha256": got, "licence": "CC BY-SA 4.0",
        "classes": DOLGO_NOTE,
        "conversion": "native verbs (v1/v5*/vk, excl. exp/vs); first common Hiragana reading; sorted by ascending "
                      "JMdict ID; consonants to Dolgopolsky classes (っ dropped, ふ->P, ち/つ->K, だ/で/ど->T); "
                      "length 2-4; first 502 distinct skeletons",
        **info,
    })


REGISTRY.update({"japanese-verbs": japanese_verbs, "japanese-verbs-dolgo": japanese_verbs_dolgo})


# ---- Consonant+Vowel (CV) lexicons, for method M2CV ----------------------------------------------
# Same four languages and selection rules, retaining vowels in a 5-vowel system (a, e, i, o, u) alongside
# Dolgopolsky's ten consonant classes (uppercase: P, T, S, K, M, N, R, W, J, H). Form lengths 3-8.

CV_MIN_LEN = 3
CV_MAX_LEN = 8
CV_NOTE = "Dolgopolsky consonants (10 classes, uppercase) + 5 vowels (a, e, i, o, u, lowercase); length 3-8"

HEBREW_VOWELS = {
    "\u05b7": "a", "\u05b8": "a", "\u05b2": "a",  # patah, qamats, hataf patah
    "\u05b5": "e", "\u05b6": "e", "\u05b1": "e",  # tsere, segol, hataf segol
    "\u05b4": "i",                                # hiriq
    "\u05b9": "o", "\u05ba": "o", "\u05b3": "o", "\u05c7": "o",  # holam, hataf qamats, qamats qatan
    "\u05bb": "u",                                # qubuts
}
_HEBREW_IGNORED = {"\u05b0", "\u05bc", "\u05c1", "\u05c2"}  # sheva, dagesh, shin/sin dots

ENGLISH_CV = {
    **ENGLISH_DOLGO,
    "ER": "eR",
    "AA": "a", "AE": "a", "AH": "a",
    "EH": "e",
    "IH": "i", "IY": "i",
    "AO": "o",
    "UH": "u", "UW": "u",
    "AW": "au", "AY": "ai", "EY": "ei", "OW": "ou", "OY": "oi",
}

TURKISH_CV = {
    **TURKISH_DOLGO,
    "a": "a", "â": "a",
    "e": "e",
    "i": "i", "ı": "i", "î": "i",
    "o": "o", "ö": "o",
    "u": "u", "ü": "u", "û": "u",
}


def hebrew_cv_form(word: str) -> str:
    """Convert a vocalized Hebrew/Aramaic word (with niqqud) to M2CV classes.

    Handles shuruq (ו + dagesh not followed by a vowel -> 'u') and holam male (ו + holam -> 'o').
    Sheva, non-shuruq dagesh, shin/sin dots, and cantillation marks are dropped.
    """
    out: list[str] = []
    i = 0
    n = len(word)
    while i < n:
        c = word[i]
        if c == "ו" and i + 1 < n:
            nxt = word[i + 1]
            if nxt == "\u05bc" and (i + 2 >= n or word[i + 2] not in HEBREW_VOWELS):
                out.append("u")
                i += 2
                continue
            if nxt in ("\u05b9", "\u05ba"):
                out.append("o")
                i += 2
                continue
        if c in HEBREW_DOLGO:
            out.append(HEBREW_DOLGO[c])
        elif c in HEBREW_VOWELS:
            out.append(HEBREW_VOWELS[c])
        # cantillation marks and _HEBREW_IGNORED are skipped
        i += 1
    return "".join(out)


def hebrew_verb_cv_forms(xml: str, min_len: int = CV_MIN_LEN, max_len: int = CV_MAX_LEN) -> frozenset[str]:
    """Vocalized CV forms of verb lemmas (Hebrew and Biblical Aramaic) in HebrewStrong.xml."""
    out: set[str] = set()
    for m in _VERB.finditer(xml):
        f = hebrew_cv_form(m.group(2))
        if min_len <= len(f) <= max_len:
            out.add(f)
    return frozenset(out)


def hebrew_strong_verbs_cv(path: Path = HEBREW_XML, verify_hash: bool = True) -> Lexicon:
    base = hebrew_strong_verbs(path, verify_hash=verify_hash)
    forms = hebrew_verb_cv_forms(path.read_text(encoding="utf-8"))
    meta = {k: v for k, v in base.meta.items() if k != "conversion"}
    return Lexicon("hebrew-strong-verbs-cv", forms, "real", {
        **meta, "classes": CV_NOTE,
        "conversion": "verb lemmas (heb, arc); consonants to Dolgopolsky classes and niqqud vowels to 5-vowel "
                      "classes (shuruq->u, holam male->o, sheva/dagesh/cantillation dropped); length 3-8",
    })


def english_verbs_cv(cmudict: Path = CMUDICT, wordnet_zip: Path = WORDNET_ZIP, verify_hash: bool = True) -> Lexicon:
    import zipfile
    base = english_verbs(cmudict, wordnet_zip, verify_hash=verify_hash)
    with zipfile.ZipFile(wordnet_zip) as z:
        index_verb = z.read("wordnet/index.verb").decode("utf-8")
    forms, info = english_verb_skeletons(index_verb, cmudict.read_text(encoding="utf-8"),
                                         size=ENGLISH_SIZE, classes=ENGLISH_CV,
                                         min_len=CV_MIN_LEN, max_len=CV_MAX_LEN)
    meta = {k: v for k, v in base.meta.items() if k not in ("conversion", "last_verb_taken", "skipped")}
    return Lexicon("english-verbs-cv", forms, "real", {
        **meta, **info, "classes": CV_NOTE,
        "conversion": "single-word verbs by SemCor tagged-sense count; first CMUdict pronunciation; phones to "
                      "M2CV classes (ENGLISH_CV: Dolgopolsky consonants + 5 vowels, diphthongs as two vowels, "
                      "ER->eR); length 3-8; first 502 distinct forms",
    })


def turkish_cv_form(verb: str) -> str:
    """CV form of a Turkish verb stem (infinitive without -mak/-mek)."""
    stem = verb[:-3]
    out = []
    for c in stem:
        if c not in TURKISH_CV:
            raise ValueError(f"no CV class for {c!r} in {verb!r}")
        out.append(TURKISH_CV[c])
    return "".join(out)


def turkish_verb_cv_forms(dictionary: str, frequencies: str, size: int = ENGLISH_SIZE,
                          min_len: int = CV_MIN_LEN, max_len: int = CV_MAX_LEN) -> tuple[frozenset[str], dict]:
    entries = zemberek_verbs(dictionary)
    counts = word_counts(frequencies)
    compounds = sorted(v for v in entries if turkish_compound(v, entries))
    ranked = sorted((v for v in entries if v not in set(compounds)), key=lambda v: (-counts.get(v, 0), v))
    forms: list[str] = []
    seen: set[str] = set()
    skipped = {"length": 0, "duplicate": 0}
    last = None
    for v in ranked:
        if len(forms) == size:
            break
        f = turkish_cv_form(v)
        if not min_len <= len(f) <= max_len:
            skipped["length"] += 1
            continue
        if f in seen:
            skipped["duplicate"] += 1
            continue
        seen.add(f)
        forms.append(f)
        last = (v, counts.get(v, 0))
    if len(forms) < size:
        raise ValueError(f"only {len(forms)} distinct CV forms, {size} wanted")
    return frozenset(forms), {"verbs": len(entries), "compounds_excluded": len(compounds),
                              "verbs_ranked": len(ranked), "last_verb_taken": last, "skipped": skipped}


def turkish_verbs_cv(dictionary: Path = ZEMBEREK_DICT, frequencies: Path = TR_FREQ, verify_hash: bool = True) -> Lexicon:
    base = turkish_verbs(dictionary, frequencies, verify_hash=verify_hash)
    forms, info = turkish_verb_cv_forms(dictionary.read_text(encoding="utf-8"), frequencies.read_text(encoding="utf-8"))
    meta = {k: v for k, v in base.meta.items() if k not in ("conversion", "last_verb_taken", "skipped")}
    return Lexicon("turkish-verbs-cv", forms, "real", {
        **meta, **info, "classes": CV_NOTE,
        "conversion": "infinitive verbs; light-verb compounds excluded; ranked by infinitive count; stem to M2CV "
                      "classes (TURKISH_CV: Dolgopolsky consonants + 5 vowels, ğ dropped); length 3-8; first 502 "
                      "distinct forms",
    })


def japanese_verbs_cv(path: Path = JMDICT_ZIP, verify_hash: bool = True) -> Lexicon:
    payload, got = _load_jmdict(path, verify_hash)
    forms, info = japanese_verb_forms(payload, mode="cv", size=ENGLISH_SIZE, min_len=CV_MIN_LEN, max_len=CV_MAX_LEN)
    return Lexicon("japanese-verbs-cv", forms, "real", {
        "source": f"EDRDG JMdict common subset (scriptin/jmdict-simplified {JMDICT_RELEASE})",
        "release": JMDICT_RELEASE, "sha256": got, "licence": "CC BY-SA 4.0",
        "classes": CV_NOTE,
        "conversion": "native verbs (v1/v5*/vk, excl. exp/vs); first common Hiragana reading; sorted by ascending "
                      "JMdict ID; Hiragana to M2CV classes (Dolgopolsky consonants + 5 vowels, っ dropped, ふ->Pu, "
                      "ち/つ->Ki/Ku, yōon palatal glide J except sibilants/affricates); length 3-8; first 502 "
                      "distinct forms",
        **info,
    })


REGISTRY.update({
    "hebrew-strong-verbs-cv": hebrew_strong_verbs_cv,
    "english-verbs-cv": english_verbs_cv,
    "turkish-verbs-cv": turkish_verbs_cv,
    "japanese-verbs-cv": japanese_verbs_cv,
})
