# linearb-words (Linear B word-role cross-check, A1.10)

Pinned snapshot of `word-sets/words.csv` from https://github.com/InsiderPhD/Linear-B-Dataset (commit `50099082190f2b0b98ad5e15fc35cfed51161587`, 2018-02-17).

- **Contents:** 2,330 Linear B word entries scraped from the now-offline `minoan.deaditerranean.com` glossary (citing Ventris & Chadwick 1973, McArthur 1993, Melena, Duhoux, etc.), with explicit category tags (`anthroponym`, `toponym`/`place-name`, `theonym`, `ethnic`, `occupation`, `title`).
- **Role in this repo:** secondary independent cross-check alongside `linearb.xyz/lexicon.js` for functional-role labels in A8.8 and onomastic checks in A3.9. Only `words.csv` is fetched (not `tablets.csv`).
- **Licence:** none stated in the upstream repository. Fetched locally via `python data/raw/linearb-words/fetch.py`, never committed.
