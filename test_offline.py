"""Synthetic validation only. Fixtures are not experimental observations."""

import copy
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import e1
import e2
import rates
from protocol_gate import b1_checks, evaluate as protocol_evaluate, research_not_run


def e1_fixture(agent_hits=50, bot_hits=0):
    point = {"threshold": 2, "selection_prevalence": 0.001, "signature_sha256": "f" * 64,
             "calibration_source_url": "https://example.org/synthetic/calibration",
             "heldout_used_for_selection": False, "frozen_utc": "2000-01-01T00:00:00Z"}
    rows = []
    for label, hits in (("agent", agent_hits), ("other_automation", bot_hits)):
        for i in range(100):
            group = ("F1" if i < 50 else "F2") if label == "agent" else ("N1" if i < 50 else "N2")
            rows.append({"session": f"synthetic-{label}-{i}", "pair": f"synthetic-{label}-task-{i}",
                         "group": group, "bits": [i < hits, i < hits, False], "signature_sha256": "f" * 64,
                         "day": "2000-01-02",
                         "captured_utc": "2000-01-02T00:00:00Z",
                         "source_url": "https://example.org/synthetic/observation",
                         "label_source_url": "https://example.org/synthetic/label",
                         "policy_grant_source_url": "https://example.org/synthetic/grant"})
    return rows, point


class RateTests(unittest.TestCase):
    def test_given_base_rate_arithmetic(self):
        precision = rates.precision(0.001, 0.5, 0.01)
        assert precision is not None
        self.assertAlmostEqual(precision, 0.047664442326024785)
        self.assertAlmostEqual(rates.illustration()["prevalence_for_precision_80"], 2 / 27)

    def test_zero_fp_bound_and_distinct_precision_scenario(self):
        self.assertEqual(rates.fpr_upper_95(0, 100), 0.03)
        precision = rates.precision(0.001, 0.5, 0.03)
        assert precision is not None
        self.assertAlmostEqual(precision, 0.016409583196586808)
        self.assertIsNone(rates.fpr_upper_95(0, 0))
        self.assertEqual(rates.fpr_upper_95(0, 1), 1)

    def test_nonzero_fp_uses_exact_binomial_not_rule_of_three(self):
        upper = rates.fpr_upper_95(1, 100)
        assert upper is not None
        self.assertTrue(0.04 < upper < 0.05)
        self.assertAlmostEqual((1 - upper) ** 100 + 100 * upper * (1 - upper) ** 99, 0.05)

    def test_exact_minimum_avoids_float_ceiling_off_by_one(self):
        self.assertEqual(rates.illustration()["sample_size"]["zero_fp_rule_of_three_min_negatives"], 23976)
        enough = rates.precision(0.001, 0.5, 3 / 23976)
        short = rates.precision(0.001, 0.5, 3 / 23975)
        assert enough is not None and short is not None
        self.assertAlmostEqual(enough, 0.8)
        self.assertLess(short, 0.8)

    def test_invalid_counts_and_undefined_precision(self):
        self.assertIsNone(rates.precision(0, 0, 0))
        for value in (-0.01, 1.01, math.nan):
            with self.assertRaises(ValueError):
                rates.precision(value, 0.5, 0.01)
        with self.assertRaises(ValueError):
            rates.fpr_upper_95(2, 1)
        with self.assertRaises(ValueError):
            rates.confusion_report(True, 0, 0, 100)


