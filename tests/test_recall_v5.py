import unittest

from analysis.recall_v5 import proportional
from analysis.recall_v5 import FOUR_RULES, build
from analysis.fetch import ROOT
from analysis.v5_gate import evaluate as integration_evaluate, published_numbers_retained
import json


class ProportionalTests(unittest.TestCase):
    def test_application_label_removal_does_not_allow_lost_measurements(self):
        measurement = "The honeypot completed 90 minutes."
        prior = measurement + " [M3 proposal](M3_BRIEF.md) maps the recorder and disclosure study to problem 08."
        self.assertTrue(published_numbers_retained("README.md", prior, measurement))
        self.assertFalse(published_numbers_retained("README.md", prior, "The honeypot completed observation."))
        self.assertFalse(published_numbers_retained("WRITEUP.md", prior, measurement))

    def test_missing_rules_leave_the_denominator(self):
        rules = {"a": True, "b": True, "c": False, "d": False, "e": None}
        half = proportional(rules, list(rules), .5)
        self.assertEqual((half["observable"], half["threshold"], half["signal"]), (4, 2, True))
        self.assertFalse(proportional(rules, list(rules), .6)["signal"])

    def test_two_is_a_floor_and_insufficient_observation_abstains(self):
        row = proportional({"a": True, "b": False}, ["a", "b"], .5)
        self.assertEqual(row["threshold"], 2)
        self.assertFalse(row["signal"])
        self.assertIsNone(proportional({"a": True, "b": None}, ["a", "b"], .5)["signal"])

    def test_boolean_inputs_and_unique_membership_required(self):
        with self.assertRaises(ValueError):
            proportional({"a": 1}, ["a"], .5)
        with self.assertRaises(ValueError):
            proportional({"a": True}, ["a", "a"], .5)

    def test_s6_does_not_increase_the_four_rule_score(self):
        row = proportional({"S1": True, "S2": False, "S3": False, "S6": True, "S7": False}, FOUR_RULES, .5)
        self.assertEqual(row["hits"], 1)
        self.assertFalse(row["signal"])

    def test_post_hoc_artifacts_replay_without_replacing_session_e1(self):
        report = build(ROOT, drop_s6=True)
        self.assertEqual(json.loads((ROOT / "data/e1b_revisions.json").read_text()), report)
        self.assertEqual(report["E1"]["metrics"]["recall"], 0)
        self.assertEqual(report["E1"]["threshold"], 2)
        self.assertEqual(report["E1"]["status"], "FAIL")
        self.assertEqual(report["E1b"]["unit"], "saved revision, not session")
        self.assertEqual(report["E1b"]["rules"], FOUR_RULES)
        self.assertEqual(len(report["sensitivity"]), 3)

    def test_integration_keeps_research_failure_and_old_numbers(self):
        report = integration_evaluate(ROOT)
        self.assertEqual(report["status"], "PASS", report.get("failed_gates"))
        self.assertEqual(report["E1"]["status"], "FAIL")
        self.assertEqual(report["E1b"]["status"], "POST_HOC_NOT_VALIDATED")
