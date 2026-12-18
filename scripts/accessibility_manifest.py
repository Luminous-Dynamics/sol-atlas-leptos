#!/usr/bin/env python3
"""Fail-closed audit of an accessibility matrix against an independent cohort manifest.

The manifest must declare the expected origin universe, opportunity universe,
mode/time cohorts, source snapshots and exact matrix SHA-256. This detects rows
or entire origins/opportunities silently omitted from the matrix. It cannot prove
that a manifest itself is complete; that requires source-owner reconciliation
and independent review.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse
from typing import Any

REQUIRED_COLUMNS = {
    "origin_id", "population", "equity_group", "opportunity_id",
    "opportunity_type", "opportunity_weight", "mode", "time_period",
    "candidate_status", "candidate_p50_min", "candidate_p90_min",
    "reference_status", "reference_p50_min", "reference_p90_min",
}
STATUS_VALUES = {"reachable", "unreachable", "unknown"}


class ManifestAuditError(ValueError):
    """Raised when a manifest or matrix cannot be safely reconciled."""


def _fail(condition: bool, message: str) -> None:
    if not condition:
        raise ManifestAuditError(message)


def _finite_positive(value: Any, label: str) -> float:
    _fail(isinstance(value, (int, float)) and not isinstance(value, bool), f"{label} must be numeric")
    parsed = float(value)
    _fail(math.isfinite(parsed) and parsed > 0, f"{label} must be finite and > 0")
    return parsed


def _iso_date(value: Any, label: str) -> None:
    _fail(isinstance(value, str), f"{label} must be an ISO date string")
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ManifestAuditError(f"{label} must be an ISO date") from exc


def _iso_datetime(value: Any, label: str) -> None:
    _fail(isinstance(value, str), f"{label} must be an ISO-8601 datetime")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ManifestAuditError(f"{label} must be an ISO-8601 datetime") from exc
    _fail(parsed.tzinfo is not None, f"{label} must include a timezone")


def _sha256(value: Any, label: str) -> str:
    _fail(isinstance(value, str) and len(value) == 64, f"{label} must be a 64-character SHA-256 hex digest")
    _fail(all(ch in "0123456789abcdefABCDEF" for ch in value), f"{label} must be hexadecimal")
    return value.lower()


def _source(source: Any, label: str) -> dict[str, Any]:
    _fail(isinstance(source, dict), f"{label} source metadata must be an object")
    uri = source.get("source_uri")
    _fail(isinstance(uri, str) and urlparse(uri).scheme in {"https", "http"} and bool(urlparse(uri).netloc),
          f"{label}.source_uri must be an absolute HTTP(S) URI")
    _iso_datetime(source.get("retrieved_at"), f"{label}.retrieved_at")
    if source.get("publication_date") is not None:
        _iso_date(source.get("publication_date"), f"{label}.publication_date")
        published = date.fromisoformat(source["publication_date"])
        retrieved = datetime.fromisoformat(source["retrieved_at"].replace("Z", "+00:00"))
        _fail(published <= retrieved.date(), f"{label}.publication_date cannot be after retrieved_at")
    digest = _sha256(source.get("snapshot_sha256"), f"{label}.snapshot_sha256")
    licence = source.get("licence")
    _fail(isinstance(licence, str) and bool(licence.strip()), f"{label}.licence must be explicit (use 'unknown' if unresolved)")
    scope = source.get("spatial_scope")
    _fail(isinstance(scope, str) and bool(scope.strip()), f"{label}.spatial_scope is required")
    base_year = source.get("base_year")
    _fail(isinstance(base_year, int) and not isinstance(base_year, bool) and 1900 <= base_year <= 2200,
          f"{label}.base_year must be a plausible integer year")
    return {
        "source_uri": uri, "publication_date": source.get("publication_date"),
        "retrieved_at": source["retrieved_at"], "snapshot_sha256": digest,
        "licence": licence, "spatial_scope": scope, "base_year": base_year,
    }


def _read_matrix(csv_path: Path) -> tuple[list[dict[str, str]], str]:
    raw = csv_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        _fail(not missing, "matrix missing columns: " + ", ".join(sorted(missing)))
        rows = list(reader)
    _fail(bool(rows), "matrix contains no data rows")
    return rows, digest


def audit_input_manifest(csv_path: Path, manifest_path: Path) -> dict[str, Any]:
    """Validate an origin-opportunity matrix against its independent universe manifest."""
    try:
        manifest_raw = manifest_path.read_bytes()
        manifest = json.loads(manifest_raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManifestAuditError(f"cannot read manifest: {exc}") from exc
    _fail(isinstance(manifest, dict), "manifest root must be an object")
    _fail(manifest.get("schema_version") == "0.1.0", "unsupported manifest schema_version")
    _fail(isinstance(manifest.get("manifest_id"), str) and bool(manifest["manifest_id"].strip()),
          "manifest_id is required")
    _iso_datetime(manifest.get("created_at"), "created_at")

    rows, matrix_sha = _read_matrix(csv_path)
    declared_matrix_sha = _sha256(manifest.get("input_csv_sha256"), "input_csv_sha256")
    _fail(matrix_sha == declared_matrix_sha,
          f"matrix SHA-256 mismatch: expected {declared_matrix_sha}, observed {matrix_sha}")

    provenance = manifest.get("provenance")
    _fail(isinstance(provenance, dict), "provenance is required")
    population_source = _source(provenance.get("population"), "population")
    opportunity_source = _source(provenance.get("opportunities"), "opportunities")

    routing = manifest.get("routing")
    _fail(isinstance(routing, dict), "routing metadata is required")
    routing_systems = {}
    for role in ("candidate", "reference"):
        system = routing.get(role)
        _fail(isinstance(system, dict), f"routing.{role} must be an object")
        _fail(isinstance(system.get("name"), str) and bool(system["name"].strip()), f"routing.{role}.name is required")
        _fail(isinstance(system.get("version"), str) and bool(system["version"].strip()), f"routing.{role}.version is required")
        config_digest = _sha256(system.get("configuration_sha256"), f"routing.{role}.configuration_sha256")
        graph_digest = _sha256(system.get("graph_snapshot_sha256"), f"routing.{role}.graph_snapshot_sha256")
        routing_systems[role] = {"name": system["name"], "version": system["version"], "configuration_sha256": config_digest, "graph_snapshot_sha256": graph_digest}

    routing_inputs_raw = manifest.get("routing_inputs")
    _fail(isinstance(routing_inputs_raw, list) and bool(routing_inputs_raw), "routing_inputs must be a non-empty array")
    routing_inputs: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(routing_inputs_raw):
        _fail(isinstance(item, dict), f"routing_inputs[{index}] must be an object")
        input_id = item.get("input_id")
        _fail(isinstance(input_id, str) and bool(input_id.strip()), f"routing_inputs[{index}].input_id is required")
        _fail(input_id not in routing_inputs, f"duplicate routing input_id: {input_id}")
        role_name = item.get("role")
        allowed_roles = {"street_network", "transit_schedule", "transit_realtime", "fare_data", "accessibility_data", "service_observations", "boundary_data", "other"}
        _fail(isinstance(role_name, str) and role_name in allowed_roles, f"routing_inputs[{index}].role is invalid")
        used_by = item.get("used_by")
        _fail(isinstance(used_by, list) and bool(used_by)
              and all(isinstance(value, str) for value in used_by)
              and len(used_by) == len(set(used_by))
              and set(used_by) == {"candidate", "reference"},
              f"routing_inputs[{index}].used_by must contain candidate and reference exactly; otherwise the comparison is not same-input")
        source = _source(item.get("source"), f"routing_inputs[{index}]")
        routing_inputs[input_id] = {"role": role_name, "used_by": used_by, "source": source}

    modes = {mode.lower() for mode, _ in cohorts}
    roles_present = {item["role"] for item in routing_inputs.values()}
    _fail("street_network" in roles_present, "routing_inputs must include street_network")
    if modes & {"transit", "public_transport", "bus", "rail", "train", "ferry"}:
        _fail("transit_schedule" in roles_present, "transit cohorts require a transit_schedule routing input")

    origins_raw = manifest.get("origins")
    _fail(isinstance(origins_raw, list) and bool(origins_raw), "origins must be a non-empty array")
    origins: dict[str, tuple[float, str]] = {}
    for index, origin in enumerate(origins_raw):
        _fail(isinstance(origin, dict), f"origins[{index}] must be an object")
        origin_id = origin.get("origin_id")
        _fail(isinstance(origin_id, str) and bool(origin_id.strip()), f"origins[{index}].origin_id is required")
        _fail(origin_id not in origins, f"duplicate origin_id in manifest: {origin_id}")
        population = _finite_positive(origin.get("population"), f"origins[{index}].population")
        group = origin.get("equity_group")
        _fail(isinstance(group, str) and bool(group.strip()), f"origins[{index}].equity_group is required")
        origins[origin_id] = (population, group)

    opportunities_raw = manifest.get("opportunities")
    _fail(isinstance(opportunities_raw, list) and bool(opportunities_raw), "opportunities must be a non-empty array")
    opportunities: dict[str, tuple[str, float, str]] = {}
    for index, opportunity in enumerate(opportunities_raw):
        _fail(isinstance(opportunity, dict), f"opportunities[{index}] must be an object")
        opportunity_id = opportunity.get("opportunity_id")
        _fail(isinstance(opportunity_id, str) and bool(opportunity_id.strip()),
              f"opportunities[{index}].opportunity_id is required")
        _fail(opportunity_id not in opportunities, f"duplicate opportunity_id in manifest: {opportunity_id}")
        opportunity_type = opportunity.get("opportunity_type")
        _fail(isinstance(opportunity_type, str) and bool(opportunity_type.strip()),
              f"opportunities[{index}].opportunity_type is required")
        weight = _finite_positive(opportunity.get("opportunity_weight"), f"opportunities[{index}].opportunity_weight")
        weight_unit = opportunity.get("opportunity_weight_unit")
        _fail(isinstance(weight_unit, str) and bool(weight_unit.strip()),
              f"opportunities[{index}].opportunity_weight_unit is required")
        opportunities[opportunity_id] = (opportunity_type, weight, weight_unit)

    cohorts_raw = manifest.get("cohorts")
    _fail(isinstance(cohorts_raw, list) and bool(cohorts_raw), "cohorts must be a non-empty array")
    cohorts: dict[tuple[str, str], set[str]] = {}
    for index, cohort in enumerate(cohorts_raw):
        _fail(isinstance(cohort, dict), f"cohorts[{index}] must be an object")
        mode = cohort.get("mode")
        time_period = cohort.get("time_period")
        _fail(isinstance(mode, str) and bool(mode.strip()), f"cohorts[{index}].mode is required")
        _fail(isinstance(time_period, str) and bool(time_period.strip()), f"cohorts[{index}].time_period is required")
        key = (mode, time_period)
        _fail(key not in cohorts, f"duplicate cohort: {key}")
        opportunity_ids = cohort.get("opportunity_ids")
        _fail(isinstance(opportunity_ids, list) and bool(opportunity_ids),
              f"cohorts[{index}].opportunity_ids must be a non-empty array")
        _fail(all(isinstance(value, str) and bool(value.strip()) for value in opportunity_ids),
              f"cohorts[{index}].opportunity_ids must contain non-empty strings")
        _fail(len(opportunity_ids) == len(set(opportunity_ids)), f"cohorts[{index}] contains duplicate opportunity IDs")
        for opportunity_id in opportunity_ids:
            _fail(opportunity_id in opportunities, f"cohort {key} references unknown opportunity_id {opportunity_id!r}")
        cohorts[key] = set(opportunity_ids)

    used_opportunities = set().union(*cohorts.values())
    _fail(used_opportunities == set(opportunities), "every declared opportunity must be used by at least one cohort")

    review = manifest.get("independent_review")
    _fail(isinstance(review, dict), "independent_review is required")
    _fail("status" in review, "independent_review.status is required")
    review_status = review["status"]
    _fail(isinstance(review_status, str) and review_status in {"not_reviewed", "reviewed", "rejected"}, "independent_review.status is invalid")
    if review_status in {"reviewed", "rejected"}:
        _fail(isinstance(review.get("reviewer"), str) and bool(review["reviewer"].strip()),
              f"{review_status} manifest requires independent_review.reviewer")
        _iso_datetime(review.get("reviewed_at"), "independent_review.reviewed_at")
        evidence_uri = review.get("evidence_uri")
        _fail(isinstance(evidence_uri, str) and urlparse(evidence_uri).scheme in {"https", "http"} and bool(urlparse(evidence_uri).netloc),
              f"{review_status} manifest requires an absolute HTTP(S) independent_review.evidence_uri")

    minimum_coverage = manifest.get("minimum_common_known_population_opportunity_mass_share", 0.95)
    _fail(isinstance(minimum_coverage, (int, float)) and not isinstance(minimum_coverage, bool)
          and math.isfinite(float(minimum_coverage)) and 0 < float(minimum_coverage) <= 1,
          "minimum_common_known_population_opportunity_mass_share must be in (0, 1]")

    expected: set[tuple[str, str, str, str]] = set()
    expected_cohort_rows: dict[tuple[str, str], set[tuple[str, str]]] = {}
    for (mode, time_period), opportunity_ids in cohorts.items():
        pairs = {(origin_id, opportunity_id) for origin_id in origins for opportunity_id in opportunity_ids}
        expected_cohort_rows[(mode, time_period)] = pairs
        expected.update((origin_id, opportunity_id, mode, time_period) for origin_id, opportunity_id in pairs)

    actual: dict[tuple[str, str, str, str], dict[str, str]] = {}
    for row_number, row in enumerate(rows, start=2):
        origin_id = (row.get("origin_id") or "").strip()
        opportunity_id = (row.get("opportunity_id") or "").strip()
        mode = (row.get("mode") or "").strip()
        time_period = (row.get("time_period") or "").strip()
        key = (origin_id, opportunity_id, mode, time_period)
        _fail(key not in actual, f"row {row_number}: duplicate origin-opportunity-mode-time key {key}")
        _fail(origin_id in origins, f"row {row_number}: origin {origin_id!r} not declared in manifest")
        _fail(opportunity_id in opportunities, f"row {row_number}: opportunity {opportunity_id!r} not declared in manifest")
        _fail((mode, time_period) in cohorts, f"row {row_number}: undeclared cohort {(mode, time_period)}")
        exp_population, exp_group = origins[origin_id]
        exp_type, exp_weight, _exp_weight_unit = opportunities[opportunity_id]
        try:
            population = float(row.get("population", ""))
            weight = float(row.get("opportunity_weight", ""))
        except (TypeError, ValueError) as exc:
            raise ManifestAuditError(f"row {row_number}: population and opportunity_weight must be numeric") from exc
        _fail(math.isfinite(population) and math.isclose(population, exp_population, rel_tol=0, abs_tol=1e-9),
              f"row {row_number}: population does not match manifest for origin {origin_id}")
        _fail((row.get("equity_group") or "").strip() == exp_group,
              f"row {row_number}: equity_group does not match manifest for origin {origin_id}")
        _fail((row.get("opportunity_type") or "").strip() == exp_type,
              f"row {row_number}: opportunity_type does not match manifest for {opportunity_id}")
        _fail(math.isfinite(weight) and math.isclose(weight, exp_weight, rel_tol=0, abs_tol=1e-9),
              f"row {row_number}: opportunity_weight does not match manifest for {opportunity_id}")
        _fail(opportunity_id in cohorts[(mode, time_period)],
              f"row {row_number}: opportunity {opportunity_id} is not expected in cohort {(mode, time_period)}")
        for role in ("candidate", "reference"):
            status = (row.get(f"{role}_status") or "").strip().lower()
            _fail(status in STATUS_VALUES, f"row {row_number}: {role}_status has invalid value")
            try:
                p50 = float(row[f"{role}_p50_min"]) if (row.get(f"{role}_p50_min") or "").strip() else None
                p90 = float(row[f"{role}_p90_min"]) if (row.get(f"{role}_p90_min") or "").strip() else None
            except ValueError as exc:
                raise ManifestAuditError(f"row {row_number}: {role} travel times must be numeric") from exc
            if status == "reachable":
                _fail(p50 is not None and p90 is not None and math.isfinite(p50) and math.isfinite(p90)
                      and 0 <= p50 <= p90, f"row {row_number}: reachable {role} requires 0 <= p50 <= p90")
            else:
                _fail(p50 is None and p90 is None, f"row {row_number}: {status} {role} requires blank travel times")
        actual[key] = row

    missing = expected - set(actual)
    extra = set(actual) - expected
    _fail(not extra, f"matrix contains {len(extra)} unexpected rows; first={sorted(extra)[:3]}")
    _fail(not missing, f"matrix is missing {len(missing)} rows from the declared universe; first={sorted(missing)[:3]}")

    cohort_reports = []
    for (mode, time_period), opportunity_ids in sorted(cohorts.items()):
        cohort_rows = [actual[(origin_id, opportunity_id, mode, time_period)]
                       for origin_id in origins for opportunity_id in sorted(opportunity_ids)]
        total_mass = sum(origins[o][0] * opportunities[p][1] for o in origins for p in opportunity_ids)
        candidate_mass = sum(origins[(r["origin_id"]).strip()][0] * opportunities[r["opportunity_id"].strip()][1]
                             for r in cohort_rows if r["candidate_status"].strip().lower() != "unknown")
        reference_mass = sum(origins[(r["origin_id"]).strip()][0] * opportunities[r["opportunity_id"].strip()][1]
                             for r in cohort_rows if r["reference_status"].strip().lower() != "unknown")
        common_mass = sum(origins[r["origin_id"].strip()][0] * opportunities[r["opportunity_id"].strip()][1]
                          for r in cohort_rows
                          if r["candidate_status"].strip().lower() != "unknown"
                          and r["reference_status"].strip().lower() != "unknown")
        group_reports = []
        for group in sorted({value[1] for value in origins.values()}):
            group_origins = {origin_id for origin_id, (_, origin_group) in origins.items() if origin_group == group}
            group_total = sum(origins[o][0] * opportunities[p][1] for o in group_origins for p in opportunity_ids)
            group_common = sum(origins[r["origin_id"].strip()][0] * opportunities[r["opportunity_id"].strip()][1]
                               for r in cohort_rows
                               if r["origin_id"].strip() in group_origins
                               and r["candidate_status"].strip().lower() != "unknown"
                               and r["reference_status"].strip().lower() != "unknown")
            group_share = group_common / group_total if group_total else 0.0
            group_reports.append({
                "equity_group": group,
                "common_known_population_opportunity_mass_share": group_share,
                "meets_minimum_coverage": group_share >= float(minimum_coverage),
            })
        common_share = common_mass / total_mass if total_mass else 0.0
        coverage_pass = common_share >= float(minimum_coverage) and all(g["meets_minimum_coverage"] for g in group_reports)
        review_status = manifest["independent_review"]["status"]
        comparison_eligible = coverage_pass and review_status == "reviewed"
        decision_status = ("eligible_for_independent_decision_review" if comparison_eligible
                           else "insufficient_evidence" if not coverage_pass
                           else "manifest_rejected" if review_status == "rejected"
                           else "awaiting_independent_review")
        cohort_reports.append({
            "mode": mode, "time_period": time_period,
            "expected_pair_count": len(expected_cohort_rows[(mode, time_period)]),
            "actual_pair_count": len(cohort_rows),
            "candidate_known_population_opportunity_mass_share": candidate_mass / total_mass if total_mass else 0.0,
            "reference_known_population_opportunity_mass_share": reference_mass / total_mass if total_mass else 0.0,
            "common_known_population_opportunity_mass_share": common_share,
            "coverage_gate_passed": coverage_pass,
            "equity_group_coverage": group_reports,
            "manifest_independent_review_status": review_status,
            "decision_status": decision_status,
        })
    all_eligible = all(item["decision_status"] == "eligible_for_independent_decision_review" for item in cohort_reports)
    insufficient = any(item["decision_status"] == "insufficient_evidence" for item in cohort_reports)
    rejected = any(item["decision_status"] == "manifest_rejected" for item in cohort_reports)
    return {
        "manifest_id": manifest["manifest_id"],
        "manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
        "input_csv_sha256": matrix_sha,
        "source_snapshots": {"population": population_source, "opportunities": opportunity_source},
        "routing_systems": routing_systems,
        "routing_inputs": routing_inputs,
        "expected_origin_count": len(origins),
        "expected_opportunity_count": len(opportunities),
        "expected_pair_count": len(expected),
        "actual_pair_count": len(actual),
        "minimum_common_known_population_opportunity_mass_share": float(minimum_coverage),
        "cohorts": cohort_reports,
        "overall_decision_status": ("eligible_for_independent_decision_review" if all_eligible
                                    else "manifest_rejected" if rejected
                                    else "insufficient_evidence" if insufficient
                                    else "awaiting_independent_review"),
        "limitations": [
            "A manifest detects deviations from its declared universe; it cannot prove the declared universe itself is complete.",
            "Population and opportunity source snapshots require independent source-owner reconciliation and licence review.",
            "Coverage is population multiplied by opportunity weight; it is not a probability of successful travel.",
            "A reviewed status is a declared review record and must be supported by an external reviewer and retained evidence.",
        ],
    }
