#!/usr/bin/env python3
"""Validate relation-aware water-quality observable-property crosswalk fixtures."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

QUERY_ELIGIBLE_RELATIONS = {"EXACT", "EQUIVALENT"}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def _signature(variable: dict[str, Any]) -> dict[str, Any]:
    """Canonicalize set-like component constraints without changing their meaning."""
    components = dict(variable["components"])
    components["constraints"] = sorted(components["constraints"])
    return components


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

    mappings = fixture["mappings"]
    case_ids = [mapping["case_id"] for mapping in mappings]
    if len(case_ids) != len(set(case_ids)):
        messages.append("$.mappings: duplicate case_id")

    for index, mapping in enumerate(mappings):
        prefix = f"$.mappings[{index}]"
        relation = mapping["declared_relation"]
        expected = mapping["expected_relation"]
        source = mapping["source"]
        target = mapping["target"]
        rule = mapping.get("rule")

        if relation != expected:
            messages.append(
                f"{prefix}.declared_relation: expected {expected}, got {relation}"
            )

        expected_query_eligible = relation in QUERY_ELIGIBLE_RELATIONS
        if mapping["query_alignment_eligible"] != expected_query_eligible:
            messages.append(
                f"{prefix}.query_alignment_eligible: must be "
                f"{expected_query_eligible} for relation {relation}"
            )

        if relation == "EXACT":
            if source["concept_uri"] != target["concept_uri"]:
                messages.append(f"{prefix}: EXACT requires identical concept URIs")
            if source["vocabulary_version"] != target["vocabulary_version"]:
                messages.append(f"{prefix}: EXACT requires identical vocabulary versions")
            if _signature(source) != _signature(target):
                messages.append(f"{prefix}: EXACT requires identical component signatures")

        if relation == "EQUIVALENT":
            if _signature(source) != _signature(target):
                messages.append(
                    f"{prefix}: EQUIVALENT requires identical decomposed observable-property components"
                )
            if rule is None or rule["review_status"] != "APPROVED":
                messages.append(
                    f"{prefix}.rule: EQUIVALENT requires an approved, evidenced rule"
                )
            elif not rule["evidence_uris"] or not rule["review_authority"].strip():
                messages.append(
                    f"{prefix}.rule: EQUIVALENT requires evidence and review authority"
                )
            if (
                source["concept_uri"] == target["concept_uri"]
                and source["vocabulary_version"] == target["vocabulary_version"]
            ):
                messages.append(
                    f"{prefix}: same URI/version must be represented as EXACT"
                )

        if relation in {"NARROWER", "BROADER", "RELATED"}:
            if rule is None or not rule["evidence_uris"]:
                messages.append(
                    f"{prefix}.rule: directional/related mappings require evidence"
                )

        if relation == "NOT_EQUIVALENT" and not mapping["incompatibility_reasons"]:
            messages.append(
                f"{prefix}.incompatibility_reasons: NOT_EQUIVALENT requires "
                "an explicit component incompatibility"
            )

        if relation in {"UNRESOLVED", "NOT_COVERED"} and rule is not None:
            if rule["review_status"] == "APPROVED":
                messages.append(
                    f"{prefix}.rule: unresolved/not-covered mappings cannot "
                    "carry an approved equivalence rule"
                )

        if relation not in QUERY_ELIGIBLE_RELATIONS and mapping["query_alignment_eligible"]:
            messages.append(
                f"{prefix}: {relation} cannot authorize shared-concept query alignment"
            )

    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema", type=Path,
        default=root / "schemas/wq-observable-property-crosswalk-v0.1.schema.json",
    )
    parser.add_argument(
        "--fixture", type=Path,
        default=root / "research/water-infrastructure/WQ_OBSERVABLE_PROPERTY_CROSSWALK_FIXTURE_V0_1.json",
    )
    args = parser.parse_args()
    try:
        errors = validate_fixture(load_json(args.schema), load_json(args.fixture))
    except (OSError, ValueError) as exc:
        print(f"WQ-OPCA validation: ERROR: {exc}", file=sys.stderr)
        return 2

    if errors:
        print("WQ-OPCA validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    count = len(load_json(args.fixture)["mappings"])
    print(
        "WQ-OPCA validation: PASS "
        f"({count} frozen pairs; all relation labels and non-promotion rules agree)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
