"""Synthetic validation only. Fixtures are not experimental observations."""

import copy
import hashlib
import math
import unittest
from datetime import datetime, timedelta, timezone

import e1
import e2
import rates
from protocol_gate import b1_checks


def e1_fixture(agent_hits=50, bot_hits=0):
    point = {"threshold": 3, "selection_prevalence": 0.001, "signature_sha256": "f" * 64,
             "calibration_source_url": "https://example.org/synthetic/calibration",
             "heldout_used_for_selection": False, "frozen_utc": "2000-01-01T00:00:00Z"}
    rows = []
    for label, hits in (("agent", agent_hits), ("other_automation", bot_hits)):
        for i in range(100):
            rows.append({"session_id": f"synthetic-{label}-{i}", "pair_id": f"synthetic-task-{i}",
                         "label": label, "score": 3 if i < hits else 0, "signature_sha256": "f" * 64,
                         "captured_utc": "2000-01-02T00:00:00Z",
                         "source_url": "https://example.org/synthetic/observation",
                         "label_source_url": "https://example.org/synthetic/label",
                         "policy_grant_source_url": "https://example.org/synthetic/grant"})
    return rows, point


class RateTests(unittest.TestCase):
    def test_given_base_rate_arithmetic(self):
        self.assertAlmostEqual(rates.precision(0.001, 0.5, 0.01), 0.047664442326024785)
        self.assertAlmostEqual(rates.illustration()["prevalence_for_precision_80"], 2 / 27)

    def test_zero_fp_bound_and_distinct_precision_scenario(self):
        self.assertEqual(rates.fpr_upper_95(0, 100), 0.03)
        self.assertAlmostEqual(rates.precision(0.001, 0.5, 0.03), 0.016409583196586808)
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
        for change in ({"selection_prevalence": 0.5}, {"heldout_used_for_selection": True},
                       {"frozen_utc": "2000-01-03T00:00:00Z"}):
            with self.assertRaises(ValueError):
                e1.evaluate(rows, {**point, **change}, synthetic=True)
        duplicate = copy.deepcopy(rows)
        duplicate[-1]["session_id"] = duplicate[0]["session_id"]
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
        rows.append({"unit_id": unit["unit_id"], "task_id": "synthetic-matched-task",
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


class ProtocolTests(unittest.TestCase):
    def test_old_one_row_archive_or_independence_claim_fails(self):
        rows = [{"source_url": f"https://example.org/dict/body-{i}", "label_source_url": "https://example.org/dse/person"} for i in range(7)]
        bodies = sorted({r["source_url"] for r in rows})
        identities = ["https://example.org/dse/person"]
        result = {"signatures": {"negative_sets": {"B1": {"n": 7}}, "b1_provenance": {
            "independence": "not established; shared author and identity evidence with A", "revision_source_urls": bodies,
            "identity_source_urls": identities, "shared_authors_with_a": ["synthetic-author"], "shared_identity_sources_with_a": identities}},
            "source_strength": [{"claim": "fp_corpus_B1", "value": 7, "revision_source_urls": bodies, "identity_source_urls": identities}]}
        protocol = "B1_N: 7\nB1_INDEPENDENCE: shared_author_identity_with_A; not_independent_human_baseline\nA/B1 share author and identity evidence."
        writeup = "| B1 / ProWiki | 7 (single-source) | not independent. |\nA/B1 share author and identity evidence."
        self.assertTrue(all(b1_checks(protocol, writeup, result, rows).values()))
        self.assertFalse(all(b1_checks(protocol.replace("B1_N: 7", "B1_N: 1"), writeup, result, rows).values()))
        old = copy.deepcopy(result)
        old["signatures"]["negative_sets"]["B1"]["n"] = 1
        self.assertFalse(all(b1_checks(protocol, writeup, old, rows).values()))
        self.assertFalse(all(b1_checks(protocol, writeup.replace("not independent.", "independent."), result, rows).values()))


if __name__ == "__main__":
    unittest.main()
