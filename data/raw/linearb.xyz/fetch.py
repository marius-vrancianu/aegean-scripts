"""Fetch the pinned linearb.xyz files (LinearBInscriptions.js and lexicon.js) and verify hashes.

Source: https://github.com/mwenge/linearb.xyz (Rob Hogan).
Transcriptions and metadata come from DAMOS (https://damos.hf.uio.no, CC BY-NC-SA 4.0);
lexicon comes from https://linear-b.kinezika.com/lexicon.html (no licence stated).
The repository has no LICENSE file, so files are fetched, never committed.

Note: annotations.js in that repository is an unrelated Linear A file copied from
lineara.xyz and is intentionally NOT fetched.

Usage: python data/raw/linearb.xyz/fetch.py
"""
from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

COMMIT = "84e0b00ec00292e7afd4f88315dd715b11666efb"
FILES = {
    "LinearBInscriptions.js": "0967d75699b814888f47e7abff3e0b40e5e3aaa2cc67983bfcc371925fa5c1cf",
    "lexicon.js": "0a9c71829dfb5c45ed0b68fbe9ef5c1e6c5e7569ec229c22b521461d063ebf6c",
}
BASE_URL = f"https://raw.githubusercontent.com/mwenge/linearb.xyz/{COMMIT}"
DEST_DIR = Path(__file__).resolve().parent / COMMIT[:12]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        dest = DEST_DIR / name
        if dest.exists() and sha256(dest) == expected:
            print(f"OK (cached): {dest}")
            continue
        url = f"{BASE_URL}/{name}"
        tmp = dest.with_suffix(".part")
        with urllib.request.urlopen(url, timeout=120) as r:
            tmp.write_bytes(r.read())
        got = sha256(tmp)
        if got != expected:
            tmp.unlink()
            print(f"HASH MISMATCH for {name}: expected {expected}, got {got}", file=sys.stderr)
            return 1
        tmp.replace(dest)
        print(f"OK: {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
