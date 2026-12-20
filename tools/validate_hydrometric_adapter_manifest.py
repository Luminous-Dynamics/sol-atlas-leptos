#!/usr/bin/env python3
"""Validate provider adapter manifests for global evidence invariants."""
from __future__ import annotations
import json, math, sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/hydrometric-adapter-manifest-v0.1.schema.json"
FIXTURE = ROOT / "schemas/examples/hydrometric-adapter-manifest-synthetic-v0.1.json"
REQUIRED_LINEAGE = {
    "source_uri_or_dataset_id", "provider_id", "source_version", "retrieved_at",
    "raw_payload_sha256", "license_or_access_class", "adapter_version",
}
REQUIRED_TESTS = {
    "raw_payload_preserved", "payload_checksum_verified", "provider_identity_retained",
    "station_identity_stable", "phenomenon_result_time_separated", "original_unit_retained",
    "normalized_unit_verified", "vertical_datum_explicit_or_blocked", "rating_validity_preserved",
    "uncertainty_preserved", "quality_and_censoring_flags_preserved", "unknown_fields_preserved",
    "missing_values_not_zero_filled", "license_and_access_policy_retained",
}
REQUIRED_CARAVAN_TESTS = {
    "raw_observation_preserved_separately_from_processed_value",
    "left_censoring_flag_and_detection_limit_preserved",
    "imputation_method_preserved_and_not_relabelled_as_observed",
    "outlier_flag_preserved_without_silent_deletion",
}
REQUIRED_CARAVAN_MAPPINGS = {
    ("raw_obs", "raw_observation_value"),
    ("obs", "processed_value"),
    ("limit_flag", "quality_flag"),
    ("flag", "censoring_status"),
    ("detection_limit", "detection_limit"),
    ("imputation_method", "imputation_method"),
    ("raw_unit", "original_unit"),
}
REQUIRED_CARAVAN_ZARR_MAPPINGS = {
    ("wqms_id", "station_identity"),
    ("param_name", "processed_value"),
    ("param_name_flag", "quality_flag"),
    ("param_name_flag", "imputation_method"),
    ("param_name_detection_limit", "detection_limit"),
    ("gauge_id", "linked_gauge_identity"),
    ("streamflow", "linked_flow_context"),
    ("merged_LINKNO", "reach_identity"),
    ("hydrobasin_level12", "hydrobasin_identity"),
    ("param_name", "normalized_unit"),
}
REQUIRED_CARAVAN_ZARR_TESTS = {
    "daily_aggregate_loss_is_disclosed",
    "daily_flag_is_not_treated_as_per_sample_flag",
    "outlier_values_included_in_daily_mean_are_disclosed",
    "missing_sample_level_raw_obs_blocks_raw_observation_claim",
    "missing_original_unit_blocks_unverified_unit_conversion",
    "first_non_empty_imputation_method_is_not_treated_as_exact_daily_method",
}
REQUIRED_USGS_MAPPINGS = {
    ("monitoring_location_id", "station_identity"),
    ("time_series_id", "timeseries_identity"),
    ("parameter_code", "observed_property"),
    ("statistic_id", "statistic_definition"),
    ("time", "phenomenon_time"),
    ("value", "original_value"),
    ("unit_of_measure", "original_unit"),
    ("approval_status", "approval_status"),
    ("qualifier", "qualifier_code"),
}
REQUIRED_WQP_RESULT_MAPPINGS = {
    ("MonitoringLocationIdentifier", "station_identity"),
    ("ActivityIdentifier", "activity_identity"),
    ("ResultIdentifier", "result_identity"),
    ("ActivityStartDate", "phenomenon_time"),
    ("CharacteristicName", "observed_property"),
    ("ResultMeasureValue", "raw_observation_value"),
    ("ResultMeasure/MeasureUnitCode", "original_unit"),
    ("ResultDetectionConditionText", "censoring_status"),
    ("DetectionQuantitationLimitTypeName", "detection_limit_type"),
    ("DetectionQuantitationLimitMeasure/MeasureValue", "detection_limit"),
    ("DetectionQuantitationLimitMeasure/MeasureUnitCode", "detection_limit_unit"),
    ("ResultAnalyticalMethod/MethodIdentifier", "analytical_method"),
    ("ResultSampleFractionText", "sample_fraction"),
    ("ResultValueTypeName", "result_value_type"),
}
REQUIRED_WQP_DQL_MAPPINGS = {
    ("ResultIdentifier", "result_identity"),
    ("DetectionQuantitationLimitTypeName", "detection_limit_type"),
    ("DetectionQuantitationLimitMeasure/MeasureValue", "detection_limit"),
    ("DetectionQuantitationLimitMeasure/MeasureUnitCode", "detection_limit_unit"),
    ("DetectionQuantitationLimitCommentText", "detection_limit_comment"),
}
EEA_ENDPOINT_MAPPINGS = {
    ("resultMinimumValue", "aggregate_minimum_value"),
    ("resultMeanValue", "aggregate_mean_value"),
    ("resultMaximumValue", "aggregate_maximum_value"),
    ("resultMedianValue", "aggregate_median_value"),
    ("resultQualityMinimumBelowLOQ", "aggregate_minimum_below_loq_flag"),
    ("resultQualityMeanBelowLOQ", "aggregate_mean_below_loq_flag"),
    ("resultQualityMaximumBelowLOQ", "aggregate_maximum_below_loq_flag"),
    ("resultQualityMedianBelowLOQ", "aggregate_median_below_loq_flag"),
}

