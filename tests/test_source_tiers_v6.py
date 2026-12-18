import json
import unittest

from analysis.fetch import ROOT
from analysis.source_tiers_v6 import build, classify


class SourceTierTests(unittest.TestCase):
    def test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim(self):
        self.assertEqual(classify([{"families": ["same_author", "same_author"]}], []), "single-source")
        self.assertEqual(classify([{"families": ["A", "B"]}, {"families": ["A"]}], []), "single-source")
        self.assertEqual(classify([{"families": ["A", "B"]}], []), "corroborated")

    def test_same_corpus_replay_is_not_replication(self):
        components = [{"families": ["A", "B"], "source_sha256": ["original"]}]
        replay = {"acquisition_id": "Linux", "same_quantity": True, "source_sha256": ["original"], "independent_collection": True}
        self.assertEqual(classify(components, [replay]), "corroborated")
        independent = {**replay, "source_sha256": ["independent_collection"]}
        self.assertEqual(classify(components, [independent]), "replicated")

    def test_three_tier_ledger_replays_and_preserves_values(self):
        report = build(ROOT)
        self.assertEqual(report, json.loads((ROOT / "data/source_tiers_v6.json").read_text(encoding="utf-8")))
        original = json.loads((ROOT / "data/source_strength.json").read_text(encoding="utf-8"))
        self.assertEqual({r["claim"]: r["value"] for r in report["rows"]}, {r["claim"]: r["value"] for r in original})
        self.assertEqual(sum(report["counts"].values()), len(original))
        self.assertEqual(report["counts"]["corroborated"], 0)
