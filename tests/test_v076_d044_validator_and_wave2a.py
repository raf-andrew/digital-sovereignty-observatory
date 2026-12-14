import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestV076D044ValidatorAndWave2A(unittest.TestCase):
    def test_citation_cff_exact_working_paper_title_and_version(self):
        cff = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn('version: "0.7.6"', cff)
        self.assertIn("Empirical Evidence Across 217 Economies and 100 Departments", cff)

    def test_rfc_disposition_cli_rejects_unknown_extra_keys(self):
        header = {
            "_template_header": True,
            "schema_version": "0.7.0",
            "rfc_id": "DS-RFC-VS9-v0.2.0",
            "status": "SYNTHETIC_UNIT_TEST_FIXTURE",
            "global_baseline_status": "NOT_ESTABLISHED",
            "global_guarantee_flag": False,
            "thresholds_status": "NOT_PROPOSED",
        }
        entry_with_extra = {
            "comment_id": "RFC-2026-099",
            "received_utc": "2026-12-14T12:00:00Z",
            "github_issue_url": "https://github.com/raf-andrew/digital-sovereignty-observatory/issues/1",
            "reviewer_label": "synthetic-extra-key-test",
            "coi_sector": "ACADEMIC_RESEARCH",
            "target_department_or_schema": "D044",
            "issue_category": "ACCESSIBILITY_D044",
            "summary": "Synthetic test entry with disallowed extra key.",
            "ruling": "OPEN",
            "rationale": "Synthetic test rationale confirming additionalProperties rejection.",
            "target_release": "PENDING_TRIAGE",
            "unexpected_field": "should_fail",
        }
        with tempfile.TemporaryDirectory(prefix="dso_rfc_extra_") as tmp:
            p = Path(tmp) / "extra.jsonl"
            p.write_text(json.dumps(header) + "\n" + json.dumps(entry_with_extra) + "\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "rfc_disposition_tool.py"), "--validate", str(p), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            res = json.loads(proc.stdout)
            self.assertFalse(res["passed"])
            self.assertTrue(any("additionalProperties" in e for e in res["errors"]))

    def test_d044_validator_accepts_blank_draft_template(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "src" / "d044_dossier_validator.py"),
                "--validate",
                str(REPO_ROOT / "rfc" / "d044-pilot-dossier-template-v0.1.0.json"),
                "--json",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        res = json.loads(proc.stdout)
        self.assertTrue(res["passed"])
        self.assertEqual(res["dossier"]["status"], "DRAFT_REQUIRES_ETHICS_AND_DPO_APPROVAL")

    def test_d044_validator_blocks_premature_pilot_assured_and_pii(self):
        base = json.loads((REPO_ROOT / "rfc" / "d044-pilot-dossier-template-v0.1.0.json").read_text(encoding="utf-8"))
        bad = dict(base, pilot_status="PILOT_ASSURED", pii_stored=True, d099_blind_verifier_count=1)
        with tempfile.TemporaryDirectory(prefix="dso_d044_bad_") as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text(json.dumps(bad), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "d044_dossier_validator.py"), "--validate", str(p), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            res = json.loads(proc.stdout)
            self.assertFalse(res["passed"])
            errs = " | ".join(res["dossier"]["errors"])
            self.assertIn("pii_stored MUST be false", errs)
            self.assertIn("ethics_irb_approval_id", errs)
            self.assertIn("d099_blind_verifier_count >= 3", errs)

    def test_d044_validator_enforces_n10_small_cell_privacy_suppression(self):
        dossier_path = REPO_ROOT / "rfc" / "d044-pilot-dossier-template-v0.1.0.json"
        good_cells = [
            {"cell_id": "CELL-D044-TEST-01", "denominator": 12, "status": "OBSERVED_LIMITED", "value": 83.3},
            {"cell_id": "CELL-D044-TEST-02", "denominator": 7, "status": "SUPPRESSED_FOR_PRIVACY", "value": None},
        ]
        leaking_cells = [
            {"cell_id": "CELL-D044-LEAK-01", "denominator": 6, "status": "OBSERVED_LIMITED", "value": 50.0},
        ]
        with tempfile.TemporaryDirectory(prefix="dso_d044_priv_") as tmp:
            t = Path(tmp)
            g = t / "good.jsonl"
            g.write_text("\n".join(json.dumps(c) for c in good_cells) + "\n", encoding="utf-8")
            p_ok = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "d044_dossier_validator.py"), "--validate", str(dossier_path), "--check-cells", str(g), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout + p_ok.stderr)
            res_ok = json.loads(p_ok.stdout)
            self.assertTrue(res_ok["passed"])
            self.assertEqual(res_ok["small_cell_privacy"]["suppressed_cells"], 1)

            b = t / "leak.jsonl"
            b.write_text("\n".join(json.dumps(c) for c in leaking_cells) + "\n", encoding="utf-8")
            p_bad = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "d044_dossier_validator.py"), "--validate", str(dossier_path), "--check-cells", str(b), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(p_bad.returncode, 0)
            res_bad = json.loads(p_bad.stdout)
            self.assertFalse(res_bad["passed"])
            self.assertTrue(any("SUPPRESSED_FOR_PRIVACY" in e for e in res_bad["small_cell_privacy"]["errors"]))

    def test_wave2a_adapters_offline_config_and_deterministic_schema_output(self):
        cfg = subprocess.run(
            [sys.executable, str(REPO_ROOT / "src" / "wave2a_adapters.py"), "--check-config"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(cfg.returncode, 0, cfg.stdout + cfg.stderr)
        cfg_obj = json.loads(cfg.stdout)
        self.assertEqual(cfg_obj["adapter_count"], 4)
        self.assertFalse(cfg_obj["frozen_v06_consultation_dataset_modified"])
        self.assertEqual(cfg_obj["thresholds_status"], "NOT_PROPOSED")

        with tempfile.TemporaryDirectory(prefix="dso_wave2a_") as tmp:
            t = Path(tmp)
            csv_in = t / "unctad_sample.csv"
            csv_in.write_text(
                "geography_iso3,geography_m49,geography_name,observation_period,value\n"
                "DEU,276,Germany,2026,4\n"
                "SOM,706,Somalia,2026,\n",
                encoding="utf-8",
            )
            out_jsonl = t / "d022.jsonl"
            p1 = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "wave2a_adapters.py"), "--adapter", "d022_unctad_cyberlaw", "--input-file", str(csv_in), "--out", str(out_jsonl)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(p1.returncode, 0, p1.stdout + p1.stderr)
            rows = [json.loads(ln) for ln in out_jsonl.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["status"], "OBSERVED_LIMITED")
            self.assertEqual(rows[0]["value"], 4)
            self.assertEqual(rows[1]["status"], "NOT_COLLECTED")
            self.assertIsNone(rows[1]["value"])
            for r in rows:
                self.assertEqual(r["threshold_status"], "NOT_PROPOSED")
                self.assertEqual(r["record_status"], "DRAFT_PROTOTYPE_NOT_BASELINE")
                self.assertEqual(len(r["raw_snapshot_sha256"]), 64)

            pqc_in = t / "cf_pqc.json"
            pqc_in.write_text(json.dumps({"result": {"summary_0": {"supported": 41.25}}}), encoding="utf-8")
            pqc_out = t / "d055.jsonl"
            p2 = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "wave2a_adapters.py"), "--adapter", "d055_cloudflare_pqc", "--input-file", str(pqc_in), "--out", str(pqc_out)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(p2.returncode, 0, p2.stdout + p2.stderr)
            pqc_row = json.loads(pqc_out.read_text(encoding="utf-8").strip())
            self.assertEqual(pqc_row["department_id"], "D055")
            self.assertEqual(pqc_row["track"], "Infrastructure")
            self.assertEqual(pqc_row["value"], 41.25)
            self.assertIn("asset_class", pqc_row)


if __name__ == "__main__":
    unittest.main()
