"""Counterexamples found during the audit. Fixtures never enter study data."""

import unittest

from bs4 import BeautifulSoup

from analysis.acceptance import human_set_valid
from analysis.dataset import unverified_pointer, x_notice
from analysis.operator_metrics import attribution
from analysis.signatures import timing


class DeepAuditTests(unittest.TestCase):
    def test_unverified_pointer_does_not_exclude_confirmed_section(self):
        quote = "DemoWiki and GruenderWiki. And some pointers, not verified by me: Bitily/MYLABI."
        self.assertTrue(unverified_pointer("bitily.in_MYLABI", quote))
        self.assertFalse(unverified_pointer("wikiservice.at_demo", quote))
        self.assertFalse(unverified_pointer("wikiservice.at_gruender", quote))

    def test_reply_marker_is_not_bound_to_focal_timestamp(self):
        html = '''<meta property="og:url" content="https://x.com/user/status/1">
        <meta property="article:published_time" content="2026-09-04T12:00:00Z">
        <div class="text-lead" dir="auto" lang="en">A different site.</div>
        <div class="text-body">later.example appeared in a reply.</div>'''
        soup = BeautifulSoup(html, "html.parser")
        self.assertIsNone(x_notice(soup, "https://x.com/user/status/1", "later.example"))

    def test_expanded_focal_links_and_duplicate_ssr_copies(self):
        html = '''<meta property="og:url" content="https://x.com/user/status/1">
        <meta property="article:published_time" content="2026-09-04T12:00:00Z">
        <div class="text-lead" dir="auto" lang="en">Found <a title="https://site.example/page">short link</a></div>
        <div class="text-lead" dir="auto" lang="en">Found <a title="https://site.example/page">short link</a></div>'''
        result = x_notice(BeautifulSoup(html, "html.parser"), "https://x.com/user/status/1", "site.example")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result[0], "2026-09-04T12:00:00+00:00")
        self.assertIn("https://site.example/page", result[1])
        self.assertIsNone(x_notice(BeautifulSoup(html, "html.parser"), "https://x.com/user/status/2", "site.example"))

    def test_tied_burst_does_not_depend_on_revision_id_order(self):
        rows = [dict(edit_id=str(i), site_id="wiki", username="one", page_name=page,
                     timestamp_utc="2026-01-01T00:00:00Z", timestamp_precision="second")
                for i, page in enumerate(("A", "B", "C"))]
        result = timing(rows)
        self.assertTrue(all(result[r["edit_id"]][1] is True for r in rows))
        self.assertTrue(all(result[r["edit_id"]][0] is None for r in rows))
        renamed = [{**r, "edit_id": str(9 - int(r["edit_id"]))} for r in rows]
        other = timing(renamed)
        self.assertEqual([result[r["edit_id"]] for r in rows], [other[r["edit_id"]] for r in renamed])

    def test_unknown_page_keeps_minute_burst_indeterminate(self):
        rows = [dict(edit_id=str(i), site_id="wiki", username="one", page_name=page,
                     timestamp_utc="unknown", timestamp_local="2026-01-01T00:00:00",
                     timestamp_precision="minute_local_unverified")
                for i, page in enumerate(("A", "unknown", "B"))]
        self.assertIsNone(timing(rows)["2"][1])

    def test_gate_rejects_impossible_and_naive_revision_clocks(self):
        rows = [dict(edit_id=str(i), label="human", text="body", site_id="dse",
                     timestamp_utc="2026-01-01T00:00:00Z", source_url="https://example.org/revision",
                     label_source_url="https://example.org/author") for i in range(50)]
        self.assertTrue(human_set_valid(rows, "A"))
        for invalid in ("2026-01-99T00:00:00Z", "2026-01-01T00:00:00"):
            rows[0]["timestamp_utc"] = invalid
            self.assertFalse(human_set_valid(rows, "A"))

    def test_operator_attribution_is_not_just_first_noticer(self):
        rows = [dict(site_id="wiki", first_footprint_utc="2026-05-24", first_notice_utc="2026-09-01", noticer="community")]
        events = [dict(site_id="wiki", notice_date="2026-09-02T12:00:00Z", noticer="operator")]
        result = attribution(rows, events)
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["first_public_operator_count"], 0)
        events[0]["notice_date"] = "2026-09-04T12:00:00Z"
        result = attribution(rows, events)
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["same_day_uncertain_sites"], ["wiki"])


if __name__ == "__main__":
    unittest.main()
