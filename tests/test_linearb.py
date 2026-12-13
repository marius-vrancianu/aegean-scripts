"""Linear B control corpus (A1.10): hand-checked fixture tests, edge cases, and manifest checks.

Fixture sources checked (2026-12-13):
- PY Ta 641: LiBER tablet/view/5344; Ventris & Chadwick 1973 (DMG2).
- PY An 1: Smodlaka Vitas 2021 (Antiquitas Viva 62); Zadka 2019; Ventris & Chadwick 1973.
- KN Fp(1) 1 + 31: CoMIK; LiBER tablet/view/4088 (Scribe 138); Duev 2019; Salgarella 2021.
- KN Dd 1366 + 5360: Knossos 100-sheep tablet (72 + 27 + 1 = 100), verifying recovery of the
  primary DAMOS numeral 72 against the upstream linearb.xyz Unicode bug (74).
- PY Aa 60: Pylos women/children ration tablet with DA/TA isolated abbreviations.
- KN K(1) 877 + 1052: vessel ligature *212VAS+U decomposition.
"""
from __future__ import annotations

import json

import pytest

from aegean.corpus import linearb


def test_fixture_py_ta_641():
    """Hand-checked against LiBER tablet/view/5344 and Ventris & Chadwick 1973 (DMG2)."""
    rec = {
        "label": "PY Ta 641",
        "site": "Pylos",
        "scribe": "",
        "findspot": "",
        "context": "-",
        "transliteratedWords": [
            "ti-ri-po-de", "a3-ke-u", "ke-re-si-jo", "we-ke", "*201VAS", "2",
            "\n",
            "qe-to", "*203VAS", "3", "di-pa", "me-zo-e", "qe-to-ro-we", "*202VAS", "1",
        ],
        "words": [
            "𐀴𐀪𐀡𐀆", "𐁁𐀐𐀄", "𐀐𐀩𐀯𐀍", "𐀸𐀐", "𐃠", "𐄈",
            "\n",
            "𐀤𐀵", "𐃢", "𐄉", "𐀇𐀞", "𐀕𐀿𐀁", "𐀤𐀵𐀫𐀸", "𐃡", "𐄇",
        ],
    }
    doc = linearb.parse_record("Py641", rec)
    assert doc["site"] == "Pylos" and doc["site_code"] == "PY"
    assert doc["support"] == "tablet" and doc["series"] == "Ta" and doc["series_prefix"] == "T"
    assert doc["scribe"] is None
    assert len(doc["lines"]) == 2
    ln0 = doc["lines"][0]["items"]
    assert [(it["kind"], it["translit"]) for it in ln0] == [
        ("word", "ti-ri-po-de"), ("word", "a3-ke-u"), ("word", "ke-re-si-jo"),
        ("word", "we-ke"), ("logogram", "*201VAS"), ("numeral", "2"),
    ]
    assert ln0[0]["sign_ids"] == ["B037", "B053", "B011", "B045"]
    assert ln0[0]["n_signs"] == 4 and ln0[0]["intact"] is True
    assert ln0[4]["base_logogram"] == "*201VAS" and ln0[4]["is_ligature"] is False
    assert ln0[5]["numeral_value"] == 2 and "flags" not in ln0[5]

    ln1 = doc["lines"][1]["items"]
    assert ln1[0]["translit"] == "qe-to" and ln1[2]["numeral_value"] == 3
    assert ln1[6]["base_logogram"] == "*202VAS" and ln1[7]["numeral_value"] == 1


def test_fixture_py_an_1_rowers():
    """Hand-checked against Smodlaka Vitas 2021 & Zadka 2019: 5 coastal towns summing to 30 VIR."""
    rec = {
        "label": "PY An 1 + fr. + fr.",
        "site": "Pylos",
        "scribe": "",
        "transliteratedWords": [
            "e-re-ta", "pe-re-u-ro-na-de", "/", "i-jo-te", "\n",
            "ro-o-wa", "VIR", "8", "\n",
            "ri-jo", "VIR", "5", "\n",
            "po-ra-pi", "VIR", "4", "\n",
            "te-ta-ra-ne", "VIR", "6", "\n",
            "a-po-ne-we", "VIR", "7", "\n",
            "vac.",
        ],
        "words": [
            "𐀁𐀩𐀲", "𐀟𐀩𐀄𐀫𐀙𐀆", "/", "𐀂𐀍𐀳", "\n",
            "𐀫𐀃𐀷", "𐂀", "𐄎", "\n",
            "𐀪𐀍", "𐂀", "𐄋", "\n",
            "𐀡𐀨𐀠", "𐂀", "𐄊", "\n",
            "𐀳𐀲𐀨𐀚", "𐂀", "𐄌", "\n",
            "𐀀𐀡𐀚𐀸", "𐂀", "𐄍", "\n",
            "vac.",
        ],
    }
    doc = linearb.parse_record("Py1", rec)
    assert doc["series"] == "An"
    nums = [it["numeral_value"] for ln in doc["lines"] for it in ln["items"] if it["kind"] == "numeral"]
    assert nums == [8, 5, 4, 6, 7] and sum(nums) == 30
    assert doc["lines"][-1]["items"] == [{"kind": "vacat", "translit": "vac.", "unicode": "vac."}]


