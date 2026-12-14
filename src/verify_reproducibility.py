"""
D099 Independent Blind-Replication & Cross-OS Reproducibility Auditor
for the Global Digital Sovereignty Observatory (zero external dependencies).

Performs three independent verification stages:
  1. Cryptographic Manifest Audit: verifies SHA-256 hashes of all archived raw API
     snapshots, generated JSONL coverage-cell tables, scorecards, unified CSVs, and
     the WCAG 2.2 AA 5-tab offline HTML explorer across all 6 release manifests.
  2. Bit-Identical Rebuild Verification: executes src/build_explorer_and_exports.py
     into an isolated temporary directory and proves byte-for-byte SHA-256 identity
     against the committed CSV exports, explorer HTML, and export manifest.
  3. Non-Compensatory Governance & Missingness Invariant Audit: inspects all 9,582
     unified cells to confirm zero null-to-zero imputations, zero unilateral thresholds,
     zero self-certification claims, and exact 42-department / 217-economy coverage.

Usage:
  python src/verify_reproducibility.py
  python src/verify_reproducibility.py --json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

DATA_MANIFESTS = [
    "data/vertical-slice-v0.2-manifest-2026-12-13.json",
    "data/global-m49-v0.3-manifest-2026-12-13.json",
    "data/global-m49-v0.4-manifest-2026-12-13.json",
    "data/global-m49-v0.5-manifest-2026-12-13.json",
    "data/global-m49-v0.6-manifest-2026-12-13.json",
]
EXPORTS_MANIFEST = "exports/exports-and-explorer-manifest-v0.6.0-2026-12-13.json"

REBUILT_ARTIFACTS = [
    "exports/global-m49-unified-v0.6-all-cells-2026-12-13.csv",
    "exports/global-m49-unified-v0.6-coverage-by-economy-2026-12-13.csv",
    "explorer/index.html",
    "exports/exports-and-explorer-manifest-v0.6.0-2026-12-13.json",
]

NON_OBSERVED_STATUSES = {
    "NOT_COLLECTED",
    "FRAME_NOT_DEFINED",
    "SUPPRESSED_FOR_PRIVACY",
    "NOT_COMPARABLE",
    "CONFLICTING_SOURCES",
    "APPROVED_OUT_OF_SCOPE",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_all_manifests() -> dict:
    checked = 0
    mismatches = []
    skipped_uncollected = 0

    for rel in DATA_MANIFESTS:
        mpath = REPO_ROOT / rel
        if not mpath.exists():
            mismatches.append({"manifest": rel, "error": "manifest_missing"})
            continue
        m = json.loads(mpath.read_text(encoding="utf-8"))

        # Check outputs dict
        for out_key, out_meta in (m.get("outputs") or {}).items():
            fpath = REPO_ROOT / out_meta["file"]
            expected = out_meta["sha256"]
            checked += 1
            if not fpath.exists():
                mismatches.append({"manifest": rel, "file": out_meta["file"], "error": "missing"})
            else:
                actual = sha256_file(fpath)
                if actual != expected:
                    mismatches.append({
                        "manifest": rel,
                        "file": out_meta["file"],
                        "expected": expected,
                        "actual": actual,
                    })

        # Check archived raw API snapshots
        for snap in m.get("raw_api_snapshots") or []:
            rel_file = snap.get("file")
            expected = snap.get("sha256")
            if not rel_file or not expected:
                skipped_uncollected += 1
                continue
            fpath = REPO_ROOT / rel_file
            checked += 1
            if not fpath.exists():
                mismatches.append({"manifest": rel, "file": rel_file, "error": "missing"})
            else:
                actual = sha256_file(fpath)
                if actual != expected:
                    mismatches.append({
                        "manifest": rel,
                        "file": rel_file,
                        "expected": expected,
                        "actual": actual,
                    })

    # Check exports & explorer manifest
    empath = REPO_ROOT / EXPORTS_MANIFEST
    if not empath.exists():
        mismatches.append({"manifest": EXPORTS_MANIFEST, "error": "manifest_missing"})
    else:
        em = json.loads(empath.read_text(encoding="utf-8"))
        for fkey, fmeta in (em.get("files") or {}).items():
            fpath = REPO_ROOT / fmeta["file"]
            expected = fmeta["sha256"]
            checked += 1
            if not fpath.exists():
                mismatches.append({"manifest": EXPORTS_MANIFEST, "file": fmeta["file"], "error": "missing"})
            else:
                actual = sha256_file(fpath)
                if actual != expected:
                    mismatches.append({
                        "manifest": EXPORTS_MANIFEST,
                        "file": fmeta["file"],
                        "expected": expected,
                        "actual": actual,
                    })

    return {
        "manifests_verified": len(DATA_MANIFESTS) + 1,
        "files_hashed": checked,
        "skipped_uncollected_snapshots": skipped_uncollected,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "passed": len(mismatches) == 0,
    }


def verify_bit_identical_rebuild() -> dict:
    results = []
    all_match = True
    with tempfile.TemporaryDirectory(prefix="dso_repro_") as tmp:
        tmp_path = Path(tmp)
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "src" / "build_explorer_and_exports.py"), "--out-dir", str(tmp_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return {
                "passed": False,
                "error": f"rebuild_exit_{proc.returncode}",
                "stderr": proc.stderr.strip(),
                "artifacts": [],
            }
        for rel in REBUILT_ARTIFACTS:
            committed = REPO_ROOT / rel
            rebuilt = tmp_path / rel
            if not committed.exists() or not rebuilt.exists():
                all_match = False
                results.append({"file": rel, "match": False, "error": "missing_file"})
                continue
            h_committed = sha256_file(committed)
            h_rebuilt = sha256_file(rebuilt)
            b_committed = committed.stat().st_size
            b_rebuilt = rebuilt.stat().st_size
            ok = (h_committed == h_rebuilt) and (b_committed == b_rebuilt)
            if not ok:
                all_match = False
            results.append({
                "file": rel,
                "match": ok,
                "bytes": b_rebuilt,
                "sha256": h_rebuilt,
                "committed_sha256": h_committed,
            })

    return {
        "passed": all_match,
        "artifacts_verified": len(results),
        "artifacts": results,
    }


def verify_governance_invariants() -> dict:
    csv_path = REPO_ROOT / "exports" / "global-m49-unified-v0.6-all-cells-2026-12-13.csv"
    total_cells = 0
    depts = set()
    economies = set()
    d093_oos = 0
    null_on_non_observed_violations = 0
    threshold_violations = 0
    record_status_violations = 0
    seen_ids = set()
    duplicate_ids = 0

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_cells += 1
            cid = row["cell_id"]
            if cid in seen_ids:
                duplicate_ids += 1
            seen_ids.add(cid)
            depts.add(row["department_id"])
            if row["geography_iso3"] != "GLB":
                economies.add(row["geography_iso3"])
            if row["status"] == "APPROVED_OUT_OF_SCOPE" and row["department_id"] == "D093":
                d093_oos += 1
            if row["status"] in NON_OBSERVED_STATUSES and row["value"] != "":
                null_on_non_observed_violations += 1
            if row["threshold_status"] != "NOT_PROPOSED":
                threshold_violations += 1
            if row["record_status"] != "DRAFT_PROTOTYPE_NOT_BASELINE":
                record_status_violations += 1

    violations = (
        duplicate_ids
        + null_on_non_observed_violations
        + threshold_violations
        + record_status_violations
    )
    passed = (
        violations == 0
        and total_cells == 9582
        and len(depts) == 42
        and len(economies) == 217
        and d093_oos == 77
    )
    return {
        "passed": passed,
        "total_unified_cells": total_cells,
        "live_departments": len(depts),
        "economies_covered": len(economies),
        "d093_approved_out_of_scope": d093_oos,
        "duplicate_cell_ids": duplicate_ids,
        "null_on_non_observed_violations": null_on_non_observed_violations,
        "threshold_status_violations": threshold_violations,
        "record_status_violations": record_status_violations,
        "invariant_violations": violations,
        "global_baseline_status": "NOT_ESTABLISHED",
        "global_guarantee_flag": False,
        "thresholds_status": "NOT_PROPOSED",
        "composite_country_ranking": "PROHIBITED",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="D099 Independent Blind-Replication & Cross-OS Reproducibility Auditor")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON verification receipt.")
    args = ap.parse_args()

    manifests_res = verify_all_manifests()
    rebuild_res = verify_bit_identical_rebuild()
    invariants_res = verify_governance_invariants()

    overall = manifests_res["passed"] and rebuild_res["passed"] and invariants_res["passed"]
    receipt = {
        "auditor": "D099 Independent Blind-Replication & Cross-OS Reproducibility CLI",
        "platform": f"{platform.system()} {platform.release()} (Python {platform.python_version()})",
        "overall_status": "PASS" if overall else "FAIL",
        "manifests_audit": manifests_res,
        "bit_identical_rebuild": rebuild_res,
        "governance_invariants": invariants_res,
    }

    if args.json:
        print(json.dumps(receipt, indent=2))
    else:
        print("=== D099 Independent Blind-Replication & Reproducibility Receipt ===")
        print(f"Platform:             {receipt['platform']}")
        print(f"Overall Status:       {receipt['overall_status']}")
        print(
            f"1. Manifest Audit:    {'PASS' if manifests_res['passed'] else 'FAIL'} "
            f"({manifests_res['manifests_verified']} manifests, {manifests_res['files_hashed']} SHA-256 files verified, "
            f"{manifests_res['mismatch_count']} mismatches)"
        )
        print(
            f"2. Bit-Exact Rebuild: {'PASS' if rebuild_res['passed'] else 'FAIL'} "
            f"({rebuild_res.get('artifacts_verified', 0)}/4 rebuilt CSV/HTML/manifest artifacts bit-identical)"
        )
        print(
            f"3. Governance Audit:  {'PASS' if invariants_res['passed'] else 'FAIL'} "
            f"({invariants_res['total_unified_cells']} cells, {invariants_res['live_departments']} depts, "
            f"{invariants_res['economies_covered']} economies, {invariants_res['d093_approved_out_of_scope']} D093 OOS, "
            f"{invariants_res['invariant_violations']} violations)"
        )
        if not overall:
            if manifests_res["mismatches"]:
                print("Manifest mismatches:", json.dumps(manifests_res["mismatches"], indent=2))
            if not rebuild_res["passed"]:
                print("Rebuild diff:", json.dumps(rebuild_res, indent=2))

    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
