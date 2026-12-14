"""
Stage 0 OSS / DPGA Governance Compliance & Public-Release Hygiene Verification Suite
for Global Digital Sovereignty Observatory (v0.6.1-prelaunch).
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_GOVERNANCE_FILES = [
    "LICENSE",
    "LICENSE-DATA-DOCS",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    ".github/ISSUE_TEMPLATE/rfc-comment.yml",
    ".github/ISSUE_TEMPLATE/right-of-reply-correction.yml",
    ".github/workflows/verify-contract.yml",
]

# Files scanned strictly for accidental local workstation path or credential leaks
PUBLIC_TEXT_GLOBS = [
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "LICENSE-DATA-DOCS",
    "schema/*.json",
    "src/*.py",
    "tests/*.py",
    "paper/*.md",
    "governance/*.md",
    "rfc/*.md",
    "scorecards/*.md",
    ".github/ISSUE_TEMPLATE/*.yml",
    ".github/workflows/*.yml",
]

FORBIDDEN_PATTERNS = [
    (re.compile(r"[A-Za-z]:[\\/]Users[\\/][A-Za-z0-9._-]+", re.IGNORECASE), "Local Windows user directory path"),
    (re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+"), "Local POSIX user home path"),
    (re.compile(r"(?:^|[\s`'\"(])[D-Z]:\\"), "Local non-system Windows drive path"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "GitHub personal access token"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "Secret API key pattern"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key pattern"),
]


class TestStage0OssDpgaHygiene(unittest.TestCase):
    def test_required_oss_and_dpga_governance_files_present(self):
        for rel in REQUIRED_GOVERNANCE_FILES:
            p = REPO_ROOT / rel
            self.assertTrue(p.exists(), f"Missing required OSS/DPGA governance file: {rel}")
            self.assertGreater(p.stat().st_size, 100, f"Governance file appears empty: {rel}")

        lic_text = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Apache License", lic_text)
        self.assertIn("Version 2.0", lic_text)

        data_lic = (REPO_ROOT / "LICENSE-DATA-DOCS").read_text(encoding="utf-8")
        self.assertIn("CC BY 4.0", data_lic)

    def test_minimum_viable_governance_cut_documented(self):
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Minimum Viable Governance Scope", readme)
        self.assertIn("Draft / not dispatched", readme)
        self.assertIn("RECORDED_DEFER", readme)

    def test_public_release_hygiene_zero_local_paths_or_secrets(self):
        violations = []
        for pattern in PUBLIC_TEXT_GLOBS:
            for p in REPO_ROOT.glob(pattern):
                if not p.is_file():
                    continue
                txt = p.read_text(encoding="utf-8", errors="replace")
                for regex, label in FORBIDDEN_PATTERNS:
                    if regex.search(txt):
                        violations.append(f"{p.relative_to(REPO_ROOT)}: matched {label}")
        self.assertEqual(violations, [], "Public-release hygiene violations detected:\n" + "\n".join(violations))

    def test_private_launch_drafts_excluded_and_file_sizes_github_safe(self):
        self.assertFalse((REPO_ROOT / "launch").exists(), "Private launch/ drafts must stay excluded from public Git tree")
        oversized = []
        for p in REPO_ROOT.rglob("*"):
            if ".git" in p.parts or not p.is_file():
                continue
            if p.stat().st_size > 50 * 1024 * 1024:
                oversized.append(f"{p.relative_to(REPO_ROOT)} ({p.stat().st_size / (1024*1024):.1f} MB)")
        self.assertEqual(oversized, [], f"Files exceeding 50 MB GitHub safety ceiling: {oversized}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