def test_fixture_kn_fp1_measures_and_total():
    """Hand-checked against CoMIK / LiBER tablet/view/4088 (Scribe 138) / Duev 2019 / Salgarella 2021."""
    rec = {
        "label": "KN Fp(1) 1 + 31",
        "site": "Knossos",
        "scribe": "Scribe 138",
        "transliteratedWords": [
            "de-u-ki-jo-jo", "me-no", "\n",
            "di-ka-ta-jo", "/", "di-we", "OLE", "S", "1", "\n",
            "qe-ra-si-ja", "OLE", "S", "1", "[", "\n",
            "to-so", "OLE", "3", "S", "2", "V", "2",
        ],
        "words": [
            "𐀆𐀄𐀑𐀍𐀍", "𐀕𐀜", "\n",
            "𐀇𐀏𐀲𐀍", "/", "𐀇𐀸", "𐂕", "𐄽", "𐄇", "\n",
            "𐀤𐀨𐀯𐀊", "𐂕", "𐄽", "𐄇", "[", "\n",
            "𐀵𐀰", "𐂕", "𐄉", "𐄽", "𐄈", "𐄾", "𐄈",
        ],
    }
    doc = linearb.parse_record("Kn1", rec)
    assert doc["site"] == "Knossos" and doc["series"] == "Fp(1)" and doc["series_base"] == "Fp"
    assert doc["scribe"] == "Scribe 138"
    # Check liquid measure S and dry/liquid measure V
    ln1 = doc["lines"][1]["items"]
    assert ln1[4]["kind"] == "measure" and ln1[4]["unit"] == "S" and ln1[4]["measure_class"] == "liquid"
    # Check trailing `[` marks previous numeral as right_break / not intact
    ln2 = doc["lines"][2]["items"]
    assert ln2[-1]["kind"] == "numeral" and ln2[-1]["right_break"] is True and ln2[-1]["intact"] is False
    # Check to-so total line
    ln3 = doc["lines"][3]["items"]
    assert [(it["kind"], it["translit"]) for it in ln3] == [
        ("word", "to-so"), ("logogram", "OLE"), ("numeral", "3"),
        ("measure", "S"), ("numeral", "2"), ("measure", "V"), ("numeral", "2"),
    ]


def test_fixture_kn_dd_1366_upstream_numeral_bug_recovery():
    """KN Dd 1366 + 5360: 72 + 27 + 1 = 100 sheep. linearb.xyz encodes '72' as Unicode 74 (𐄖𐄊)."""
    rec = {
        "label": "KN Dd 1366 + 5360",
        "site": "Knossos",
        "scribe": "Scribe 117",
        "transliteratedWords": [
            "]", "OVIS:m", "72", "OVIS:f", "27", "\n",
            "]", "na", "/", "da-wo", "pa", "OVIS:m", "1",
        ],
        "words": [
            "]", "𐂇", "𐄖𐄊", "𐂆", "𐄑𐄍", "\n",
            "]", "𐀙", "/", "𐀅𐀺", "𐀞", "𐂇", "𐄇",
        ],
    }
    doc = linearb.parse_record("Kn1366", rec)
    ln0 = doc["lines"][0]["items"]
    assert ln0[0]["kind"] == "logogram" and ln0[0]["base_logogram"] == "OVIS" and ln0[0]["variant"] == "m"
    assert ln0[0]["left_break"] is True and ln0[0]["intact"] is False
    assert ln0[1]["kind"] == "numeral" and ln0[1]["numeral_value"] == 72
    assert "unicode_numeral_mismatch" in ln0[1]["flags"]
    assert ln0[3]["numeral_value"] == 27 and "flags" not in ln0[3]
    nums = [it["numeral_value"] for ln in doc["lines"] for it in ln["items"] if it["kind"] == "numeral"]
    assert sum(nums) == 100


