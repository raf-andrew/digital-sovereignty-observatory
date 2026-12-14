"""
Automated verification suite for Observatory v0.7.0-governance-ready:
GitHub Pages CI workflow, D099 Independent Assurance Charter, Custodian Right-of-Reply SOP,
RFC Disposition Log templates, DPGA copy-paste sheet, Stage 1 outreach kit, & D044 Field Kit.
"""

import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestV07GovernanceBundle(unittest.TestCase):
    def test_github_pages_deploy_workflow_least_privilege(self):
        wf = REPO_ROOT / ".github" / "workflows" / "deploy-explorer-pages.yml"
        self.assertTrue(wf.exists(), "Missing GitHub Pages deploy workflow")
        txt = wf.read_text(encoding="utf-8")
        self.assertIn("contents: read", txt)
        self.assertIn("pages: write", txt)
        self.assertIn("id-token: write", txt)
        self.assertIn("python -m unittest discover -s tests -v", txt)
        self.assertIn('path: "explorer"', txt)

    def test_d099_charter_anti_self_certification_and_iso17029(self):
        p = REPO_ROOT / "governance" / "d099-independent-assurance-charter-v0.1.0.md"
        self.assertTrue(p.exists())
        txt = p.read_text(encoding="utf-8")
        for req in ("ISO/IEC 17029", "Hard Prohibition on Self-Certification", "PILOT_ASSURED", "NOT_ESTABLISHED", "NOT_PROPOSED", "SUPPRESSED_FOR_PRIVACY"):
            self.assertIn(req, txt, f"D099 charter missing required clause: {req}")

    def test_right_of_reply_sop_immutable_snapshots_and_conflicts(self):
        p = REPO_ROOT / "governance" / "right-of-reply-and-dispute-sop-v0.1.0.md"
        self.assertTrue(p.exists())
        txt = p.read_text(encoding="utf-8")
        for req in ("Never Silently Mutate Frozen Snapshots", "CONFLICTING_SOURCES", "APPROVED_OUT_OF_SCOPE", "NOT_ESTABLISHED", "NOT_PROPOSED"):
            self.assertIn(req, txt, f"Right-of-Reply SOP missing required clause: {req}")

    def test_rfc_disposition_template_blank_and_valid_jsonl(self):
        jp = REPO_ROOT / "rfc" / "rfc-disposition-log-template-v0.7.0.jsonl"
        mp = REPO_ROOT / "rfc" / "rfc-disposition-log-template-v0.7.0.md"
        self.assertTrue(jp.exists() and mp.exists())
        lines = [l for l in jp.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(lines), 1, "Blank RFC disposition template must contain only the header line (zero fake comments)")
        hdr = json.loads(lines[0])
        self.assertTrue(hdr.get("_template_header"))
        self.assertEqual(hdr.get("status"), "BLANK_TEMPLATE_ZERO_EXTERNAL_COMMENTS_RECEIVED")
        self.assertFalse(hdr.get("global_guarantee_flag"))
        self.assertEqual(hdr.get("thresholds_status"), "NOT_PROPOSED")
        self.assertIn("BLANK_TEMPLATE_ZERO_EXTERNAL_COMMENTS_RECEIVED", mp.read_text(encoding="utf-8"))

    def test_d044_field_kit_guardrails(self):
        d044 = REPO_ROOT / "rfc" / "d044-field-pilot-ethics-consent-and-test-kit-v0.1.0.md"
        self.assertTrue(d044.exists())
        dtxt = d044.read_text(encoding="utf-8")
        for req in ("DRAFT_REQUIRES_ETHICS_AND_DPO_APPROVAL", "Zero human-subject recruitment", "SUPPRESSED_FOR_PRIVACY", "n < 10", "NOT_PROPOSED"):
            self.assertIn(req, dtxt, f"D044 field kit missing required safeguard: {req}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