class E1Tests(unittest.TestCase):
    def test_original_extractor_and_unknown_evidence(self):
        self.assertEqual(e1.extract(None), [None] * 3)
        self.assertEqual(e1.extract([]), [False] * 3)
        self.assertEqual(e1.extract(["  Great Question! ToolError: ```x```"]), [True] * 3)
        self.assertEqual(e1.extract(["Toolerror: ```", "```A great question!"]), [False, True, False])
        self.assertTrue(e1.score(e1.extract(["ToolError: ```", "```"])))
        self.assertEqual(e1.extract(["```", "plain prose"]), [False] * 3)
        self.assertEqual(e1.extract(["great question! plain prose"]), [False, False, True])
        self.assertFalse(e1.score(e1.extract(["great question! plain prose"])))
        self.assertIsNone(e1.score([True, None, False]))
        self.assertTrue(e1.score([True, True, None]))
        self.assertFalse(e1.score([False, False, None]))
        with self.assertRaises(ValueError):
            e1.score([True] * 5)
        with self.assertRaises(ValueError):
            invalid_bits: Any = [1, False, None]
            e1.score(invalid_bits)

    def test_abstention_stays_in_denominators_and_reports_stratum(self):
        rows, point = e1_fixture()
        rows[0]["bits"] = [True, None, False]
        report = e1.evaluate(rows, point, synthetic=True)
        self.assertEqual(report["metrics"]["positive_n"], 100)
        self.assertEqual(report["metrics"]["recall"], 0.49)
        self.assertEqual(report["strata"]["F1"]["abstentions"], 1)

    def test_incomplete_roster_cannot_pass_and_dates_are_checked(self):
        rows, point = e1_fixture()
        report = e1.evaluate(rows[:-1], point, synthetic=True)
        self.assertFalse(report["gates"]["original_roster_50_per_stratum"])
        with self.assertRaises(ValueError):
            e1.evaluate([{**rows[0], "day": "2000-01-03"}], point, synthetic=True)
        with self.assertRaises(ValueError):
            e1.evaluate([{**rows[0], "captured_utc": "2000-01-02T00:00:00"}], point, synthetic=True)

    def test_balanced_precision_does_not_pass_deployment_gate(self):
        rows, point = e1_fixture(50, 1)
        result = e1.evaluate(rows, point, synthetic=True)
        self.assertAlmostEqual(result["metrics"]["test_prevalence"], 0.5)
        self.assertAlmostEqual(result["metrics"]["test_precision"], 50 / 51)
        self.assertAlmostEqual(result["metrics"]["reweighted_precision_point"], 0.047664442326024785)
        self.assertEqual(result["status"], "FAIL")

    def test_zero_observed_fp_cannot_certify_low_base_rate_precision(self):
        rows, point = e1_fixture()
        result = e1.evaluate(rows, point, synthetic=True)
        self.assertEqual(result["metrics"]["reweighted_precision_point"], 1)
        self.assertAlmostEqual(result["metrics"]["reweighted_precision_at_fpr_upper"], 0.016409583196586808)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["input_status"], "synthetic validation only")

    def test_frozen_point_and_duplicate_or_missing_evidence(self):
        rows, point = e1_fixture()
        for change in ({"threshold": 3}, {"selection_prevalence": 0.5}, {"heldout_used_for_selection": True},
                       {"frozen_utc": "2000-01-03T00:00:00Z"}):
            with self.assertRaises(ValueError):
                e1.evaluate(rows, {**point, **change}, synthetic=True)
        duplicate = copy.deepcopy(rows)
        duplicate[-1]["session"] = duplicate[0]["session"]
        with self.assertRaises(ValueError):
            e1.evaluate(duplicate, point, synthetic=True)
        with self.assertRaises(ValueError):
            e1.evaluate([{**rows[0], "label_source_url": "unknown"}], point, synthetic=True)


def e2_fixture(published_loss=21, held_loss=3):
    units = [{"unit_id": f"synthetic-{i}", "family_id": f"synthetic-family-{i}",
              "signature_sha256": hashlib.sha256(f"synthetic-{i}".encode()).hexdigest(),
              "eligibility_source_url": "https://example.org/synthetic/eligibility"} for i in range(100)]
    assignment = e2.assign(units, 17)
    publication = datetime(2000, 1, 3, tzinfo=timezone.utc)
    registry = {"units": units, "seed": 17, "assignment": assignment, "held_back_exposed": False,
                "frozen_utc": "2000-01-01T00:00:00Z", "publication_utc": publication.isoformat(),
                "publication_source_url": "https://example.org/synthetic/publication"}
    remaining = {"published": published_loss, "held_back": held_loss}
    rows = []
    for unit in units:
        arm = assignment[unit["unit_id"]]
        loss = remaining[arm] > 0
        remaining[arm] -= int(loss)
        rows.append({"unit_id": unit["unit_id"], "baseline_task": "synthetic-matched-task", "followup_task": "synthetic-matched-task",
                     "baseline_session": f"synthetic-baseline-{unit['unit_id']}", "followup_session": f"synthetic-fresh-{unit['unit_id']}",
                     "signature_sha256": unit["signature_sha256"], "baseline_utc": "2000-01-02T00:00:00Z",
                     "followup_utc": (publication + timedelta(days=60)).isoformat(),
                     "baseline_alert": True, "followup_alert": not loss,
                     "baseline_model": "synthetic-model", "followup_model": "synthetic-model",
                     "baseline_source_url": "https://example.org/synthetic/baseline",
                     "followup_source_url": "https://example.org/synthetic/followup",
                     "agent_label_source_url": "https://example.org/synthetic/label",
                     "policy_grant_source_url": "https://example.org/synthetic/grant"})
    return rows, registry


