import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestReproducibilityAndCitation(unittest.TestCase):
    def test_citation_cff_valid_metadata_and_guardrails(self):
        cff_path = REPO_ROOT / "CITATION.cff"
        self.assertTrue(cff_path.exists(), "CITATION.cff missing at repository root")
        text = cff_path.read_text(encoding="utf-8")
        for token in [
            "cff-version: 1.2.0",
            'title: "Global Digital Sovereignty Observatory & Coverage-Frame Standard"',
            'license: "Apache-2.0"',
            'repository-code: "https://github.com/raf-andrew/digital-sovereignty-observatory"',
            'url: "https://raf-andrew.github.io/digital-sovereignty-observatory/"',
            "preferred-citation:",
            "DRAFT_PROTOTYPE_NOT_BASELINE",
            "NOT_ESTABLISHED",
            "NOT_PROPOSED",
        ]:
            self.assertIn(token, text, f"Missing required CITATION.cff field/guardrail: {token}")

    def test_cross_os_lf_line_endings_on_rebuilt_artifacts(self):
        gitattr = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
        for rel in [
            "explorer/index.html",
            "exports/global-m49-unified-v0.6-all-cells-2026-12-13.csv",
            "exports/global-m49-unified-v0.6-coverage-by-economy-2026-12-13.csv",
            "exports/exports-and-explorer-manifest-v0.6.0-2026-12-13.json",
        ]:
            self.assertIn(f"{rel} text eol=lf", gitattr)
            raw = (REPO_ROOT / rel).read_bytes()
            self.assertNotIn(b"\r\n", raw, f"CRLF detected in cross-OS LF artifact: {rel}")

    def test_d099_verify_reproducibility_cli_passes_end_to_end(self):
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "src" / "verify_reproducibility.py"), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"verify_reproducibility.py failed: {proc.stdout}\n{proc.stderr}")
        receipt = json.loads(proc.stdout)
        self.assertEqual(receipt["overall_status"], "PASS")
        self.assertEqual(receipt["manifests_audit"]["manifests_verified"], 6)
        self.assertEqual(receipt["manifests_audit"]["mismatch_count"], 0)
        self.assertGreaterEqual(receipt["manifests_audit"]["files_hashed"], 125)
        self.assertTrue(receipt["bit_identical_rebuild"]["passed"])
        self.assertEqual(receipt["bit_identical_rebuild"]["artifacts_verified"], 4)
        gov = receipt["governance_invariants"]
        self.assertTrue(gov["passed"])
        self.assertEqual(gov["total_unified_cells"], 9582)
        self.assertEqual(gov["live_departments"], 42)
        self.assertEqual(gov["economies_covered"], 217)
        self.assertEqual(gov["d093_approved_out_of_scope"], 77)
        self.assertEqual(gov["invariant_violations"], 0)

    def test_ci_workflow_executes_d099_reproducibility_audit(self):
        wf = (REPO_ROOT / ".github" / "workflows" / "verify-contract.yml").read_text(encoding="utf-8")
        self.assertIn("python -m unittest discover -s tests -v", wf)
        self.assertIn("python src/verify_reproducibility.py", wf)


if __name__ == "__main__":
    unittest.main()
