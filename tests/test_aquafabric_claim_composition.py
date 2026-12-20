"""Adversarial tests for non-compensatory AquaFabric claim-ceiling composition."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/aquafabric-claim-composition"))
from validate import evaluate, validate_benchmark  # noqa: E402

SCHEMA_PATH = ROOT / "schemas/aquafabric-claim-ceiling-composition-v0.1.schema.json"
FIXTURE_PATH = ROOT / "research/water-infrastructure/AQUAFABRIC_CLAIM_CEILING_COMPOSITION_FIXTURE_V0_1.json"

class ClaimCeilingCompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        cls.cases = {item["case_id"]: item for item in cls.fixture["cases"]}

    def case(self, case_id: str) -> dict:
        return copy.deepcopy(self.cases[case_id])

    def test_schema_and_all_frozen_gate_vectors_match(self) -> None:
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(validate_benchmark(self.schema, self.fixture), [])

    def test_exactly_three_upstream_owners_are_pinned(self) -> None:
        ids = [item["artifact_id"] for item in self.fixture["upstream_artifacts"]]
        self.assertEqual(set(ids), {"hsacb", "xswc", "aiob"})
        self.assertEqual(len(ids), len(set(ids)))
        for bundle in self.fixture["upstream_artifacts"]:
            self.assertEqual(len(bundle["commit_sha"]), 40)
            self.assertTrue(all(len(item["blob_sha"]) == 40 for item in bundle["files"]))

    def test_synthetic_method_test_never_establishes_a_field_claim(self) -> None:
        result = evaluate(self.case("method-test-only-baseline"))
        self.assertEqual(result["disposition"], "METHOD_TEST_ONLY")
        self.assertEqual(result["claim_status"], "METHOD_BEHAVIOR_TESTED")
        self.assertEqual(result["gate_vector"]["physical_accounting"], "SYNTHETIC_ONLY")
        self.assertNotEqual(result["claim_status"], "ELIGIBLE_NOT_ESTABLISHED")

    def test_source_rejection_cannot_be_rescued_by_downstream_success(self) -> None:
        result = evaluate(self.case("rejected-source-cannot-be-rescued"))
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("source_rejected", result["reason_codes"])

    def test_source_investigation_downgrades_strong_downstream_claim(self) -> None:
        result = evaluate(self.case("investigating-source-cannot-promote"))
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("source_requires_investigation", result["reason_codes"])

    def test_synthetic_water_balance_cannot_support_observed_or_causal_claim(self) -> None:
        result = evaluate(self.case("synthetic-physical-result-cannot-promote-to-causal"))
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("physical_evidence_synthetic", result["reason_codes"])

    def test_unknown_rights_are_not_a_pass(self) -> None:
        result = evaluate(self.case("unknown-rights-block-observed-outcome"))
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("rights_unknown", result["reason_codes"])

    def test_failed_guardrail_is_non_compensatory(self) -> None:
        result = evaluate(self.case("failed-quality-guardrail-blocks-causal"))
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("guardrail_failed", result["reason_codes"])

    def test_unknown_guardrail_requires_investigation(self) -> None:
        result = evaluate(self.case("unknown-guardrail-requires-investigation"))
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("guardrail_unknown", result["reason_codes"])

    def test_low_tier_effect_estimate_is_blocked(self) -> None:
        result = evaluate(self.case("e1-effect-estimate-is-invalid"))
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("effect_estimate_not_permitted_at_tier", result["reason_codes"])

    def test_causal_claim_requires_preregistration_and_counterfactual(self) -> None:
        result = evaluate(self.case("missing-preregistration-blocks-causal"))
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("preregistration_missing", result["reason_codes"])
        self.assertIn("counterfactual_missing", result["reason_codes"])

    def test_modelled_projection_is_not_an_observed_outcome(self) -> None:
        result = evaluate(self.case("modelled-evidence-cannot-be-observed-outcome"))
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("physical_evidence_class_mismatch", result["reason_codes"])
        self.assertIn("outcome_evidence_class_mismatch", result["reason_codes"])

    def test_fully_qualified_causal_case_is_only_eligible_for_review(self) -> None:
        result = evaluate(self.case("causal-effect-eligible-for-review"))
        self.assertEqual(result["disposition"], "ELIGIBLE_FOR_INDEPENDENT_REVIEW")
        self.assertEqual(result["claim_status"], "ELIGIBLE_NOT_ESTABLISHED")
        self.assertNotEqual(result["claim_status"], "CLAIM_ESTABLISHED")

    def test_weakening_rights_cannot_improve_a_claim_ceiling(self) -> None:
        case = self.case("causal-effect-eligible-for-review")
        before = evaluate(case)
        case["source_stage"]["rights_status"] = "unknown"
        after = evaluate(case)
        self.assertEqual(before["disposition"], "ELIGIBLE_FOR_INDEPENDENT_REVIEW")
        self.assertEqual(after["disposition"], "INVESTIGATE")

    def test_downgrading_physical_evidence_cannot_preserve_causal_eligibility(self) -> None:
        case = self.case("causal-effect-eligible-for-review")
        case["physical_stage"]["result_status"] = "PASS_SYNTHETIC_COMPOSITION_ONLY"
        case["physical_stage"]["evidence_class"] = "synthetic"
        case["physical_stage"]["claim_ceiling"] = "SYNTHETIC_COMPOSITION_ONLY"
        result = evaluate(case)
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("physical_evidence_synthetic", result["reason_codes"])

    def test_downgrading_outcome_tier_cannot_preserve_causal_eligibility(self) -> None:
        case = self.case("causal-effect-eligible-for-review")
        case["outcome_stage"]["evidence_tier"] = "E1"
        case["outcome_stage"]["evidence_class"] = "synthetic"
        result = evaluate(case)
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertIn("outcome_evidence_tier_insufficient", result["reason_codes"])
        self.assertIn("effect_estimate_not_permitted_at_tier", result["reason_codes"])

    def test_artifact_id_substitution_is_rejected_by_schema(self) -> None:
        mutated = copy.deepcopy(self.fixture)
        mutated["cases"][0]["source_stage"]["artifact_id"] = "xswc"
        validator = Draft202012Validator(self.schema, format_checker=FormatChecker())
        self.assertTrue(list(validator.iter_errors(mutated)))

    def test_unknown_fields_are_rejected(self) -> None:
        mutated = copy.deepcopy(self.fixture)
        mutated["cases"][0]["source_stage"]["water_is_unlimited"] = True
        validator = Draft202012Validator(self.schema, format_checker=FormatChecker())
        self.assertTrue(list(validator.iter_errors(mutated)))

    def test_no_single_aggregate_score_is_emitted(self) -> None:
        result = evaluate(self.case("causal-effect-eligible-for-review"))
        self.assertEqual(
            set(result["gate_vector"]),
            {
                "source_applicability",
                "rights_and_purpose",
                "measurement",
                "physical_accounting",
                "outcome_identification",
            },
        )
        self.assertFalse(any("score" in key.lower() for key in result))

if __name__ == "__main__":
    unittest.main(verbosity=2)
