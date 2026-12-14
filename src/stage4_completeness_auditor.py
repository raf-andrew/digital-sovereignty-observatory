"""
100-Department End-to-End Architecture Completeness Auditor (v0.8.0-staging)
for the Global Digital Sovereignty Observatory (zero external dependencies).

Audits the authoritative 100-Department Observability Matrix
(data/100-department-open-data-observability-matrix-v1.0.0-2026-12-13.jsonl)
and verifies that every single department D001-D100 maps cleanly to exactly one
non-overlapping operational pathway across:
  1. Frozen v0.6 Consultation Baseline (42 live departments)
  2. Stage 4 Wave 2A Live Staging Feeds (2 live departments: D022, D090)
  3. Stage 4 Wave 2A Opt-In Institutional Adapters (2 departments: D004, D055)
  4. Stage 4 Wave 2B Partner Device & Switching Lab (5 departments)
  5. Stage 4 Wave 2C Double-Coded Legal & AI Rubrics (7 departments)
  6. Stage 4 Tier 3 Sequential Partner Coalitions C1-C5 (42 departments)

Also confirms every referenced protocol, schema, adapter, and pipeline file exists
on disk and that total == 100 with 0 missing departments and 0 duplicate assignments.

Usage:
  python src/stage4_completeness_auditor.py
  python src/stage4_completeness_auditor.py --json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"

V06_CELL_FILES = [
    DATA_DIR / "global-m49-v0.3-coverage-cells-2026-12-13.jsonl",
    DATA_DIR / "global-m49-v0.4-expanded-cells-2026-12-13.jsonl",
    DATA_DIR / "global-m49-v0.5-complete-tier1-cells-2026-12-13.jsonl",
    DATA_DIR / "global-m49-v0.6-tier2-structural-cells-2026-12-13.jsonl",
]
V08_STAGING_CELLS = DATA_DIR / "staging-v0.8-wave2a-cells-2026-12-14.jsonl"
MATRIX_PATH = DATA_DIR / "100-department-open-data-observability-matrix-v1.0.0-2026-12-13.jsonl"

WAVE2A_OPT_IN = {"D004", "D055"}
WAVE2B_LAB = {"D051", "D068", "D072", "D073", "D078"}
WAVE2C_RUBRIC = {"D036", "D071", "D079", "D081", "D083", "D085", "D088"}
TIER3_COALITIONS = {
    "C1_DISABILITY_LANGUAGE_EMERGENCY": {"D009", "D015", "D016", "D017", "D019", "D049"},
    "C2_PRIVACY_SURVEILLANCE_REMEDY": {
        "D002", "D003", "D005", "D006", "D021", "D023", "D026",
        "D027", "D028", "D029", "D041", "D043", "D057", "D058",
    },
    "C3_CHILD_SURVIVOR_INDIGENOUS_HUMANITARIAN": {"D007", "D008", "D010", "D025", "D048", "D096"},
    "C4_CRITICAL_INFRA_CLOUD_EXIT": {"D038", "D039", "D040", "D045", "D046", "D060", "D062", "D097"},
    "C5_ALGORITHMIC_LABOR_CONSUMER_GOVERNANCE": {"D076", "D077", "D080", "D082", "D084", "D089", "D099", "D100"},
}

REQUIRED_ARTIFACTS = [
    "src/ingest_staging_v08_wave2a.py",
    "src/wave2a_adapters.py",
    "src/irr_krippendorff.py",
    "data/staging-v0.8-wave2a-cells-2026-12-14.jsonl",
    "data/staging-v0.8-manifest-2026-12-14.json",
    "stage4/wave2b-device-and-switching-lab-protocol-v0.1.0.md",
    "schema/wave2b-lab-test-record.schema.json",
    "stage4/wave2c-regulatory-double-coding-rubric-v0.1.0.md",
    "schema/wave2c-double-coding-record.schema.json",
    "stage4/tier3-5-partner-coalitions-charter-and-safeguards-v0.1.0.md",
    "schema/tier3-coalition-submission.schema.json",
]


def audit_100_departments() -> dict:
    matrix_depts = set()
    tier_by_dept = {}
    for line in MATRIX_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            m = json.loads(line)
            matrix_depts.add(m["department_id"])
            tier_by_dept[m["department_id"]] = m["observability_tier"]

    v06_live = set()
    for p in V06_CELL_FILES:
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                v06_live.add(json.loads(line)["department_id"])

    v08_live = set()
    for line in V08_STAGING_CELLS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            v08_live.add(json.loads(line)["department_id"])

    tier3_union = set().union(*TIER3_COALITIONS.values())
    buckets = {
        "v06_frozen_consultation_live": v06_live,
        "v08_staging_wave2a_live": v08_live,
        "wave2a_opt_in_adapters": WAVE2A_OPT_IN,
        "wave2b_device_switching_lab": WAVE2B_LAB,
        "wave2c_double_coded_rubrics": WAVE2C_RUBRIC,
        "tier3_5_partner_coalitions": tier3_union,
    }

    # Check pairwise overlaps across all buckets + within coalitions
    overlaps = []
    bucket_items = list(buckets.items())
    for i in range(len(bucket_items)):
        for j in range(i + 1, len(bucket_items)):
            n1, s1 = bucket_items[i]
            n2, s2 = bucket_items[j]
            inter = sorted(s1 & s2)
            if inter:
                overlaps.append({"pair": [n1, n2], "departments": inter})

    coal_items = list(TIER3_COALITIONS.items())
    for i in range(len(coal_items)):
        for j in range(i + 1, len(coal_items)):
            n1, s1 = coal_items[i]
            n2, s2 = coal_items[j]
            inter = sorted(s1 & s2)
            if inter:
                overlaps.append({"pair": [n1, n2], "departments": inter})

    covered = set().union(*buckets.values())
    missing = sorted(matrix_depts - covered)
    extra = sorted(covered - matrix_depts)
    missing_artifacts = [rel for rel in REQUIRED_ARTIFACTS if not (REPO_ROOT / rel).exists()]

    # Verify schema enum parity for Tier 3 schema
    t3_schema = json.loads((REPO_ROOT / "schema" / "tier3-coalition-submission.schema.json").read_text(encoding="utf-8"))
    t3_schema_enum = set(t3_schema["properties"]["department_id"]["enum"])
    schema_mismatch = sorted(tier3_union ^ t3_schema_enum)

    passed = (
        len(matrix_depts) == 100
        and len(covered) == 100
        and not missing
        and not extra
        and not overlaps
        and not missing_artifacts
        and not schema_mismatch
    )

    return {
        "passed": passed,
        "status": "PASS_100_OF_100_EXACT_PARTITION" if passed else "FAIL",
        "matrix_departments_total": len(matrix_depts),
        "covered_departments_total": len(covered),
        "live_departments_v06_consultation": len(v06_live),
        "live_departments_v08_staging_combined": len(v06_live | v08_live),
        "bucket_counts": {k: len(v) for k, v in buckets.items()},
        "coalition_counts": {k: len(v) for k, v in TIER3_COALITIONS.items()},
        "missing_departments": missing,
        "extra_departments": extra,
        "overlaps": overlaps,
        "missing_artifacts": missing_artifacts,
        "tier3_schema_enum_mismatch": schema_mismatch,
        "global_baseline_status": "NOT_ESTABLISHED",
        "global_guarantee_flag": False,
        "thresholds_status": "NOT_PROPOSED",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify exact 100/100 department operational pathway partition on v0.8.0-staging.")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON audit receipt.")
    args = ap.parse_args()

    res = audit_100_departments()
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"100-Department Architecture Audit: {res['status']} | passed={res['passed']}")
        print(f"  Buckets: {res['bucket_counts']}")
        print(f"  Tier 3 Coalitions: {res['coalition_counts']}")
        print(f"  Live Combined (Staging): {res['live_departments_v08_staging_combined']}/100 (Frozen Consultation: {res['live_departments_v06_consultation']}/100)")
        if not res["passed"]:
            print("  Details:", json.dumps(res, indent=2))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
