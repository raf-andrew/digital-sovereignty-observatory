"""
Automated contract, Tier-2 structural completeness, 5-tab explorer/export,
working paper / launch packet, and SHA-256 verification suite for Observatory v0.6.0.
"""

import csv
import hashlib
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schema" / "coverage-cell.schema.json"
DATA_DIR = REPO_ROOT / "data"
EXPORTS_DIR = REPO_ROOT / "exports"
EXPLORER_HTML = REPO_ROOT / "explorer" / "index.html"
CELLS_PATH = DATA_DIR / "global-m49-v0.6-tier2-structural-cells-2026-12-13.jsonl"
MANIFEST_PATH = DATA_DIR / "global-m49-v0.6-manifest-2026-12-13.json"
SUMMARY_PATH = REPO_ROOT / "scorecards" / "global-m49-v0.6-tier2-structural-summary-and-missingness-map-2026-12-13.md"
EXPORTS_MANIFEST_PATH = EXPORTS_DIR / "exports-and-explorer-manifest-v0.6.0-2026-12-13.json"
MATRIX_PATH = DATA_DIR / "100-department-open-data-observability-matrix-v1.0.0-2026-12-13.jsonl"


class TestObservatoryV06Tier2Structural(unittest.TestCase):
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
        cls.exp_manifest = json.loads(EXPORTS_MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_v06_scale_unique_ids_and_42_combined_departments(self):
        self.assertEqual(len(self.cells), 2172)
        ids = [c["cell_id"] for c in self.cells]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate cell_id in v0.6 JSONL")
        economies = {c["geography_iso3"] for c in self.cells if c["geography_iso3"] != "GLB"}
        self.assertEqual(len(economies), 217)

        v05_m = json.loads((DATA_DIR / "global-m49-v0.5-manifest-2026-12-13.json").read_text(encoding="utf-8"))
        combined = set(v05_m["combined_live_department_ids"]) | set(self.manifest["new_departments_added"])
        self.assertEqual(len(combined), 42)
        self.assertEqual(self.manifest["combined_live_departments_v03_to_v06"], 42)
        self.assertEqual(self.manifest["combined_global_cells_v03_to_v06"], 9582)
        self.assertEqual(len(self.manifest["d093_approved_out_of_scope_high_income_iso3"]), 77)

    def test_schema_fields_enums_and_missingness_rules(self):
        required = self.schema["required"]
        allowed_tracks = set(self.schema["properties"]["track"]["enum"])
        allowed_tiers = set(self.schema["properties"]["ohchr_tier"]["enum"])
        allowed_statuses = set(self.schema["properties"]["status"]["enum"])
        null_statuses = {"FRAME_NOT_DEFINED", "NOT_COLLECTED", "SUPPRESSED_FOR_PRIVACY", "APPROVED_OUT_OF_SCOPE", "NOT_COMPARABLE"}

        # Confirm schema now supports array raw_snapshot_sha256 (v0.2 backlog resolved)
        self.assertIn("oneOf", self.schema["properties"]["raw_snapshot_sha256"])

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

    def test_v06_manifest_and_all_11_snapshot_hashes(self):
        self.assertFalse(self.manifest["global_guarantee_flag"])
        self.assertEqual(self.manifest["global_baseline_status"], "NOT_ESTABLISHED")
        self.assertEqual(self.manifest["thresholds_status"], "NOT_PROPOSED")
        self.assertEqual(len(self.manifest["raw_api_snapshots"]), 11)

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
            self.assertEqual(snap["http_status"], 200, f"Expected HTTP 200 for {snap['tag']}")
            p = REPO_ROOT / snap["file"]
            self.assertTrue(p.exists(), f"Missing v0.6 snapshot {p}")
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(h, snap["sha256"], f"SHA-256 mismatch on {p}")
            snap_hashes.add(h)

        for c in self.cells:
            if c["raw_snapshot_sha256"] is not None:
                self.assertIn(c["raw_snapshot_sha256"], snap_hashes)

    def test_v06_unified_csvs_out_of_scope_and_5tab_explorer(self):
        self.assertEqual(self.exp_manifest["total_unified_cells"], 9582)
        self.assertEqual(self.exp_manifest["live_departments_count"], 42)
        self.assertEqual(self.exp_manifest["d093_approved_out_of_scope_count"], 77)
        self.assertEqual(self.exp_manifest["embedded_100_department_matrix_count"], 100)
        self.assertTrue(MATRIX_PATH.exists())

        for key, info in self.exp_manifest["files"].items():
            p = REPO_ROOT / info["file"]
            self.assertTrue(p.exists(), f"Missing export/explorer file {p}")
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), info["sha256"], f"Hash mismatch on {key}")

        all_csv = REPO_ROOT / self.exp_manifest["files"]["unified_all_cells_csv"]["file"]
        with all_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 9582)
        oos_rows = [r for r in rows if r["status"] == "APPROVED_OUT_OF_SCOPE"]
        self.assertEqual(len(oos_rows), 77)
        for r in oos_rows:
            self.assertEqual(r["value"], "", "APPROVED_OUT_OF_SCOPE row must have empty/null value")

        eco_csv = REPO_ROOT / self.exp_manifest["files"]["economy_coverage_summary_csv"]["file"]
        with eco_csv.open("r", encoding="utf-8", newline="") as f:
            erows = list(csv.DictReader(f))
        self.assertEqual(len(erows), 217)

        html_text = EXPLORER_HTML.read_text(encoding="utf-8")
        self.assertIn("DRAFT_PROTOTYPE_NOT_BASELINE", html_text)
        self.assertIn("NO cross-track composite average", html_text)
        self.assertIn("5. 100-Department Matrix", html_text)
        self.assertIn("TIER_3_PARTNER_FIELD_OR_AUDIT_ONLY", html_text)
        self.assertNotIn("https://cdn.", html_text)
        self.assertNotIn("unpkg.com", html_text)

    def test_flagship_paper_present_and_guardrailed(self):
        p = REPO_ROOT / "paper" / "global-missingness-map-of-digital-sovereignty-working-paper-v0.6.0-2026-12-13.md"
        self.assertTrue(p.exists(), f"Missing flagship working paper: {p}")
        txt = p.read_text(encoding="utf-8")
        self.assertIn("NOT_PROPOSED", txt)
        self.assertIn("NOT_ESTABLISHED", txt)
        self.assertIn("DRAFT_PROTOTYPE_NOT_BASELINE", txt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
