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


    def adapter(self, adapter_id):
        return next(a for a in self.payload["adapters"] if a["adapter_id"] == adapter_id)

    def test_usgs_continuous_and_daily_are_separate_v1_products(self):
        continuous = self.adapter("usgs_waterdata_continuous_v1")
        daily = self.adapter("usgs_waterdata_daily_v1")
        self.assertIn("api.waterdata.usgs.gov/ogcapi/v1/", continuous["source_reference"])
        self.assertIn("api.waterdata.usgs.gov/ogcapi/v1/", daily["source_reference"])
        self.assertNotIn("waterservices.usgs.gov", continuous["source_reference"])
        self.assertNotIn("waterservices.usgs.gov", daily["source_reference"])
        self.assertEqual(continuous["representation_profile"]["temporal_support"], "continuous_time_series")
        self.assertEqual(daily["representation_profile"]["aggregation_state"], "daily_statistic")
        self.assertTrue(daily["representation_profile"]["lossy"])
        daily_pairs = {(m["source_property"], m["canonical_property"]) for m in daily["mappings"]}
        self.assertIn(("value", "daily_statistic_value"), daily_pairs)
        self.assertNotIn(("value", "original_value"), daily_pairs)

    def test_usgs_time_series_and_statistic_vocabulary_are_retained(self):
        for adapter_id in ("usgs_waterdata_continuous_v1", "usgs_waterdata_daily_v1"):
            adapter = self.adapter(adapter_id)
            pairs = {(m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
            self.assertIn(("time_series_id", "timeseries_identity"), pairs)
            self.assertIn(("statistic_id", "statistic_definition"), pairs)
            self.assertIn(("approval_status", "approval_status"), pairs)
            self.assertIn(("qualifier", "qualifier_code"), pairs)

    def test_wqp_result_censoring_fields_and_units_are_row_level(self):
        adapter = self.adapter("epa_wqp_wqx_result_records")
        pairs = {(m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
        self.assertIn(("ResultMeasureValue", "raw_observation_value"), pairs)
        self.assertIn(("ResultDetectionConditionText", "censoring_status"), pairs)
        self.assertIn(("DetectionQuantitationLimitTypeName", "detection_limit_type"), pairs)
        self.assertIn(("DetectionQuantitationLimitMeasure/MeasureValue", "detection_limit"), pairs)
        self.assertIn(("DetectionQuantitationLimitMeasure/MeasureUnitCode", "detection_limit_unit"), pairs)

    def test_wqp_detection_limit_collection_uses_only_documented_attributes(self):
        adapter = self.adapter("epa_wqp_result_detection_quantitation_limits")
        sources = {m["source_property"] for m in adapter["mappings"]}
        self.assertIn("ResultIdentifier", sources)
        self.assertIn("DetectionQuantitationLimitTypeName", sources)
        self.assertIn("DetectionQuantitationLimitMeasure/MeasureValue", sources)
        self.assertIn("DetectionQuantitationLimitMeasure/MeasureUnitCode", sources)
        self.assertIn("DetectionQuantitationLimitCommentText", sources)
        self.assertNotIn("DetectionQuantitationLimitIdentifier", sources)
        mapping_ids = [m["mapping_id"] for m in adapter["mappings"]]
        self.assertEqual(len(mapping_ids), len(set(mapping_ids)))

    def test_wqp_multiple_detection_limits_remain_separate_linked_records(self):
        results = self.adapter("epa_wqp_wqx_result_records")
        limits = self.adapter("epa_wqp_result_detection_quantitation_limits")
        result_pairs = {(m["source_property"], m["canonical_property"]) for m in results["mappings"]}
        limit_pairs = {(m["source_property"], m["canonical_property"]) for m in limits["mappings"]}
        self.assertIn(("ResultIdentifier", "result_identity"), result_pairs)
        self.assertIn(("ResultIdentifier", "result_identity"), limit_pairs)
        self.assertIn("multiple detection", " ".join(limits["implementation_notes"]).lower())

    def test_eea_disaggregated_below_loq_is_not_imputed_at_ingestion(self):
        adapter = self.adapter("eea_waterbase_wise6_disaggregated")
        pairs = {(m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
        self.assertIn(("resultObservedValue", "raw_observation_value"), pairs)
        self.assertIn(("resultQualityObservedValueBelowLOQ", "reported_value_below_loq_flag"), pairs)
        self.assertIn(("procedureLOQValue", "detection_limit"), pairs)
        self.assertEqual(adapter["representation_profile"]["aggregation_state"], "raw_sample")
        self.assertFalse(adapter["representation_profile"]["lossy"])

    def test_eea_water_body_category_is_not_a_water_body_identifier(self):
        for adapter_id in ("eea_waterbase_wise6_disaggregated", "eea_waterbase_wise6_annual_site_aggregates", "eea_waterbase_wise6_annual_waterbody_aggregates"):
            adapter = self.adapter(adapter_id)
            pairs = {(m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
            self.assertIn(("parameterWaterBodyCategory", "water_body_category"), pairs)
            self.assertNotIn(("parameterWaterBodyCategory", "water_body_identity"), pairs)

    def test_eea_annual_site_statistics_keep_four_values_and_four_flags(self):
        adapter = self.adapter("eea_waterbase_wise6_annual_site_aggregates")
        pairs = {(m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
        for pair in {
            ("resultMinimumValue", "aggregate_minimum_value"),
            ("resultMeanValue", "aggregate_mean_value"),
            ("resultMaximumValue", "aggregate_maximum_value"),
            ("resultMedianValue", "aggregate_median_value"),
            ("resultQualityMinimumBelowLOQ", "aggregate_minimum_below_loq_flag"),
            ("resultQualityMeanBelowLOQ", "aggregate_mean_below_loq_flag"),
            ("resultQualityMaximumBelowLOQ", "aggregate_maximum_below_loq_flag"),
            ("resultQualityMedianBelowLOQ", "aggregate_median_below_loq_flag"),
        }:
            self.assertIn(pair, pairs)
        self.assertIn(("resultStandardDeviationValue", "within_group_standard_deviation"), pairs)
        self.assertTrue(adapter["representation_profile"]["lossy"])

    def test_eea_waterbody_identity_and_two_stage_aggregation_are_explicit(self):
        adapter = self.adapter("eea_waterbase_wise6_annual_waterbody_aggregates")
        pairs = {(m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
        self.assertIn(("waterBodyIdentifier + waterBodyIdentifierScheme", "water_body_identity"), pairs)
        self.assertIn(("parameterWaterBodyCategory", "water_body_category"), pairs)
        notes = " ".join(adapter["implementation_notes"]).lower()
        self.assertIn("two-stage", notes)
        self.assertIn("site-level annual means", notes)
        self.assertEqual(adapter["representation_profile"]["aggregation_state"], "annual_water_body_statistic")

    def test_provider_validator_rejects_missing_eea_statistic_flag(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "eea_waterbase_wise6_annual_site_aggregates")
        adapter["mappings"] = [m for m in adapter["mappings"] if m["mapping_id"] != "eea-site-mean-flag"]
        self.assertTrue(any("aggregate_mean_below_loq_flag" in error for error in validate(payload)))

    def test_provider_validator_rejects_legacy_usgs_endpoint(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "usgs_waterdata_continuous_v1")
        adapter["source_reference"] = "https://waterservices.usgs.gov/nwis/iv/"
        self.assertTrue(any("modern USGS Water Data OGC API v1" in error for error in validate(payload)))

    def test_provider_validator_rejects_wqp_loss_of_censor_unit(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "epa_wqp_wqx_result_records")
        adapter["mappings"] = [m for m in adapter["mappings"] if m["mapping_id"] != "wqp-limit-unit"]
        self.assertTrue(any("detection_limit_unit" in error for error in validate(payload)))


    def test_whos_provider_catalogue_identity_is_not_station_identity(self):
        adapter = self.adapter("wmo_whos_wis2_discovery")
        pairs = {(m["source_property"], m["canonical_property"]) for m in adapter["mappings"]}
        self.assertIn(("Provider and data source catalogue identifier", "provider_identity"), pairs)
        self.assertIn(("Service endpoint and dataset resource metadata", "service_endpoint"), pairs)
        self.assertNotIn(("Provider and data source catalogue identifier", "station_identity"), pairs)

    def test_whos_identity_conflation_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        adapter = next(a for a in payload["adapters"] if a["adapter_id"] == "wmo_whos_wis2_discovery")
        mapping = next(m for m in adapter["mappings"] if m["mapping_id"] == "whos-provider")
        mapping["canonical_property"] = "station_identity"
        self.assertTrue(any("cannot map to station_identity" in e for e in validate(payload)))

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
