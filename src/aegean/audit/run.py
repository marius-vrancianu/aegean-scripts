"""CLI runner and batch BH-FDR evaluator for the A9.2 claims audit (H-A9-01 to H-A9-08).

Usage:
    python -m aegean.audit.run --out experiments/A9/results

Verifies that H-A9-01..H-A9-08 are merged on main (CLAUDE.md rule 3), loads the
training split of corpus-v1.0 via aegean.corpus.load (0 held-out documents read)
and the NeuroDecipher Linear B control, runs all eight pre-registered tests,
applies Benjamini-Hochberg FDR control at q = 0.05 (fixed m = 8), and writes
H-A9-01.json .. H-A9-08.json, batch.json, and batch-summary.md.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import multiprocessing
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from aegean.audit.claims import (
    run_h_a9_01,
    run_h_a9_02,
    run_h_a9_03,
    run_h_a9_04,
    run_h_a9_05,
    run_h_a9_06,
    run_h_a9_07,
    run_h_a9_08,
)
from aegean.audit.constants import BATCH_IDS, N_PERM, N_RESAMPLE, Q_FDR, SEEDS, SOURCE_ORDER
from aegean.audit.extract import linear_b_ab_words
from aegean.audit.stats import bh_adjust
from aegean.corpus import load

REPO = Path(__file__).resolve().parents[3]
DEFAULT_OUT = REPO / "experiments/A9/results"
MAIN_REFS = ("origin/main", "main")


class AuditRegistrationError(RuntimeError):
    """Raised when an A9 hypothesis file is missing or differs from main."""


def _git_show_main(repo: Path, rel: str) -> bytes | None:
    found_ref = False
    for ref in MAIN_REFS:
        r = subprocess.run(["git", "-C", str(repo), "show", f"{ref}:{rel}"], capture_output=True)
        if r.returncode == 0:
            return r.stdout
        if subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "-q", ref], capture_output=True).returncode == 0:
            found_ref = True
    if not found_ref:
        raise AuditRegistrationError(f"no {' or '.join(MAIN_REFS)} ref in {repo}")
    return None


def check_registered_batch(repo: Path = REPO) -> None:
    """Verify that H-A9-01..H-A9-08 exist and match the merged files on main."""
    for hid in BATCH_IDS:
        rel = f"hypotheses/{hid}.md"
        path = repo / rel
        if not path.is_file():
            raise AuditRegistrationError(f"{rel} does not exist (CLAUDE.md rule 3)")
        merged = _git_show_main(repo, rel)
        if merged is None:
            raise AuditRegistrationError(f"{rel} is not merged on main (CLAUDE.md rule 3)")
        if merged != path.read_bytes():
            raise AuditRegistrationError(f"{rel} differs from merged version on main")


def _sanitize_json(obj: Any) -> Any:
    """Recursively replace NaN/Inf floats with None for strict JSON output."""
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, dict):
        return {k: _sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_json(v) for v in obj]
    return obj


def decide_verdict(hid: str, res: dict[str, Any], p_adj: float, q: float = Q_FDR) -> str:
    """Apply the exact pre-registered decision rule for hypothesis `hid`."""
    if not res.get("guard_ok", False):
        return "inconclusive"
    prim = res["primary"]

    if hid in ("H-A9-01", "H-A9-02", "H-A9-03", "H-A9-05", "H-A9-07"):
        T = prim["T"]
        if T is None or math.isnan(T):
            return "inconclusive"
        return "supported" if (T > 0 and p_adj <= q) else "not_supported"

    if hid == "H-A9-04":
        T = prim["T"]
        p_glide_la = res["companion_internal"]["p_upper"]
        if T is None or math.isnan(T) or p_glide_la is None or math.isnan(p_glide_la):
            return "inconclusive"
        if p_glide_la <= 0.05 or T <= 0:
            return "not_supported"
        if T > 0 and p_adj <= q and p_glide_la > 0.05:
            return "supported"
        return "inconclusive"

    if hid == "H-A9-06":
        C = prim["C"]
        if C is None or math.isnan(C):
            return "inconclusive"
        if C >= 0.90 and p_adj <= q:
            return "supported"
        if C < 0.75 or p_adj > q:
            return "not_supported"
        return "inconclusive"

    if hid == "H-A9-08":
        T = prim["T"]
        null_mean = prim["null_mean"]
        if T is None or math.isnan(T) or null_mean is None or math.isnan(null_mean):
            return "inconclusive"
        return "supported" if (T < null_mean and p_adj <= q) else "not_supported"

    raise ValueError(f"unknown hypothesis ID: {hid}")


def evaluate_batch(results_by_id: dict[str, dict[str, Any]], *, q: float = Q_FDR) -> list[dict[str, Any]]:
    """Apply fixed m = 8 Benjamini-Hochberg FDR adjustment and assign verdicts.

    Any hypothesis whose guard fails receives p_for_bh = 1.0 so that m = 8 remains
    fixed and guarded tests cannot relax the significance threshold for others.
    """
    missing = [hid for hid in BATCH_IDS if hid not in results_by_id]
    if missing:
        raise ValueError(f"incomplete A9 batch; missing {missing}")

    p_for_bh: list[float] = []
    for hid in BATCH_IDS:
        r = results_by_id[hid]
        p_raw = r["primary"].get("p")
        if r.get("guard_ok", False) and p_raw is not None and not math.isnan(p_raw):
            p_for_bh.append(float(p_raw))
        else:
            p_for_bh.append(1.0)

    p_adjs = bh_adjust(p_for_bh)
    rows: list[dict[str, Any]] = []
    for hid, p_bh, p_adj in zip(BATCH_IDS, p_for_bh, p_adjs):
        r = results_by_id[hid]
        prim = r["primary"]
        stat_val = prim.get("C") if hid == "H-A9-06" else prim.get("T")
        verdict = decide_verdict(hid, r, p_adj, q=q)
        lb_val = r.get("linear_b_validation")
        rows.append({
            "hypothesis": hid,
            "layer": r["layer"],
            "statistic": stat_val,
            "p_raw": prim.get("p"),
            "p_for_bh": p_bh,
            "p_adj": p_adj,
            "guard_ok": r["guard_ok"],
            "guard_reason": r.get("guard_reason"),
            "linear_b_passed": lb_val["passed"] if lb_val is not None else None,
            "verdict": verdict,
        })
    return rows


def _git_head(repo: Path) -> str:
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "unknown"


def _fmt_num(x: float | None, digits: int = 4) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:.{digits}f}"


def render_batch_markdown(batch_payload: dict[str, Any]) -> str:
    """Render a concise Markdown summary table for the A9.2 audit batch."""
    prov = batch_payload["provenance"]
    lines = [
        "# A9.2 Claims-Audit Batch Summary (`H-A9-01` to `H-A9-08`)",
        "",
        f"Generated by `python -m aegean.audit.run` on `corpus-v1.0 @ {prov['git_commit']}` "
        f"(training split: {prov['training_documents']} documents; held-out documents read: 0). "
        f"Benjamini–Hochberg FDR at $q = {batch_payload['q_fdr']}$ over fixed $m = {batch_payload['m']}$.",
        "",
        "| Hypothesis | Layer | Primary stat | Raw $p$ | BH $p_{\\text{adj}}$ | Linear B check | Guard | Verdict |",
        "|---|---|---:|---:|---:|---|---|---|",
    ]
    for row in batch_payload["batch_table"]:
        lb = "n/a" if row["linear_b_passed"] is None else ("PASS" if row["linear_b_passed"] else "FAIL")
        guard = "OK" if row["guard_ok"] else f"BLOCKED ({row['guard_reason']})"
        lines.append(
            f"| `{row['hypothesis']}` | {row['layer']} | {_fmt_num(row['statistic'])} | "
            f"{_fmt_num(row['p_raw'])} | {_fmt_num(row['p_adj'])} | {lb} | {guard} | **{row['verdict']}** |"
        )
    lines.append("")
    return "\n".join(lines)


_SHARED_STATE: dict[str, Any] = {}


def _run_single_claim(args: tuple[str, int, int]) -> tuple[str, dict[str, Any], float]:
    hid, n_perm, n_resample = args
    t0 = time.monotonic()
    ws = _SHARED_STATE["witnesses"]
    docs = _SHARED_STATE["docs"]
    lb_words = _SHARED_STATE["lb_words"]
    seed = SEEDS[hid]
    if hid == "H-A9-01":
        res = run_h_a9_01(ws, docs, lb_words, n_perm=n_perm, n_resample=n_resample, seed=seed)
    elif hid == "H-A9-02":
        res = run_h_a9_02(ws, docs, n_perm=n_perm, n_resample=n_resample, seed=seed)
    elif hid == "H-A9-03":
        res = run_h_a9_03(ws, docs, lb_words, n_perm=n_perm, n_resample=n_resample, seed=seed)
    elif hid == "H-A9-04":
        res = run_h_a9_04(ws, docs, lb_words, n_perm=n_perm, n_resample=n_resample, seed=seed)
    elif hid == "H-A9-05":
        res = run_h_a9_05(ws, docs, n_perm=n_perm, n_resample=n_resample, seed=seed)
    elif hid == "H-A9-06":
        res = run_h_a9_06(ws, docs, n_perm=n_perm, n_resample=n_resample, seed=seed)
    elif hid == "H-A9-07":
        res = run_h_a9_07(ws, docs, n_perm=n_perm, n_resample=n_resample, seed=seed)
    elif hid == "H-A9-08":
        res = run_h_a9_08(ws, docs, n_perm=n_perm, n_resample=n_resample, seed=seed)
    else:
        raise ValueError(f"unknown hypothesis ID: {hid}")
    return hid, res, time.monotonic() - t0


def run_all(
    *,
    out_dir: Path = DEFAULT_OUT,
    n_perm: int = N_PERM,
    n_resample: int = N_RESAMPLE,
    workers: int | None = None,
    verify_registration: bool = True,
    repo: Path = REPO,
) -> dict[str, Any]:
    """Run all eight A9.2 tests on the training split and write results to `out_dir`."""
    if verify_registration:
        check_registered_batch(repo)

    docs = {r["key"]: r for r in load.documents()}
    witnesses = load.witnesses()  # training split only; verifies corpus-v1.0 manifest hash
    lb_words, lb_meta = linear_b_ab_words()

    n_workers = max(1, workers if workers is not None else min(os.cpu_count() or 1, 4))
    _SHARED_STATE["witnesses"] = witnesses
    _SHARED_STATE["docs"] = docs
    _SHARED_STATE["lb_words"] = lb_words

    tasks = [(hid, n_perm, n_resample) for hid in BATCH_IDS]
    results: dict[str, dict[str, Any]] = {}
    if n_workers == 1 or "fork" not in multiprocessing.get_all_start_methods():
        for task in tasks:
            hid, res, dt = _run_single_claim(task)
            results[hid] = res
            print(f"[audit] {hid} done in {dt:.1f}s", file=sys.stderr, flush=True)
    else:
        ctx = multiprocessing.get_context("fork")
        with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
            for hid, res, dt in ex.map(_run_single_claim, tasks):
                results[hid] = res
                print(f"[audit] {hid} done in {dt:.1f}s", file=sys.stderr, flush=True)

    batch_table = evaluate_batch(results, q=Q_FDR)
    verdict_by_id = {row["hypothesis"]: row for row in batch_table}

    witnesses_sha = hashlib.sha256(load.WITNESSES.read_bytes()).hexdigest()
    provenance = {
        "corpus": "corpus-v1.0",
        "split": "train",
        "heldout_docs_read": 0,
        "training_documents": len(docs),
        "training_witnesses": len(witnesses),
        "witnesses_sha256": witnesses_sha,
        "source_order": list(SOURCE_ORDER),
        "neurodecipher": lb_meta,
        "git_commit": _git_head(repo),
        "n_perm": n_perm,
        "n_resample": n_resample,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    for hid in BATCH_IDS:
        payload = _sanitize_json({
            **results[hid],
            "batch": verdict_by_id[hid],
            "provenance": provenance,
        })
        (out_dir / f"{hid}.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    batch_payload = _sanitize_json({
        "task": "A9.2",
        "batch_name": "A9 claims-audit batch 1",
        "m": len(BATCH_IDS),
        "q_fdr": Q_FDR,
        "provenance": provenance,
        "batch_table": batch_table,
    })
    (out_dir / "batch.json").write_text(json.dumps(batch_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out_dir / "batch-summary.md").write_text(render_batch_markdown(batch_payload), encoding="utf-8")
    return batch_payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run A9.2 claims-audit batch (H-A9-01 to H-A9-08).")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output directory for JSON/MD results.")
    parser.add_argument("--n-perm", type=int, default=N_PERM, help="Monte Carlo permutation replicates (default 10000).")
    parser.add_argument("--n-resample", type=int, default=N_RESAMPLE, help="A1.14 resampling draws (default 1000).")
    parser.add_argument("--workers", type=int, default=None, help="Parallel worker processes (default min(cpus, 4)).")
    args = parser.parse_args(argv)
    payload = run_all(out_dir=args.out, n_perm=args.n_perm, n_resample=args.n_resample, workers=args.workers)
    print(render_batch_markdown(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
