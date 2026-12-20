from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from tools.validate_federated_hydrometric_receipts import validate_bundle, validate_receipt

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "schemas/examples/federated-hydrometric-receipt-bundle-synthetic-v0.1.json"
RECEIPT_SCHEMA = ROOT / "schemas/federated-hydrometric-evaluation-receipt-v0.1.schema.json"
BUNDLE_SCHEMA = ROOT / "schemas/federated-hydrometric-receipt-bundle-v0.1.schema.json"


class FederatedHydrometricReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(FIXTURE.read_text(encoding="utf-8"))
        cls.receipt_schema = json.loads(RECEIPT_SCHEMA.read_text(encoding="utf-8"))
        cls.bundle_schema = json.loads(BUNDLE_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.receipt_schema)
        Draft202012Validator.check_schema(cls.bundle_schema)

    def test_synthetic_bundle_validates(self):
        result = validate_bundle(self.bundle)
        self.assertEqual(result["status"], "SYNTHETIC_COVERAGE_ONLY")
        self.assertTrue(result["coverage_thresholds_met"])

    def test_coverage_thresholds_can_pass_without_claiming_global_proof(self):
        result = validate_bundle(self.bundle)
        self.assertEqual(result["status"], "SYNTHETIC_COVERAGE_ONLY")
        self.assertTrue(result["coverage_thresholds_met"])
        self.assertFalse(result["verified_global_performance_claim_eligible"])
        self.assertTrue(any("synthetic" in reason for reason in result["blocking_reasons"]))
        self.assertTrue(any("cryptographically verifies" in reason for reason in result["blocking_reasons"]))

    def test_receipts_cover_six_continents_seven_climates_and_eight_regimes(self):
        result = validate_bundle(self.bundle)
        self.assertEqual(result["counts"]["continent_count"], 6)
        self.assertEqual(result["counts"]["climate_family_count"], 7)
        self.assertGreaterEqual(result["counts"]["hydrologic_regime_count"], 8)
        self.assertGreaterEqual(result["counts"]["instrument_family_count"], 3)

    def test_priority_region_strata_include_sub_saharan_or_mena(self):
        result = validate_bundle(self.bundle)
        self.assertGreaterEqual(result["counts"]["priority_region_strata_count"], 2)
        self.assertTrue(result["counts"]["african_priority_stratum_present"])


    def test_provider_pseudonyms_require_random_256_bit_generation(self):
        receipt = copy.deepcopy(self.bundle["receipts"][0])
        self.assertEqual(receipt["dataset"]["provider_token_generation"], "random_256_bit")
        receipt["dataset"]["provider_token_generation"] = "sha256_of_agency_name"
        self.assertTrue(validate_receipt(receipt))

    def test_instrument_family_vocabulary_is_controlled(self):
        receipt = copy.deepcopy(self.bundle["receipts"][0])
        receipt["dataset"]["instrument_families"] = ["unknown_sensor_type"]
        self.assertTrue(validate_receipt(receipt))

    def test_bundle_cannot_mix_synthetic_and_empirical_receipts(self):
        payload = copy.deepcopy(self.bundle)
        payload["evidence_class"] = "empirical_federated_local"
        self.assertTrue(any("may not mix synthetic and empirical" in error for error in validate_bundle(payload)))

    def test_bundle_schema_uses_no_remote_reference_resolution(self):
        self.assertNotIn("$ref", json.dumps(self.bundle_schema))

    def test_unique_dataset_fingerprints_are_required(self):
        payload = copy.deepcopy(self.bundle)
        payload["receipts"][1]["dataset"]["manifest_sha256"] = payload["receipts"][0]["dataset"]["manifest_sha256"]
        self.assertTrue(any("duplicate dataset manifest fingerprint" in error for error in validate_bundle(payload)))

    def test_frozen_benchmark_and_method_versions_must_match(self):
        payload = copy.deepcopy(self.bundle)
        payload["receipts"][0]["method"]["commit_sha"] = "f" * 40
        self.assertTrue(any("one frozen method release" in error for error in validate_bundle(payload)))

    def test_global_claim_requires_region_held_out_receipts(self):
        payload = copy.deepcopy(self.bundle)
        payload["receipts"][0]["evaluation"]["holdout_type"] = "chronological"
        result = validate_bundle(payload)
        self.assertFalse(result["coverage_thresholds_met"])
        self.assertFalse(result["verified_global_performance_claim_eligible"])

    def test_missing_local_data_retention_fails_closed(self):
        payload = copy.deepcopy(self.bundle)
        payload["receipts"][0]["dataset"]["raw_data_retained_locally"] = False
        self.assertTrue(validate_bundle(payload))

    def test_site_identifiers_coordinates_and_personal_data_cannot_be_disclosed(self):
        for field in ("station_identifiers_disclosed","precise_coordinates_disclosed","personal_data_included"):
            payload = copy.deepcopy(self.bundle)
            payload["receipts"][0]["dataset"][field] = True
            self.assertTrue(validate_bundle(payload), field)

    def test_metric_tail_order_and_sample_count_are_checked(self):
        payload = copy.deepcopy(self.bundle)
        payload["receipts"][0]["evaluation"]["metrics"][0]["p95_absolute_relative_error_pct"] = 1.0
        self.assertTrue(any("p95 absolute error" in error for error in validate_bundle(payload)))
        payload = copy.deepcopy(self.bundle)
        payload["receipts"][0]["evaluation"]["metrics"][0]["sample_count"] = 999999
        self.assertTrue(any("cannot exceed evaluation_sample_count" in error for error in validate_bundle(payload)))

    def test_receipt_schema_rejects_unknown_sensitive_fields(self):
        receipt = copy.deepcopy(self.bundle["receipts"][0])
        receipt["station_ids"] = ["STATION-EXAMPLE"]
        self.assertTrue(validate_receipt(receipt))


if __name__ == "__main__":
    unittest.main()
