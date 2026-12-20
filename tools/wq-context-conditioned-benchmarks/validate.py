#!/usr/bin/env python3
"""Validate context-conditioned model benchmark envelopes and leakage controls."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

HARD_REASONS = {
    "anchor_stratum_mismatch",
    "anchor_partition_mismatch",
    "evaluation_partition_leakage",
    "metric_definition_mismatch",
    "lower_anchor_role_invalid",
    "upper_anchor_role_invalid",
    "benchmark_direction_inconsistent",
}
UNKNOWN_STRATUM_VALUES = {"UNKNOWN", None}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def evaluate_envelope(envelope: dict[str, Any]) -> dict[str, Any]:
    reasons: set[str] = set()
    stratum = envelope["stratum"]
    partition = envelope["partition"]
    lower = envelope["lower_skill_anchor"]
    upper = envelope["upper_skill_anchor"]
    candidate = envelope["candidate"]
    upper_status = envelope["upper_anchor_status"]

    lower_score = lower["score"]
    candidate_score = candidate["score"]

    if lower["role"] != "LOWER_SKILL_ANCHOR":
        reasons.add("lower_anchor_role_invalid")
    if lower["stratum_sha256"] != stratum["stratum_sha256"]:
        reasons.add("anchor_stratum_mismatch")
    if lower["partition_sha256"] != partition["split_sha256"]:
        reasons.add("anchor_partition_mismatch")

    if upper_status == "ESTIMATED":
        if upper is None:
            reasons.add("upper_anchor_not_estimable")
        else:
            if upper["role"] != "UPPER_SKILL_ANCHOR":
                reasons.add("upper_anchor_role_invalid")
            if upper["stratum_sha256"] != stratum["stratum_sha256"]:
                reasons.add("anchor_stratum_mismatch")
            if upper["partition_sha256"] != partition["split_sha256"]:
                reasons.add("anchor_partition_mismatch")
    elif upper is not None:
        reasons.add("upper_anchor_status_mismatch")
    elif upper_status == "NOT_ESTIMABLE":
        reasons.add("upper_benchmark_not_estimable")

    scores = [lower_score, candidate_score]
    if upper is not None:
        scores.append(upper["score"])
    metric_signatures = {(score["metric"], score["direction"]) for score in scores}
    if len(metric_signatures) != 1:
        reasons.add("metric_definition_mismatch")

    if upper is not None:
        upper_score = upper["score"]
        if lower_score["direction"] != upper_score["direction"]:
            reasons.add("metric_definition_mismatch")
        elif lower_score["direction"] == "LOWER_IS_BETTER":
            # The lower-skill anchor should have a worse (higher) score.
            if lower_score["value"] < upper_score["value"]:
                reasons.add("benchmark_direction_inconsistent")
        elif lower_score["direction"] == "HIGHER_IS_BETTER":
            if lower_score["value"] > upper_score["value"]:
                reasons.add("benchmark_direction_inconsistent")

    fitting = (
        set(partition["training_ids"])
        | set(partition["calibration_ids"])
        | set(partition["assimilation_ids"])
    )
    holdout = set(partition["holdout_ids"])
    if fitting.intersection(holdout):
        reasons.add("evaluation_partition_leakage")

    for field in (
        "catchment_regime",
        "property_uri",
        "matrix_uri",
        "method_uri",
        "unit_uri",
        "support_class",
        "censoring_model",
        "seasonal_regime",
        "observation_density_class",
    ):
        if stratum.get(field) in UNKNOWN_STRATUM_VALUES:
            reasons.add("stratum_context_unknown")

    hard = reasons.intersection(HARD_REASONS)
    if hard:
        status = "BLOCKED"
    elif reasons:
        status = "INVESTIGATE"
    else:
        status = "COMPARABLE"
    return {"status": status, "reason_codes": sorted(reasons)}


def validate_case(envelope: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    partition = envelope["partition"]
    categories = {
        "training": set(partition["training_ids"]),
        "calibration": set(partition["calibration_ids"]),
        "assimilation": set(partition["assimilation_ids"]),
        "holdout": set(partition["holdout_ids"]),
    }
    all_ids = [
        value
        for values in categories.values()
        for value in values
    ]
    if len(all_ids) != len(set((category, value) for category, values in categories.items() for value in values)):
        # Duplicates within one partition are schema-rejected; same ID across roles is a leakage test.
        pass
    role_names = list(categories)
    for i, left in enumerate(role_names):
        for right in role_names[i + 1:]:
            overlap = categories[left].intersection(categories[right])
            if overlap and (left == "holdout" or right == "holdout"):
                errors.append(
                    f"partition: {left}/{right} overlap includes {', '.join(sorted(overlap))}"
                )
    return errors


def validate_fixture(schema: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    Draft202012Validator.check_schema(schema)
    schema_errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(fixture),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )
    messages: list[str] = []
    for error in schema_errors:
        location = "$"
        for part in error.absolute_path:
            location += f"[{part}]" if isinstance(part, int) else f".{part}"
        messages.append(f"{location}: {error.message}")
    if messages:
        return messages

    ids = [envelope["envelope_id"] for envelope in fixture["envelopes"]]
    if len(ids) != len(set(ids)):
        messages.append("$.envelopes: duplicate envelope_id")

    for envelope in fixture["envelopes"]:
        prefix = f"$.envelopes[{envelope['envelope_id']}]"
        messages.extend(f"{prefix}.{error}" for error in validate_case(envelope))
        actual = evaluate_envelope(envelope)
        if actual["status"] != envelope["expected_status"]:
            messages.append(
                f"{prefix}.status: expected {envelope['expected_status']}, got {actual['status']}"
            )
        expected_reasons = sorted(envelope["expected_reason_codes"])
        if actual["reason_codes"] != expected_reasons:
            messages.append(
                f"{prefix}.reason_codes: expected {expected_reasons}, got {actual['reason_codes']}"
            )
    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema", type=Path,
        default=root / "schemas/wq-context-conditioned-benchmark-v0.1.schema.json",
    )
    parser.add_argument(
        "--fixture", type=Path,
        default=root / "research/water-infrastructure/WQ_CONTEXT_CONDITIONED_BENCHMARK_FIXTURE_V0_1.json",
    )
    args = parser.parse_args()
    try:
        schema = load_json(args.schema)
        fixture = load_json(args.fixture)
        errors = validate_fixture(schema, fixture)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"WQ-CONTEXT-ENVELOPE validation: ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("WQ-CONTEXT-ENVELOPE validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    counts = {
        status: sum(item["expected_status"] == status for item in fixture["envelopes"])
        for status in ("COMPARABLE", "INVESTIGATE", "BLOCKED")
    }
    print(
        "WQ-CONTEXT-ENVELOPE validation: PASS "
        f"({len(fixture['envelopes'])} envelopes; "
        f"COMPARABLE={counts['COMPARABLE']}, INVESTIGATE={counts['INVESTIGATE']}, "
        f"BLOCKED={counts['BLOCKED']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
