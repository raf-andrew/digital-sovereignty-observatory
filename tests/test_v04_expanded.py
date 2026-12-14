"""
Automated contract and integrity verification suite for
Global Digital Sovereignty Observatory v0.4.0 (Expanded Tier 1 Global Edition).
"""

import hashlib
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schema" / "coverage-cell.schema.json"
DATA_DIR = REPO_ROOT / "data"
CELLS_PATH = DATA_DIR / "global-m49-v0.4-expanded-cells-2026-12-13.jsonl"
MANIFEST_PATH = DATA_DIR / "global-m49-v0.4-manifest-2026-12-13.json"
SUMMARY_PATH = REPO_ROOT / "scorecards" / "global-m49-v0.4-expanded-summary-and-missingness-map-2026-12-13.md"


class TestObservatoryV04Expanded(unittest.TestCase):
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

    def test_expanded_scale_and_unique_ids(self):
        self.assertGreaterEqual(len(self.cells), 1500)
        ids = [c["cell_id"] for c in self.cells]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate cell_id in v0.4 expanded JSONL")
        economies = {c["geography_iso3"] for c in self.cells if c["geography_iso3"] != "GLB"}
        self.assertGreaterEqual(len(economies), 180)
        depts = {c["department_id"] for c in self.cells}
        for req_d in ("D013", "D014", "D032", "D034", "D054", "D065", "D074", "D094", "D095", "D098"):
            self.assertIn(req_d, depts, f"Missing expected v0.4 department {req_d}")

    def test_schema_fields_enums_and_missingness_rules(self):
        required = self.schema["required"]
        allowed_tracks = set(self.schema["properties"]["track"]["enum"])
        allowed_tiers = set(self.schema["properties"]["ohchr_tier"]["enum"])
        allowed_statuses = set(self.schema["properties"]["status"]["enum"])
        null_statuses = {"FRAME_NOT_DEFINED", "NOT_COLLECTED", "SUPPRESSED_FOR_PRIVACY", "APPROVED_OUT_OF_SCOPE", "NOT_COMPARABLE"}

        for c in self.cells:
            cid = c.get("cell_id")
            for k in required:
                self.assertIn(k, c, f"{cid}: missing required field {k}")
            self.assertRegex(cid, r"^CELL-D[0-9]{3}-[A-Z0-9_-]+$")
            self.assertRegex(c["geography_m49"], r"^[0-9]{3}$")
            self.assertRegex(c["geography_iso3"], r"^[A-Z]{3}$")
            self.assertIn(c["track"], allowed_tracks)
            self.assertIn(c["ohchr_tier"], allowed_tiers)
            self.assertIn(c["status"], allowed_statuses)
            self.assertEqual(c["threshold_status"], "NOT_PROPOSED")
            if c["status"] in null_statuses:
                self.assertIsNone(c["value"], f"{cid}: {c['status']} cell must have value=null")
            elif c["status"] in ("OBSERVED_COMPARABLE", "OBSERVED_LIMITED"):
                self.assertIsInstance(c["value"], (int, float), f"{cid}: observed cell must be numeric")
                self.assertTrue(c["unit"])

    def test_d065_audit_polish_no_negative_sentinel(self):
        d65 = [c for c in self.cells if c["department_id"] == "D065"]
        self.assertEqual(len(d65), 6)
        for c in d65:
            if c["value"] is not None:
                self.assertGreaterEqual(c["value"], 0, f"{c['cell_id']}: sentinel -1 should be NOT_COMPARABLE with value=null")

    def test_manifest_and_all_v04_snapshot_hashes(self):
        self.assertFalse(self.manifest["global_guarantee_flag"])
        self.assertEqual(self.manifest["global_baseline_status"], "NOT_ESTABLISHED")
        self.assertEqual(self.manifest["thresholds_status"], "NOT_PROPOSED")

        self.assertEqual(
            hashlib.sha256(CELLS_PATH.read_bytes()).hexdigest(),
            self.manifest["outputs"]["coverage_cells_jsonl"]["sha256"],
        )
        self.assertEqual(
            hashlib.sha256(SUMMARY_PATH.read_bytes()).hexdigest(),
            self.manifest["outputs"]["scorecards_md"]["sha256"],
        )

        snap_hashes = set()
        for snap in self.manifest["raw_api_snapshots"]:
            if snap["http_status"] == 200 and snap["file"]:
                p = REPO_ROOT / snap["file"]
                self.assertTrue(p.exists(), f"Missing v0.4 snapshot {p}")
                h = hashlib.sha256(p.read_bytes()).hexdigest()
                self.assertEqual(h, snap["sha256"], f"SHA-256 mismatch on {p}")
                snap_hashes.add(h)

        for c in self.cells:
            if c["raw_snapshot_sha256"] is not None:
                self.assertIn(c["raw_snapshot_sha256"], snap_hashes)

    def test_non_compensatory_guardrails(self):
        self.assertIn("INSUFFICIENT COVERAGE / NOT ASSESSED", self.summary_md)
        self.assertIn("no cross-track composite average", self.summary_md.lower())
        v03_manifest = json.loads((DATA_DIR / "global-m49-v0.3-manifest-2026-12-13.json").read_text(encoding="utf-8"))
        combined_depts = set(v03_manifest["departments_in_scope"]) | set(self.manifest["new_departments_added"])
        self.assertEqual(len(combined_depts), 20)
        self.assertEqual(self.manifest["combined_live_departments_v03_plus_v04"], len(combined_depts))
        epss_cell = next(c for c in self.cells if c["cell_id"] == "CELL-D054-FIRST-EPSS-GLB")
        self.assertNotIn("top100_min_epss", epss_cell.get("estimation_method") or "")
        self.assertNotIn("top-100 minimum EPSS", self.summary_md)


if __name__ == "__main__":
    unittest.main(verbosity=2)
