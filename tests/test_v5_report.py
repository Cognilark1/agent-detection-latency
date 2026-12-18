import unittest

from analysis.fetch import ROOT
from analysis.v5_report import B1_NOTE, augment, b1_evidence, hf_evidence, hf_paragraph


class ReportTests(unittest.TestCase):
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
