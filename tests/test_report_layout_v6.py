import unittest

from analysis.fetch import ROOT
from analysis.report_layout_v6 import document, page_count, validate


class ReportLayoutTests(unittest.TestCase):
    def test_pdf_count_excludes_pages_collection(self):
        self.assertEqual(page_count(b"%PDF-1.7\n/Type /Pages /Count 2\n/Type /Page\n/Type /Page\n%%EOF"), 2)
        with self.assertRaises(ValueError):
            page_count(b"not a PDF")

    def test_markdown_cells_and_escaped_text_are_rendered(self):
        rendered = document("# Results\n\n|Rule|Recall|\n|---|---|\n|S2|0.36|\n\nA < B & C\n")
        self.assertIn("<td>0.36</td>", rendered)
        self.assertIn("A &lt; B &amp; C", rendered)
        self.assertNotIn("<td>---</td>", rendered)

    def test_actual_four_page_artifact_and_two_prospective_paragraphs(self):
        report = validate(ROOT)
        self.assertEqual(report["pages"], 4)
        self.assertLessEqual(report["words"], 1800)
        text = (ROOT / "WRITEUP.md").read_text(encoding="utf-8")
        section = text.split("## Prospective test\n", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(len([p for p in section.strip().split("\n\n") if p.strip()]), 2)
