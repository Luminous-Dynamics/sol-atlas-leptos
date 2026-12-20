#!/usr/bin/env python3
"""Validate AquaFabric One Health evidence schema and typed reference integrity."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/one-health-evidence-v0.1.schema.json"
FIXTURE_PATH = ROOT / "schemas/examples/one-health-evidence-synthetic-v0.1.json"


def validate(path: Path = FIXTURE_PATH) -> list[str]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    payload = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"schema: {'/'.join(str(part) for part in error.absolute_path)}: {error.message}"
        for error in validator.iter_errors(payload)
    ]
    if errors:
        return errors

    records = payload["records"]
    index = {record["record_id"]: record for record in records}
    if len(index) != len(records):
        errors.append("integrity: duplicate record_id")

    reference_types = {
        "sample_ref": "environmental_sample",
        "isolate_ref": "pathogen_isolate",
        "environmental_genome_ref": "genome_analysis",
    }
    for record in records:
        for field, expected_type in reference_types.items():
            if field not in record:
                continue
            target = index.get(record[field])
            if target is None:
                errors.append(f"integrity: {record['record_id']} has unresolved {field}={record[field]}")
            elif target["record_type"] != expected_type:
                errors.append(
                    f"integrity: {record['record_id']} {field} must reference "
                    f"{expected_type}, got {target['record_type']}"
                )

    if payload["evidence_class"] == "synthetic":
        if any(record["evidence_class"] != "synthetic" for record in records):
            errors.append("integrity: synthetic dataset cannot contain non-synthetic records")
        if any(record["access_class"] != "synthetic_only" for record in records):
            errors.append("integrity: synthetic dataset records must be synthetic_only")

    return errors


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE_PATH
    errors = validate(path)
    if errors:
        for error in errors:
            print(f"BLOCKED: {error}", file=sys.stderr)
        return 1
    print(f"PASS: One Health evidence contract validated ({path.name})")
    print("Claim ceiling: schema/fixture validation only; no field evidence is validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
