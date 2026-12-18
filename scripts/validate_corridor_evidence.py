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
    """Check cross-field invariants without crashing on malformed nested values.

    Structural type errors are reported by JSON Schema. This layer adds
    semantic contradictions while remaining defensive against invalid shapes.
    """
    errors: list[str] = []
    claim = record.get("claim_status")
    delivery = record.get("delivery_status")

    if claim == "scenario" and delivery != "scenario":
        errors.append("scenario claim must have delivery_status='scenario'")
    if delivery == "operational" and claim not in {"observed", "authority_published"}:
        errors.append("operational delivery requires observed or authority_published claim status")
    if claim == "unknown" and delivery != "unknown":
        errors.append("unknown claim must have delivery_status='unknown'")

    provenance = record.get("provenance")
    if isinstance(provenance, dict):
        sources = provenance.get("sources", [])
        if isinstance(sources, list):
            source_ids = [
                source.get("source_id")
                for source in sources
                if isinstance(source, dict) and isinstance(source.get("source_id"), str)
            ]
            if len(source_ids) != len(set(source_ids)):
                errors.append("provenance source_id values must be unique")

            published = provenance.get("publication_date")
            retrieved = provenance.get("retrieved_at")
            if isinstance(published, str) and isinstance(retrieved, str):
                try:
                    if _parse_dt(retrieved).date() < date.fromisoformat(published):
                        errors.append("record retrieved_at precedes provenance publication_date")
                except ValueError:
                    errors.append("publication/retrieval date could not be compared")

            for index, source in enumerate(sources):
                if not isinstance(source, dict):
                    continue
                pub = source.get("publication_date")
                ret = source.get("retrieved_at")
                if isinstance(pub, str) and isinstance(ret, str):
                    try:
                        if _parse_dt(ret).date() < date.fromisoformat(pub):
                            errors.append(f"source[{index}] retrieved_at precedes publication_date")
                    except ValueError:
                        errors.append(f"source[{index}] publication/retrieval date could not be compared")

    cost = record.get("cost")
    if isinstance(cost, dict):
        triple = [cost.get("capex_low"), cost.get("capex_central"), cost.get("capex_high")]
        if all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in triple):
            if not (triple[0] <= triple[1] <= triple[2]):
                errors.append("capex_low <= capex_central <= capex_high is required")
        p50, p80 = cost.get("capex_p50"), cost.get("capex_p80")
        if (
            isinstance(p50, (int, float)) and not isinstance(p50, bool)
            and isinstance(p80, (int, float)) and not isinstance(p80, bool)
            and p50 > p80
        ):
            errors.append("capex_p50 must not exceed capex_p80")

    uncertainty = record.get("uncertainty")
    if isinstance(uncertainty, dict):
        interval = uncertainty.get("confidence_interval")
        if isinstance(interval, dict):
            lower, upper = interval.get("lower"), interval.get("upper")
            if (
                isinstance(lower, (int, float)) and not isinstance(lower, bool)
                and isinstance(upper, (int, float)) and not isinstance(upper, bool)
                and lower > upper
            ):
                errors.append("uncertainty confidence_interval lower must not exceed upper")

    if record.get("geometry_confidence") == "surveyed" and not record.get("geometry"):
        errors.append("surveyed geometry_confidence requires geometry")

    assessment = record.get("assessment")
    if isinstance(assessment, dict) and assessment.get("decision") == "proceed_to_next_gate":
        gates = assessment.get("hard_gates", [])
        if not isinstance(gates, list) or not gates:
            errors.append("proceed_to_next_gate requires explicit hard-gate records")
        else:
            for index, gate in enumerate(gates):
                if not isinstance(gate, dict):
                    errors.append(f"hard_gates[{index}] must be an object")
                    continue
                status = gate.get("status")
                if status not in {"passed", "waived_not_applicable"}:
                    errors.append(f"hard_gates[{index}] is not passed or waived_not_applicable")
                conditions = gate.get("conditions", [])
                if status == "waived_not_applicable" and (not isinstance(conditions, list) or not conditions):
                    errors.append(f"hard_gates[{index}] waiver requires a reason in conditions")

    endpoints = record.get("endpoints", [])
    if isinstance(endpoints, list):
        source_ids = set()
        if isinstance(provenance, dict) and isinstance(provenance.get("sources", []), list):
            source_ids = {
                source.get("source_id")
                for source in provenance.get("sources", [])
                if isinstance(source, dict) and isinstance(source.get("source_id"), str)
            }
        for endpoint_index, endpoint in enumerate(endpoints):
            if not isinstance(endpoint, dict):
                continue
            endpoint_sources = endpoint.get("source_ids", [])
            if isinstance(endpoint_sources, list):
                for source_id in endpoint_sources:
                    if isinstance(source_id, str) and source_id not in source_ids:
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
