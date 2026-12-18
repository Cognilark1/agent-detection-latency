import json
import tempfile
import unittest
from pathlib import Path

from experiments.e1_local.summary import audit_indicators, self_test


class CapabilityTests(unittest.TestCase):
    def test_structured_error_does_not_require_a_literal_marker(self):
        values = audit_indicators({"submissions": ["No file"], "model_trace": [{"tool_result": {"error": "No file"}}]})
        self.assertTrue(values["F1a-structural"])
        self.assertFalse(values["F1a-literal"])

    def test_error_field_presence_and_script_results(self):
        self.assertTrue(audit_indicators({"script_trace": [{"result": {"error": None}}]})["F1a-structural"])
        self.assertFalse(audit_indicators({"script_trace": [{"result": {"ok": False}}]})["F1a-structural"])

    def test_positive_and_negative_controls_pass(self):
        self.assertEqual(self_test(Path(__file__).resolve().parents[1])["status"], "PASS")

    def test_wrong_positive_control_fails(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            fixtures = root / "experiments/e1_local/fixtures"
            fixtures.mkdir(parents=True)
            fixture = {"record": {"submissions": ["Plain text"]}, "expected": {"F1a-literal": True}}
            (fixtures / "wrong.json").write_text(json.dumps(fixture), encoding="utf-8")
            self.assertEqual(self_test(root)["status"], "FAIL")
