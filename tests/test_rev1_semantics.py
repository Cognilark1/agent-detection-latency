import json
import unittest

from analysis.fetch import ROOT
from analysis.rev1_semantics import parsed, replay


class RevisionSemanticsTests(unittest.TestCase):
    def test_history_is_not_creation_body(self):
        history = b"<pre>description:\nIP|example|TS|1|REV|1\nrevision 1.1\n</pre>"
        value = parsed(history)
        self.assertTrue(value["rcs_creation_metadata"])
        self.assertTrue(value["rcs_history"])
        self.assertIsNone(value["text"])

    def test_text_hash_input_decodes_entities_and_line_endings(self):
        value = parsed(b'<h1>Version 1.1</h1><textarea name="text"> \r\nA &amp; B\r\n</textarea>')
        self.assertEqual(value["text"], "A & B\n")
        self.assertTrue(value["version_1_1_caption"])

    def test_recorded_responses_replay_without_network(self):
        fresh = replay(ROOT)
        recorded = json.loads((ROOT / "data/rev1_semantics.json").read_text(encoding="utf-8"))
        self.assertEqual(fresh, recorded)
        self.assertTrue(fresh["page_matches_frozen_rev1"])
        self.assertIsNone(fresh["text_equal"])
        self.assertTrue(fresh["requested_versions_have_different_text"])
