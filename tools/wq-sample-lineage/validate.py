#!/usr/bin/env python3
"""Fail-closed validator for typed water-quality sample lineage fixtures."""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict, deque
from datetime import datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

PHYSICAL_TYPES = {"sample", "composite_sample", "aliquot"}
NON_GRAPH_EVENTS = {"TRANSFERRED", "RECEIVED"}
HARD_REASONS = {
    "duplicate_entity_id",
    "entity_identity_collision",
    "lineage_entity_reference_missing",
    "event_cardinality_or_type_invalid",
    "lineage_cycle",
    "timezone_assumed_without_evidence",
    "event_order_inversion",
    "result_link_not_physical_sample",
    "result_sample_lineage_mismatch",
    "split_cardinality_invalid",
}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def parse_time(value: str | None) -> datetime | None:
    if value is None:
        return None
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    return datetime.fromisoformat(normalized)


def _has_path(graph: dict[str, set[str]], start: str, end: str) -> bool:
    if start == end:
        return True
    seen = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in graph.get(current, set()):
            if neighbor == end:
                return True
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    return False


def _has_cycle(graph: dict[str, set[str]], nodes: set[str]) -> bool:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> bool:
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for neighbor in graph.get(node, set()):
            if visit(neighbor):
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    return any(visit(node) for node in nodes if node not in visited)


