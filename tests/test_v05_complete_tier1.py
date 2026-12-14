"""
Automated contract, Tier-1 completeness, explorer/export, and SHA-256 verification suite
for Global Digital Sovereignty Observatory v0.5.0 (Complete Tier 1 Global Edition).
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
CELLS_PATH = DATA_DIR / "global-m49-v0.5-complete-tier1-cells-2026-12-13.jsonl"
MANIFEST_PATH = DATA_DIR / "global-m49-v0.5-manifest-2026-12-13.json"
SUMMARY_PATH = REPO_ROOT / "scorecards" / "global-m49-v0.5-complete-tier1-summary-and-missingness-map-2026-12-13.md"
EXPORTS_MANIFEST_PATH = EXPORTS_DIR / "exports-and-explorer-manifest-v0.5.0-2026-12-13.json"

ALL_26_TIER1_DEPTS = {
    "D001", "D011", "D012", "D013", "D014", "D020",
    "D031", "D032", "D034", "D035", "D037", "D047", "D050", "D054", "D056",
    "D061", "D064", "D065", "D069", "D070",
    "D074", "D075", "D087", "D093", "D094", "D098",
}


class TestObservatoryV05CompleteTier1(unittest.TestCase):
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

    def test_v05_scale_unique_ids_and_all_26_tier1_complete(self):
        self.assertGreaterEqual(len(self.cells), 2100)
        ids = [c["cell_id"] for c in self.cells]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate cell_id in v0.5 JSONL")
        economies = {c["geography_iso3"] for c in self.cells if c["geography_iso3"] != "GLB"}
        self.assertEqual(len(economies), 217)

        # Verify union across v0.3 + v0.4 + v0.5 covers ALL 26/26 Tier 1 departments and exact 31 live depts
        v03_m = json.loads((DATA_DIR / "global-m49-v0.3-manifest-2026-12-13.json").read_text(encoding="utf-8"))
        v04_m = json.loads((DATA_DIR / "global-m49-v0.4-manifest-2026-12-13.json").read_text(encoding="utf-8"))
        combined = set(v03_m["departments_in_scope"]) | set(v04_m["new_departments_added"]) | set(self.manifest["new_departments_added"])
        self.assertEqual(len(combined), 31)
        self.assertEqual(self.manifest["combined_live_departments_v03_to_v05"], 31)
        self.assertTrue(ALL_26_TIER1_DEPTS.issubset(combined), f"Missing Tier 1 depts: {ALL_26_TIER1_DEPTS - combined}")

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

    def test_v05_manifest_and_all_snapshot_hashes(self):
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
                self.assertTrue(p.exists(), f"Missing v0.5 snapshot {p}")
                h = hashlib.sha256(p.read_bytes()).hexdigest()
                self.assertEqual(h, snap["sha256"], f"SHA-256 mismatch on {p}")
                snap_hashes.add(h)

        for c in self.cells:
            if c["raw_snapshot_sha256"] is not None:
                self.assertIn(c["raw_snapshot_sha256"], snap_hashes)

    def test_unified_csv_exports_and_offline_html_explorer(self):
        self.assertFalse(self.exp_manifest["global_guarantee_flag"])
        self.assertEqual(self.exp_manifest["global_baseline_status"], "NOT_ESTABLISHED")
        self.assertEqual(self.exp_manifest["total_unified_cells"], 7410)
        self.assertEqual(self.exp_manifest["live_departments_count"], 31)

        for key, info in self.exp_manifest["files"].items():
            if key == "offline_html_explorer":
                # explorer/index.html is superseded by v0.6.0 and verified in test_v06_tier2_structural.py
                continue
            p = REPO_ROOT / info["file"]
            self.assertTrue(p.exists(), f"Missing export/explorer file {p}")
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), info["sha256"], f"Hash mismatch on {key}")

        all_csv = REPO_ROOT / self.exp_manifest["files"]["unified_all_cells_csv"]["file"]
        with all_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows) - 1, 7410)

        eco_csv = REPO_ROOT / self.exp_manifest["files"]["economy_coverage_summary_csv"]["file"]
        with eco_csv.open("r", encoding="utf-8", newline="") as f:
            erows = list(csv.reader(f))
        self.assertEqual(len(erows) - 1, 217)

        html_text = EXPLORER_HTML.read_text(encoding="utf-8")
        self.assertIn("DRAFT_PROTOTYPE_NOT_BASELINE", html_text)
        self.assertIn("NOT_ESTABLISHED", html_text)
        self.assertIn("NOT_PROPOSED", html_text)
        self.assertIn("NO cross-track composite average", html_text)
        # Ensure zero external script/stylesheet CDN dependencies
        self.assertNotIn("https://cdn.", html_text)
        self.assertNotIn("unpkg.com", html_text)

    def test_non_compensatory_guardrails(self):
        self.assertIn("INSUFFICIENT COVERAGE / NOT ASSESSED", self.summary_md)
        self.assertIn("no cross-track composite average", self.summary_md.lower())
        # Prevent HTTP 429 missing-to-zero prose regression
        self.assertNotIn("HTTP `429` (`0`", self.summary_md)
        for c in self.cells:
            if c["department_id"] == "D056" and c["status"] == "NOT_COMPARABLE":
                self.assertNotIn("None/10", c.get("estimation_method") or "")
                self.assertIn("NOT_COMPARABLE", c.get("status_reason") or "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
