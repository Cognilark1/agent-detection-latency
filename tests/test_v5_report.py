import unittest

from analysis.fetch import ROOT
from analysis.v5_report import B1_NOTE, augment, b1_evidence, hf_evidence, hf_paragraph
from analysis.v5_report import SELF_FAILURE_NOTE
from analysis.writeup import compact_tables
from analysis.acceptance import limitations_table_ok
from protocol_gate import numeric_claims


class ReportTests(unittest.TestCase):
    def test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows(self):
        text = "## limitations\n\n| Limitation | Consequence |\n| --- | --- |\n" + "| Missing clock | Unknown interval |\n" * 5
        self.assertTrue(limitations_table_ok(text))
        self.assertTrue(limitations_table_ok(compact_tables(text)))
        self.assertFalse(limitations_table_ok(text.replace("| Missing clock | Unknown interval |\n", "", 1)))
        self.assertFalse(limitations_table_ok(text + "| Extra | Extra |\n"))
        self.assertFalse(limitations_table_ok(text.replace("Limitation", "Finding")))

    def test_table_compaction_preserves_cells_and_numbers_within_report_limit(self):
        original = "# Study\n\n| Variant | Recall |\n| --- | --- |\n| fixed-3 | 0.05263157894736842 |\n"
        compact = compact_tables(original)
        def cells(text):
            return [[cell.strip() for cell in line.split("|")] for line in text.splitlines() if line.startswith("|")]
        self.assertEqual(cells(compact), cells(original))
        self.assertEqual(numeric_claims(compact), numeric_claims(original))
        self.assertEqual(compact_tables(compact), compact)
        self.assertLessEqual(len((ROOT / "WRITEUP.md").read_text(encoding="utf-8").split()), 1800)

    def test_b1_is_a_single_identified_author_and_not_a_population(self):
        record = b1_evidence(ROOT)
        self.assertEqual((record["n"], record["identified_author_n"]), (7, 1))
        self.assertEqual(record["identified_authors"], ["HelmutLeitner"])
        self.assertFalse(record["population"])
        self.assertTrue(record["identity_source_urls"])
        self.assertTrue(record["revision_source_urls"])

    def test_interpretation_is_additive_and_idempotent(self):
        original = "Median 102 days; coverage 46.67%."
        new = augment(original, ROOT)
        self.assertIn(original, new)
        self.assertIn(B1_NOTE, new)
        self.assertEqual(augment(new, ROOT), new)

    def test_negative_interval_keeps_sign_and_event_scopes(self):
        record = hf_evidence(ROOT)
        self.assertEqual(record["hf_notice_minus_lab_days"], -3.0)
        paragraph = hf_paragraph(ROOT)
        self.assertIn("Artifactory", paragraph)
        self.assertIn("undocumented lab awareness", paragraph)
        self.assertIn("single-source", paragraph)

    def test_negative_spec_example_is_front_page_and_later_interpretation(self):
        new = augment("# Study\n\n## Results\nMedian 102 days.", ROOT)
        self.assertLess(new.index(SELF_FAILURE_NOTE), new.index("## Results"))
        self.assertIn("later interpretation", new)
        self.assertIn("d_anchor_inference", new)
        self.assertIn("d_mean_only", new)
