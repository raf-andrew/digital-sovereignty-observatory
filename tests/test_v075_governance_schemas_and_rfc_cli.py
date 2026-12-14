import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestV075GovernanceSchemasAndRfcCli(unittest.TestCase):
    def test_rfc_disposition_entry_schema_draft2020_12_and_guardrails(self):
        schema_path = REPO_ROOT / "schema" / "rfc-disposition-entry.schema.json"
        self.assertTrue(schema_path.exists())
        s = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertFalse(s["additionalProperties"])
        for field in [
            "comment_id", "received_utc", "github_issue_url", "reviewer_label",
            "coi_sector", "target_department_or_schema", "issue_category",
            "summary", "ruling", "rationale", "target_release",
        ]:
            self.assertIn(field, s["required"])
        self.assertIn("CONFLICTING_SOURCES", s["properties"]["ruling"]["enum"])
        self.assertIs(s["properties"]["snapshot_immutability_preserved"]["const"], True)

    def test_d044_pilot_dossier_schema_enforces_ethics_dpo_zero_pii_and_n10(self):
        schema_path = REPO_ROOT / "schema" / "d044-pilot-dossier.schema.json"
        self.assertTrue(schema_path.exists())
        s = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(s["properties"]["department_id"]["const"], "D044")
        self.assertEqual(s["properties"]["track"]["const"], "Bridge")
        self.assertIs(s["properties"]["pii_stored"]["const"], False)
        self.assertIs(s["properties"]["synthetic_test_personas_only"]["const"], True)
        self.assertIs(s["properties"]["global_guarantee_flag"]["const"], False)
        self.assertGreaterEqual(s["properties"]["small_cell_privacy_threshold"]["minimum"], 10)
        self.assertGreaterEqual(s["properties"]["custodian_right_of_reply_window_days"]["minimum"], 30)
        # Ensure PILOT_ASSURED promotion requires >=3 D099 blind verifiers, 3 services, 5 modalities
        then_props = s["allOf"][0]["then"]["properties"]
        self.assertGreaterEqual(then_props["d099_blind_verifier_count"]["minimum"], 3)
        self.assertGreaterEqual(then_props["services_tested"]["minItems"], 3)
        self.assertGreaterEqual(then_props["modalities_tested"]["minItems"], 5)

    def test_rfc_disposition_cli_validates_blank_template_cleanly(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "src" / "rfc_disposition_tool.py"),
                "--validate",
                str(REPO_ROOT / "rfc" / "rfc-disposition-log-template-v0.7.0.jsonl"),
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        res = json.loads(proc.stdout)
        self.assertTrue(res["passed"])
        self.assertEqual(res["status"], "VALID_EMPTY_PRE_CONSULTATION")
        self.assertEqual(res["entry_count"], 0)
        self.assertEqual(res["errors"], [])

    def test_rfc_disposition_cli_accepts_valid_fixture_and_rejects_snapshot_mutation(self):
        header = {
            "_template_header": True,
            "schema_version": "0.7.0",
            "rfc_id": "DS-RFC-VS9-v0.2.0",
            "status": "SYNTHETIC_UNIT_TEST_FIXTURE",
            "global_baseline_status": "NOT_ESTABLISHED",
            "global_guarantee_flag": False,
            "thresholds_status": "NOT_PROPOSED",
        }
        valid_entry = {
            "comment_id": "RFC-2026-001",
            "received_utc": "2026-12-14T10:00:00Z",
            "github_issue_url": "https://github.com/raf-andrew/digital-sovereignty-observatory/issues/1",
            "reviewer_label": "synthetic-test-reviewer",
            "coi_sector": "TECHNICAL_STANDARDS",
            "target_department_or_schema": "D037",
            "issue_category": "METHODOLOGY",
            "summary": "Synthetic test critique validating denominator scope in unit test.",
            "ruling": "REVISE",
            "rationale": "Synthetic test rationale documenting transparent revision path.",
            "target_release": "v0.8.0-rfc-revised",
            "snapshot_immutability_preserved": True,
        }
        invalid_entry = dict(valid_entry, comment_id="ROR-2026-002", snapshot_immutability_preserved=False)

        with tempfile.TemporaryDirectory(prefix="dso_rfc_test_") as tmp:
            tmp_dir = Path(tmp)
            good_jsonl = tmp_dir / "good.jsonl"
            good_md = tmp_dir / "good.md"
            good_jsonl.write_text(json.dumps(header) + "\n" + json.dumps(valid_entry) + "\n", encoding="utf-8")
            p_ok = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "rfc_disposition_tool.py"), "--validate", str(good_jsonl), "--render-md", str(good_md), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout + p_ok.stderr)
            res_ok = json.loads(p_ok.stdout)
            self.assertEqual(res_ok["status"], "VALID_WITH_EXTERNAL_ENTRIES")
            self.assertEqual(res_ok["entry_count"], 1)
            self.assertIn("RFC-2026-001", good_md.read_text(encoding="utf-8"))

            bad_jsonl = tmp_dir / "bad.jsonl"
            bad_jsonl.write_text(json.dumps(header) + "\n" + json.dumps(invalid_entry) + "\n", encoding="utf-8")
            p_bad = subprocess.run(
                [sys.executable, str(REPO_ROOT / "src" / "rfc_disposition_tool.py"), "--validate", str(bad_jsonl), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(p_bad.returncode, 0)
            res_bad = json.loads(p_bad.stdout)
            self.assertFalse(res_bad["passed"])
            self.assertTrue(any("snapshot_immutability_preserved" in e for e in res_bad["errors"]))

    def test_d099_recruitment_coi_form_and_ci_wiring(self):
        form_path = REPO_ROOT / "governance" / "d099-panel-recruitment-and-coi-form-v0.1.0.md"
        self.assertTrue(form_path.exists())
        text = form_path.read_text(encoding="utf-8")
        for token in [
            "DRAFT_OPEN_FOR_STAGE_2_RECRUITMENT",
            "Zero Self-Certification",
            "ISO/IEC 17029",
            "SUPPRESSED_FOR_PRIVACY",
            "Unilateral Veto Power",
            "NOT_ESTABLISHED",
            "NOT_PROPOSED",
            "d099_panel_application:",
        ]:
            self.assertIn(token, text, f"Missing required D099 recruitment/COI clause: {token}")
        wf = (REPO_ROOT / ".github" / "workflows" / "verify-contract.yml").read_text(encoding="utf-8")
        self.assertIn("python src/rfc_disposition_tool.py --validate rfc/rfc-disposition-log-template-v0.7.0.jsonl", wf)


if __name__ == "__main__":
    unittest.main()
