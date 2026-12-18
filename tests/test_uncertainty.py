import unittest

from analysis.uncertainty import kaplan_meier, wilson


class UncertaintyTests(unittest.TestCase):
    def test_km_tied_events_use_risk_before_censoring(self):
        curve, median = kaplan_meier([(1., True), (1., False), (2., True)])
        self.assertAlmostEqual(curve[0]["survival_undisclosed"], 2 / 3)
        self.assertEqual(curve[1]["at_risk"], 1)
        self.assertEqual(median, 2.)

    def test_km_no_median_and_negative_duration(self):
        self.assertIsNone(kaplan_meier([(3., False)])[1])
        with self.assertRaises(ValueError):
            kaplan_meier([(-1., True)])

    def test_wilson_exposes_small_perfect_sample_and_absent_precision(self):
        self.assertAlmostEqual(wilson(5, 5)["lower"], .5655175352168252)
        self.assertIsNone(wilson(0, 0)["estimate"])
        self.assertGreater(wilson(0, 100)["upper"], .03)
