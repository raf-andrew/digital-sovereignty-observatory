"""
Automated contract and integrity verification suite for the
Global Digital Sovereignty Observatory (v0.2.0).

Validates without external third-party dependencies (standard library only):
1. Formal schema conformance for every cell in the emitted Coverage-Cell JSONL.
2. Contract missingness rule: FRAME_NOT_DEFINED / NOT_COLLECTED / SUPPRESSED_FOR_PRIVACY /
   APPROVED_OUT_OF_SCOPE cells MUST have value == null (never silently converted to 0 or pass).
3. Observed cells (OBSERVED_COMPARABLE / OBSERVED_LIMITED) MUST have numeric value, non-empty
   unit, and (when backed by a live API snapshot) a matching SHA-256 snapshot on disk.
4. Infrastructure cells carry asset_class/operator/control_jurisdiction/dependency/service_function/materiality_rationale;
   Bridge cells additionally carry affected_population_link.
5. Three-track non-compensatory separation: no cross-track composite average in scorecards,
   all thresholds remain NOT_PROPOSED, and global guarantee flag remains false.
6. Every raw API snapshot listed in the reproducibility manifest exists and matches its SHA-256.
"""

import hashlib
import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schema" / "coverage-cell.schema.json"
DATA_DIR = REPO_ROOT / "data"
CELLS_PATH = DATA_DIR / "vertical-slice-v0.2-coverage-cells-2026-12-13.jsonl"
MANIFEST_PATH = DATA_DIR / "vertical-slice-v0.2-manifest-2026-12-13.json"
SCORECARDS_PATH = REPO_ROOT / "scorecards" / "vertical-slice-v0.2-scorecards-and-missingness-map-2026-12-13.md"


class TestObservatoryContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.cells = [
            json.loads(line)
            for line in CELLS_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.scorecards_md = SCORECARDS_PATH.read_text(encoding="utf-8")

    def test_non_empty_and_unique_cell_ids(self):
        self.assertGreaterEqual(len(self.cells), 150, "Expected >=150 cells across 10 countries x 9 departments + OSS")
        ids = [c["cell_id"] for c in self.cells]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate cell_id detected")

    def test_all_required_schema_fields_and_enums(self):
        required = self.schema["required"]
        allowed_tracks = set(self.schema["properties"]["track"]["enum"])
        allowed_tiers = set(self.schema["properties"]["ohchr_tier"]["enum"])
        allowed_statuses = set(self.schema["properties"]["status"]["enum"])
        allowed_thresholds = set(self.schema["properties"]["threshold_status"]["enum"])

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
            self.assertIn(c["threshold_status"], allowed_thresholds)
            self.assertEqual(c["threshold_status"], "NOT_PROPOSED", f"{cid}: thresholds must remain NOT_PROPOSED")
            self.assertIsInstance(c["status_reason"], str)
            self.assertGreaterEqual(len(c["status_reason"]), 10, f"{cid}: status_reason too short")

    def test_missingness_never_converted_to_zero_or_pass(self):
        missing_statuses = {"FRAME_NOT_DEFINED", "NOT_COLLECTED", "SUPPRESSED_FOR_PRIVACY", "APPROVED_OUT_OF_SCOPE"}
        observed_statuses = {"OBSERVED_COMPARABLE", "OBSERVED_LIMITED"}
        for c in self.cells:
            cid = c["cell_id"]
            if c["status"] in missing_statuses:
                self.assertIsNone(c["value"], f"{cid}: {c['status']} cell must have value=null (never 0 or pass)")
            elif c["status"] in observed_statuses:
                self.assertIsInstance(c["value"], (int, float), f"{cid}: observed cell must have numeric value")
                self.assertTrue(c["unit"], f"{cid}: observed cell must have non-empty unit")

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

    def test_ten_m49_countries_and_nine_departments_present(self):
        expected_depts = {"D001", "D011", "D012", "D037", "D044", "D047", "D064", "D065", "D066"}
        expected_countries = {"DEU", "EST", "USA", "JPN", "BRA", "CHL", "IND", "IDN", "KEN", "ZAF"}
        seen_depts = {c["department_id"] for c in self.cells}
        seen_countries = {c["geography_iso3"] for c in self.cells if c["geography_iso3"] != "GLB"}
        self.assertEqual(seen_depts, expected_depts)
        self.assertEqual(seen_countries, expected_countries)

    def test_manifest_and_raw_snapshot_hashes(self):
        self.assertFalse(self.manifest["global_guarantee_flag"])
        self.assertEqual(self.manifest["global_baseline_status"], "NOT_ESTABLISHED")
        self.assertEqual(self.manifest["thresholds_status"], "NOT_PROPOSED")

        actual_cells_sha = hashlib.sha256(CELLS_PATH.read_bytes()).hexdigest()
        self.assertEqual(actual_cells_sha, self.manifest["outputs"]["coverage_cells_jsonl"]["sha256"])

        actual_sc_sha = hashlib.sha256(SCORECARDS_PATH.read_bytes()).hexdigest()
        self.assertEqual(actual_sc_sha, self.manifest["outputs"]["scorecards_md"]["sha256"])

        snap_hashes = set()
        for snap in self.manifest["raw_api_snapshots"]:
            if snap["http_status"] == 200 and snap["file"]:
                p = REPO_ROOT / snap["file"]
                self.assertTrue(p.exists(), f"Missing raw snapshot {p}")
                h = hashlib.sha256(p.read_bytes()).hexdigest()
                self.assertEqual(h, snap["sha256"], f"SHA-256 mismatch on {p}")
                snap_hashes.add(h)

        # Every non-null raw_snapshot_sha256 referenced by a cell must match a verified snapshot on disk
        for c in self.cells:
            if c["raw_snapshot_sha256"] is not None:
                self.assertIn(c["raw_snapshot_sha256"], snap_hashes, f"{c['cell_id']} references unknown snapshot hash")

    def test_non_compensatory_scorecards_headers(self):
        for heading in [
            "## 1. Headline Missingness & Blind-Spot Map",
            "## 2. Scorecard — Individual Track",
            "## 3. Scorecard — Infrastructure Track",
            "## 4. Scorecard — Bridge Track",
        ]:
            self.assertIn(heading, self.scorecards_md)
        self.assertIn("INSUFFICIENT COVERAGE / NOT ASSESSED", self.scorecards_md)
        self.assertIn("no cross-track composite average", self.scorecards_md.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
