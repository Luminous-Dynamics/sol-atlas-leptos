"""Adversarial tests for context-conditioned benchmark envelope comparability."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-context-conditioned-benchmarks"))
from validate import evaluate_envelope, validate_fixture  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-context-conditioned-benchmark-v0.1.schema.json").read_text())
FIXTURE = json.loads((ROOT / "research/water-infrastructure/WQ_CONTEXT_CONDITIONED_BENCHMARK_FIXTURE_V0_1.json").read_text())


class ContextConditionedBenchmarkTests(unittest.TestCase):
    def case(self, envelope_id: str) -> dict:
        return next(item for item in FIXTURE["envelopes"] if item["envelope_id"] == envelope_id)

    def test_frozen_five_envelope_corpus_passes(self) -> None:
        self.assertEqual(len(FIXTURE["envelopes"]), 5)
        self.assertEqual(validate_fixture(SCHEMA, FIXTURE), [])

    def test_matched_stratum_and_split_are_comparable(self) -> None:
        result = evaluate_envelope(self.case("comparable-context-conditioned-envelope"))
        self.assertEqual(result["status"], "COMPARABLE")
        self.assertEqual(result["reason_codes"], [])

    def test_matrix_mismatch_blocks_anchor_comparison(self) -> None:
        result = evaluate_envelope(self.case("matrix-mismatch-cannot-share-envelope"))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("anchor_stratum_mismatch", result["reason_codes"])

    def test_holdout_leakage_blocks_envelope(self) -> None:
        result = evaluate_envelope(self.case("candidate-heldout-leakage-is-blocked"))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("evaluation_partition_leakage", result["reason_codes"])

    def test_upper_anchor_not_estimable_is_investigate(self) -> None:
        result = evaluate_envelope(self.case("upper-anchor-not-estimable-is-investigate"))
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("upper_benchmark_not_estimable", result["reason_codes"])

    def test_censoring_mismatch_blocks_non_detect_comparison(self) -> None:
        result = evaluate_envelope(self.case("nondetect-censoring-mismatch-is-blocked"))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("anchor_stratum_mismatch", result["reason_codes"])

    def test_metric_direction_mismatch_blocks_comparison(self) -> None:
        envelope = copy.deepcopy(self.case("comparable-context-conditioned-envelope"))
        envelope["candidate"]["score"]["direction"] = "HIGHER_IS_BETTER"
        result = evaluate_envelope(envelope)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("metric_definition_mismatch", result["reason_codes"])

    def test_lower_and_upper_anchor_order_must_match_score_direction(self) -> None:
        envelope = copy.deepcopy(self.case("comparable-context-conditioned-envelope"))
        envelope["lower_skill_anchor"]["score"]["value"] = 0.1
        result = evaluate_envelope(envelope)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("benchmark_direction_inconsistent", result["reason_codes"])

    def test_split_digest_mismatch_blocks_comparison(self) -> None:
        envelope = copy.deepcopy(self.case("comparable-context-conditioned-envelope"))
        envelope["upper_skill_anchor"]["partition_sha256"] = "f" * 64
        result = evaluate_envelope(envelope)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("anchor_partition_mismatch", result["reason_codes"])

    def test_unknown_context_remains_investigate(self) -> None:
        envelope = copy.deepcopy(self.case("comparable-context-conditioned-envelope"))
        envelope["stratum"]["observation_density_class"] = "UNKNOWN"
        result = evaluate_envelope(envelope)
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("stratum_context_unknown", result["reason_codes"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
