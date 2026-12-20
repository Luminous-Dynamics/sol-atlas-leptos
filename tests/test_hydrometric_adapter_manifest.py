from __future__ import annotations
import copy, json, unittest
from pathlib import Path
from tools.validate_hydrometric_adapter_manifest import validate

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "schemas/examples/hydrometric-adapter-manifest-synthetic-v0.1.json"

class HydrometricAdapterManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_manifest_validates(self):
        self.assertEqual(validate(self.payload), [])

    def test_provider_types_cover_standards_brokers_datasets_and_files(self):
        classes = {item["source_class"] for item in self.payload["adapters"]}
        self.assertTrue({"approved_standard","operational_broker","published_dataset","provider_file_template"}.issubset(classes))

    def test_all_adapters_preserve_raw_payloads(self):
        self.assertTrue(all(item["raw_payload_preserved"] for item in self.payload["adapters"]))

    def test_all_adapters_require_provenance_and_quality_conformance(self):
        self.assertTrue(all("raw_payload_sha256" in item["lineage_fields"] for item in self.payload["adapters"]))
        self.assertTrue(all("uncertainty_preserved" in item["conformance_tests"] for item in self.payload["adapters"]))

    def test_duplicate_adapter_id_fails(self):
        payload = copy.deepcopy(self.payload)
        payload["adapters"][1]["adapter_id"] = payload["adapters"][0]["adapter_id"]
        self.assertTrue(any("duplicate adapter_id" in error for error in validate(payload)))

    def test_lossy_mapping_requires_reason(self):
        payload = copy.deepcopy(self.payload)
        mapping = payload["adapters"][0]["mappings"][0]
        mapping["lossy"] = True
        self.assertTrue(any("lossy mapping requires a reason" in error for error in validate(payload)))

    def test_critical_identity_and_datum_mappings_cannot_be_lossy(self):
        payload = copy.deepcopy(self.payload)
        mapping = payload["adapters"][1]["mappings"][0]
        mapping["canonical_property"] = "station_identity"
        mapping["lossy"] = True
        mapping["loss_reason"] = "intentionally dropped"
        self.assertTrue(any("critical identity/datum mapping cannot be lossy" in error for error in validate(payload)))

    def test_missing_lineage_fields_fail(self):
        payload = copy.deepcopy(self.payload)
        payload["adapters"][0]["lineage_fields"].remove("raw_payload_sha256")
        self.assertTrue(validate(payload))

    def test_missing_datum_test_fails(self):
        payload = copy.deepcopy(self.payload)
        payload["adapters"][0]["conformance_tests"].remove("vertical_datum_explicit_or_blocked")
        self.assertTrue(validate(payload))

    def test_zero_imputation_is_not_an_allowed_policy(self):
        payload = copy.deepcopy(self.payload)
        payload["adapters"][0]["missing_value_policy"] = "fill_zero"
        self.assertTrue(validate(payload))

if __name__ == "__main__":
    unittest.main()
