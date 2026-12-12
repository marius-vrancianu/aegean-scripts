"""Fetch the pinned jmdict-eng-common JSON zip and verify its hash.

EDRDG JMdict (via scriptin/jmdict-simplified); CC BY-SA 4.0 (see DATA_SOURCES.md).
Fetched, not committed, to keep the repository small.
Usage: python data/raw/jmdict/fetch.py
"""
import hashlib
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RELEASE = "3.6.2+20261208010459"
FILE = f"jmdict-eng-common-{RELEASE}.json.zip"
SHA256 = "6f8cf9c5a04edc5f9f15d2a9f858cdd7fd2d7634c40820549dce8565ce579569"
URL = (
    "https://github.com/scriptin/jmdict-simplified/releases/download/"
    f"{urllib.parse.quote(RELEASE, safe='')}/{urllib.parse.quote(FILE, safe='')}"
)

dest = Path(__file__).resolve().parent / RELEASE / FILE


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if dest.exists() and sha256(dest) == SHA256:
        print(f"OK (cached): {dest}")
        return 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    with urllib.request.urlopen(URL, timeout=120) as r:
        tmp.write_bytes(r.read())
    got = sha256(tmp)
    if got != SHA256:
        tmp.unlink()
        print(f"HASH MISMATCH: expected {SHA256}, got {got}", file=sys.stderr)
        return 1
    tmp.replace(dest)
    print(f"OK: {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
