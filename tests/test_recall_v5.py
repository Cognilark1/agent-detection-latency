import unittest

from analysis.recall_v5 import proportional


class ProportionalTests(unittest.TestCase):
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
