"""Synthetic regression cases; these never enter the study's results."""

import unittest
from typing import Any

import pandas as pd

from analysis.exposure import interval, stats
from analysis.signatures import evaluate, metrics, prediction, rule_rates, timing


def context(edit_id, seconds, page, username="one", site="wiki"):
    return {"edit_id": edit_id, "site_id": site, "timestamp_utc": f"2026-01-01T00:{seconds // 60:02d}:{seconds % 60:02d}Z",
            "timestamp_precision": "second", "username": username, "page_name": page}


class MeasurementTests(unittest.TestCase):
    def test_signed_and_missing_latency(self):
        self.assertEqual(interval("2026-07-19", "2026-07-16"), -3)
        self.assertIsNone(interval("unknown", "2026-07-16"))
        result = stats(pd.Series([-1.0, 1, 5, 9, float("nan")]))
        self.assertEqual((result["n"], result["median"], result["q1"], result["q3"]), (4, 3, 0.5, 6))
        self.assertEqual(result["min"], -1)
        self.assertIsNone(stats(pd.Series([], dtype=float))["median"])

    def test_timing_uses_full_context_and_strict_cadence(self):
        rows = [context("c", 90, "p3"), context("a", 0, "p1"), context("b", 89, "p2")]
        result = timing(rows)
        self.assertIsNone(result["a"][0])
        self.assertTrue(result["b"][0])
        self.assertTrue(result["c"][0])
        self.assertFalse(timing([context("a", 0, "p1"), context("c", 90, "p2")])["c"][0])

    def test_burst_boundary_and_username_site_isolation(self):
        rows = [context("a", 0, "p1"), context("b", 30, "p2"), context("c", 60, "p3")]
        self.assertTrue(timing(rows)["c"][1])
        rows[-1] = context("c", 61, "p3")
        self.assertFalse(timing(rows)["c"][1])
        rows[-1] = context("c", 60, "p3", username="two")
        self.assertFalse(timing(rows)["c"][1])
        rows[-1] = context("c", 60, "p3", site="another")
        self.assertFalse(timing(rows)["c"][1])

    def test_missing_context_is_not_a_measured_negative(self):
        rows = [context("a", 0, "p1"), context("b", 30, "unknown"), context("c", 60, "p3")]
        self.assertIsNone(timing(rows)["c"][1])
        rows[1]["timestamp_utc"] = "unknown"
        self.assertIsNone(timing(rows)["c"][1])

    def test_minute_rounding_cannot_prove_cadence(self):
        rows = [context("a", 0, "p1"), context("b", 120, "p2")]
        for row in rows:
            row["timestamp_precision"] = "minute_local_unverified"
            row["timestamp_local"] = row["timestamp_utc"].removesuffix("Z")
            row["timestamp_utc"] = "unknown"
        self.assertIsNone(timing(rows)["b"][0])
        self.assertFalse(timing(rows)["b"][1])

    def test_rule_evidence_and_bounds(self):
        row = {"text": "unknown", "username": "OpenAIExample", "page_name": "ZZZPage",
               "source_ip": "20.172", "asn": "8075", "asn_source_url": "unknown"}
        rules = evaluate(row, (None, False))
        self.assertIsNone(rules["S1"])
        self.assertNotIn("S5", rules)
        self.assertTrue(rules["S2"])
        self.assertEqual(prediction(rules), (2, 5, None))
        rules["S3"] = True
        self.assertTrue(prediction(rules)[2])
        row["text"] = "R3 due now; ETA 2"
        self.assertTrue(evaluate(row, (None, False))["S7"])
        row["text"] = "R6 due now"
        self.assertFalse(evaluate(row, (None, False))["S7"])
        row["text"] = ""
        self.assertFalse(evaluate(row, (None, False))["S1"])
        self.assertFalse(evaluate(row, (None, False))["S7"])

    def test_fp_denominators_and_undefined_metrics(self):
        from analysis.signatures import RULES
        scored: list[dict[str, Any]] = [{"label": "human", "rules": {rule: None for rule in RULES}} for _ in range(3)]
        scored[0]["rules"]["S1"] = True
        scored[1]["rules"]["S1"] = False
        rates = rule_rates(scored)
        self.assertEqual(rates["S1"]["fp_rate"], 0.5)
        self.assertEqual(rates["S1"]["observable_human_n"], 2)
        self.assertNotIn("S5", rates)
        self.assertIsNone(metrics([])["precision"])
        self.assertIsNone(metrics([("agent", True)])["precision"])
        result = metrics([("agent", True), ("agent", False), ("human", True), ("human", False)])
        self.assertEqual((result["precision"], result["recall"], result["f1"], result["classifier_fp_rate"]), (0.5, 0.5, 0.5, 0.5))


if __name__ == "__main__":
    unittest.main()