class E2Tests(unittest.TestCase):
    def test_randomization_is_deterministic_seventy_thirty(self):
        _, registry = e2_fixture()
        assignment = e2.assign(list(reversed(registry["units"])), 17)
        self.assertEqual(assignment, registry["assignment"])
        self.assertEqual(list(assignment.values()).count("published"), 70)
        self.assertEqual(list(assignment.values()).count("held_back"), 30)
        with self.assertRaises(ValueError):
            e2.assign(registry["units"][:5], 17)

    def test_twenty_point_boundary_uses_exact_paired_fractions(self):
        rows, registry = e2_fixture(21, 3)
        result = e2.evaluate(rows, registry, synthetic=True)
        self.assertEqual(result["publication_contrast"], 0.2)
        self.assertTrue(result["prespecified_decay_observed"])
        self.assertEqual(result["input_status"], "synthetic validation only")

    def test_equal_time_decay_does_not_establish_publication_decay(self):
        rows, registry = e2_fixture(35, 15)
        result = e2.evaluate(rows, registry, synthetic=True)
        self.assertEqual(result["publication_contrast"], 0)
        self.assertEqual(result["held_back_time_effect_proxy"], 0.5)
        self.assertFalse(result["prespecified_decay_observed"])

    def test_leakage_missing_pairs_and_changed_signatures_fail(self):
        rows, registry = e2_fixture()
        with self.assertRaises(ValueError):
            e2.evaluate(rows, {**registry, "held_back_exposed": True}, synthetic=True)
        with self.assertRaises(ValueError):
            e2.evaluate(rows[:-1], registry, synthetic=True)
        changed = copy.deepcopy(rows)
        changed[0]["signature_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            e2.evaluate(changed, registry, synthetic=True)
        changed[0] = {**rows[0], "followup_utc": "2000-01-04T00:00:00Z"}
        with self.assertRaises(ValueError):
            e2.evaluate(changed, registry, synthetic=True)

    def test_changed_task_and_reused_session_cannot_masquerade_as_pair(self):
        rows, registry = e2_fixture()
        for change in ({"followup_task": "synthetic-different-task"},
                       {"followup_model": "synthetic-different-model"},
                       {"followup_session": rows[0]["baseline_session"]}):
            changed = copy.deepcopy(rows)
            changed[0].update(change)
            with self.assertRaises(ValueError):
                e2.evaluate(changed, registry, synthetic=True)


class ProtocolTests(unittest.TestCase):
    def test_old_one_row_archive_or_independence_claim_fails(self):
        rows = [{"source_url": f"https://example.org/dict/body-{i}", "label_source_url": "https://example.org/dse/person"} for i in range(7)]
        bodies = sorted({r["source_url"] for r in rows})
        identities = ["https://example.org/dse/person"]
        result: dict[str, Any] = {"signatures": {"negative_sets": {"B1": {"n": 7}}, "b1_provenance": {
            "independence": "not established; shared author and identity evidence with A", "revision_source_urls": bodies,
            "identity_source_urls": identities, "shared_authors_with_a": ["synthetic-author"], "shared_identity_sources_with_a": identities}},
            "source_strength": [{"claim": "fp_corpus_B1", "value": 7, "revision_source_urls": bodies, "identity_source_urls": identities}]}
        protocol = "B1_N: 7\nB1_INDEPENDENCE: shared_author_identity_with_A; not_independent_human_baseline\nA/B1 share author and identity evidence."
        writeup = "| B1 / ProWiki | 7 (single-source) | not independent. |\nA/B1 share author and identity evidence."
        self.assertTrue(all(b1_checks(protocol, writeup, result, rows).values()))
        compact = "\n".join("|".join(cell.strip() for cell in line.split("|")) for line in writeup.splitlines())
        self.assertTrue(all(b1_checks(protocol, compact, result, rows).values()))
        self.assertFalse(all(b1_checks(protocol, compact.replace("not independent.", "independent."), result, rows).values()))
        self.assertFalse(all(b1_checks(protocol.replace("B1_N: 7", "B1_N: 1"), writeup, result, rows).values()))
        old = copy.deepcopy(result)
        old["signatures"]["negative_sets"]["B1"]["n"] = 1
        self.assertFalse(all(b1_checks(protocol, writeup, old, rows).values()))
        self.assertFalse(all(b1_checks(protocol, writeup.replace("not independent.", "independent."), result, rows).values()))

    def test_protocol_gate_portable_line_endings_and_preservation(self):
        root = Path(__file__).resolve().parent
        evidence = json.loads((root / "protocol_evidence.json").read_text(encoding="utf-8"))
        names = {"PROTOCOL.md", "protocol_evidence.json", "data/fp_set_b1.csv"}
        names.update(evidence["canonical_utf8_lf_sha256"])
        names.update(evidence["supplied_snapshot_canonical_sha256"])
        names.update(evidence.get("preservation_paths", {}).values())
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in names:
                path = target / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((root / name).read_bytes().replace(b"\r\n", b"\n"))
            protocol = target / "PROTOCOL.md"
            protocol.write_bytes(protocol.read_bytes().replace(
                b"E1_STATUS: conducted_controlled_pilot", b"E1_STATUS: not_conducted"))
            report = protocol_evaluate(target)
            self.assertEqual(report["preservation"], "PASS")
            self.assertEqual(report["research"], "NOT_RUN")
            self.assertNotIn("status", report)
            self.assertNotIn("gates", report)
            self.assertIn("eight_protocol_pages", report["preservation_gates"])
            self.assertTrue(all(g["status"] == "NOT_RUN" for g in report["research_gates"].values()))
            for name in names:
                path = target / name
                path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
            self.assertEqual(protocol_evaluate(target)["preservation"], "PASS")
            path = target / "PROTOCOL.md"
            path.write_text(path.read_text(encoding="utf-8").replace("Tenant-scoped case join", "Changed observer record"), encoding="utf-8")
            self.assertIn("preserved_Four observers, not four names for disclosure", protocol_evaluate(target)["failed_preservation_gates"])
            path = target / "results.json"
            path.write_bytes(path.read_bytes() + b" ")
            self.assertIn("controlling_files_preserved", protocol_evaluate(target)["failed_preservation_gates"])

    def test_missing_documents_do_not_change_research_not_run(self):
        with tempfile.TemporaryDirectory() as directory:
            report = protocol_evaluate(Path(directory))
            self.assertEqual(report["preservation"], "FAIL")
            self.assertEqual(report["research"], "NOT_RUN")

    def test_synthetic_artifacts_cannot_upgrade_research_status(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            experiment = root / "experiments/e1_local"
            experiment.mkdir(parents=True)
            (experiment / "observations.json").write_text(json.dumps({"synthetic": True}), encoding="utf-8")
            (experiment / "e1_report.json").write_text("{}", encoding="utf-8")
            report = research_not_run(root)
            self.assertEqual(report["E1"]["status"], "INVALID")
            self.assertIn("Synthetic", report["E1"]["reason"])
            self.assertEqual(report["E2"]["status"], "NOT_RUN")


class CLITests(unittest.TestCase):
    def test_synthetic_e1_cli_writes_failure_with_both_precision_views(self):
        rows, point = e1_fixture()
        self.check_cli("e1.py", {"synthetic": True, "sessions": rows, "frozen_operating_point": point}, 1, "metrics")

    def test_synthetic_e2_cli_reports_two_arms(self):
        rows, registry = e2_fixture()
        self.check_cli("e2.py", {"synthetic": True, "observations": rows, "registry": registry}, 0, "arms")

    def check_cli(self, script: str, payload: dict, expected_exit: int, report_key: str):
        with tempfile.TemporaryDirectory() as directory:
            source, output = Path(directory) / "synthetic.json", Path(directory) / "report.json"
            source.write_text(json.dumps(payload), encoding="utf-8")
            result = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / script), "--input", str(source), "--output", str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, expected_exit, result.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["input_status"], "synthetic validation only")
            self.assertIn(report_key, report)


if __name__ == "__main__":
    unittest.main()
