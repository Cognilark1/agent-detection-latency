"""Synthetic validation only. Fixtures are not experimental observations."""

import copy
import math
import unittest

import e1
import rates


def e1_fixture(agent_hits=50, bot_hits=0):
    point = {"threshold": 3, "selection_prevalence": 0.001, "signature_sha256": "f" * 64,
             "calibration_source_url": "https://example.org/synthetic/calibration",
             "heldout_used_for_selection": False, "frozen_utc": "2000-01-01T00:00:00Z"}
    rows = []
    for label, hits in (("agent", agent_hits), ("other_automation", bot_hits)):
        for i in range(100):
            rows.append({"session_id": f"synthetic-{label}-{i}", "pair_id": f"synthetic-task-{i}",
                         "label": label, "score": 3 if i < hits else 0, "signature_sha256": "f" * 64,
                         "captured_utc": "2000-01-02T00:00:00Z",
                         "source_url": "https://example.org/synthetic/observation",
                         "label_source_url": "https://example.org/synthetic/label",
                         "policy_grant_source_url": "https://example.org/synthetic/grant"})
    return rows, point


class RateTests(unittest.TestCase):
    def test_given_base_rate_arithmetic(self):
        self.assertAlmostEqual(rates.precision(0.001, 0.5, 0.01), 0.047664442326024785)
        self.assertAlmostEqual(rates.illustration()["prevalence_for_precision_80"], 2 / 27)

    def test_zero_fp_bound_and_distinct_precision_scenario(self):
        self.assertEqual(rates.fpr_upper_95(0, 100), 0.03)
        self.assertAlmostEqual(rates.precision(0.001, 0.5, 0.03), 0.016409583196586808)
        self.assertIsNone(rates.fpr_upper_95(0, 0))
        self.assertEqual(rates.fpr_upper_95(0, 1), 1)

    def test_nonzero_fp_uses_exact_binomial_not_rule_of_three(self):
        upper = rates.fpr_upper_95(1, 100)
        assert upper is not None
        self.assertTrue(0.04 < upper < 0.05)
        self.assertAlmostEqual((1 - upper) ** 100 + 100 * upper * (1 - upper) ** 99, 0.05)

    def test_exact_minimum_avoids_float_ceiling_off_by_one(self):
        self.assertEqual(rates.illustration()["sample_size"]["zero_fp_rule_of_three_min_negatives"], 23976)
        enough = rates.precision(0.001, 0.5, 3 / 23976)
        short = rates.precision(0.001, 0.5, 3 / 23975)
        assert enough is not None and short is not None
        self.assertAlmostEqual(enough, 0.8)
        self.assertLess(short, 0.8)

    def test_invalid_counts_and_undefined_precision(self):
        self.assertIsNone(rates.precision(0, 0, 0))
        for value in (-0.01, 1.01, math.nan):
            with self.assertRaises(ValueError):
                rates.precision(value, 0.5, 0.01)
        with self.assertRaises(ValueError):
            rates.fpr_upper_95(2, 1)
        with self.assertRaises(ValueError):
            rates.confusion_report(True, 0, 0, 100)


class E1Tests(unittest.TestCase):
    def test_balanced_precision_does_not_pass_deployment_gate(self):
        rows, point = e1_fixture(50, 1)
        result = e1.evaluate(rows, point, synthetic=True)
        self.assertAlmostEqual(result["metrics"]["test_prevalence"], 0.5)
        self.assertAlmostEqual(result["metrics"]["test_precision"], 50 / 51)
        self.assertAlmostEqual(result["metrics"]["reweighted_precision_point"], 0.047664442326024785)
        self.assertEqual(result["status"], "FAIL")

    def test_zero_observed_fp_cannot_certify_low_base_rate_precision(self):
        rows, point = e1_fixture()
        result = e1.evaluate(rows, point, synthetic=True)
        self.assertEqual(result["metrics"]["reweighted_precision_point"], 1)
        self.assertAlmostEqual(result["metrics"]["reweighted_precision_at_fpr_upper"], 0.016409583196586808)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["input_status"], "synthetic validation only")

    def test_frozen_point_and_duplicate_or_missing_evidence(self):
        rows, point = e1_fixture()
        for change in ({"selection_prevalence": 0.5}, {"heldout_used_for_selection": True},
                       {"frozen_utc": "2000-01-03T00:00:00Z"}):
            with self.assertRaises(ValueError):
                e1.evaluate(rows, {**point, **change}, synthetic=True)
        duplicate = copy.deepcopy(rows)
        duplicate[-1]["session_id"] = duplicate[0]["session_id"]
        with self.assertRaises(ValueError):
            e1.evaluate(duplicate, point, synthetic=True)
        with self.assertRaises(ValueError):
            e1.evaluate([{**rows[0], "label_source_url": "unknown"}], point, synthetic=True)


if __name__ == "__main__":
    unittest.main()
