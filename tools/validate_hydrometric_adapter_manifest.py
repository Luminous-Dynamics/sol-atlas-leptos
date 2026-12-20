#!/usr/bin/env python3
"""Validate provider adapter manifests for global evidence invariants."""
from __future__ import annotations
import json, sys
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

def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        errors = validate(payload)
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