def test_fixture_abbrevs_and_ligatures():
    """PY Aa 60 (DA/TA abbreviations) and KN K(1) 877 (*212VAS+U ligature)."""
    py60 = linearb.parse_record("Py60", {
        "label": "PY Aa 60",
        "site": "Pylos",
        "transliteratedWords": ["e-wi-ri-pi-ja", "MUL", "16", "DA", "1", "TA", "1"],
        "words": ["𐀁𐀹𐀪𐀠𐀊", "𐂁", "𐄐𐄌", "𐀅", "𐄇", "𐀲", "𐄇"],
    })
    kinds = [(it["kind"], it["translit"]) for it in py60["lines"][0]["items"]]
    assert kinds == [
        ("word", "e-wi-ri-pi-ja"), ("logogram", "MUL"), ("numeral", "16"),
        ("abbrev", "DA"), ("numeral", "1"), ("abbrev", "TA"), ("numeral", "1"),
    ]

    kn877 = linearb.parse_record("Kn877", {
        "label": "KN K(1) 877 [+] 1052",
        "site": "Knossos",
        "transliteratedWords": ["a-tu-ko", "*212VAS+U", "TELA;1+TE", "OVIS"],
        "words": ["𐀀𐀶𐀒", "𐃫𐀄", "𐂧𐀳", "𐀥"],
    })
    items = kn877["lines"][0]["items"]
    assert items[1]["kind"] == "logogram" and items[1]["base_logogram"] == "*212VAS"
    assert items[1]["adjuncts"] == ["U"] and items[1]["is_ligature"] is True
    assert items[2]["base_logogram"] == "TELA" and items[2]["variant"] == "1" and items[2]["adjuncts"] == ["TE"]
    # OVIS shares syllabogram codepoint B021 (qi) but is a named logogram, not an abbrev
    assert items[3]["kind"] == "logogram" and items[3]["base_logogram"] == "OVIS"


def test_editorial_markers_erasures_and_support_types():
    """Latin editorial notes never become words; erasure/partial/broken hyphens set intact=False; vase/sealing supports."""
    rec = {
        "label": "TH Wv 1",
        "site": "Thebes",
        "transliteratedWords": [
            "inf.", "sup.", "vacat", "deest", "sigillum", "⟦", "pa-i-to", "⟧",
            "⌞", "ko-no-so", "⌟", "*56-", "-jo", "Q", "1",
        ],
        "words": [
            "inf.", "sup.", "vacat", "deest", "sigillum", "⟦", "𐀞𐀂𐀵", "⟧",
            "⌞", "𐀒𐀜𐀰", "⌟", "𐁖", "𐀍", "Q", "𐄇",
        ],
    }
    doc = linearb.parse_record("ThWv1", rec)
    assert doc["site"] == "Thebes" and doc["support"] == "sealing" and doc["series_base"] == "Wv"
    items = doc["lines"][0]["items"]
    by_t = {it["translit"]: it for it in items}
    assert by_t["inf."]["kind"] == "marker" and by_t["sigillum"]["kind"] == "marker"
    assert by_t["vacat"]["kind"] == "vacat" and by_t["deest"]["kind"] == "vacat"
    assert by_t["pa-i-to"]["erased"] is True and by_t["pa-i-to"]["intact"] is False
    assert by_t["ko-no-so"]["partial"] is True and by_t["ko-no-so"]["intact"] is False
    assert by_t["*56"]["kind"] == "word" and by_t["*56"]["right_break"] is True and by_t["*56"]["intact"] is False
    assert by_t["jo"]["kind"] == "word" and by_t["jo"]["left_break"] is True and by_t["jo"]["intact"] is False
    assert by_t["Q"]["kind"] == "measure" and by_t["Q"]["measure_class"] == "weight"

    vase = linearb.parse_record("Va1", {"label": "SID 1", "site": "Vases - Sidon", "transliteratedWords": [], "words": []})
    assert vase["site"] == "Sidon" and vase["support"] == "vase" and vase["site_code"] == "SID"


def test_committed_manifest_and_optional_built_files():
    assert linearb.MANIFEST_PATH.exists()
    m = json.loads(linearb.MANIFEST_PATH.read_text(encoding="utf-8"))
    assert m["task"] == "A1.10"
    assert m["counts"]["documents"] == 5889
    assert m["counts"]["by_site_detail"]["Knossos"]["tablet"] + m["counts"]["by_site_detail"]["Knossos"]["sealing"] == 4223
    assert m["counts"]["by_site"]["Pylos"] == 986
    assert m["counts"]["unicode_numeral_mismatches"] == 60
    assert "CC BY-NC-SA 4.0" in m["licence"]

    if linearb.TABLETS_PATH.exists() and linearb.LEXICON_PATH.exists():
        kn = linearb.load_tablets(sites={"Knossos"}, supports={"tablet"})
        py = linearb.load_tablets(sites={"Pylos"}, supports={"tablet"})
        assert len(kn) == 4157 and len(py) == 943
        lex = linearb.load_lexicon()
        assert "pa-i-to" in lex and "place" in lex["pa-i-to"]["lex_tags"]
        assert "to-so" in lex and "o-pe-ro" in lex
    else:
        pytest.skip("built Linear B JSONL files not present on this machine")
