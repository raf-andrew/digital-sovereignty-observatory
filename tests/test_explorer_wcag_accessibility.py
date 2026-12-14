"""
Automated WCAG 2.2 AA accessibility and UX contract test suite for
explorer/index.html (practicing D044 accessibility standards in our own tool).
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPLORER_HTML = REPO_ROOT / "explorer" / "index.html"


class TestExplorerWcagAccessibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = EXPLORER_HTML.read_text(encoding="utf-8")
        # Split HTML markup before embedded DATA JSON for fast regex inspection
        cls.markup_only = cls.html.split("const DATA = ", 1)[0]
        cls.script_tail = cls.html.split("const TAB_IDS = ", 1)[1] if "const TAB_IDS = " in cls.html else ""

    def test_skip_link_main_landmark_and_focus_visible(self):
        self.assertIn('class="skip-link" href="#main-content"', self.markup_only)
        self.assertIn('<main id="main-content"', self.markup_only)
        self.assertIn(":focus-visible", self.markup_only)

    def test_wai_aria_tablist_and_tabpanel_semantics(self):
        self.assertIn('role="tablist"', self.markup_only)
        self.assertEqual(self.markup_only.count('role="tab"'), 5)
        self.assertEqual(self.markup_only.count('role="tabpanel"'), 5)
        self.assertIn("ArrowRight", self.script_tail)
        self.assertIn("ArrowLeft", self.script_tail)

    def test_zero_inaccessible_span_onclick_and_native_buttons_used(self):
        self.assertNotIn("<span class=\"clickable\"", self.html)
        self.assertNotRegex(self.script_tail, r"<span[^>]+onclick=")
        self.assertIn('<button type="button" class="link-btn"', self.script_tail)

    def test_all_form_controls_have_explicit_labels(self):
        control_ids = re.findall(r'<(?:input|select)\s+[^>]*id="([^"]+)"', self.markup_only)
        self.assertGreaterEqual(len(control_ids), 8)
        for cid in control_ids:
            self.assertIn(f'for="{cid}"', self.markup_only, f"Form control #{cid} is missing an explicit <label for=...>")

    def test_accessible_tables_live_regions_and_consultation_links(self):
        self.assertGreaterEqual(self.markup_only.count('aria-live="polite"'), 4)
        self.assertGreaterEqual(self.markup_only.count('<caption class="sr-only">'), 3)
        self.assertGreaterEqual(self.markup_only.count('<th scope="col">'), 20)
        self.assertIn("https://github.com/raf-andrew/digital-sovereignty-observatory/issues/1", self.markup_only)
        self.assertIn("https://github.com/raf-andrew/digital-sovereignty-observatory", self.markup_only)


if __name__ == "__main__":
    unittest.main(verbosity=2)