def evaluate_case(case: dict[str, Any]) -> dict[str, Any]:
    reasons: set[str] = set()
    entities = case["entities"]
    by_id: dict[str, dict[str, Any]] = {}
    identity_keys: set[tuple[str, str, str]] = set()

    for entity in entities:
        entity_id = entity["entity_id"]
        if entity_id in by_id:
            reasons.add("duplicate_entity_id")
            continue
        by_id[entity_id] = entity
        identity_key = (
            entity["entity_type"],
            entity["provider_namespace"],
            entity["external_id"],
        )
        if identity_key in identity_keys:
            reasons.add("entity_identity_collision")
        identity_keys.add(identity_key)

    graph: dict[str, set[str]] = defaultdict(set)
    nodes = set(by_id)
    latest_created: dict[str, datetime] = {}
    seen_event_ids: set[str] = set()
    event_types: set[str] = set()

    physical_input_types = PHYSICAL_TYPES
    for event in case["events"]:
        event_id = event["event_id"]
        if event_id in seen_event_ids:
            reasons.add("duplicate_event_id")
        seen_event_ids.add(event_id)
        event_type = event["event_type"]
        event_types.add(event_type)
        source_ids = event["source_entity_ids"]
        target_ids = event["target_entity_ids"]

        if any(entity_id not in by_id for entity_id in source_ids + target_ids):
            reasons.add("lineage_entity_reference_missing")
            continue

        if event["occurred_at"] is not None:
            if event["timezone_evidence"] == "assumed":
                reasons.add("timezone_assumed_without_evidence")
            elif event["timezone_evidence"] == "missing":
                reasons.add("timezone_evidence_missing")
        elif event["timezone_evidence"] in {"missing", "assumed"}:
            reasons.add("timezone_evidence_missing")

        event_time = parse_time(event["occurred_at"])
        if event_time is not None:
            for source_id in source_ids:
                prior_time = latest_created.get(source_id)
                if prior_time is not None and event_time < prior_time:
                    reasons.add("event_order_inversion")

        source_types = [by_id[x]["entity_type"] for x in source_ids]
        target_types = [by_id[x]["entity_type"] for x in target_ids]
        valid = True

        if event_type == "COLLECTED":
            valid = (
                len(source_ids) == 1
                and len(target_ids) == 1
                and source_types == ["sampling_feature"]
                and target_types == ["sample"]
            )
        elif event_type == "COMPOSITED":
            valid = (
                len(source_ids) >= 2
                and len(target_ids) == 1
                and all(x in physical_input_types for x in source_types)
                and target_types == ["composite_sample"]
            )
        elif event_type == "SPLIT":
            valid = (
                len(source_ids) == 1
                and len(target_ids) >= 2
                and source_types[0] in physical_input_types
                and all(x == "aliquot" for x in target_types)
                and len(set(target_ids)) == len(target_ids)
                and source_ids[0] not in target_ids
            )
            if not valid:
                reasons.add("split_cardinality_invalid")
        elif event_type in {"FILTERED", "PRESERVED", "PREPARED"}:
            valid = (
                len(source_ids) == 1
                and len(target_ids) == 1
                and source_types[0] in physical_input_types
                and target_types[0] in {"aliquot", "sample"}
            )
        elif event_type == "ANALYZED":
            valid = (
                len(source_ids) == 1
                and len(target_ids) == 1
                and source_types[0] in physical_input_types
                and target_types == ["lab_accession"]
            )
            if event["procedure_uri"] is None:
                reasons.add("analysis_procedure_missing")
        elif event_type == "REPORTED":
            valid = (
                len(source_ids) == 1
                and len(target_ids) == 1
                and source_types == ["lab_accession"]
                and target_types == ["observation"]
            )
        elif event_type in {"TRANSFERRED", "RECEIVED"}:
            valid = (
                len(source_ids) == 1
                and len(target_ids) == 1
                and source_ids[0] == target_ids[0]
                and source_types[0] in physical_input_types
            )
            if event_type == "TRANSFERRED" and (
                not event["actor_from"] or not event["actor_to"]
            ):
                reasons.add("custody_actor_missing")
            if event_type == "RECEIVED" and not event["actor_to"]:
                reasons.add("custody_actor_missing")

        if not valid:
            reasons.add("event_cardinality_or_type_invalid")

        if event_type not in NON_GRAPH_EVENTS:
            for source_id in source_ids:
                for target_id in target_ids:
                    graph[source_id].add(target_id)
        if event_time is not None:
            for target_id in target_ids:
                latest_created[target_id] = max(
                    latest_created.get(target_id, event_time), event_time
                )

    if _has_cycle(graph, nodes):
        reasons.add("lineage_cycle")

    missing_required = set(case["required_event_types"]) - event_types
    if missing_required.intersection({"TRANSFERRED", "RECEIVED"}):
        reasons.add("required_custody_event_missing")
    if missing_required - {"TRANSFERRED", "RECEIVED"}:
        reasons.add("required_lineage_event_missing")

    for link in case["result_links"]:
        observation_id = link["observation_entity_id"]
        sample_id = link["sample_entity_id"]
        if observation_id not in by_id or sample_id not in by_id:
            reasons.add("lineage_entity_reference_missing")
            continue
        if by_id[observation_id]["entity_type"] != "observation":
            reasons.add("result_link_not_observation")
        if by_id[sample_id]["entity_type"] not in PHYSICAL_TYPES:
            reasons.add("result_link_not_physical_sample")
        if (
            by_id[observation_id]["entity_type"] == "observation"
            and by_id[sample_id]["entity_type"] in PHYSICAL_TYPES
            and not _has_path(graph, sample_id, observation_id)
        ):
            other_physical_roots = [
                entity_id
                for entity_id, entity in by_id.items()
                if entity["entity_type"] in PHYSICAL_TYPES
                and _has_path(graph, entity_id, observation_id)
            ]
            if other_physical_roots:
                reasons.add("result_sample_lineage_mismatch")
            else:
                reasons.add("result_lineage_unresolved")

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
        if actual["status"] != case["expected_status"]:
            messages.append(
                f"$.cases[{case['case_id']}].status: expected "
                f"{case['expected_status']} got {actual['status']}"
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
        default=root / "schemas/wq-sample-lineage-v0.1.schema.json",
    )
    parser.add_argument(
        "--fixture", type=Path,
        default=root / "research/water-infrastructure/WQ_SAMPLE_LINEAGE_FIXTURE_V0_1.json",
    )
    args = parser.parse_args()
    try:
        schema = load_json(args.schema)
        fixture = load_json(args.fixture)
        errors = validate_fixture(schema, fixture)
    except (OSError, ValueError) as exc:
        print(f"WQ-SL validation: ERROR: {exc}", file=sys.stderr)
        return 2

    if errors:
        print("WQ-SL validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    counts = {
        status: sum(case["expected_status"] == status for case in fixture["cases"])
        for status in ("PRESERVE", "INVESTIGATE", "REJECT")
    }
    print(
        "WQ-SL validation: PASS "
        f"({len(fixture['cases'])} cases; "
        f"PRESERVE={counts['PRESERVE']}, INVESTIGATE={counts['INVESTIGATE']}, "
        f"REJECT={counts['REJECT']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
