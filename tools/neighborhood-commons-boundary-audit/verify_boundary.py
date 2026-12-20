#!/usr/bin/env python3
"""Strict, standard-library-only auditor for the neighbourhood commons boundary corpus."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ARMS = {
    "INDEPENDENT_SERVICES",
    "SHARED_UTILITY",
    "HYBRID_LOCAL_AUTONOMY",
    "NEIGHBORHOOD_RESILIENCE_COMMONS",
}
HOUSEHOLD_CONTRACT = "HIGHVELD-HOUSEHOLD-SERVICE-001"
COMMONS_CONTRACT = "CITY-SERVICE-OPPORTUNITY-RESILIENCE-001"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SCOPE_FIELDS = (
    "scope_id", "scope_digest", "scenario_id", "population_frame_id",
    "beneficiary_group_id", "service_id", "functional_unit_id", "time_horizon",
)


def _pairs_no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-standard JSON constant is forbidden: {value}")


def load_strict(path: Path) -> Any:
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_pairs_no_duplicates,
        parse_constant=_reject_constant,
    )


def validate_schema_instance(instance: Any, schema: dict[str, Any]) -> list[str]:
    """Validate the closed Draft 2020-12 subset used by this frozen schema."""
    errors: list[str] = []

    def resolve_ref(ref: str) -> dict[str, Any]:
        if not ref.startswith("#/"):
            raise ValueError(f"unsupported external schema reference: {ref}")
        node: Any = schema
        for part in ref[2:].split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            node = node[part]
        if not isinstance(node, dict):
            raise ValueError(f"schema reference is not an object: {ref}")
        return node

    def visit(value: Any, rule: dict[str, Any], path: str) -> None:
        if "$ref" in rule:
            visit(value, resolve_ref(rule["$ref"]), path)
        for index, child_rule in enumerate(rule.get("allOf", [])):
            visit(value, child_rule, f"{path}.allOf[{index}]")
        if "const" in rule and value != rule["const"]:
            errors.append(f"{path}: expected const {rule['const']!r}")
        if "enum" in rule and value not in rule["enum"]:
            errors.append(f"{path}: value {value!r} not in enum")
        typ = rule.get("type")
        if typ == "object":
            if not isinstance(value, dict):
                errors.append(f"{path}: expected object")
                return
            for key in rule.get("required", []):
                if key not in value:
                    errors.append(f"{path}: missing required key {key!r}")
            props = rule.get("properties", {})
            if rule.get("additionalProperties") is False:
                for key in sorted(set(value) - set(props)):
                    errors.append(f"{path}: unexpected property {key!r}")
            for key, child_rule in props.items():
                if key in value:
                    visit(value[key], child_rule, f"{path}.{key}")
        elif typ == "array":
            if not isinstance(value, list):
                errors.append(f"{path}: expected array")
                return
            if len(value) < rule.get("minItems", 0):
                errors.append(f"{path}: fewer than minItems")
            if "maxItems" in rule and len(value) > rule["maxItems"]:
                errors.append(f"{path}: more than maxItems")
            if rule.get("uniqueItems"):
                canonical = [json.dumps(x, sort_keys=True, separators=(",", ":")) for x in value]
                if len(canonical) != len(set(canonical)):
                    errors.append(f"{path}: duplicate array item")
            item_rule = rule.get("items")
            if isinstance(item_rule, dict):
                for index, item in enumerate(value):
                    visit(item, item_rule, f"{path}[{index}]")
        elif typ == "string":
            if not isinstance(value, str):
                errors.append(f"{path}: expected string")
                return
            if len(value) < rule.get("minLength", 0):
                errors.append(f"{path}: shorter than minLength")
            if "pattern" in rule and re.search(rule["pattern"], value) is None:
                errors.append(f"{path}: pattern mismatch")
        elif typ == "integer":
            if isinstance(value, bool) or not isinstance(value, int):
                errors.append(f"{path}: expected integer")
                return
            if value < rule.get("minimum", value):
                errors.append(f"{path}: below minimum")
        elif typ == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors.append(f"{path}: expected number")
                return
            if value < rule.get("minimum", value):
                errors.append(f"{path}: below minimum")
        elif typ == "boolean":
            if not isinstance(value, bool):
                errors.append(f"{path}: expected boolean")
        elif typ is not None:
            errors.append(f"{path}: unsupported schema type {typ!r}")

    visit(instance, schema, "$")
    return errors


def _identity_problem(receipt: dict[str, Any], expected: dict[str, Any]) -> str | None:
    for field in ("scope_digest", "scenario_id", "beneficiary_group_id", "service_id",
                  "functional_unit_id"):
        if receipt.get(field) != expected.get(field):
            return field
    return None


def _receipt_shape_problem(receipt: Any, expected_contract: str) -> str | None:
    if not isinstance(receipt, dict):
        return "EVIDENCE_RECEIPT_MISSING_OR_NOT_OBJECT"
    if receipt.get("source_contract") != expected_contract:
        return "EVIDENCE_SOURCE_CONTRACT_MISMATCH"
    if receipt.get("contract_version") != "0.1.0":
        return "EVIDENCE_CONTRACT_VERSION_UNSUPPORTED"
    if not isinstance(receipt.get("source_revision"), str) or not HEX40.fullmatch(
        receipt["source_revision"]
    ):
        return "EVIDENCE_SOURCE_REVISION_INVALID"
    if not isinstance(receipt.get("payload_sha256"), str) or not HEX64.fullmatch(
        receipt["payload_sha256"]
    ):
        return "EVIDENCE_PAYLOAD_DIGEST_INVALID"
    if not isinstance(receipt.get("scope_digest"), str) or not HEX64.fullmatch(
        receipt["scope_digest"]
    ):
        return "EVIDENCE_SCOPE_DIGEST_INVALID"
    if not isinstance(receipt.get("evidence_id"), str) or not receipt["evidence_id"]:
        return "EVIDENCE_ID_INVALID"
    return None


def _freshness_unknown(receipt: dict[str, Any]) -> bool:
    return receipt.get("freshness") in {"STALE", "REVOKED", "UNKNOWN"}


def evaluate_case(case: dict[str, Any], group_comparable: bool = True) -> dict[str, Any]:
    """Project separate household-floor and supplemental-opportunity dispositions."""
    reasons: set[str] = set()
    architecture = case.get("architecture")
    scope = case.get("scope", {})
    floor_receipt = case.get("household_floor")
    commons = case.get("commons_opportunity", {})
    is_commons = architecture == "NEIGHBORHOOD_RESILIENCE_COMMONS"

    result = {
        "case_id": case.get("case_id"),
        "comparison_state": "COMPARABLE",
        "household_floor": "UNKNOWN",
        "supplemental_opportunity": "NOT_IN_SCOPE" if not is_commons else "UNKNOWN",
        "overall": "UNKNOWN_FLOOR",
        "reason_codes": [],
    }

    if architecture not in ARMS:
        reasons.add("ARCHITECTURE_UNSUPPORTED")
    if not group_comparable:
        result["comparison_state"] = "NOT_COMPARABLE"
        result["household_floor"] = "NOT_COMPARABLE"
        result["supplemental_opportunity"] = (
            "NOT_COMPARABLE" if is_commons else "NOT_IN_SCOPE"
        )
        result["overall"] = "NOT_COMPARABLE"
        reasons.add("COMPARISON_SCOPE_MISMATCH")
        result["reason_codes"] = sorted(reasons)
        return result

    if case.get("allocation_state") != "NOT_EVALUATED":
        reasons.add("ALLOCATION_CLAIM_OUT_OF_SCOPE")
    if case.get("delivery_state") != "NOT_MEASURED":
        reasons.add("DELIVERY_CLAIM_OUT_OF_SCOPE")

    # Household-floor owner receipt is evaluated independently of any hub opportunity.
    shape_problem = _receipt_shape_problem(floor_receipt, HOUSEHOLD_CONTRACT)
    floor_state = "UNKNOWN"
    if shape_problem:
        reasons.add(shape_problem)
        floor_state = "INVALID"
    else:
        mismatch = _identity_problem(floor_receipt, scope)
        if mismatch:
            reasons.add(f"HOUSEHOLD_{mismatch.upper()}_MISMATCH")
            floor_state = "NOT_COMPARABLE"
        elif _freshness_unknown(floor_receipt):
            reasons.add("HOUSEHOLD_FLOOR_EVIDENCE_NOT_CURRENT")
            floor_state = "UNKNOWN"
        elif floor_receipt.get("freshness") != "CURRENT":
            reasons.add("HOUSEHOLD_FLOOR_FRESHNESS_UNSUPPORTED")
            floor_state = "INVALID"
        elif floor_receipt.get("raw_state") == "SATISFIED":
            floor_state = "SATISFIED"
        elif floor_receipt.get("raw_state") == "BREACHED":
            floor_state = "BLOCKED"
            reasons.add("HOUSEHOLD_FLOOR_BREACHED")
        elif floor_receipt.get("raw_state") == "UNKNOWN":
            floor_state = "UNKNOWN"
            reasons.add("HOUSEHOLD_FLOOR_UNKNOWN")
        else:
            floor_state = "INVALID"
            reasons.add("HOUSEHOLD_FLOOR_STATE_UNSUPPORTED")

    if is_commons:
        if commons.get("applicable") is not True or "owner_receipt" not in commons:
            reasons.add("COMMONS_RECEIPT_REQUIRED")
            supplemental = "INVALID"
        else:
            opportunity = commons.get("owner_receipt")
            shape_problem = _receipt_shape_problem(opportunity, COMMONS_CONTRACT)
            if shape_problem:
                reasons.add(shape_problem)
                supplemental = "INVALID"
            else:
                mismatch = _identity_problem(opportunity, scope)
                if mismatch:
                    reasons.add(f"COMMONS_{mismatch.upper()}_MISMATCH")
                    supplemental = "NOT_COMPARABLE"
                elif _freshness_unknown(opportunity):
                    reasons.add("COMMONS_OPPORTUNITY_EVIDENCE_NOT_CURRENT")
                    supplemental = "UNKNOWN"
                elif opportunity.get("freshness") != "CURRENT":
                    reasons.add("COMMONS_OPPORTUNITY_FRESHNESS_UNSUPPORTED")
                    supplemental = "INVALID"
                elif opportunity.get("raw_state") == "UNKNOWN":
                    reasons.add("COMMONS_OPPORTUNITY_UNKNOWN")
                    supplemental = "UNKNOWN"
                elif opportunity.get("raw_state") == "NOT_COMPARABLE":
                    supplemental = "NOT_COMPARABLE"
                    reasons.add("COMMONS_OPPORTUNITY_NOT_COMPARABLE")
                elif opportunity.get("raw_state") == "UNAVAILABLE":
                    supplemental = "UNAVAILABLE"
                    reasons.add("COMMONS_OPPORTUNITY_UNAVAILABLE")
                elif opportunity.get("raw_state") == "AVAILABLE":
                    dependency = opportunity.get("dependency_relation")
                    if dependency == "INDEPENDENT_FOR_DECLARED_FAULT_MODEL":
                        supplemental = "AVAILABLE"
                    elif dependency == "SHARED_FAILURE_DOMAIN":
                        supplemental = "CORRELATED"
                        reasons.add("COMMONS_DEPENDENCY_SHARED")
                    elif dependency == "UNKNOWN":
                        supplemental = "UNKNOWN"
                        reasons.add("COMMONS_DEPENDENCY_UNKNOWN")
                    else:
                        supplemental = "INVALID"
                        reasons.add("COMMONS_DEPENDENCY_STATE_UNSUPPORTED")
                else:
                    supplemental = "INVALID"
                    reasons.add("COMMONS_OPPORTUNITY_STATE_UNSUPPORTED")
    else:
        if commons.get("applicable") is not False or "owner_receipt" in commons:
            reasons.add("COMMONS_RECEIPT_OUT_OF_SCOPE_FOR_HOUSEHOLD_ARM")
            supplemental = "INVALID"
        else:
            supplemental = "NOT_IN_SCOPE"

    # A malformed claim about allocation/delivery is invalid, but a hub never repairs a floor.
    if "ALLOCATION_CLAIM_OUT_OF_SCOPE" in reasons or "DELIVERY_CLAIM_OUT_OF_SCOPE" in reasons:
        floor_state = "INVALID"

    result["household_floor"] = floor_state
    result["supplemental_opportunity"] = supplemental
    if floor_state == "SATISFIED":
        result["overall"] = "FLOOR_SATISFIED"
    elif floor_state == "BLOCKED":
        result["overall"] = "BLOCKED_FLOOR"
    elif floor_state == "NOT_COMPARABLE":
        result["overall"] = "NOT_COMPARABLE"
    elif floor_state == "INVALID":
        result["overall"] = "INVALID"
    else:
        result["overall"] = "UNKNOWN_FLOOR"
    result["reason_codes"] = sorted(reasons)
    return result


def suite_comparability(cases: list[dict[str, Any]]) -> tuple[dict[str, bool], dict[str, list[str]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for case in cases:
        grouped[str(case.get("comparison_id", ""))].append(case)
    comparability: dict[str, bool] = {}
    failures: dict[str, list[str]] = {}
    for comparison_id, group in grouped.items():
        issues: list[str] = []
        if len(group) != len(ARMS) or {x.get("architecture") for x in group} != ARMS:
            issues.append("COMPARISON_ARM_SET_INCOMPLETE")
        if len({x.get("comparison_id") for x in group}) != 1:
            issues.append("COMPARISON_ID_MISMATCH")
        baseline_scope = group[0].get("scope")
        if any(x.get("scope") != baseline_scope for x in group[1:]):
            issues.append("COMPARISON_SCOPE_MISMATCH")
        commons_rows = [
            x for x in group if x.get("architecture") == "NEIGHBORHOOD_RESILIENCE_COMMONS"
        ]
        if len(commons_rows) == 1:
            opportunity = commons_rows[0].get("commons_opportunity", {})
            if opportunity.get("applicable") is not True or "owner_receipt" not in opportunity:
                issues.append("COMMONS_ARM_OPPORTUNITY_MISSING")
        for row in group:
            if row.get("architecture") != "NEIGHBORHOOD_RESILIENCE_COMMONS":
                opportunity = row.get("commons_opportunity", {})
                if opportunity.get("applicable") is not False or "owner_receipt" in opportunity:
                    issues.append("COMMONS_OPPORTUNITY_LEAKED_INTO_HOUSEHOLD_ARM")
        comparability[comparison_id] = not issues
        if issues:
            failures[comparison_id] = sorted(set(issues))
    return comparability, failures


def validate_corpus(fixture: dict[str, Any]) -> list[str]:
    failures: list[str] = []
    cases = fixture.get("cases", [])
    if fixture.get("execution_state") != "SYNTHETIC_REFERENCE_ONLY":
        failures.append("CLAIM_STATE_NOT_SYNTHETIC_ONLY")
    if len(cases) != 56 or len({x.get("case_id") for x in cases}) != len(cases):
        failures.append("CASE_COUNT_OR_IDENTITY_INVALID")
    if fixture.get("comparison_group_count") != 14:
        failures.append("COMPARISON_GROUP_COUNT_INVALID")
    if set(fixture.get("comparison_arms", [])) != ARMS:
        failures.append("COMPARISON_ARM_SET_INVALID")
    comparability, group_failures = suite_comparability(cases)
    for comparison_id, reasons in group_failures.items():
        failures.extend(f"{comparison_id}:{reason}" for reason in reasons)
    if len(comparability) != 14:
        failures.append("COMPARISON_GROUP_CARDINALITY_INVALID")

    evidence_ids: list[str] = []
    for case in cases:
        floor = case.get("household_floor")
        if isinstance(floor, dict) and isinstance(floor.get("evidence_id"), str):
            evidence_ids.append(floor["evidence_id"])
        opportunity = case.get("commons_opportunity", {}).get("owner_receipt")
        if isinstance(opportunity, dict) and isinstance(opportunity.get("evidence_id"), str):
            evidence_ids.append(opportunity["evidence_id"])
    duplicate_ids = sorted(x for x, count in Counter(evidence_ids).items() if count > 1)
    if duplicate_ids:
        failures.append("CORPUS_DUPLICATE_EVIDENCE_ID")

    # No non-commons row may declare an opportunity receipt, and every commons record is scoped.
    for case in cases:
        if case.get("allocation_state") != "NOT_EVALUATED":
            failures.append(f"{case.get('case_id')}:ALLOCATION_CLAIM_OUT_OF_SCOPE")
        if case.get("delivery_state") != "NOT_MEASURED":
            failures.append(f"{case.get('case_id')}:DELIVERY_CLAIM_OUT_OF_SCOPE")
    return failures


def verify_fixture(fixture: dict[str, Any]) -> tuple[list[dict[str, Any]], list[str]]:
    cases = fixture.get("cases", [])
    failures = validate_corpus(fixture)
    comparability, _ = suite_comparability(cases)
    results = []
    for case in cases:
        result = evaluate_case(
            case,
            group_comparable=comparability.get(str(case.get("comparison_id", "")), False),
        )
        expected = case.get("expected", {})
        for field in ("comparison_state", "household_floor", "supplemental_opportunity", "overall"):
            if result.get(field) != expected.get(field):
                failures.append(
                    f"{case.get('case_id')}:{field}:expected={expected.get(field)}:actual={result.get(field)}"
                )
        if sorted(result.get("reason_codes", [])) != sorted(expected.get("reason_codes", [])):
            failures.append(
                f"{case.get('case_id')}:reason-codes-expected={expected.get('reason_codes', [])}:"
                f"actual={result.get('reason_codes', [])}"
            )
        results.append(result)

    positive = any(
        x.get("architecture") == "NEIGHBORHOOD_RESILIENCE_COMMONS"
        and x.get("expected", {}).get("household_floor") == "SATISFIED"
        and x.get("expected", {}).get("supplemental_opportunity") == "AVAILABLE"
        for x in cases
    )
    negative = any(x.get("expected", {}).get("household_floor") == "BLOCKED" for x in cases)
    unknown = any(x.get("expected", {}).get("household_floor") == "UNKNOWN" for x in cases)
    if not positive:
        failures.append("POSITIVE_CONTROL_MISSING")
    if not negative:
        failures.append("NEGATIVE_BLOCK_CONTROL_MISSING")
    if not unknown:
        failures.append("UNKNOWN_EVIDENCE_CONTROL_MISSING")
    return results, failures


def main() -> int:
    parser = argparse.ArgumentParser()
    base = Path(__file__).resolve().parents[2]
    parser.add_argument(
        "--fixture",
        type=Path,
        default=base / "docs/research/neighborhood-resilience-commons/"
        "NEIGHBORHOOD_COMMONS_SERVICE_BOUNDARY_CASES_V0_1.json",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=base / "docs/research/neighborhood-resilience-commons/"
        "NEIGHBORHOOD_COMMONS_SERVICE_BOUNDARY_CASES_V0_1.schema.json",
    )
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    try:
        fixture = load_strict(args.fixture)
        schema = load_strict(args.schema)
        schema_failures = validate_schema_instance(fixture, schema)
        results, failures = verify_fixture(fixture)
        failures.extend(f"SCHEMA:{x}" for x in schema_failures)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    counts = {
        state: sum(x["overall"] == state for x in results)
        for state in ("FLOOR_SATISFIED", "BLOCKED_FLOOR", "UNKNOWN_FLOOR",
                      "NOT_COMPARABLE", "INVALID")
    }
    receipt = {
        "study_id": fixture.get("study_id"),
        "source_revision": os.environ.get(
            "COMMONS_SOURCE_SHA", os.environ.get("GITHUB_SHA", "UNBOUND")
        ),
        "fixture_sha256": hashlib.sha256(args.fixture.read_bytes()).hexdigest(),
        "schema_sha256": hashlib.sha256(args.schema.read_bytes()).hexdigest(),
        "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "comparison_group_count": fixture.get("comparison_group_count"),
        "case_count": len(results),
        "counts": counts,
        "failures": failures,
        "results": results,
        "claim_ceiling": fixture.get("claim_ceiling"),
    }
    rendered = json.dumps(receipt, sort_keys=True, indent=2) + "\n"
    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(rendered, encoding="utf-8")
    print(rendered)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
