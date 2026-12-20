#!/usr/bin/env python3
"""Validate modality-aware evidence support and claim-ceiling fixtures."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

HARD_REASONS = {
    "model_output_promoted_to_direct_observation",
    "remote_product_promoted_to_direct_observation",
    "forecast_valid_time_mislabeled",
    "support_mismatch_without_transform_receipt",
    "evaluation_partition_leakage",
    "remote_quality_flags_discarded",
    "taxonomic_resolution_promoted",
    "edna_abundance_not_validated",
    "ecological_index_not_constituent_measurement",
    "claim_modality_mismatch",
}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def _valid_sha(value: str | None) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(char in "0123456789abcdef" for char in value)
    )


def _has_model_provenance(provenance: dict[str, Any]) -> bool:
    return all((
        provenance["algorithm_or_model_uri"],
        provenance["version"],
        _valid_sha(provenance["configuration_sha256"]),
        bool(provenance["input_digests"]),
        _valid_sha(provenance["forcings_sha256"]),
        _valid_sha(provenance["grid_sha256"]),
        provenance["independent_validation_receipt"],
    ))


def _has_remote_provenance(provenance: dict[str, Any]) -> bool:
    return all((
        provenance["algorithm_or_model_uri"],
        provenance["version"],
        _valid_sha(provenance["configuration_sha256"]),
        bool(provenance["input_digests"]),
        _valid_sha(provenance["grid_sha256"]),
    ))


def _partition_leaks(provenance: dict[str, Any]) -> bool:
    fit_partitions = (
        set(provenance["training_partition_ids"])
        | set(provenance["calibration_partition_ids"])
        | set(provenance["assimilation_partition_ids"])
    )
    holdout = set(provenance["holdout_partition_ids"])
    return bool(fit_partitions.intersection(holdout))


def _resolution_rank(value: str) -> int | None:
    ranks = {"ORDER": 1, "FAMILY": 2, "GENUS": 3, "SPECIES": 4}
    return ranks.get(value)


def evaluate_case(case: dict[str, Any]) -> dict[str, Any]:
    reasons: set[str] = set()
    modality = case["modality"]
    claim = case["requested_claim"]
    support = case["support"]
    provenance = case["provenance"]
    biological = case["biological"]

    if claim == "DIRECT_OBSERVED":
        if modality == "MODEL_DERIVED":
            reasons.add("model_output_promoted_to_direct_observation")
        elif modality == "REMOTE_SENSING_DERIVED":
            reasons.add("remote_product_promoted_to_direct_observation")

    if claim == "MODEL_DERIVED" and modality != "MODEL_DERIVED":
        reasons.add("claim_modality_mismatch")
    if claim == "REMOTE_DERIVED" and modality != "REMOTE_SENSING_DERIVED":
        reasons.add("claim_modality_mismatch")

    if modality == "MODEL_DERIVED":
        if not _has_model_provenance(provenance):
            reasons.add("model_provenance_incomplete")
        if _partition_leaks(provenance):
            reasons.add("evaluation_partition_leakage")

    if modality == "REMOTE_SENSING_DERIVED":
        if not _has_remote_provenance(provenance):
            reasons.add("remote_provenance_incomplete")
        if not provenance["quality_flags_complete"]:
            reasons.add("remote_quality_flags_discarded")

    if (
        claim == "DIRECT_OBSERVED"
        and support["temporal_class"] == "FORECAST_VALID_TIME"
    ):
        reasons.add("forecast_valid_time_mislabeled")

    if support["spatial_class"] == "UNKNOWN" or support["temporal_class"] == "UNKNOWN":
        reasons.add("support_unknown")

    if claim == "SPATIAL_TEMPORAL_JOIN":
        support_mismatch = (
            support["spatial_class"] != support["requested_spatial_class"]
            or support["temporal_class"] != support["requested_temporal_class"]
        )
        if support_mismatch:
            transformation = support["transformation"]
            valid_transform = (
                transformation["present"]
                and bool(transformation["rule_id"])
                and transformation["uncertainty_propagated"]
            )
            if not valid_transform:
                reasons.add("support_mismatch_without_transform_receipt")

    if claim == "BIOLOGICAL_TAXONOMIC_ID":
        observed_rank = _resolution_rank(biological["observed_taxonomic_resolution"])
        requested_rank = _resolution_rank(biological["requested_taxonomic_resolution"])
        if observed_rank is None or requested_rank is None:
            reasons.add("taxonomic_resolution_unresolved")
        elif requested_rank > observed_rank:
            reasons.add("taxonomic_resolution_promoted")

    if claim == "BIOLOGICAL_ABUNDANCE":
        if biological["abundance_claim"] and (
            biological["method"] == "EDNA"
            and not biological["quantitative_method_validated"]
        ):
            reasons.add("edna_abundance_not_validated")

    if claim == "DIRECT_OBSERVED" and biological["ecological_index"]:
        reasons.add("ecological_index_not_constituent_measurement")

    hard = reasons.intersection(HARD_REASONS)
    if hard:
        status = "REJECT"
    elif reasons:
        status = "INVESTIGATE"
    else:
        status = "PRESERVE"

    return {"status": status, "reason_codes": sorted(reasons)}


def validate_fixture(schema: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(fixture),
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

    case_ids = [case["case_id"] for case in fixture["cases"]]
    if len(case_ids) != len(set(case_ids)):
        messages.append("$.cases: duplicate case_id")

    for case in fixture["cases"]:
        actual = evaluate_case(case)
        if actual["status"] != case["expected_disposition"]:
            messages.append(
                f"$.cases[{case['case_id']}].status: expected "
                f"{case['expected_disposition']} got {actual['status']}"
            )
        if actual["reason_codes"] != case["expected_reason_codes"]:
            messages.append(
                f"$.cases[{case['case_id']}].reasons: expected "
                f"{case['expected_reason_codes']} got {actual['reason_codes']}"
            )
    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema", type=Path,
        default=root / "schemas/wq-modality-support-v0.1.schema.json",
    )
    parser.add_argument(
        "--fixture", type=Path,
        default=root / "research/water-infrastructure/WQ_MODALITY_SUPPORT_FIXTURE_V0_1.json",
    )
    args = parser.parse_args()
    try:
        errors = validate_fixture(load_json(args.schema), load_json(args.fixture))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"WQ-MODALITY validation: ERROR: {exc}", file=sys.stderr)
        return 2

    if errors:
        print("WQ-MODALITY validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    fixture = load_json(args.fixture)
    counts = {
        status: sum(case["expected_disposition"] == status for case in fixture["cases"])
        for status in ("PRESERVE", "INVESTIGATE", "REJECT")
    }
    print(
        "WQ-MODALITY validation: PASS "
        f"({len(fixture['cases'])} cases; "
        f"PRESERVE={counts['PRESERVE']}, INVESTIGATE={counts['INVESTIGATE']}, "
        f"REJECT={counts['REJECT']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
