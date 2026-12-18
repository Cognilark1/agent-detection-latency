import tempfile
import unittest
from pathlib import Path

from analysis.dataset import write_csv


class FrozenReplayTests(unittest.TestCase):
    def test_equal_replay_preserves_crlf_bytes_and_rejects_differences(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data/sites.csv"
            path.parent.mkdir()
            original = b"site_id\r\na\r\n"
            path.write_bytes(original)
            write_csv(path, ["site_id"], [{"site_id": "a"}])
            self.assertEqual(path.read_bytes(), original)
            with self.assertRaises(ValueError):
                write_csv(path, ["site_id"], [{"site_id": "b"}])
            self.assertEqual(path.read_bytes(), original)
