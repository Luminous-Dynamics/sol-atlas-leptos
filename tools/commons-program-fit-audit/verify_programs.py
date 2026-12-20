#!/usr/bin/env python3
"""Design-time Commons programme-fit reference evaluator.

This is a narrow synthetic benchmark oracle, not a booking or certification system.
It consumes declared owner evidence; it never creates evidence or assigns residents.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ARMS = {
    "DEDICATED_SINGLE_USE", "CONCURRENT_CO_USE",
    "SEQUENTIAL_TIME_SHARE", "HYBRID_ZONED_SHARED",
}
CURRENT = "CURRENT"


def _strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_strict(path: Path) -> Any:
    def reject_constant(value: str) -> None:
        raise ValueError(f"non-standard JSON constant: {value}")
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_strict_object,
        parse_constant=reject_constant,
    )


def _evidence_problem(evidence: dict[str, Any] | None, scope_id: str) -> str | None:
    if not isinstance(evidence, dict):
        return "EVIDENCE_MISSING"
    if evidence.get("scope_id") != scope_id:
        return "EVIDENCE_SCOPE_MISMATCH"
    if evidence.get("state") not in (CURRENT, "PASS", "BLOCKED"):
        return "EVIDENCE_NOT_CURRENT"
    return None


def _pair_map(case: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    out = {}
    for item in case.get("compatibility", []):
        ids = item.get("activity_ids", [])
        if len(ids) == 2:
            out[tuple(sorted(ids))] = item
    return out


def evaluate_case(case: dict[str, Any]) -> dict[str, Any]:
    """Return ACCEPT/BLOCK/UNKNOWN/INVALID with all reason codes."""
    invalid: set[str] = set()
    blocked: set[str] = set()
    unknown: set[str] = set()
    scope = case.get("scope", {})
    scope_id = scope.get("scope_id")
    if not scope_id:
        invalid.add("SCOPE_ID_MISSING")

    activities_list = case.get("activities", [])
    activity_ids = [x.get("activity_id") for x in activities_list]
    if len(activity_ids) != len(set(activity_ids)) or None in activity_ids:
        invalid.add("DUPLICATE_OR_MISSING_ACTIVITY_ID")
    activities = {x["activity_id"]: x for x in activities_list if x.get("activity_id")}
    rooms_list = case.get("rooms", [])
    room_ids = [x.get("room_id") for x in rooms_list]
    if len(room_ids) != len(set(room_ids)) or None in room_ids:
        invalid.add("DUPLICATE_OR_MISSING_ROOM_ID")
    rooms = {x["room_id"]: x for x in rooms_list if x.get("room_id")}

    assignments = case.get("assignments", [])
    assigned_ids = [x.get("activity_id") for x in assignments]
    if len(assigned_ids) != len(set(assigned_ids)):
        invalid.add("ACTIVITY_ASSIGNED_MORE_THAN_ONCE")
    if set(assigned_ids) != set(activity_ids):
        invalid.add("ACTIVITY_ASSIGNMENT_SET_MISMATCH")

    if invalid:
        return {"case_id": case.get("case_id"), "disposition": "INVALID",
                "reason_codes": sorted(invalid)}

    assignment_by_activity: dict[str, dict[str, Any]] = {}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for assignment in assignments:
        activity_id = assignment["activity_id"]
        room_id = assignment.get("room_id")
        activity = activities[activity_id]
        room = rooms.get(room_id)
        if room is None:
            invalid.add("ASSIGNED_ROOM_MISSING")
            continue
        start = assignment.get("start_minute")
        end = assignment.get("end_minute")
        duration = activity.get("required_minutes")
        if (not isinstance(start, int) or not isinstance(end, int)
                or start < 0 or end <= start
                or end > scope.get("programme_window_minutes", -1)):
            invalid.add("INVALID_PROGRAMME_INTERVAL")
            continue
        if end - start < duration:
            blocked.add("ACTIVITY_DURATION_UNDERSERVED")
        assignment_by_activity[activity_id] = assignment
        grouped[room_id].append(assignment)

        if not set(activity.get("required_capabilities", [])).issubset(
                set(room.get("capabilities", []))):
            blocked.add("ROOM_CAPABILITY_MISSING")

        if room.get("state", CURRENT) != CURRENT:
            unknown.add("ROOM_EVIDENCE_NOT_CURRENT")

        cap = room.get("capacity_evidence", {})
        problem = _evidence_problem(cap, scope_id)
        if problem:
            unknown.add(problem)
        elif activity.get("demand_people", 0) > cap.get("max_people", -1):
            blocked.add("ROOM_CAPACITY_INSUFFICIENT")

        for field in ("accessibility_evidence", "egress_evidence"):
            evidence = room.get(field)
            problem = _evidence_problem(evidence, scope_id)
            if problem:
                unknown.add(problem)
            elif evidence.get("state") == "BLOCKED":
                blocked.add("SHARED_ROOM_ACCESS_OR_EGRESS_BLOCKED")
            elif evidence.get("state") != "PASS":
                unknown.add("ACCESS_OR_EGRESS_NOT_QUALIFIED")

    pair_map = _pair_map(case)
    transition_map = {
        (x.get("from_activity"), x.get("to_activity")): x
        for x in case.get("transitions", [])
    }

    for room_id, blocks in grouped.items():
        room = rooms[room_id]
        # Sweep every boundary to calculate the maximum simultaneous demand.
        boundaries = sorted({x["start_minute"] for x in blocks}
                            | {x["end_minute"] for x in blocks})
        cap = room.get("capacity_evidence", {}).get("max_people", -1)
        for left, right in zip(boundaries, boundaries[1:]):
            if right <= left:
                continue
            active = [x for x in blocks
                      if x["start_minute"] < right and x["end_minute"] > left]
            if len(active) > 1:
                total = sum(activities[x["activity_id"]]["demand_people"]
                            for x in active)
                if total > cap:
                    blocked.add("SIMULTANEOUS_CAPACITY_EXCEEDED")
                for i, first in enumerate(active):
                    for second in active[i + 1:]:
                        key = tuple(sorted((first["activity_id"], second["activity_id"])))
                        compatibility = pair_map.get(key)
                        if compatibility is None:
                            unknown.add("COMPATIBILITY_EVIDENCE_MISSING")
                            continue
                        problem = _evidence_problem(
                            compatibility.get("evidence"), scope_id)
                        if problem:
                            unknown.add("COMPATIBILITY_EVIDENCE_NOT_CURRENT")
                            continue
                        if compatibility.get("concurrent_disposition") != "CO_USE_COMPATIBLE":
                            blocked.add("CO_USE_REQUIRES_SEPARATION"
                                        if compatibility.get("concurrent_disposition")
                                        == "SEPARATION_REQUIRED"
                                        else "CO_USE_NOT_AUTHORIZED")
        # Sequential changes within the same room require explicit transition evidence.
        ordered = sorted(blocks, key=lambda x: (x["start_minute"], x["end_minute"]))
        for previous, following in zip(ordered, ordered[1:]):
            if following["start_minute"] < previous["end_minute"]:
                continue
            from_id, to_id = previous["activity_id"], following["activity_id"]
            key = tuple(sorted((from_id, to_id)))
            compatibility = pair_map.get(key)
            if compatibility is None:
                unknown.add("COMPATIBILITY_EVIDENCE_MISSING")
            else:
                problem = _evidence_problem(compatibility.get("evidence"), scope_id)
                if problem:
                    unknown.add("COMPATIBILITY_EVIDENCE_NOT_CURRENT")
                elif compatibility.get("time_share_disposition") != "ALLOWED":
                    blocked.add("TIME_SHARE_NOT_AUTHORIZED")
            transition = transition_map.get((from_id, to_id))
            if transition is None:
                unknown.add("TRANSITION_EVIDENCE_MISSING")
                continue
            problem = _evidence_problem(transition.get("evidence"), scope_id)
            if problem:
                unknown.add("TRANSITION_EVIDENCE_UNKNOWN")
                continue
            if transition.get("operator_state") != "AVAILABLE":
                if transition.get("operator_state") == "UNAVAILABLE":
                    blocked.add("TRANSITION_OPERATOR_UNAVAILABLE")
                else:
                    unknown.add("TRANSITION_OPERATOR_UNKNOWN")
            required_gap = sum(transition.get(field, 0) for field in (
                "setup_minutes", "teardown_minutes",
                "cleaning_minutes", "inspection_minutes"))
            gap = following["start_minute"] - previous["end_minute"]
            if gap < required_gap:
                blocked.add("CHANGEOVER_WINDOW_INSUFFICIENT")
            storage = room.get("storage_evidence", {})
            problem = _evidence_problem(storage, scope_id)
            if problem:
                unknown.add("STORAGE_EVIDENCE_NOT_CURRENT")
            elif transition.get("storage_required_units", 0) > storage.get(
                    "capacity_units", -1):
                blocked.add("TRANSITION_STORAGE_INSUFFICIENT")

    if invalid:
        disposition = "INVALID"
        reasons = invalid | blocked | unknown
    elif blocked:
        disposition = "BLOCK"
        reasons = blocked | unknown
    elif unknown:
        disposition = "UNKNOWN"
        reasons = unknown
    else:
        disposition = "ACCEPT"
        reasons = set()
    return {"case_id": case.get("case_id"), "disposition": disposition,
            "reason_codes": sorted(reasons)}


def suite_comparability(cases: list[dict[str, Any]]) -> dict[str, list[str]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for case in cases:
        grouped[case.get("scenario_id", "")].append(case)
    failures: dict[str, list[str]] = {}
    for scenario_id, group in grouped.items():
        arms = [x.get("arm") for x in group]
        if len(arms) != len(ARMS) or set(arms) != ARMS:
            failures[scenario_id] = ["COMPARISON_ARM_SET_INCOMPLETE"]
            continue
        baseline_scope = group[0].get("scope")
        baseline_activities = group[0].get("activities")
        for case in group[1:]:
            if case.get("scope") != baseline_scope:
                failures.setdefault(scenario_id, []).append("COMMON_SCOPE_MISMATCH")
            if case.get("activities") != baseline_activities:
                failures.setdefault(scenario_id, []).append("ACTIVITY_BASKET_MISMATCH")
    return failures


def verify_fixture(fixture: dict[str, Any]) -> tuple[list[dict[str, Any]], list[str]]:
    cases = fixture.get("cases", [])
    failures = []
    if fixture.get("execution_state") != "SYNTHETIC_REFERENCE_ONLY":
        failures.append("CLAIM_STATE_NOT_SYNTHETIC_ONLY")
    if len(cases) != 32 or len({x.get("case_id") for x in cases}) != len(cases):
        failures.append("CASE_COUNT_OR_IDENTITY_INVALID")
    if set(fixture.get("comparison_arms", [])) != ARMS:
        failures.append("COMPARISON_ARM_SET_INVALID")
    for scenario_id, reasons in suite_comparability(cases).items():
        failures.extend(f"{scenario_id}:{x}" for x in reasons)
    results = []
    for case in cases:
        result = evaluate_case(case)
        if result["disposition"] != case.get("expected_disposition"):
            failures.append(
                f'{case.get("case_id")}:expected={case.get("expected_disposition")}'
                f':actual={result["disposition"]}'
            )
        if sorted(result["reason_codes"]) != sorted(case.get("expected_reason_codes", [])):
            failures.append(
                f'{case.get("case_id")}:reason-codes-expected='
                f'{case.get("expected_reason_codes", [])}:actual={result["reason_codes"]}'
            )
        results.append(result)
    if not any(x["disposition"] == "ACCEPT" for x in results):
        failures.append("POSITIVE_CONTROL_MISSING")
    if not any(x["disposition"] == "BLOCK" for x in results):
        failures.append("NEGATIVE_BLOCK_CONTROL_MISSING")
    if not any(x["disposition"] == "UNKNOWN" for x in results):
        failures.append("UNKNOWN_EVIDENCE_CONTROL_MISSING")
    return results, failures



def validate_schema_instance(instance: Any, schema: dict[str, Any]) -> list[str]:
    """Validate the benchmark's closed Draft 2020-12 subset, including local $defs refs."""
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
            return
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
                extras = set(value) - set(props)
                for key in sorted(extras):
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
        elif typ is not None:
            errors.append(f"{path}: unsupported schema type {typ!r}")

    visit(instance, schema, "$")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", type=Path, default=Path(__file__).resolve().parents[2] /
        "docs/research/adaptive-commons-programming/COMMONS_PROGRAM_FIT_CASES_V0_1.json")
    parser.add_argument("--schema", type=Path, default=Path(__file__).resolve().parents[2] /
        "docs/research/adaptive-commons-programming/COMMONS_PROGRAM_FIT_CASES_V0_1.schema.json")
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
    counts = {state: sum(x["disposition"] == state for x in results)
              for state in ("ACCEPT", "BLOCK", "UNKNOWN", "INVALID")}
    receipt = {
        "study_id": fixture.get("study_id"),
        "source_revision": os.environ.get("COMMONS_SOURCE_SHA", os.environ.get("GITHUB_SHA", "UNBOUND")),
        "fixture_sha256": hashlib.sha256(args.fixture.read_bytes()).hexdigest(),
        "schema_sha256": hashlib.sha256(args.schema.read_bytes()).hexdigest(),
        "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "counts": counts,
        "case_count": len(results),
        "failures": failures,
        "results": results,
        "claim_ceiling": fixture.get("claim_ceiling"),
    }
    rendered = json.dumps(receipt, sort_keys=True, indent=2) + "\n"
    if args.receipt:
        args.receipt.write_text(rendered, encoding="utf-8")
    print(rendered)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
