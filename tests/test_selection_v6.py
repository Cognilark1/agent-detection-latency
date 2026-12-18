import json
import unittest

from analysis.fetch import ROOT
from analysis.selection_v6 import build, scored


class SelectionTests(unittest.TestCase):
    def test_name_removed_score_survives_name_mutation(self):
        row: dict = {"edit_id": "example", "label": "human", "set": "A", "rules": {"S1": True, "S2": False, "S3": None, "S7": False}}
        renamed = {**row, "rules": {**row["rules"], "S2": True}}
        self.assertEqual(scored([row], "S2-removed"), scored([renamed], "S2-removed"))
        self.assertFalse(scored([row], "composite")[0]["signal"])
        self.assertTrue(scored([renamed], "composite")[0]["signal"])

    def test_unknown_name_is_not_silent_negative(self):
        row = {"edit_id": "example", "label": "agent", "set": "positive", "rules": {"S2": None}}
        self.assertIsNone(scored([row], "S2-alone")[0]["signal"])

    def test_recorded_ablation_replays_and_remains_separate_from_E1(self):
        fresh = build(ROOT)
        recorded = json.loads((ROOT / "data/selection_v6.json").read_text(encoding="utf-8"))
        self.assertEqual(fresh, recorded)
        self.assertEqual(fresh["variants"][2]["metrics"]["tp"], 29)
        self.assertEqual(fresh["composite_hits_requiring_S2"], len(fresh["lost_hits_without_S2"]))
        self.assertTrue(fresh["name_counterfactual"]["behavior_predictions_invariant_to_name_mask"])
        self.assertEqual(fresh["new_hits_without_S2"], [])
