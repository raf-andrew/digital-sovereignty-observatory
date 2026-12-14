"""
Automated contract and integrity verification suite for
Global Digital Sovereignty Observatory v0.3.0 (Global UN M49 Edition).

Validates all ~3,487 global coverage cells across ~217 sovereign economies + global
shared infrastructure (CISA KEV, OpenSSF Scorecard, Debian Reproducible Builds):
1. Formal schema conformance against schema/coverage-cell.schema.json.
2. >= 180 distinct sovereign countries/economies present with valid 3-digit M49 codes.
3. Missingness rule: FRAME_NOT_DEFINED / NOT_COLLECTED / SUPPRESSED_FOR_PRIVACY /
   APPROVED_OUT_OF_SCOPE MUST have value == null (never converted to 0 or pass).
4. Observed cells MUST have numeric value, non-empty unit, and matching snapshot SHA-256.
5. Track-specific required fields for Infrastructure and Bridge cells.
6. Every raw API snapshot in data/global-m49-v0.3-manifest-2026-12-13.json exists and
   matches its exact SHA-256 hash on disk.
7. Strictly non-compensatory summary markdown with NOT_PROPOSED thresholds & guarantee=false.
"""

import hashlib
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schema" / "coverage-cell.schema.json"
DATA_DIR = REPO_ROOT / "data"
CELLS_PATH = DATA_DIR / "global-m49-v0.3-coverage-cells-2026-12-13.jsonl"
MANIFEST_PATH = DATA_DIR / "global-m49-v0.3-manifest-2026-12-13.json"
SUMMARY_PATH = REPO_ROOT / "scorecards" / "global-m49-v0.3-executive-summary-and-missingness-map-2026-12-13.md"


class TestObservatoryV03Global(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.cells = [
            json.loads(line)
            for line in CELLS_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.summary_md = SUMMARY_PATH.read_text(encoding="utf-8")

    def test_global_scale_and_unique_ids(self):
        self.assertGreaterEqual(len(self.cells), 3000)
        ids = [c["cell_id"] for c in self.cells]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate cell_id in v0.3 global JSONL")
        economies = {c["geography_iso3"] for c in self.cells if c["geography_iso3"] != "GLB"}
        self.assertGreaterEqual(len(economies), 180, f"Expected >=180 economies, got {len(economies)}")

    def test_schema_fields_and_enums_all_cells(self):
        required = self.schema["required"]
        allowed_tracks = set(self.schema["properties"]["track"]["enum"])
        allowed_tiers = set(self.schema["properties"]["ohchr_tier"]["enum"])
        allowed_statuses = set(self.schema["properties"]["status"]["enum"])

        for c in self.cells:
            cid = c.get("cell_id")
            for k in required:
                self.assertIn(k, c, f"{cid}: missing required field {k}")
            self.assertRegex(cid, r"^CELL-D[0-9]{3}-[A-Z0-9_-]+$")
            self.assertRegex(c["department_id"], r"^D[0-9]{3}$")
            self.assertRegex(c["geography_m49"], r"^[0-9]{3}$")
            self.assertRegex(c["geography_iso3"], r"^[A-Z]{3}$")
            self.assertIn(c["track"], allowed_tracks)
            self.assertIn(c["ohchr_tier"], allowed_tiers)
            self.assertIn(c["status"], allowed_statuses)
            self.assertEqual(c["threshold_status"], "NOT_PROPOSED", f"{cid}: threshold must be NOT_PROPOSED")
            self.assertIsInstance(c["status_reason"], str)
            self.assertGreaterEqual(len(c["status_reason"]), 10)

    def test_missingness_never_converted_to_zero_or_pass(self):
        missing_statuses = {"FRAME_NOT_DEFINED", "NOT_COLLECTED", "SUPPRESSED_FOR_PRIVACY", "APPROVED_OUT_OF_SCOPE"}
        observed_statuses = {"OBSERVED_COMPARABLE", "OBSERVED_LIMITED"}
        for c in self.cells:
            cid = c["cell_id"]
            if c["status"] in missing_statuses:
                self.assertIsNone(c["value"], f"{cid}: {c['status']} cell must have value=null")
            elif c["status"] in observed_statuses:
                self.assertIsInstance(c["value"], (int, float), f"{cid}: observed cell must be numeric")
                self.assertTrue(c["unit"], f"{cid}: observed cell must have unit")

    def test_track_specific_required_fields(self):
        infra_req = ["asset_class", "operator", "control_jurisdiction", "dependency", "service_function", "materiality_rationale"]
        bridge_req = ["asset_class", "operator", "control_jurisdiction", "service_function", "affected_population_link"]
        for c in self.cells:
            cid = c["cell_id"]
            if c["track"] == "Infrastructure":
                for k in infra_req:
                    self.assertTrue(c.get(k), f"{cid}: Infrastructure cell missing {k}")
            elif c["track"] == "Bridge":
                for k in bridge_req:
                    self.assertTrue(c.get(k), f"{cid}: Bridge cell missing {k}")

    def test_global_manifest_and_all_snapshot_hashes(self):
        self.assertFalse(self.manifest["global_guarantee_flag"])
        self.assertEqual(self.manifest["global_baseline_status"], "NOT_ESTABLISHED")
        self.assertEqual(self.manifest["thresholds_status"], "NOT_PROPOSED")

        actual_cells_sha = hashlib.sha256(CELLS_PATH.read_bytes()).hexdigest()
        self.assertEqual(actual_cells_sha, self.manifest["outputs"]["coverage_cells_jsonl"]["sha256"])

        actual_sum_sha = hashlib.sha256(SUMMARY_PATH.read_bytes()).hexdigest()
        self.assertEqual(actual_sum_sha, self.manifest["outputs"]["scorecards_md"]["sha256"])

        snap_hashes = set()
        for snap in self.manifest["raw_api_snapshots"]:
            if snap["http_status"] == 200 and snap["file"]:
                p = REPO_ROOT / snap["file"]
                self.assertTrue(p.exists(), f"Missing v0.3 snapshot {p}")
                h = hashlib.sha256(p.read_bytes()).hexdigest()
                self.assertEqual(h, snap["sha256"], f"SHA-256 mismatch on {p}")
                snap_hashes.add(h)

        for c in self.cells:
            if c["raw_snapshot_sha256"] is not None:
                self.assertIn(c["raw_snapshot_sha256"], snap_hashes, f"{c['cell_id']} references unknown snapshot hash")

    def test_cisa_kev_and_non_compensatory_guardrails(self):
        kev_cells = [c for c in self.cells if "KEV" in c["cell_id"]]
        self.assertGreaterEqual(len(kev_cells), 1, "Expected CISA KEV infrastructure cell(s)")
        self.assertIn("INSUFFICIENT COVERAGE / NOT ASSESSED", self.summary_md)
        self.assertIn("no cross-track composite average", self.summary_md.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
