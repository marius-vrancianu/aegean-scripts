"""Fetch the pinned Linear B word-role dataset (words.csv) and verify its hash.

Source: https://github.com/InsiderPhD/Linear-B-Dataset (word-sets/words.csv),
compiled from the now-offline minoan.deaditerranean.com Linear B glossary
(citing Ventris & Chadwick 1973, McArthur 1993, Duhoux 2008, etc.).
No licence is stated, so the file is fetched, never committed.

Usage: python data/raw/linearb-words/fetch.py
"""
from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

COMMIT = "50099082190f2b0b98ad5e15fc35cfed51161587"
REMOTE_PATH = "word-sets/words.csv"
SHA256 = "46fd41a0ec20c76e8905f8bc106cfaaa47208075ea46b29252987b66a01891ce"
URL = f"https://raw.githubusercontent.com/InsiderPhD/Linear-B-Dataset/{COMMIT}/{REMOTE_PATH}"
DEST = Path(__file__).resolve().parent / COMMIT[:12] / "words.csv"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if DEST.exists() and sha256(DEST) == SHA256:
        print(f"OK (cached): {DEST}")
        return 0
    DEST.parent.mkdir(parents=True, exist_ok=True)
    tmp = DEST.with_suffix(".part")
    with urllib.request.urlopen(URL, timeout=120) as r:
        tmp.write_bytes(r.read())
    got = sha256(tmp)
    if got != SHA256:
        tmp.unlink()
        print(f"HASH MISMATCH: expected {SHA256}, got {got}", file=sys.stderr)
        return 1
    tmp.replace(DEST)
    print(f"OK: {DEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
