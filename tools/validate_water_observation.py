#!/usr/bin/env python3
"""Fail-closed AquaFabric water-observation profile validator."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/aquafabric-water-observation-v0.1.schema.json"
FIXTURE_PATH = ROOT / "schemas/examples/water-observation-synthetic-v0.1.json"

UNITS = {
    "water_level": {"m", "cm"},
    "discharge": {"m3/s", "L/s"},
    "rainfall": {"mm"},
    "water_temperature": {"degC"},
    "pH": {"pH"},
    "electrical_conductivity": {"uS/cm", "mS/cm"},
    "turbidity": {"NTU"},
    "total_dissolved_solids": {"mg/L"},
    "chemical_concentration": {"mg/L", "ug/L"},
    "microbial_indicator": {"CFU/100 mL", "log10 CFU/100 mL", "MPN/100 mL"},
}


def parse_time(value: str, label: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label}: invalid RFC3339 timestamp: {value!r}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{label}: timezone offset is required")
    return parsed


def validate_payload(payload: dict) -> list[str]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"schema: {'/'.join(str(part) for part in error.absolute_path)}: {error.message}"
        for error in validator.iter_errors(payload)
    ]
    if errors:
        return errors

    observations = payload["observations"]
    index = {item["record_id"]: item for item in observations}
    if len(index) != len(observations):
        errors.append("integrity: duplicate record_id")

    for item in observations:
        record_id = item["record_id"]
        property_name = item["observed_property"]
        if item["unit"] not in UNITS[property_name]:
            errors.append(
                f"units: {record_id} unit {item['unit']!r} is not valid for {property_name}"
            )

        phenomenon = parse_time(item["phenomenon_time"], f"{record_id}.phenomenon_time")
        result = parse_time(item["result_time"], f"{record_id}.result_time")
        if result < phenomenon:
            errors.append(f"time: {record_id} result_time precedes phenomenon_time")

        if item["quality_flag"] == "invalid" and item["used_in_estimation"]:
            errors.append(f"quality: {record_id} is invalid but marked used_in_estimation")

        if item["measurement_basis"] == "rating_curve_derived":
            derivation = item["derivation"]
            start = parse_time(derivation["valid_from"], f"{record_id}.derivation.valid_from")
            end = parse_time(derivation["valid_to"], f"{record_id}.derivation.valid_to")
            if end <= start:
                errors.append(f"rating_curve: {record_id} validity interval is empty or reversed")
            if not start <= phenomenon <= end:
                errors.append(f"rating_curve: {record_id} observation falls outside curve validity")
            if item["station"].get("vertical_datum") != derivation["stage_datum"]:
                errors.append(f"rating_curve: {record_id} stage datum does not match station datum")
            stage = index.get(derivation["source_stage_observation_ref"])
            if stage is None:
                errors.append(f"rating_curve: {record_id} source stage observation is unresolved")
            elif stage["observed_property"] != "water_level":
                errors.append(f"rating_curve: {record_id} source observation is not water_level")
            elif stage["station"]["station_id"] != item["station"]["station_id"]:
                errors.append(f"rating_curve: {record_id} source stage station does not match")

    return errors


def validate(path: Path = FIXTURE_PATH) -> list[str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return validate_payload(payload)


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE_PATH
    errors = validate(path)
    if errors:
        for error in errors:
            print(f"BLOCKED: {error}", file=sys.stderr)
        return 1
    print(f"PASS: water observation profile validated ({path.name})")
    print("Claim ceiling: exchange-profile validation only; no OGC certification or field data is implied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