def validate(payload: dict) -> list[str]:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = [
        f"schema: {'/'.join(str(p) for p in err.absolute_path)}: {err.message}"
        for err in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(payload)
    ]
    if errors:
        return errors
    adapters = payload["adapters"]
    ids = [item["adapter_id"] for item in adapters]
    if len(ids) != len(set(ids)):
        errors.append("adapters: duplicate adapter_id")
    classes = {item["source_class"] for item in adapters}
    for required_class in {"approved_standard", "operational_broker", "published_dataset", "provider_file_template"}:
        if required_class not in classes:
            errors.append(f"adapters: required source class missing: {required_class}")
    adapter_by_id = {item["adapter_id"]: item for item in adapters}

    def mapping_pairs(item):
        return {
            (mapping["source_property"], mapping["canonical_property"])
            for mapping in item["mappings"]
        }

    def require_mappings(adapter_id, required_pairs):
        item = adapter_by_id.get(adapter_id)
        if item is None:
            errors.append(f"providers: required adapter missing: {adapter_id}")
            return
        actual = mapping_pairs(item)
        for pair in required_pairs:
            if pair not in actual:
                errors.append(f"{adapter_id}: required source mapping missing: {pair}")

    # A broker/provider identity is not a monitoring-station identity.
    whos = adapter_by_id.get("wmo_whos_wis2_discovery")
    if whos is None:
        errors.append("providers: required adapter missing: wmo_whos_wis2_discovery")
    else:
        whos_pairs = mapping_pairs(whos)
        if ("Provider and data source catalogue identifier", "provider_identity") not in whos_pairs:
            errors.append("wmo_whos_wis2_discovery: provider catalogue ID must map to provider_identity")
        if ("Provider and data source catalogue identifier", "station_identity") in whos_pairs:
            errors.append("wmo_whos_wis2_discovery: provider catalogue ID cannot map to station_identity")
        if ("Service endpoint and dataset resource metadata", "service_endpoint") not in whos_pairs:
            errors.append("wmo_whos_wis2_discovery: service endpoint mapping is required")

    # USGS Water Data API v1: continuous time series and daily statistics are
    # distinct temporal products, not interchangeable point observations.
    for adapter_id in ("usgs_waterdata_continuous_v1", "usgs_waterdata_daily_v1"):
        item = adapter_by_id.get(adapter_id)
        if item is None:
            errors.append(f"providers: required adapter missing: {adapter_id}")
            continue
        if "api.waterdata.usgs.gov/ogcapi/v1/" not in item["source_reference"]:
            errors.append(f"{adapter_id}: source must pin the modern USGS Water Data OGC API v1")
        if "waterservices.usgs.gov" in item["source_reference"]:
            errors.append(f"{adapter_id}: retired legacy Water Services endpoint is prohibited")
        usgs_required = set(REQUIRED_USGS_MAPPINGS)
        if adapter_id.endswith("_daily_v1"):
            usgs_required.discard(("value", "original_value"))
            usgs_required.add(("value", "daily_statistic_value"))
        require_mappings(adapter_id, usgs_required)
        profile = item.get("representation_profile", {})
        if adapter_id.endswith("_continuous_v1"):
            if profile.get("temporal_support") != "continuous_time_series":
                errors.append(f"{adapter_id}: continuous observation temporal support is required")
            if profile.get("aggregation_state") != "continuous_observation" or profile.get("lossy") is not False:
                errors.append(f"{adapter_id}: continuous measurements must not be relabelled as daily aggregates")
        else:
            if profile.get("temporal_support") != "daily" or profile.get("aggregation_state") != "daily_statistic":
                errors.append(f"{adapter_id}: daily values must be represented as daily statistics")
            if profile.get("sample_rows_retained") is not False or profile.get("lossy") is not True:
                errors.append(f"{adapter_id}: daily aggregation must be declared lossy")
            value_maps = [m for m in item["mappings"] if m["source_property"] == "value"]
            if not value_maps or not all(m["lossy"] and m["canonical_property"] == "daily_statistic_value" for m in value_maps):
                errors.append(f"{adapter_id}: daily value must be marked as a lossy statistic")
        notes = " ".join(item.get("implementation_notes", [])).lower()
        if "statistic_id" not in notes or "time_series_id" not in notes:
            errors.append(f"{adapter_id}: statistic and time-series vocabulary linkage must be documented")

    # EPA/WQX sample results and one-to-many detection-limit records remain
    # separate so multiple limits and row-level censor conditions are retained.
    require_mappings("epa_wqp_wqx_result_records", REQUIRED_WQP_RESULT_MAPPINGS)
    require_mappings("epa_wqp_result_detection_quantitation_limits", REQUIRED_WQP_DQL_MAPPINGS)
    wqp = adapter_by_id.get("epa_wqp_wqx_result_records")
    if wqp is not None:
        profile = wqp.get("representation_profile", {})
        if profile.get("aggregation_state") != "raw_sample" or profile.get("sample_rows_retained") is not True:
            errors.append("epa_wqp_wqx_result_records: WQX results must remain sample-level")
        notes = " ".join(wqp.get("implementation_notes", [])).lower()
        if "wqx2.2" not in notes or "3.0" not in notes:
            errors.append("epa_wqp_wqx_result_records: WQX 2.2 versus 3.0 source coverage must be documented")
        if "multiple" not in notes or "resultidentifier" not in notes:
            errors.append("epa_wqp_wqx_result_records: one-to-many result detection limits must be documented")
    dql = adapter_by_id.get("epa_wqp_result_detection_quantitation_limits")
    if dql is not None:
        dql_notes = " ".join(dql.get("implementation_notes", [])).lower()
        if "multiple" not in dql_notes or "resultidentifier" not in dql_notes:
            errors.append("epa_wqp_result_detection_quantitation_limits: multiple limit records must retain result linkage")

    # EEA Waterbase sample data and annual aggregates are different evidence
    # products; aggregate endpoint values and below-LOQ flags remain distinct.
    eea_disaggregated = adapter_by_id.get("eea_waterbase_wise6_disaggregated")
    if eea_disaggregated is None:
        errors.append("providers: required adapter missing: eea_waterbase_wise6_disaggregated")
    else:
        pairs = mapping_pairs(eea_disaggregated)
        for pair in {
            ("resultObservedValue", "raw_observation_value"),
            ("resultQualityObservedValueBelowLOQ", "reported_value_below_loq_flag"),
            ("procedureLOQValue", "detection_limit"),
            ("parameterWaterBodyCategory", "water_body_category"),
        }:
            if pair not in pairs:
                errors.append(f"eea_waterbase_wise6_disaggregated: required raw sample mapping missing: {pair}")
        if ("parameterWaterBodyCategory", "water_body_identity") in pairs:
            errors.append("eea_waterbase_wise6_disaggregated: water-body category is not water-body identity")
        profile = eea_disaggregated.get("representation_profile", {})
        if profile.get("aggregation_state") != "raw_sample" or profile.get("sample_rows_retained") is not True or profile.get("lossy") is not False:
            errors.append("eea_waterbase_wise6_disaggregated: raw sample representation is required")
        notes = " ".join(eea_disaggregated.get("implementation_notes", [])).lower()
        if "resultobservedvalue" not in notes and "below loq" not in notes:
            errors.append("eea_waterbase_wise6_disaggregated: below-LOQ blank/value semantics must be documented")

    for adapter_id in ("eea_waterbase_wise6_annual_site_aggregates", "eea_waterbase_wise6_annual_waterbody_aggregates"):
        item = adapter_by_id.get(adapter_id)
        if item is None:
            errors.append(f"providers: required adapter missing: {adapter_id}")
            continue
        pairs = mapping_pairs(item)
        for pair in EEA_ENDPOINT_MAPPINGS:
            if pair not in pairs:
                errors.append(f"{adapter_id}: endpoint value/flag mapping missing: {pair}")
        profile = item.get("representation_profile", {})
        expected_state = "annual_site_statistic" if adapter_id.endswith("_site_aggregates") else "annual_water_body_statistic"
        if profile.get("aggregation_state") != expected_state or profile.get("sample_rows_retained") is not False or profile.get("lossy") is not True:
            errors.append(f"{adapter_id}: annual aggregate must be represented as lossy {expected_state}")
        # Sample SD is not an individual observation uncertainty.
        if ("resultStandardDeviationValue", "within_group_standard_deviation") not in pairs:
            errors.append(f"{adapter_id}: sample standard deviation must be retained distinctly")
        if ("resultStandardDeviationValue", "measurement_uncertainty") in pairs:
            errors.append(f"{adapter_id}: within-group SD cannot be relabelled as gauging uncertainty")

    waterbody = adapter_by_id.get("eea_waterbase_wise6_annual_waterbody_aggregates")
    if waterbody is not None:
        pairs = mapping_pairs(waterbody)
        if ("waterBodyIdentifier + waterBodyIdentifierScheme", "water_body_identity") not in pairs:
            errors.append("eea_waterbase_wise6_annual_waterbody_aggregates: composite water-body identity is required")
        if ("parameterWaterBodyCategory", "water_body_identity") in pairs:
            errors.append("eea_waterbase_wise6_annual_waterbody_aggregates: category code cannot substitute for water-body identity")
        notes = " ".join(waterbody.get("implementation_notes", [])).lower()
        if "two-stage" not in notes or "site-level annual means" not in notes:
            errors.append("eea_waterbase_wise6_annual_waterbody_aggregates: two-stage mean/median method must be explicit")

    for item in adapters:
        name = item["adapter_id"]
        if not REQUIRED_LINEAGE.issubset(set(item["lineage_fields"])):
            errors.append(f"{name}: incomplete source lineage")
        if not REQUIRED_TESTS.issubset(set(item["conformance_tests"])):
            errors.append(f"{name}: incomplete adapter conformance tests")
        mapping_ids = [mapping["mapping_id"] for mapping in item["mappings"]]
        if len(mapping_ids) != len(set(mapping_ids)):
            errors.append(f"{name}: duplicate mapping_id")
        for mapping in item["mappings"]:
            if mapping["lossy"] and not mapping.get("loss_reason"):
                errors.append(f"{name}/{mapping['mapping_id']}: lossy mapping requires a reason")
            if mapping["canonical_property"] in {"station_identity", "rating_version", "vertical_datum"} and mapping["lossy"]:
                errors.append(f"{name}/{mapping['mapping_id']}: critical identity/datum mapping cannot be lossy")
        if name == "caravan_qual_bulk_dataset":
            semantics = item.get("censoring_and_processing")
            if not isinstance(semantics, dict):
                errors.append(f"{name}: censoring_and_processing semantics are required")
            else:
                expected_semantics = {
                    "raw_observation_field": "raw_obs",
                    "processed_observation_field": "obs",
                    "source_flag_field": "limit_flag",
                    "processed_flag_field": "flag",
                    "detection_limit_field": "detection_limit",
                    "imputation_method_field": "imputation_method",
                    "left_censored_flag": "<",
                    "outlier_flag": "*",
                    "ros_min_detects": 5,
                    "ros_min_detect_fraction": 0.5,
                    "substitution_method": "LOD/2",
                    "processed_values_are_raw_observations": False,
                }
                for key, expected in expected_semantics.items():
                    if semantics.get(key) != expected:
                        errors.append(f"{name}: {key} must equal {expected!r}")
            actual_mappings = {
                (mapping["source_property"].split(" ")[0], mapping["canonical_property"])
                for mapping in item["mappings"]
            }
            for required_mapping in REQUIRED_CARAVAN_MAPPINGS:
                if required_mapping not in actual_mappings:
                    errors.append(f"{name}: required censoring/provenance mapping missing: {required_mapping}")
            if not REQUIRED_CARAVAN_TESTS.issubset(set(item["conformance_tests"])):
                errors.append(f"{name}: censoring/imputation conformance tests are incomplete")
        if name == "caravan_qual_zarr_daily":
            aggregation = item.get("aggregation_semantics")
            if not isinstance(aggregation, dict):
                errors.append(f"{name}: aggregation_semantics are required")
            else:
                expected_aggregation = {
                    "temporal_resolution": "daily",
                    "observation_aggregation": "arithmetic_mean_of_non_missing_obs",
                    "flag_priority": ["*", "<", ""],
                    "imputation_method_aggregation": "first_non_empty",
                    "detection_limit_aggregation": "arithmetic_mean_of_non_missing_limits",
                    "source_sample_rows_retained": False,
                    "aggregation_is_lossy": True,
                    "outlier_values_included_in_observation_mean": True,
                }
                for key, expected in expected_aggregation.items():
                    if aggregation.get(key) != expected:
                        errors.append(f"{name}: {key} must equal {expected!r}")
            actual_zarr_mappings = {
                (mapping["source_property"].split(" ")[0], mapping["canonical_property"])
                for mapping in item["mappings"]
            }
            for required_mapping in REQUIRED_CARAVAN_ZARR_MAPPINGS:
                if required_mapping not in actual_zarr_mappings:
                    errors.append(f"{name}: required Zarr mapping missing: {required_mapping}")
            if not REQUIRED_CARAVAN_ZARR_TESTS.issubset(set(item["conformance_tests"])):
                errors.append(f"{name}: daily Zarr loss/flag conformance tests are incomplete")
            limits = set(item.get("representation_limits", []))
            required_limits = {
                "Does not contain the source raw_obs field or individual laboratory sample rows.",
                "Outlier-flagged values remain in the daily observation mean because obs aggregation includes all non-missing obs values.",
                "Original per-sample source units and per-sample method lineage are unavailable in this Zarr representation.",
            }
            if not required_limits.issubset(limits):
                errors.append(f"{name}: critical daily Zarr representation limits are missing")
        if item["raw_payload_preserved"] is not True:
            errors.append(f"{name}: raw payload must be preserved")
        if item["missing_value_policy"] != "block_and_preserve":
            errors.append(f"{name}: missing values must block derivation and be preserved")
    invariants = payload["global_invariants"]
    if not REQUIRED_LINEAGE.issubset(set(invariants["lineage_required"])):
        errors.append("global_invariants: required source lineage is incomplete")
    if not REQUIRED_TESTS.issubset(set(invariants["required_conformance_tests"])):
        errors.append("global_invariants: required conformance tests are incomplete")
    if "No live provider connection" not in payload["claim_ceiling"]:
        errors.append("claim_ceiling: must distinguish design manifest from live integration")
    return errors

