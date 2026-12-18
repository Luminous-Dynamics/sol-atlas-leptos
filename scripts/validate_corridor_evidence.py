#!/usr/bin/env python3
"""Validate Sol Atlas corridor evidence records.

Requires: python -m pip install -r scripts/requirements-evidence.txt
This is an offline review helper. It does not certify engineering feasibility,
source truth, regulatory approval, or completeness of the source itself.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _parse_dt(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def semantic_errors(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    claim = record.get("claim_status")
    delivery = record.get("delivery_status")

    if claim == "scenario" and delivery != "scenario":
        errors.append("scenario claim must have delivery_status='scenario'")
    if delivery == "operational" and claim not in {"observed", "authority_published"}:
        errors.append("operational delivery requires observed or authority_published claim status")
    if claim == "unknown" and delivery != "unknown":
        errors.append("unknown claim must have delivery_status='unknown'")

    provenance = record.get("provenance", {})
    sources = provenance.get("sources", [])
    source_ids = [source.get("source_id") for source in sources]
    if len(source_ids) != len(set(source_ids)):
        errors.append("provenance source_id values must be unique")

    published = provenance.get("publication_date")
    retrieved = provenance.get("retrieved_at")
    if published and retrieved:
        try:
            if _parse_dt(retrieved).date() < date.fromisoformat(published):
                errors.append("record retrieved_at precedes provenance publication_date")
        except ValueError:
            errors.append("publication/retrieval date could not be compared")

    for index, source in enumerate(sources):
        pub = source.get("publication_date")
        ret = source.get("retrieved_at")
        if pub and ret:
            try:
                if _parse_dt(ret).date() < date.fromisoformat(pub):
                    errors.append(f"source[{index}] retrieved_at precedes publication_date")
            except ValueError:
                errors.append(f"source[{index}] publication/retrieval date could not be compared")

    cost = record.get("cost", {})
    triple = [cost.get("capex_low"), cost.get("capex_central"), cost.get("capex_high")]
    if all(value is not None for value in triple):
        if not (triple[0] <= triple[1] <= triple[2]):
            errors.append("capex_low <= capex_central <= capex_high is required")
    p50, p80 = cost.get("capex_p50"), cost.get("capex_p80")
    if p50 is not None and p80 is not None and p50 > p80:
        errors.append("capex_p50 must not exceed capex_p80")

    uncertainty = record.get("uncertainty", {})
    interval = uncertainty.get("confidence_interval")
    if interval and interval.get("lower") > interval.get("upper"):
        errors.append("uncertainty confidence_interval lower must not exceed upper")

    geometry_confidence = record.get("geometry_confidence")
    if geometry_confidence == "surveyed" and not record.get("geometry"):
        errors.append("surveyed geometry_confidence requires geometry")

    assessment = record.get("assessment", {})
    if assessment.get("decision") == "proceed_to_next_gate":
        gates = assessment.get("hard_gates", [])
        if not gates:
            errors.append("proceed_to_next_gate requires explicit hard-gate records")
        for index, gate in enumerate(gates):
            status = gate.get("status")
            if status not in {"passed", "waived_not_applicable"}:
                errors.append(f"hard_gates[{index}] is not passed or waived_not_applicable")
            if status == "waived_not_applicable" and not gate.get("conditions"):
                errors.append(f"hard_gates[{index}] waiver requires a reason in conditions")

    # Endpoint source IDs, when supplied, must resolve to this record's source registry.
    for endpoint_index, endpoint in enumerate(record.get("endpoints", [])):
        for source_id in endpoint.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"endpoints[{endpoint_index}] references unknown source_id {source_id!r}")

    return errors


def validate_record(record: Any, schema: dict[str, Any]) -> list[str]:
    if not isinstance(record, dict):
        return ["record root must be a JSON object"]
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"schema: {'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in validator.iter_errors(record)
    ]
    errors.extend(f"semantic: {message}" for message in semantic_errors(record))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", default="docs/research/africa-2050/corridor-feature-0.1.schema.json")
    parser.add_argument("records", nargs="+", help="JSON evidence records to validate")
    args = parser.parse_args(argv)

    schema_path = Path(args.schema)
    schema = load_json(schema_path)
    Draft202012Validator.check_schema(schema)

    failed = 0
    for item in args.records:
        path = Path(item)
        try:
            record = load_json(path)
            errors = validate_record(record, schema)
        except Exception as exc:  # report file/format failures without hiding them
            errors = [f"load/validation error: {exc}"]
        if errors:
            failed += 1
            print(f"FAIL {path}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {path}")
    print(f"\nSummary: {len(args.records) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
