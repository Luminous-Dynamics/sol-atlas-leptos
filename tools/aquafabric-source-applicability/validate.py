#!/usr/bin/env python3
"""Task-specific, fail-closed metadata applicability reference; not a data-quality engine."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

STATE_RANK = {
    "metadata_only": 0,
    "sample_downloaded": 1,
    "ingested_not_validated": 2,
    "independently_validated": 3,
}
REGION_ANCESTORS = {
    "gauteng": ("south_africa", "africa"),
    "limpopo": ("south_africa", "africa"),
    "south_africa": ("africa",),
}
HARD_REJECTIONS = {
    "scope_prohibited",
    "claim_scope_not_permitted",
    "region_not_covered",
    "spatial_support_incompatible",
    "spatial_resolution_too_coarse",
    "temporal_support_incompatible",
    "temporal_support_too_coarse",
    "requested_period_outside_source_extent",
}

class ContractError(ValueError):
    pass

def covers_region(source: dict[str, Any], target: str) -> bool | None:
    status = source["coverage_status"]
    if status in {"unknown", "partial"}:
        # Partial coverage cannot establish complete applicability for a target
        # region without a more granular geometry intersection.
        return None
    accepted = set(source["coverage_regions"])
    lineage = (target,) + REGION_ANCESTORS.get(target, ())
    if "global" in accepted or any(item in accepted for item in lineage):
        return True
    return False if status == "known" else None

def evaluate(source: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
    reasons: set[str] = set()
    scope = task["claim_scope"]

    if scope in source["prohibited_claim_scopes"]:
        reasons.add("scope_prohibited")
    elif scope not in source["permitted_claim_scopes"]:
        reasons.add("claim_scope_not_permitted")

    coverage = covers_region(source, task["target_region"])
    if coverage is None:
        reasons.add("region_coverage_unknown" if source["coverage_status"] == "unknown" else "region_coverage_partial")
    elif not coverage:
        reasons.add("region_not_covered")

    target_scale = task["target_scale"]
    if not source["supported_target_scales"]:
        reasons.add("spatial_support_unknown")
    elif target_scale not in source["supported_target_scales"]:
        reasons.add("spatial_support_incompatible")

    max_resolution = task["max_spatial_resolution_m"]
    source_resolution = source["nominal_spatial_resolution_m"]
    if max_resolution is not None:
        if source_resolution is None:
            reasons.add("spatial_resolution_unknown")
        elif source_resolution > max_resolution:
            reasons.add("spatial_resolution_too_coarse")

    temporal_requirement = task["temporal_requirement"]
    source_temporal = source["temporal_support_kind"]
    if temporal_requirement == "static":
        if source_temporal == "unknown":
            reasons.add("temporal_support_unknown")
        elif source_temporal != "static":
            reasons.add("temporal_support_incompatible")
    elif temporal_requirement == "time_series":
        if source_temporal == "unknown":
            reasons.add("temporal_support_unknown")
        elif source_temporal == "static":
            reasons.add("temporal_support_incompatible")
        else:
            source_interval = source["temporal_support_seconds"]
            max_interval = task["max_temporal_interval_seconds"]
            if source_interval is None:
                reasons.add("temporal_support_unknown")
            elif max_interval is not None and source_interval > max_interval:
                reasons.add("temporal_support_too_coarse")

    period_start = task["requested_period_start"]
    period_end = task["requested_period_end"]
    if (period_start is None) != (period_end is None):
        reasons.add("requested_period_incomplete")
    elif period_start is not None and period_end is not None:
        extent_status = source["temporal_extent_status"]
        if extent_status == "known":
            source_start = source["temporal_extent_start"]
            source_end = source["temporal_extent_end"]
            if period_start < source_start or period_end > source_end:
                reasons.add("requested_period_outside_source_extent")
        elif extent_status == "ongoing_unverified":
            if period_start < source["temporal_extent_start"]:
                reasons.add("requested_period_outside_source_extent")
            else:
                reasons.add("temporal_extent_unknown")
        elif extent_status == "static_reference":
            reasons.add("temporal_support_incompatible")
        else:
            reasons.add("temporal_extent_unknown")

    if STATE_RANK[source["source_state"]] < STATE_RANK[task["minimum_source_state"]]:
        reasons.add("source_state_below_minimum")
    if task["requires_version_pin"] and not source["version_pinned"]:
        reasons.add("product_version_unpinned")

    if task["payload_access_requested"]:
        licence = source["licence_state"]
        if licence in {"product_specific_review_required", "portal_or_request_terms", "unknown"}:
            reasons.add("licence_review_required")
        elif licence == "open_attribution_required" and not task["attribution_acknowledged"]:
            reasons.add("attribution_not_acknowledged")

    ordered = sorted(reasons)
    if reasons & HARD_REJECTIONS:
        disposition = "REJECT"
    elif reasons:
        disposition = "INVESTIGATE"
    else:
        disposition = "SCREENING_CANDIDATE"

    return {
        "disposition": disposition,
        "reason_codes": ordered,
        "claim_ceiling": "SOURCE_METADATA_SCREENING_ONLY",
    }

def validate_benchmark(schema: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(fixture),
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

    for index, source in enumerate(fixture["sources"]):
        status = source["temporal_extent_status"]
        start = source["temporal_extent_start"]
        end = source["temporal_extent_end"]
        if status == "known":
            if start is None or end is None or end < start:
                messages.append(f"$.sources[{index}]: known temporal extent requires ordered start/end dates")
        elif status == "ongoing_unverified":
            if start is None or end is not None:
                messages.append(f"$.sources[{index}]: ongoing_unverified extent requires start and null end")
        elif start is not None or end is not None:
            messages.append(f"$.sources[{index}]: unknown/static extent must not invent start/end dates")
    if messages:
        return messages

    source_by_id = {source["profile_id"]: source for source in fixture["sources"]}
    if len(source_by_id) != len(fixture["sources"]):
        return ["$.sources: duplicate profile_id"]
    case_ids = [case["case_id"] for case in fixture["cases"]]
    if len(case_ids) != len(set(case_ids)):
        return ["$.cases: duplicate case_id"]

    for case in fixture["cases"]:
        source = source_by_id.get(case["source_profile_id"])
        if source is None:
            messages.append(f"$.cases[{case['case_id']}]: unknown source_profile_id")
            continue
        period_start = case["task"]["requested_period_start"]
        period_end = case["task"]["requested_period_end"]
        if period_start is not None and period_end is not None and period_end < period_start:
            messages.append(f"$.cases[{case['case_id']}]: requested period end precedes start")
            continue
        actual = evaluate(source, case["task"])
        if actual["disposition"] != case["expected_disposition"]:
            messages.append(
                f"$.cases[{case['case_id']}]: disposition expected "
                f"{case['expected_disposition']} got {actual['disposition']}"
            )
        if actual["reason_codes"] != sorted(case["expected_reason_codes"]):
            messages.append(
                f"$.cases[{case['case_id']}]: reason codes expected "
                f"{sorted(case['expected_reason_codes'])} got {actual['reason_codes']}"
            )
        if actual["claim_ceiling"] != "SOURCE_METADATA_SCREENING_ONLY":
            messages.append(f"$.cases[{case['case_id']}]: invalid claim ceiling")
    return messages

def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, default=root / "schemas/hydrological-source-applicability-benchmark-v0.1.schema.json")
    parser.add_argument("--fixture", type=Path, default=root / "research/water-infrastructure/HYDROLOGICAL_SOURCE_APPLICABILITY_FIXTURE_V0_1.json")
    args = parser.parse_args()
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        fixture = json.loads(args.fixture.read_text(encoding="utf-8"))
        errors = validate_benchmark(schema, fixture)
    except (OSError, json.JSONDecodeError, ContractError, ValueError) as exc:
        print(f"Hydrological source applicability: ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("Hydrological source applicability: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    counts = {name: 0 for name in ("SCREENING_CANDIDATE", "INVESTIGATE", "REJECT")}
    for case in fixture["cases"]:
        counts[case["expected_disposition"]] += 1
    print(
        "Hydrological source applicability: PASS "
        f"({len(fixture['sources'])} source profiles; {len(fixture['cases'])} frozen cases; "
        f"{counts}; claim ceiling=SOURCE_METADATA_SCREENING_ONLY)"
    )
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