def validate_censoring_examples(payload: dict | None = None) -> list[str]:
    """Validate raw, censored, imputed and outlier states as distinct evidence."""
    schema_path = ROOT / "schemas/caravan-qual-censoring-processing-v0.1.schema.json"
    fixture_path = ROOT / "schemas/examples/caravan-qual-censoring-processing-synthetic-v0.1.json"
    try:
        if payload is None:
            payload = json.loads(fixture_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        errors = [
            f"censoring_fixture: {'/'.join(str(p) for p in err.absolute_path)}: {err.message}"
            for err in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(payload)
        ]
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
        return [f"censoring_fixture: {exc}"]
    if errors:
        return errors

    records = payload["records"]
    ids = [record["record_id"] for record in records]
    if len(ids) != len(set(ids)):
        errors.append("censoring_fixture: duplicate record_id")
    by_state = {record["semantic_state"]: record for record in records}
    expected_states = {"detected", "left_censored_ros", "left_censored_lod2", "outlier_flagged"}
    if set(by_state) != expected_states:
        errors.append("censoring_fixture: all four semantic states must be represented")
        return errors

    detected = by_state["detected"]
    if detected["raw_observation_value"] is None or detected["processed_value"] != detected["raw_observation_value"]:
        errors.append("detected: raw and processed values must match for an unmodified detection")
    if detected["source_flag"] != "" or detected["imputation_method"] is not None:
        errors.append("detected: unflagged detections cannot carry a censor or imputation marker")

    for state in ("left_censored_ros", "left_censored_lod2"):
        record = by_state[state]
        if record["source_flag"] != "<" or record["processed_flag"] != "<":
            errors.append(f"{state}: left-censored flags must be retained")
        if record["raw_observation_value"] is not None:
            errors.append(f"{state}: censored value must not be presented as an original detected result")
        if record["detection_limit"] is None or record["imputation_method"] is None:
            errors.append(f"{state}: detection limit and imputation method are required")
        if record["processed_value"] is None:
            errors.append(f"{state}: a synthetic processed value is required for this example")
    lod2 = by_state["left_censored_lod2"]
    if lod2["detection_limit"] is not None and lod2["processed_value"] is not None:
        if not math.isclose(lod2["processed_value"], lod2["detection_limit"] * 0.5, rel_tol=0, abs_tol=1e-12):
            errors.append("left_censored_lod2: processed value must equal one-half of the detection limit")
    ros = by_state["left_censored_ros"]
    if ros["imputation_method"] != "ROS":
        errors.append("left_censored_ros: imputation_method must remain ROS")
    if lod2["imputation_method"] != "LOD/2":
        errors.append("left_censored_lod2: imputation_method must remain LOD/2")

    outlier = by_state["outlier_flagged"]
    if outlier["source_flag"] != "*" or outlier["processed_flag"] != "*":
        errors.append("outlier_flagged: outlier flag must be retained")
    if outlier["raw_observation_value"] is None or outlier["imputation_method"] is not None:
        errors.append("outlier_flagged: retain the source value and do not invent an imputation")
    return errors


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        errors = validate(payload)
        errors.extend(validate_censoring_examples())
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("BLOCKED: " + "; ".join(errors), file=sys.stderr)
        return 1
    print(json.dumps({
        "status": "SYNTHETIC_ADAPTER_DESIGN_ONLY",
        "manifest_id": payload["manifest_id"],
        "adapter_count": len(payload["adapters"]),
        "source_classes": sorted({item["source_class"] for item in payload["adapters"]}),
        "claim_ceiling": payload["claim_ceiling"],
    }, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
