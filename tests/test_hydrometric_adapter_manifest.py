from __future__ import annotations
import copy, json, unittest
from pathlib import Path
from tools.validate_hydrometric_adapter_manifest import validate, validate_censoring_examples

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "schemas/examples/hydrometric-adapter-manifest-synthetic-v0.1.json"

class HydrometricAdapterManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_manifest_validates(self):
        self.assertEqual(validate(self.payload), [])


    def test_waterml_gauging_measurements_and_rating_curve_keep_distinct_meanings(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "ogc_waterml2_part2")
        mappings = {m["mapping_id"]: m["canonical_property"] for m in adapter["mappings"]}
        self.assertEqual(mappings["wm2-gauging-pair"], "gauging_observation")
        self.assertEqual(mappings["wm2-conversion-table"], "rating_conversion")

    def test_sensorthings_phenomenon_time_and_result_time_are_separate(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "ogc_sensorthings_observations")
        mappings = {m["mapping_id"]: m["canonical_property"] for m in adapter["mappings"]}
        self.assertEqual(mappings["sta-result-time"], "phenomenon_time")
        self.assertEqual(mappings["sta-result-time-result"], "result_time")

    def test_whos_provider_identity_is_not_confused_with_station_identity(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "wmo_whos_wis2_discovery")
        mappings = {m["mapping_id"]: m["canonical_property"] for m in adapter["mappings"]}
        self.assertEqual(mappings["whos-provider"], "provider_identity")
        self.assertEqual(mappings["whos-resource-link"], "service_endpoint")

    def test_linked_gauge_identity_is_not_assumed_to_be_river_reach_identity(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "caravan_qual_bulk_dataset")
        mapping = next(m for m in adapter["mappings"] if m["mapping_id"] == "cq-flow-link")
        self.assertEqual(mapping["canonical_property"], "linked_gauge_identity")


    def test_caravan_qual_keeps_raw_and_processed_observations_separate(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "caravan_qual_bulk_dataset")
        mappings = {m["mapping_id"]: (m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
        self.assertEqual(mappings["cq-raw-observation"][1], "raw_observation_value")
        self.assertEqual(mappings["cq-processed-observation"][1], "processed_value")
        self.assertNotEqual(mappings["cq-raw-observation"][1], mappings["cq-processed-observation"][1])
        self.assertFalse(adapter["censoring_and_processing"]["processed_values_are_raw_observations"])

    def test_caravan_qual_censoring_and_imputation_policy_is_explicit(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "caravan_qual_bulk_dataset")
        semantics = adapter["censoring_and_processing"]
        self.assertEqual(semantics["left_censored_flag"], "<")
        self.assertEqual(semantics["outlier_flag"], "*")
        self.assertEqual(semantics["ros_min_detects"], 5)
        self.assertEqual(semantics["ros_min_detect_fraction"], 0.5)
        self.assertEqual(semantics["substitution_method"], "LOD/2")

    def test_caravan_qual_censoring_fixture_covers_four_distinct_states(self):
        self.assertEqual(validate_censoring_examples(), [])

    def test_caravan_qual_processed_obs_cannot_be_relabelled_as_raw(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "caravan_qual_bulk_dataset")
        mapping = next(m for m in adapter["mappings"] if m["mapping_id"] == "cq-processed-observation")
        mapping["canonical_property"] = "raw_observation_value"
        self.assertTrue(any("required censoring/provenance mapping missing" in e for e in validate(payload)))

    def test_missing_caravan_qual_imputation_lineage_fails(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "caravan_qual_bulk_dataset")
        adapter["mappings"] = [m for m in adapter["mappings"] if m["mapping_id"] != "cq-imputation-method"]
        self.assertTrue(any("required censoring/provenance mapping missing" in e for e in validate(payload)))


    def test_caravan_qual_csv_and_zarr_are_separate_representations(self):
        ids = {a["adapter_id"] for a in self.payload["adapters"]}
        self.assertIn("caravan_qual_bulk_dataset", ids)
        self.assertIn("caravan_qual_zarr_daily", ids)

    def test_caravan_qual_zarr_daily_loss_is_explicit(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "caravan_qual_zarr_daily")
        aggregation = adapter["aggregation_semantics"]
        self.assertTrue(aggregation["aggregation_is_lossy"])
        self.assertFalse(aggregation["source_sample_rows_retained"])
        self.assertTrue(aggregation["outlier_values_included_in_observation_mean"])
        self.assertIn("daily quality flag", " ".join(adapter["representation_limits"]).lower())

    def test_caravan_qual_zarr_does_not_claim_raw_sample_values(self):
        adapter = next(a for a in self.payload["adapters"] if a["adapter_id"] == "caravan_qual_zarr_daily")
        mapped = {(m["source_property"].split(" ")[0],m["canonical_property"]) for m in adapter["mappings"]}
        self.assertNotIn(("raw_obs","raw_observation_value"), mapped)
        self.assertIn(("param_name","processed_value"), mapped)
        self.assertIn("missing_original_unit_blocks_unverified_unit_conversion", adapter["conformance_tests"])

    def test_caravan_qual_zarr_outlier_aggregation_semantics_are_fail_closed(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "caravan_qual_zarr_daily")
        adapter["aggregation_semantics"]["outlier_values_included_in_observation_mean"] = False
        self.assertTrue(any("outlier_values_included_in_observation_mean" in e for e in validate(payload)))

    def test_caravan_qual_zarr_cannot_hide_daily_aggregation_loss(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "caravan_qual_zarr_daily")
        adapter["representation_limits"].remove("Does not contain the source raw_obs field or individual laboratory sample rows.")
        self.assertTrue(any("critical daily Zarr representation limits" in e for e in validate(payload)))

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
