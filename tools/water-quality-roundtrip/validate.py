#!/usr/bin/env python3
"""Benchmark-only validator for WQ-STRB; not a production observation service."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

HARD_REASONS = {
    "non_detect_numeric_coercion",
    "mass_load_without_flow_alignment",
    "discrete_sample_promoted_to_time_series",
    "timezone_defaulted_without_evidence",
    "determinand_identity_collapsed",
    "critical_field_loss",
    "result_qualifier_lost",
    "sample_identity_lost",
    "time_role_collapsed",
    "unit_conversion_receipt_missing",
    "time_series_samples_lost",
    "field_inventory_coverage_missing",
}

NON_DETECT_QUALIFIERS = {"non_detect", "below_detection", "below_quantification"}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def evaluate_case(case: dict[str, Any], inventory: list[str]) -> dict[str, Any]:
    record = case["record"]
    projection = case["projection"]
    request = case["claim_request"]
    provenance = record["provenance"]
    reasons: set[str] = set()

    # Every case must disposition each inventory field exactly once.
    ledger = case["field_dispositions"]
    ledger_fields = [item["field"] for item in ledger]
    if len(ledger_fields) != len(set(ledger_fields)) or set(ledger_fields) != set(inventory):
        reasons.add("field_inventory_coverage_missing")

    for item in ledger:
        if item["field"] not in inventory:
            reasons.add("field_inventory_coverage_missing")
        if item["status"] in {"lossy", "prohibited"}:
            reasons.add("critical_field_loss")
        if item["status"] == "transformed_with_rule" and not item["rule_id"]:
            reasons.add("field_inventory_coverage_missing")

    if record["result_qualifier"] in NON_DETECT_QUALIFIERS and record["result_value"] is not None:
        reasons.add("non_detect_numeric_coercion")
    if projection["result_qualifier"] != record["result_qualifier"]:
        reasons.add("result_qualifier_lost")

    if request["quantity"] == "pollutant_mass_load":
        if not projection["mass_load_method_declared"] or not projection["flow_alignment_receipt_id"]:
            reasons.add("mass_load_without_flow_alignment")

    if (
        record["observation_kind"] in {"discrete_lab_sample", "field_sample"}
        and projection["observation_kind"] == "sensor_time_series"
    ):
        reasons.add("discrete_sample_promoted_to_time_series")
    if (
        request["quantity"] == "water_quality_time_series"
        and record["observation_kind"] != "sensor_time_series"
    ):
        reasons.add("discrete_sample_promoted_to_time_series")

    if record["time_zone_evidence"] in {"missing", "assumed"}:
        reasons.add("timezone_defaulted_without_evidence")
    if not projection["time_roles_preserved"]:
        reasons.add("time_role_collapsed")
    elif (
        projection["phenomenon_time"] != record["phenomenon_time"]
        or projection["result_time"] != record["result_time"]
    ):
        reasons.add("time_role_collapsed")

    if record["determinand_uri"] is None:
        reasons.add("determinand_identity_missing")
    elif projection["determinand_uri"] != record["determinand_uri"]:
        reasons.add("determinand_identity_collapsed")

    if record["matrix_uri"] is None or projection["matrix_uri"] is None:
        reasons.add("sample_matrix_unresolved")
    elif projection["matrix_uri"] != record["matrix_uri"]:
        reasons.add("critical_field_loss")
    if record["fraction_uri"] is None or projection["fraction_uri"] is None:
        reasons.add("sample_matrix_unresolved")
    elif projection["fraction_uri"] != record["fraction_uri"]:
        reasons.add("critical_field_loss")

    if record["method_uri"] is None:
        reasons.add("method_identity_missing")
    if record["unit_uri"] is None or projection["unit_uri"] is None:
        reasons.add("unit_identity_missing")

    if record["sampling_feature_id"] is None:
        reasons.add("sampling_feature_identity_missing")
    if not projection["sample_identity_preserved"]:
        reasons.add("sample_identity_lost")

    if (
        record["observation_kind"] == "discrete_lab_sample"
        and not provenance["chain_of_custody_id"]
    ):
        reasons.add("custody_provenance_missing")

    if provenance["rights_status"] in {"unknown", "not_assessed"}:
        reasons.add("rights_unresolved")

    if provenance["data_origin_kind"] in {"discovery_page", "metadata_catalog"}:
        if request["quantity"] != "sample_metadata_only":
            reasons.add("discovery_metadata_promoted_to_measurement")
        if not provenance["payload_digest"] or not provenance["source_record_id"]:
            reasons.add("source_payload_missing")

    if not provenance["payload_digest"] or not provenance["source_record_id"]:
        if request["quantity"] != "sample_metadata_only":
            reasons.add("source_payload_missing")

    # Unit changes must carry a matching conversion receipt and an exact rule.
    if record["unit_uri"] != projection["unit_uri"]:
        matches = [
            transform
            for transform in case["transformations"]
            if transform["kind"] == "unit_conversion"
            and transform["source_ref"] == record["unit_uri"]
            and transform["target_ref"] == projection["unit_uri"]
            and transform["receipt_id"] == projection["unit_conversion_receipt_id"]
            and transform["receipt_id"] is not None
            and transform["factor"] is not None
        ]
        if len(matches) != 1:
            reasons.add("unit_conversion_receipt_missing")
        else:
            factor = matches[0]["factor"]
            expected_value = (
                None if record["result_value"] is None else record["result_value"] * factor
            )
            actual_value = projection["result_value"]
            if expected_value is None:
                if actual_value is not None:
                    reasons.add("unit_conversion_receipt_missing")
            elif actual_value is None or not math.isclose(
                actual_value, expected_value, rel_tol=1e-12, abs_tol=1e-12
            ):
                reasons.add("unit_conversion_receipt_missing")
    elif projection["result_value"] != record["result_value"]:
        reasons.add("unit_conversion_receipt_missing")

    if record["observation_kind"] == "sensor_time_series":
        if not record["time_series_samples"]:
            reasons.add("time_series_samples_lost")
        elif projection["time_series_samples"] != record["time_series_samples"]:
            reasons.add("time_series_samples_lost")

    ordered = sorted(reasons)
    if reasons & HARD_REASONS:
        status = "REJECT"
    elif reasons:
        status = "INVESTIGATE"
    else:
        status = "PRESERVE"

    return {"status": status, "reason_codes": ordered}


def validate_fixture(schema: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(fixture),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )
    messages: list[str] = []
    for error in errors:
        location = "$"
        for part in error.absolute_path:
            location += f"[{part}]" if isinstance(part, int) else f".{part}"
        messages.append(f"{location}: {error.message}")
    if messages:
        return messages

    inventory = fixture["field_inventory"]
    if len(inventory) != len(set(inventory)):
        return ["$.field_inventory: duplicate field name"]
    case_ids = [case["case_id"] for case in fixture["cases"]]
    if len(case_ids) != len(set(case_ids)):
        return ["$.cases: duplicate case_id"]

    for case in fixture["cases"]:
        actual = evaluate_case(case, inventory)
        if actual["status"] != case["expected_status"]:
            messages.append(
                f"$.cases[{case['case_id']}]: status expected "
                f"{case['expected_status']} got {actual['status']}"
            )
        if actual["reason_codes"] != sorted(case["expected_reason_codes"]):
            messages.append(
                f"$.cases[{case['case_id']}]: reasons expected "
                f"{sorted(case['expected_reason_codes'])} got {actual['reason_codes']}"
            )
    return messages


def validate_manifest(manifest: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    """Reject drift between the human-facing manifest and frozen executable corpus."""
    errors: list[str] = []
    if manifest.get("benchmark_id") != fixture.get("benchmark_id"):
        errors.append("$.manifest.benchmark_id: does not match fixture")
    if manifest.get("version") != fixture.get("version"):
        errors.append("$.manifest.version: does not match fixture")
    if manifest.get("claim_ceiling") != fixture.get("claim_ceiling"):
        errors.append("$.manifest.claim_ceiling: does not match fixture")

    inventory_count = len(fixture["field_inventory"])
    if manifest.get("field_inventory_count") != inventory_count:
        errors.append(
            f"$.manifest.field_inventory_count: expected {inventory_count} got "
            f"{manifest.get('field_inventory_count')}"
        )

    case_count = len(fixture["cases"])
    if manifest.get("frozen_case_count") != case_count:
        errors.append(
            f"$.manifest.frozen_case_count: expected {case_count} got "
            f"{manifest.get('frozen_case_count')}"
        )

    actual_statuses: dict[str, int] = {"PRESERVE": 0, "INVESTIGATE": 0, "REJECT": 0}
    for case in fixture["cases"]:
        actual_statuses[case["expected_status"]] = actual_statuses.get(case["expected_status"], 0) + 1
    if manifest.get("expected_statuses") != actual_statuses:
        errors.append(
            f"$.manifest.expected_statuses: expected {actual_statuses} got "
            f"{manifest.get('expected_statuses')}"
        )

    targets = manifest.get("qualification_targets", {})
    required_zero_targets = (
        "critical_field_loss_acceptance",
        "non_detect_to_zero_coercions",
        "discrete_sample_to_timeseries_promotions",
        "timezone_default_without_evidence",
        "concentration_to_load_without_flow_and_method",
        "unsupported_determinand_identity_merges",
        "unit_conversion_without_receipt",
        "time_series_sample_value_mutations",
    )
    for target in required_zero_targets:
        if targets.get(target) != 0:
            errors.append(f"$.manifest.qualification_targets.{target}: must be 0")
    if targets.get("field_inventory_coverage") != 1:
        errors.append("$.manifest.qualification_targets.field_inventory_coverage: must be 1")
    if targets.get("oracle_disposition_accuracy") != 1:
        errors.append("$.manifest.qualification_targets.oracle_disposition_accuracy: must be 1")
    if targets.get("oracle_reason_code_accuracy") != 1:
        errors.append("$.manifest.qualification_targets.oracle_reason_code_accuracy: must be 1")
    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema",
        type=Path,
        default=root / "schemas/water-quality-roundtrip-benchmark-v0.1.schema.json",
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=root / "research/water-infrastructure/WATER_QUALITY_SEMANTIC_ROUNDTRIP_FIXTURE_V0_1.json",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=root / "benchmark/water-quality-roundtrip-manifest-v0.1.json",
    )
    args = parser.parse_args()

    try:
        schema = load_json(args.schema)
        fixture = load_json(args.fixture)
        manifest = load_json(args.manifest)
        errors = validate_fixture(schema, fixture) + validate_manifest(manifest, fixture)
    except (OSError, ValueError) as exc:
        print(f"WQ-STRB contract validation: ERROR: {exc}", file=sys.stderr)
        return 2

    if errors:
        print("WQ-STRB contract validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    counts = {name: 0 for name in ("PRESERVE", "INVESTIGATE", "REJECT")}
    for case in fixture["cases"]:
        counts[case["expected_status"]] += 1
    print(
        "WQ-STRB contract validation: PASS "
        f"({len(fixture['field_inventory'])} fields; {len(fixture['cases'])} cases; {counts}; "
        "claim ceiling=SYNTHETIC_INTEROPERABILITY_ONLY)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
