#!/usr/bin/env python3
"""Audit population-weighted opportunity accessibility and equity.

This is an aggregation/audit layer, not a routing engine. It consumes a frozen,
matched origin-opportunity table from R5/r5py, OTP, or another declared router.
Unknown pairs are excluded from candidate-vs-reference comparisons (not silently
converted to unreachable); all access values are lower bounds on that common,
known support. Opportunity types are kept separate; no hidden composite weights.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any
from accessibility_manifest import ManifestAuditError, audit_input_manifest

REQUIRED_COLUMNS = {
    "origin_id", "population", "equity_group", "opportunity_id",
    "opportunity_type", "opportunity_weight", "mode", "time_period",
    "candidate_status", "candidate_p50_min", "candidate_p90_min",
    "reference_status", "reference_p50_min", "reference_p90_min",
}
STATUSES = {"reachable", "unreachable", "unknown"}


class AccessibilityInputError(ValueError):
    """Raised when the frozen OD opportunity input is invalid."""


def _number(raw: str | None, field: str, row_number: int, *, blank_ok: bool = False) -> float | None:
    value = (raw or "").strip()
    if not value and blank_ok:
        return None
    if not value:
        raise AccessibilityInputError(f"row {row_number}: {field} is required")
    try:
        parsed = float(value)
    except ValueError as exc:
        raise AccessibilityInputError(f"row {row_number}: {field} must be numeric") from exc
    if not math.isfinite(parsed):
        raise AccessibilityInputError(f"row {row_number}: {field} must be finite")
    return parsed


def _status_and_times(row: dict[str, str], prefix: str, row_number: int) -> tuple[str, float | None, float | None]:
    status = (row.get(f"{prefix}_status") or "").strip().lower()
    if status not in STATUSES:
        raise AccessibilityInputError(
            f"row {row_number}: {prefix}_status must be one of {sorted(STATUSES)}"
        )
    p50 = _number(row.get(f"{prefix}_p50_min"), f"{prefix}_p50_min", row_number, blank_ok=True)
    p90 = _number(row.get(f"{prefix}_p90_min"), f"{prefix}_p90_min", row_number, blank_ok=True)
    if status == "reachable":
        if p50 is None or p90 is None:
            raise AccessibilityInputError(f"row {row_number}: reachable {prefix} requires p50 and p90")
        if p50 < 0 or p90 < p50:
            raise AccessibilityInputError(f"row {row_number}: {prefix} times must satisfy 0 <= p50 <= p90")
    elif p50 is not None or p90 is not None:
        raise AccessibilityInputError(f"row {row_number}: {status} {prefix} must have blank travel times")
    return status, p50, p90


def load_records(path: Path) -> list[dict[str, Any]]:
    stream = path.open("r", encoding="utf-8-sig", newline="")
    with stream:
        reader = csv.DictReader(stream)
        columns = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - columns
        if missing:
            raise AccessibilityInputError(f"missing required columns: {', '.join(sorted(missing))}")
        records: list[dict[str, Any]] = []
        seen_pairs: set[tuple[str, str, str, str]] = set()
        origin_metadata: dict[str, tuple[float, str]] = {}
        opportunity_metadata: dict[tuple[str, str, str, str], float] = {}
        opportunity_sets: dict[tuple[str, str, str], set[str]] = defaultdict(set)
        origin_sets: dict[tuple[str, str, str], set[str]] = defaultdict(set)
        mode_time_origins: dict[tuple[str, str], set[str]] = defaultdict(set)
        for row_number, row in enumerate(reader, start=2):
            origin_id = (row.get("origin_id") or "").strip()
            equity_group = (row.get("equity_group") or "").strip()
            opportunity_id = (row.get("opportunity_id") or "").strip()
            opportunity_type = (row.get("opportunity_type") or "").strip()
            mode = (row.get("mode") or "").strip()
            time_period = (row.get("time_period") or "").strip()
            if not all((origin_id, equity_group, opportunity_id, opportunity_type, mode, time_period)):
                raise AccessibilityInputError(f"row {row_number}: identifiers/group/mode/time_period cannot be blank")
            population = _number(row.get("population"), "population", row_number)
            weight = _number(row.get("opportunity_weight"), "opportunity_weight", row_number)
            assert population is not None and weight is not None
            if population <= 0:
                raise AccessibilityInputError(f"row {row_number}: population must be > 0")
            if weight <= 0:
                raise AccessibilityInputError(f"row {row_number}: opportunity_weight must be > 0")
            pair_key = (origin_id, opportunity_id, mode, time_period)
            if pair_key in seen_pairs:
                raise AccessibilityInputError(f"row {row_number}: duplicate origin/opportunity/mode/time pair {pair_key}")
            seen_pairs.add(pair_key)
            prior_origin = origin_metadata.get(origin_id)
            if prior_origin and (prior_origin[0] != population or prior_origin[1] != equity_group):
                raise AccessibilityInputError(f"row {row_number}: inconsistent population/equity_group for origin {origin_id}")
            origin_metadata[origin_id] = (population, equity_group)
            op_key = (opportunity_id, opportunity_type, mode, time_period)
            prior_weight = opportunity_metadata.get(op_key)
            if prior_weight is not None and prior_weight != weight:
                raise AccessibilityInputError(f"row {row_number}: inconsistent opportunity_weight for {op_key}")
            opportunity_metadata[op_key] = weight
            set_key = (opportunity_type, mode, time_period)
            opportunity_sets[set_key].add(opportunity_id)
            origin_sets[set_key].add(origin_id)
            mode_time_origins[(mode, time_period)].add(origin_id)
            candidate = _status_and_times(row, "candidate", row_number)
            reference = _status_and_times(row, "reference", row_number)
            records.append({
                "origin_id": origin_id, "population": population, "equity_group": equity_group,
                "opportunity_id": opportunity_id, "opportunity_type": opportunity_type,
                "opportunity_weight": weight, "mode": mode, "time_period": time_period,
                "candidate_status": candidate[0], "candidate_p50_min": candidate[1], "candidate_p90_min": candidate[2],
                "reference_status": reference[0], "reference_p50_min": reference[1], "reference_p90_min": reference[2],
            })
    if not records:
        raise AccessibilityInputError("input contains no data rows")
    # Require the same origin population and opportunity inventory per cohort.
    for set_key, origin_ids in origin_sets.items():
        expected_origins = mode_time_origins[(set_key[1], set_key[2])]
        if origin_ids != expected_origins:
            missing_origins = sorted(expected_origins - origin_ids)
            raise AccessibilityInputError(
                f"incomplete origin coverage for {set_key}; missing origins: {', '.join(missing_origins[:5])}"
            )
        expected = opportunity_sets[set_key]
        counts = defaultdict(set)
        for rec in records:
            if (rec["opportunity_type"], rec["mode"], rec["time_period"]) == set_key:
                counts[rec["origin_id"]].add(rec["opportunity_id"])
        incomplete = [origin for origin in origin_ids if counts[origin] != expected]
        if incomplete:
            raise AccessibilityInputError(
                f"incomplete OD opportunity matrix for {set_key}; origins missing pair rows: {', '.join(sorted(incomplete)[:5])}"
            )
    return records


def weighted_quantile(values: list[tuple[float, float]], q: float) -> float | None:
    if not values:
        return None
    if not 0 <= q <= 1:
        raise ValueError("q must be in [0, 1]")
    ordered = sorted(values, key=lambda item: item[0])
    total_weight = sum(weight for _, weight in ordered)
    target = q * total_weight
    cumulative = 0.0
    for value, weight in ordered:
        cumulative += weight
        if cumulative + 1e-12 >= target:
            return value
    return ordered[-1][0]


def weighted_gini(values: list[tuple[float, float]]) -> float | None:
    """Population-weighted Gini, O(n log n); returns 0 when all values are zero."""
    if not values:
        return None
    ordered = sorted(values, key=lambda item: item[0])
    total_weight = sum(weight for _, weight in ordered)
    weighted_sum = sum(value * weight for value, weight in ordered)
    if total_weight <= 0:
        return None
    if weighted_sum == 0:
        return 0.0
    cumulative_weight = 0.0
    numerator = 0.0
    for value, weight in ordered:
        numerator += value * weight * (2.0 * cumulative_weight + weight - total_weight)
        cumulative_weight += weight
    return max(0.0, min(1.0, numerator / (total_weight * weighted_sum)))


def _origin_access(rows: list[dict[str, Any]], scenario: str, percentile: int, threshold: float) -> dict[str, float]:
    access: dict[str, float] = defaultdict(float)
    for row in rows:
        if row[f"{scenario}_status"] == "reachable" and row[f"{scenario}_p{percentile}_min"] <= threshold:
            access[row["origin_id"]] += row["opportunity_weight"]
        else:
            access.setdefault(row["origin_id"], 0.0)
    return dict(access)


def _summarize_access(access: dict[str, float], complete: dict[str, bool], metadata: dict[str, tuple[float, str]]) -> dict[str, Any]:
    weighted = [(access.get(origin, 0.0), population) for origin, (population, _) in metadata.items()]
    total_population = sum(pop for pop, _ in metadata.values())
    fully_known_population = sum(pop for origin, (pop, _) in metadata.items() if complete.get(origin, True))
    group_values: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for origin, (population, group) in metadata.items():
        group_values[group].append((access.get(origin, 0.0), population))
    by_group = {}
    for group in sorted(group_values):
        values = group_values[group]
        pop = sum(w for _, w in values)
        by_group[group] = {
            "population": pop,
            "origin_count": len(values),
            "population_weighted_mean_lower_bound": sum(v * w for v, w in values) / pop,
            "population_weighted_p10": weighted_quantile(values, 0.10),
            "population_weighted_p50": weighted_quantile(values, 0.50),
            "population_weighted_p90": weighted_quantile(values, 0.90),
            "population_weighted_gini": weighted_gini(values),
            "fully_known_population_share": sum(population for origin, (population, grp) in metadata.items() if grp == group and complete.get(origin, True)) / pop,
        }
    means = [v["population_weighted_mean_lower_bound"] for v in by_group.values()]
    mean_access = sum(v * w for v, w in weighted) / total_population
    return {
        "origin_count": len(metadata),
        "population": total_population,
        "population_weighted_mean_lower_bound": mean_access,
        "population_weighted_p10": weighted_quantile(weighted, 0.10),
        "population_weighted_p50": weighted_quantile(weighted, 0.50),
        "population_weighted_p90": weighted_quantile(weighted, 0.90),
        "population_weighted_gini": weighted_gini(weighted),
        "fully_known_population_share": fully_known_population / total_population,
        "equity_group_min_mean_to_max_mean_ratio": (min(means) / max(means)) if means and max(means) > 0 else None,
        "equity_group_mean_absolute_gap": (max(means) - min(means)) if means else None,
        "by_equity_group": by_group,
    }


def _mass_coverage(rows: list[dict[str, Any]], scenario: str) -> float:
    total = sum(row["population"] * row["opportunity_weight"] for row in rows)
    known = sum(
        row["population"] * row["opportunity_weight"]
        for row in rows if row[f"{scenario}_status"] != "unknown"
    )
    return known / total if total else 0.0


def analyze(records: list[dict[str, Any]], *, candidate_name: str = "candidate", reference_name: str = "reference", thresholds: list[float] | None = None) -> dict[str, Any]:
    thresholds = thresholds or [15.0, 30.0, 45.0, 60.0]
    if not thresholds or any(not math.isfinite(t) or t <= 0 for t in thresholds):
        raise ValueError("thresholds must be positive finite numbers")
    if sorted(set(thresholds)) != sorted(thresholds):
        raise ValueError("thresholds must be unique and ascending")
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in records:
        groups[(row["mode"], row["time_period"], row["opportunity_type"])].append(row)
    results = []
    for (mode, time_period, opportunity_type), rows in sorted(groups.items()):
        metadata = {r["origin_id"]: (r["population"], r["equity_group"]) for r in rows}
        common_rows = [r for r in rows if r["candidate_status"] != "unknown" and r["reference_status"] != "unknown"]
        common_metadata = metadata
        if not common_rows:
            raise AccessibilityInputError(f"no common known origin-opportunity support for {(mode, time_period, opportunity_type)}")
        common_complete = {
            origin: all(
                row["candidate_status"] != "unknown" and row["reference_status"] != "unknown"
                for row in rows if row["origin_id"] == origin
            )
            for origin in metadata
        }
        threshold_results = []
        for threshold in thresholds:
            percentile_results = {}
            for percentile in (50, 90):
                cand_access = _origin_access(common_rows, "candidate", percentile, threshold)
                ref_access = _origin_access(common_rows, "reference", percentile, threshold)
                cand_summary = _summarize_access(cand_access, common_complete, common_metadata)
                ref_summary = _summarize_access(ref_access, common_complete, common_metadata)
                coverage_note = "Values are lower bounds on common-known pairs; full-known population share is reported separately."
                cmean = cand_summary["population_weighted_mean_lower_bound"]
                rmean = ref_summary["population_weighted_mean_lower_bound"]
                percentile_results[f"p{percentile}"] = {
                    "candidate": cand_summary,
                    "reference": ref_summary,
                    "comparison": {
                        "mean_access_opportunity_delta": cmean - rmean,
                        "mean_access_opportunity_change_percent": ((cmean / rmean) - 1.0) * 100.0 if rmean > 0 else None,
                    },
                    "interpretation": coverage_note,
                }
            p50_candidate = percentile_results["p50"]["candidate"]["population_weighted_mean_lower_bound"]
            p90_candidate = percentile_results["p90"]["candidate"]["population_weighted_mean_lower_bound"]
            p50_reference = percentile_results["p50"]["reference"]["population_weighted_mean_lower_bound"]
            p90_reference = percentile_results["p90"]["reference"]["population_weighted_mean_lower_bound"]
            threshold_results.append({
                "threshold_minutes": threshold,
                "percentiles": percentile_results,
                "p90_to_p50_access_retention": {
                    "candidate": p90_candidate / p50_candidate if p50_candidate > 0 else None,
                    "reference": p90_reference / p50_reference if p50_reference > 0 else None,
                },
            })
        results.append({
            "mode": mode,
            "time_period": time_period,
            "opportunity_type": opportunity_type,
            "origin_count": len(metadata),
            "opportunity_count": len({r["opportunity_id"] for r in rows}),
            "matched_pair_count": len(rows),
            "candidate_known_population_opportunity_mass_share": _mass_coverage(rows, "candidate"),
            "reference_known_population_opportunity_mass_share": _mass_coverage(rows, "reference"),
            "common_known_population_opportunity_mass_share": sum(
                r["population"] * r["opportunity_weight"]
                for r in rows if r["candidate_status"] != "unknown" and r["reference_status"] != "unknown"
            ) / sum(r["population"] * r["opportunity_weight"] for r in rows),
            "thresholds": threshold_results,
        })
    return {
        "schema_version": "0.1.0",
        "benchmark": "population-weighted opportunity accessibility and distributional equity",
        "candidate_system": candidate_name,
        "reference_system": reference_name,
        "thresholds_minutes": thresholds,
        "results": results,
        "method": {
            "access_measure": "cumulative opportunity weight reachable at or below the stated travel-time threshold",
            "percentiles": "p50 and p90 travel times supplied by the routing engine; no additional reliability model is fitted",
            "aggregation": "population-weighted origin statistics and equity-group summaries",
            "gini": "population-weighted Gini across origins; opportunity categories are never combined",
            "comparison_support": "candidate and reference are compared on the same origin-opportunity rows where both statuses are known",
            "unknown_policy": "unknown is not equivalent to unreachable; unknown rows are excluded from the comparison and counted in coverage shares",
            "lower_bound_policy": "access values are lower bounds on common-known support; missing opportunity pairs can only increase true access",
            "limitations": [
                "This tool audits supplied outputs; it does not route trips, verify source data, or validate the underlying network.",
                "The OD input must contain a complete origin-by-opportunity pair grid for each mode/time/opportunity type.",
                "Population weights and opportunity weights must be sourced, dated, licensed and frozen outside this tool.",
                "Cumulative opportunities do not measure affordability, personal safety, disability-specific feasibility, service capacity, crowding, land-use competition or realised uptake unless those are modelled upstream.",
                "p50/p90 accessibility is not an operational reliability guarantee; routing assumptions and service data quality still govern the result.",
                "Equity-group comparisons are descriptive and do not establish causal impact of a proposed project.",
            ],
        },
    }


def _parse_thresholds(value: str) -> list[float]:
    try:
        values = [float(part.strip()) for part in value.split(",") if part.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("thresholds must be comma-separated numbers") from exc
    if not values or any(not math.isfinite(v) or v <= 0 for v in values) or sorted(set(values)) != sorted(values):
        raise argparse.ArgumentTypeError("thresholds must be unique positive numbers in ascending order")
    return values


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--candidate", default="candidate")
    parser.add_argument("--reference", default="reference")
    parser.add_argument("--thresholds", type=_parse_thresholds, default=[15.0, 30.0, 45.0, 60.0])
    parser.add_argument("--manifest", type=Path, help="Independent manifest declaring the expected origin/opportunity universe and source snapshots")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        records = load_records(args.input_csv)
        result = analyze(records, candidate_name=args.candidate, reference_name=args.reference, thresholds=args.thresholds)
        if args.manifest:
            audit = audit_input_manifest(args.input_csv, args.manifest)
            result["input_provenance_audit"] = audit
            result["decision_gate"] = {
                "status": audit["overall_decision_status"],
                "note": "Coverage is necessary but not sufficient; independent review must be documented in the manifest.",
            }
        else:
            result["decision_gate"] = {
                "status": "exploratory_only",
                "note": "No independent universe manifest supplied. Do not use these metrics for portfolio ranking or public performance claims.",
            }
    except (OSError, AccessibilityInputError, ManifestAuditError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    payload = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(payload, end="")
    if not args.manifest:
        return 4
    if result["decision_gate"]["status"] == "insufficient_evidence":
        return 3
    if result["decision_gate"]["status"] == "awaiting_independent_review":
        return 5
    if result["decision_gate"]["status"] == "manifest_rejected":
        return 6
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
