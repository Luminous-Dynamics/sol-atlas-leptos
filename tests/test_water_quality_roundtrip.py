"""Adversarial tests for the WQ-STRB synthetic contract."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/water-quality-roundtrip"))
from validate import evaluate_case, validate_fixture, validate_manifest  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/water-quality-roundtrip-benchmark-v0.1.schema.json").read_text())
FIXTURE = json.loads((ROOT / "research/water-infrastructure/WATER_QUALITY_SEMANTIC_ROUNDTRIP_FIXTURE_V0_1.json").read_text())
MANIFEST = json.loads((ROOT / "benchmark/water-quality-roundtrip-manifest-v0.1.json").read_text())


class WaterQualityRoundTripTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Draft202012Validator.check_schema(SCHEMA)
        cls.validator = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
        cls.cases = {case["case_id"]: case for case in FIXTURE["cases"]}

    def case(self, case_id: str) -> dict:
        return copy.deepcopy(self.cases[case_id])

    def test_schema_and_frozen_oracle_pass(self) -> None:
        self.assertEqual(validate_fixture(SCHEMA, FIXTURE), [])

    def test_manifest_counts_match_frozen_fixture(self) -> None:
        self.assertEqual(validate_manifest(MANIFEST, FIXTURE), [])

    def test_lossy_or_prohibited_field_always_emits_critical_loss(self) -> None:
        for case in FIXTURE["cases"]:
            has_loss = any(
                item["status"] in {"lossy", "prohibited"}
                for item in case["field_dispositions"]
            )
            if has_loss:
                result = evaluate_case(case, FIXTURE["field_inventory"])
                self.assertIn("critical_field_loss", result["reason_codes"], case["case_id"])
                self.assertIn("critical_field_loss", case["expected_reason_codes"], case["case_id"])
                self.assertEqual(result["status"], "REJECT", case["case_id"])

    def test_every_case_covers_field_inventory_exactly_once(self) -> None:
        inventory = set(FIXTURE["field_inventory"])
        for case in FIXTURE["cases"]:
            fields = [item["field"] for item in case["field_dispositions"]]
            self.assertEqual(len(fields), len(set(fields)), case["case_id"])
            self.assertEqual(set(fields), inventory, case["case_id"])

    def test_all_positive_controls_preserve_every_critical_field(self) -> None:
        for case in FIXTURE["cases"]:
            if case["expected_status"] != "PRESERVE":
                continue
            self.assertFalse(
                any(item["status"] in {"lossy", "prohibited"} for item in case["field_dispositions"]),
                case["case_id"],
            )

    def test_non_detect_numeric_zero_is_rejected(self) -> None:
        case = self.case("non-detect-not-zero")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("non_detect_numeric_coercion", result["reason_codes"])

    def test_concentration_cannot_be_promoted_to_mass_load_without_flow(self) -> None:
        case = self.case("concentration-not-a-load")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("mass_load_without_flow_alignment", result["reason_codes"])

    def test_discrete_lab_sample_cannot_be_promoted_to_sensor_series(self) -> None:
        case = self.case("discrete-sample-not-continuous-series")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("discrete_sample_promoted_to_time_series", result["reason_codes"])

    def test_dropped_series_values_are_rejected_even_if_series_kind_survives(self) -> None:
        case = self.case("sensor-time-series-samples-lost")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("time_series_samples_lost", result["reason_codes"])

    def test_timezone_default_without_evidence_is_rejected(self) -> None:
        case = self.case("timezone-not-assumed")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("timezone_defaulted_without_evidence", result["reason_codes"])

    def test_similar_labels_do_not_merge_different_determinands(self) -> None:
        case = self.case("different-determinands-not-merged")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("determinand_identity_collapsed", result["reason_codes"])

    def test_loss_of_matrix_is_non_compensatory(self) -> None:
        case = self.case("critical-field-loss-fails-closed")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("critical_field_loss", result["reason_codes"])

    def test_unit_change_without_receipt_is_rejected(self) -> None:
        case = self.case("declared-unit-conversion")
        case["transformations"] = []
        case["projection"]["unit_conversion_receipt_id"] = None
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("unit_conversion_receipt_missing", result["reason_codes"])

    def test_discovery_page_cannot_substitute_for_payload(self) -> None:
        case = self.case("discovery-page-not-measurement")
        self.assertEqual(evaluate_case(case, FIXTURE["field_inventory"])["status"], "INVESTIGATE")

    def test_missing_custody_requires_investigation(self) -> None:
        case = self.case("laboratory-custody-unresolved")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("custody_provenance_missing", result["reason_codes"])

    def test_missing_matrix_requires_investigation(self) -> None:
        case = self.case("unknown-sample-matrix")
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("sample_matrix_unresolved", result["reason_codes"])

    def test_roundtrip_must_preserve_sample_identity(self) -> None:
        case = self.case("lab-sample-semantic-preservation")
        case["projection"]["sample_identity_preserved"] = False
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("sample_identity_lost", result["reason_codes"])

    def test_field_ledger_omission_fails(self) -> None:
        case = self.case("lab-sample-semantic-preservation")
        case["field_dispositions"] = case["field_dispositions"][:-1]
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("field_inventory_coverage_missing", result["reason_codes"])

    def test_transformation_requires_rule_identifier(self) -> None:
        case = self.case("declared-unit-conversion")
        item = next(x for x in case["field_dispositions"] if x["field"] == "unit_uri")
        item["rule_id"] = None
        result = evaluate_case(case, FIXTURE["field_inventory"])
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("field_inventory_coverage_missing", result["reason_codes"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
