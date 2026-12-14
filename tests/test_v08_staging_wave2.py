import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from irr_krippendorff import compute_krippendorff_alpha  # noqa: E402


class TestV08StagingWave2(unittest.TestCase):
    def test_v08_staging_wave2a_manifest_hashes_and_offline_rebuild(self):
        man_path = REPO_ROOT / "data" / "staging-v0.8-manifest-2026-12-14.json"
        self.assertTrue(man_path.exists())
        man = json.loads(man_path.read_text(encoding="utf-8"))
        self.assertEqual(man["observatory_version"], "0.8.0-staging")
        self.assertEqual(man["branch_scope"], "STAGING_BRANCH_NOT_CONSULTATION_SNAPSHOT")
        self.assertEqual(man["global_baseline_status"], "NOT_ESTABLISHED")
        self.assertIs(man["global_guarantee_flag"], False)
        self.assertEqual(man["thresholds_status"], "NOT_PROPOSED")
        self.assertEqual(man["new_departments_added"], ["D022", "D090"])
        self.assertEqual(man["staging_combined_live_departments"], 44)

        # Verify archived snapshot hashes & output hashes
        for snap in man["raw_api_snapshots"]:
            fp = REPO_ROOT / snap["file"]
            self.assertTrue(fp.exists(), f"Missing snapshot: {snap['file']}")
            self.assertEqual(hashlib.sha256(fp.read_bytes()).hexdigest(), snap["sha256"])
        for out_meta in man["outputs"].values():
            fp = REPO_ROOT / out_meta["file"]
            self.assertTrue(fp.exists(), f"Missing output: {out_meta['file']}")
            self.assertEqual(hashlib.sha256(fp.read_bytes()).hexdigest(), out_meta["sha256"])

        cells_path = REPO_ROOT / man["outputs"]["coverage_cells_jsonl"]["file"]
        cells = [json.loads(ln) for ln in cells_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(cells), 868)
        self.assertEqual({c["department_id"] for c in cells}, {"D022", "D090"})
        self.assertEqual(len({c["geography_iso3"] for c in cells}), 217)
        for c in cells:
            self.assertEqual(c["threshold_status"], "NOT_PROPOSED")
            self.assertEqual(c["record_status"], "DRAFT_PROTOTYPE_NOT_BASELINE")
            self.assertEqual(c["track"], "Bridge")
            if not c["status"].startswith("OBSERVED"):
                self.assertIsNone(c["value"], f"Non-observed cell must keep value=None: {c['cell_id']}")

        # Prove deterministic offline --use-cache rebuild into an isolated temp dir (read-only safe!)
        expected_cells_hash = hashlib.sha256(cells_path.read_bytes()).hexdigest()
        scorecard_path = REPO_ROOT / man["outputs"]["scorecards_md"]["file"]
        expected_sc_hash = hashlib.sha256(scorecard_path.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory(prefix="dso_v08_repro_") as tmp:
            tmp_root = Path(tmp)
            proc = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "ingest_staging_v08_wave2a.py"), "--use-cache", "--out-dir", str(tmp_root)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            rebuilt_cells = tmp_root / man["outputs"]["coverage_cells_jsonl"]["file"]
            rebuilt_sc = tmp_root / man["outputs"]["scorecards_md"]["file"]
            self.assertEqual(hashlib.sha256(rebuilt_cells.read_bytes()).hexdigest(), expected_cells_hash)
            self.assertEqual(hashlib.sha256(rebuilt_sc.read_bytes()).hexdigest(), expected_sc_hash)

    def test_frozen_v06_consultation_snapshot_remains_100pct_untouched(self):
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "src" / "verify_reproducibility.py"), "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        rec = json.loads(proc.stdout)
        self.assertEqual(rec["overall_status"], "PASS")
        self.assertEqual(rec["governance_invariants"]["total_unified_cells"], 9582)
        self.assertEqual(rec["governance_invariants"]["live_departments"], 42)
        self.assertTrue(rec["bit_identical_rebuild"]["passed"])

    def test_wave2b_protocol_and_schema_guardrails(self):
        proto = (REPO_ROOT / "stage4" / "wave2b-device-and-switching-lab-protocol-v0.1.0.md").read_text(encoding="utf-8")
        for dept in ["D051", "D068", "D072", "D073", "D078", "NOT_PROPOSED", "NOT_ESTABLISHED", "30-day Right-of-Reply"]:
            self.assertIn(dept, proto)
        s = json.loads((REPO_ROOT / "schema" / "wave2b-lab-test-record.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(s["properties"]["department_id"]["enum"], ["D051", "D068", "D072", "D073", "D078"])
        self.assertIs(s["properties"]["pii_stored"]["const"], False)
        self.assertIs(s["properties"]["coi_vendor_funding_none_24m"]["const"], True)
        self.assertIs(s["properties"]["retail_anonymous_purchase_confirmed"]["const"], True)

    def test_wave2c_rubric_and_schema_guardrails(self):
        rubric = (REPO_ROOT / "stage4" / "wave2c-regulatory-double-coding-rubric-v0.1.0.md").read_text(encoding="utf-8")
        for tok in ["D036", "D071", "D079", "D081", "D083", "D085", "D088", "0.80", "NOT_PROPOSED", "NOT_ESTABLISHED"]:
            self.assertIn(tok, rubric)
        s = json.loads((REPO_ROOT / "schema" / "wave2c-double-coding-record.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(s["properties"]["department_id"]["enum"], ["D036", "D071", "D079", "D081", "D083", "D085", "D088"])
        self.assertEqual(s["properties"]["track"]["const"], "Bridge")
        self.assertEqual(s["properties"]["coder_a_code"]["maximum"], 3)

    def test_krippendorff_alpha_exact_textbook_benchmark_2011(self):
        # Canonical 12-unit x 4-observer reliability matrix from Krippendorff (2011),
        # "Computing Krippendorff's Alpha-Reliability" (pp. 4-6):
        # Exact published values: nominal alpha = 0.743, ordinal alpha = 0.815.
        units = [
            [1, 1, None, 1],
            [2, 2, 3, 2],
            [3, 3, 3, 3],
            [3, 3, 3, 3],
            [2, 2, 2, 2],
            [1, 2, 3, 4],
            [4, 4, 4, 4],
            [1, 1, 2, 1],
            [2, 2, 2, 2],
            [None, 5, 5, 5],
            [None, None, 1, 1],
            [None, 3, None, None],  # single rating -> excluded from pairable units
        ]
        nom = compute_krippendorff_alpha(units, scale="nominal")
        self.assertEqual(nom["units_pairable"], 11)
        self.assertAlmostEqual(nom["alpha"], 0.7434, places=3)

        ord_res = compute_krippendorff_alpha(units, scale="ordinal")
        self.assertEqual(ord_res["units_pairable"], 11)
        self.assertAlmostEqual(ord_res["alpha"], 0.8150, places=3)

        perfect = compute_krippendorff_alpha([[0, 0], [1, 1], [2, 2], [3, 3]], scale="ordinal")
        self.assertAlmostEqual(perfect["alpha"], 1.0, places=6)

    def test_krippendorff_cli_enforces_080_gate_and_distinct_coders(self):
        high_agreement = [
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 0, "coder_b_code": 0},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 1, "coder_b_code": 1},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 2, "coder_b_code": 2},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 3, "coder_b_code": 3},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 3, "coder_b_code": 2},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 0, "coder_b_code": 0},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 1, "coder_b_code": 1},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 2, "coder_b_code": 2},
        ]
        low_agreement = [
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 0, "coder_b_code": 3},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 3, "coder_b_code": 0},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 1, "coder_b_code": 2},
            {"coder_a_id": "A", "coder_b_id": "B", "coder_a_code": 2, "coder_b_code": 1},
        ]
        same_coder = [
            {"coder_a_id": "SAME", "coder_b_id": "SAME", "coder_a_code": 3, "coder_b_code": 3},
            {"coder_a_id": "SAME", "coder_b_id": "SAME", "coder_a_code": 0, "coder_b_code": 0},
        ]
        with tempfile.TemporaryDirectory(prefix="dso_irr_") as tmp:
            t = Path(tmp)
            p_hi = t / "hi.jsonl"
            p_hi.write_text("\n".join(json.dumps(r) for r in high_agreement) + "\n", encoding="utf-8")
            r_hi = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "irr_krippendorff.py"), "--input", str(p_hi), "--scale", "ordinal", "--min-alpha", "0.80", "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_hi.returncode, 0, r_hi.stdout + r_hi.stderr)
            self.assertTrue(json.loads(r_hi.stdout)["passed"])

            p_lo = t / "lo.jsonl"
            p_lo.write_text("\n".join(json.dumps(r) for r in low_agreement) + "\n", encoding="utf-8")
            r_lo = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "irr_krippendorff.py"), "--input", str(p_lo), "--scale", "ordinal", "--min-alpha", "0.80", "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(r_lo.returncode, 0)
            self.assertFalse(json.loads(r_lo.stdout)["passed"])

            p_same = t / "same.jsonl"
            p_same.write_text("\n".join(json.dumps(r) for r in same_coder) + "\n", encoding="utf-8")
            r_same = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "irr_krippendorff.py"), "--input", str(p_same), "--scale", "ordinal", "--min-alpha", "0.80", "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(r_same.returncode, 0)
            self.assertTrue(any("distinct independent coders" in e for e in json.loads(r_same.stdout)["errors"]))

    def test_tier3_5_coalitions_charter_and_schema_safeguards(self):
        charter = (REPO_ROOT / "stage4" / "tier3-5-partner-coalitions-charter-and-safeguards-v0.1.0.md").read_text(encoding="utf-8")
        for tok in [
            "Coalition 1", "Coalition 2", "Coalition 3", "Coalition 4", "Coalition 5",
            "Free, Prior, and Informed Consent (FPIC)",
            "zero_live_exploit_details_exposed: true",
            "SUPPRESSED_FOR_PRIVACY",
            "NOT_ESTABLISHED",
            "NOT_PROPOSED",
            "D007", "D010", "D038", "D076", "D099", "D100",
        ]:
            self.assertIn(tok, charter, f"Missing required Tier 3 coalition charter clause: {tok}")

        s = json.loads((REPO_ROOT / "schema" / "tier3-coalition-submission.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(len(s["properties"]["department_id"]["enum"]), 42)
        self.assertIs(s["properties"]["pii_stored"]["const"], False)
        self.assertIs(s["properties"]["zero_live_exploit_details_exposed"]["const"], True)
        self.assertIs(s["properties"]["global_guarantee_flag"]["const"], False)
        self.assertGreaterEqual(s["properties"]["small_cell_privacy_threshold"]["minimum"], 10)
        self.assertGreaterEqual(s["properties"]["custodian_right_of_reply_window_days"]["minimum"], 30)

    def test_stage4_completeness_auditor_exact_100_of_100_partition(self):
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "src" / "stage4_completeness_auditor.py"), "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        res = json.loads(proc.stdout)
        self.assertTrue(res["passed"])
        self.assertEqual(res["status"], "PASS_100_OF_100_EXACT_PARTITION")
        self.assertEqual(res["matrix_departments_total"], 100)
        self.assertEqual(res["covered_departments_total"], 100)
        self.assertEqual(res["live_departments_v06_consultation"], 42)
        self.assertEqual(res["live_departments_v08_staging_combined"], 44)
        self.assertEqual(res["missing_departments"], [])
        self.assertEqual(res["extra_departments"], [])
        self.assertEqual(res["overlaps"], [])
        self.assertEqual(res["missing_artifacts"], [])
        self.assertEqual(res["tier3_schema_enum_mismatch"], [])

    def test_ci_workflow_runs_100_dept_completeness_auditor_on_staging(self):
        wf = (REPO_ROOT / ".github" / "workflows" / "verify-contract.yml").read_text(encoding="utf-8")
        self.assertIn("python src/stage4_completeness_auditor.py", wf)


if __name__ == "__main__":
    unittest.main()
