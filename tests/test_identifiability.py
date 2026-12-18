"""Verify resolution diagnostics against a small independently calculable cohort."""

import tempfile
import unittest
from pathlib import Path

from analysis.identifiability import VERDICT, diagnostic


class IdentificationTests(unittest.TestCase):
    def test_variance_identity_and_resolution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "data/sites.csv").write_text(
                "first_notice_utc,first_footprint_utc\n2026-01-10,2026-01-01\n2026-01-11,2026-01-02\n",
                encoding="utf-8")
            (root / "data/notice_events.csv").write_text(
                "notice_date,precision,site_id\n2026-01-10T12:00:00Z,second,a\n2026-01-11T00:00:00Z,second,b\n", encoding="utf-8")
            result = diagnostic(root)
            self.assertEqual(result["var_exposure_days"], 0)
            self.assertEqual(result["variance_identity"], 0)
            self.assertEqual(result["notice_share_under_independence"], .5)
            self.assertEqual(result["direct_event_span_days"], .5)
            self.assertEqual(result["verdict"], VERDICT)
