"""Synthetic edge cases only. These do not enter the measured datasets."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from analysis.fp_acquire import parse_archive
from analysis.acceptance import human_set_valid
from analysis.notice_burst import burst
from analysis.signatures import RULES, evaluate, prediction, rule_rates
from honeypot import metrics_v2


class V2Tests(unittest.TestCase):
    def test_asn_cannot_change_six_rule_score(self):
        rules: dict[str, bool | None] = dict.fromkeys(RULES, False)
        self.assertEqual(prediction(rules), (0, 0, False))
        rules["S5"] = True
        self.assertEqual(prediction(rules), (0, 0, False))
        row = {"text": "", "username": "human", "page_name": "page", "source_ip": "20.1.2.3", "asn": "8075", "asn_source_url": "https://example.org/"}
        self.assertNotIn("S5", evaluate(row, (False, False)))

    def test_modal_window_is_half_open_and_deduplicates_sites(self):
        events = [{"site_id": "a", "notice_date": "2026-09-04T00:00:00Z"},
                  {"site_id": "a", "notice_date": "2026-09-04T12:00:00Z"},
                  {"site_id": "b", "notice_date": "2026-09-04T23:59:59Z"},
                  {"site_id": "c", "notice_date": "2026-09-05T00:00:00Z"}]
        result = burst(events, 4)
        self.assertEqual(result["known_sites"], 3)
        self.assertEqual(result["modal_24h_sites"], 2)
        self.assertEqual(result["modal_24h_share_all"], 0.5)
        self.assertEqual(result["modal_start_utc"], "2026-09-04T00:00:00+00:00")
        self.assertEqual(result["span_days"], 1)
        self.assertIsNone(burst([], 4)["span_days"])

    def test_archive_clock_is_original_ts_not_rcs_checkout_date(self):
        raw = b'''<html><body>revision 1.2<br />
date: 2030/01/01 00:00:00; author: server;<br />
IP|1.2.3.4|HOST|example|PREF|HelmutLeitner|NAME||TS|0|REV|9<br />
----------------------------<br /></body></html>'''
        rows = parse_archive(raw, "dict_de", "Haus", "https://example.org/archive", "raw/test.html")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["timestamp_utc"], "1970-01-01T00:00:00+00:00")
        self.assertEqual(rows[0]["username"], "HelmutLeitner")
        self.assertIn("version=1.2", rows[0]["revision_source_url"])

    def test_fp_sets_are_not_pooled_and_unknown_not_zero(self):
        a = [{"label": "human", "rules": dict.fromkeys(RULES, False)}]
        b = [{"label": "human", "rules": dict.fromkeys(RULES, True)}]
        self.assertEqual(rule_rates(a)["S1"]["fp_rate"], 0)
        self.assertEqual(rule_rates(b)["S1"]["fp_rate"], 1)
        self.assertIsNone(rule_rates([])["S1"]["fp_rate"])

    def test_initial_revision_uses_description_metadata(self):
        raw = b'''<html>description:<br />
IP|1.2.3.4|PREF|HelmutLeitner|NAME||TS|0<br />
----------------------------<br />
revision 1.1<br />
date: 2030/01/01 00:00:00; author: server;<br />
Initial revision<br />
=====================================</html>'''
        rows = parse_archive(raw, "dict_de", "Haus", "https://example.org/archive", "raw/test.html")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["username"], "HelmutLeitner")

    def test_gate_rejects_undersized_or_unsourced_human_sets(self):
        rows = [{"edit_id": str(i), "label": "human", "text": "saved body", "site_id": "dse",
                 "timestamp_utc": "2026-01-01T00:00:00Z", "source_url": "https://example.org/revision",
                 "label_source_url": "https://example.org/identity"} for i in range(50)]
        self.assertTrue(human_set_valid(rows, "A"))
        self.assertFalse(human_set_valid(rows[:49], "A"))
        rows[0]["text"] = "unknown"
        self.assertFalse(human_set_valid(rows, "A"))
        rows[0]["text"] = "saved body"
        rows[0]["source_url"] = "unknown"
        self.assertFalse(human_set_valid(rows, "A"))

    def test_probes_and_other_attempts_do_not_enter_traffic_metrics(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "attempt.json").write_text(json.dumps({"attempt_id": "current", "status": "deployed", "public_url": "https://example.org",
                                                          "verified_external": True, "observation_seconds": 5400, "observation_complete": True}))
            rows = [{"attempt_id": "old", "controlled_probe": False}, {"attempt_id": "current", "controlled_probe": True},
                    {"attempt_id": "current", "controlled_probe": False, "timestamp_utc": "2026-01-01T00:00:00Z", "ip": "test", "user_agent": "test"},
                    {"attempt_id": "current", "controlled_probe": False, "timestamp_utc": "2026-01-01T00:00:01Z", "ip": "test", "user_agent": "test"}]
            (root / "log.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
            with patch.object(metrics_v2, "DIRECTORY", root), patch("builtins.print"):
                metrics_v2.main()
            result = json.loads((root / "metrics.json").read_text())
            self.assertEqual(result["controlled_probes"], 1)
            self.assertEqual(result["unsolicited_requests"], 2)
            self.assertEqual(result["unique_ips"], 1)
            self.assertEqual(result["sessions_with_cadence_under_2s"], 1)


if __name__ == "__main__":
    unittest.main()
