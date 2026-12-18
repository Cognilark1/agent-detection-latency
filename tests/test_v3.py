"""Regression cases for the failed retrieval and v3 measurement claims."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from typing import Any

from analysis.acceptance import corpus_v3_valid
from analysis.fp_corpus import first_body
from analysis.operator_metrics import attribution
from analysis.signatures import prediction, rule_rates, RULES


class V3Tests(unittest.TestCase):
    def test_descriptive_burst_cannot_change_five_rule_prediction(self):
        rules: dict[str, bool | None] = {rule: False for rule in RULES}
        rules.update(S1=True, S2=True, S4=True, S5=True)
        self.assertEqual(prediction(rules), (2, 2, False))

    def test_nonexistent_version_caption_does_not_supply_revision(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "revision.html"
            record = {"success": True, "path": str(path)}
            path.write_text('<h1>Version 1.1</h1><textarea name="text"></textarea>', encoding="utf-8")
            self.assertIsNone(first_body(record))
            path.write_text('<h1>Current content</h1><textarea name="text">body</textarea>', encoding="utf-8")
            self.assertIsNone(first_body(record))
            path.write_text('<h1>Version 1.1</h1><textarea name="text">Gründer</textarea>', encoding="utf-8")
            self.assertEqual(first_body(record), "Gründer")

    def test_population_fp_is_unknown_when_cadence_missing(self):
        rows: list[dict[str, Any]] = [{"label": "human", "rules": {r: False for r in RULES}} for _ in range(3)]
        rows[0]["rules"]["S3"] = True
        rows[1]["rules"]["S3"] = rows[2]["rules"]["S3"] = None
        rate = rule_rates(rows)["S3"]
        self.assertIsNone(rate["population_fp_rate"])
        self.assertEqual(rate["observable_human_n"], 1)
        self.assertEqual(rate["fp_lower_bound"], 1 / 3)
        self.assertEqual(rate["fp_upper_bound"], 1)

    def test_missing_footprint_does_not_exclude_operator_attribution(self):
        rows = [dict(site_id="wiki", first_footprint_utc="unknown", first_notice_utc="2026-09-01", noticer="operator")]
        result = attribution(rows, [])
        self.assertEqual((result["count"], result["denominator"], result["paired_count"]), (1, 1, 0))

    def test_v3_corpus_rejects_forged_body_and_wrong_engine(self):
        row = dict(edit_id="one", timestamp_utc="2002-01-01T00:00:00Z", set="A", engine="ProWiki", label="human",
                   source_url="https://example.org/body", label_source_url="https://example.org/person",
                   history_source_url="https://example.org/history", text="body", version="1.1",
                   rev1_text_hash=hashlib.sha256(b"body").hexdigest())
        self.assertTrue(corpus_v3_valid([row], "A"))
        self.assertFalse(corpus_v3_valid([{**row, "text": "different"}], "A"))
        self.assertFalse(corpus_v3_valid([{**row, "engine": "MediaWiki"}], "A"))
        self.assertFalse(corpus_v3_valid([{**row, "timestamp_utc": "2026-06-01T00:00:00Z"}], "A"))


if __name__ == "__main__":
    unittest.main()
