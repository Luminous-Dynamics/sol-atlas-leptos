#!/usr/bin/env python3
"""Analyze an adjudicated origin-destination benchmark CSV.

No network access or third-party Python packages are required. This tool
summarizes a frozen OD fixture; it does not create ground truth, certify a
route, or prove service quality outside the supplied observations.

Required CSV columns:
  case_id,stratum,ground_truth_feasible,candidate_returned_route,
  candidate_route_valid,candidate_generalized_cost,best_reference_cost,
  query_latency_ms

Boolean values are true/false. Leave candidate_route_valid and route costs
blank when the candidate returns no route. Leave both cost fields blank when
an independently valid route has no comparable generalized-cost evidence.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

Z_975 = 1.959963984540054


class BenchmarkInputError(ValueError):
    """Raised when a benchmark record is ambiguous or internally inconsistent."""


def parse_bool(value: str | None, field: str, case_id: str, *, allow_blank: bool = False) -> bool | None:
    text = (value or "").strip().lower()
    if not text and allow_blank:
        return None
    if text in {"true", "1", "yes"}:
        return True
    if text in {"false", "0", "no"}:
        return False
    raise BenchmarkInputError(f"{case_id}: {field} must be true/false" + (" or blank" if allow_blank else ""))


def parse_number(value: str | None, field: str, case_id: str, *, allow_blank: bool = False) -> float | None:
    text = (value or "").strip()
    if not text and allow_blank:
        return None
    try:
        number = float(text)
    except (TypeError, ValueError):
        raise BenchmarkInputError(f"{case_id}: {field} must be numeric" + (" or blank" if allow_blank else ""))
    if not math.isfinite(number):
        raise BenchmarkInputError(f"{case_id}: {field} must be finite")
    return number


def load_records(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise BenchmarkInputError(f"input CSV does not exist: {path}")
    required = {
        "case_id", "stratum", "ground_truth_feasible", "candidate_returned_route",
        "candidate_route_valid", "candidate_generalized_cost", "best_reference_cost",
        "query_latency_ms",
    }
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise BenchmarkInputError("missing CSV columns: " + ", ".join(sorted(missing)))
        for row_number, row in enumerate(reader, start=2):
            case_id = (row.get("case_id") or "").strip()
            stratum = (row.get("stratum") or "").strip()
            if not case_id:
                raise BenchmarkInputError(f"row {row_number}: case_id is required")
            if case_id in seen:
                raise BenchmarkInputError(f"row {row_number}: duplicate case_id {case_id!r}")
            seen.add(case_id)
            if not stratum:
                raise BenchmarkInputError(f"{case_id}: stratum is required")

            truth = parse_bool(row.get("ground_truth_feasible"), "ground_truth_feasible", case_id)
            returned = parse_bool(row.get("candidate_returned_route"), "candidate_returned_route", case_id)
            route_valid = parse_bool(row.get("candidate_route_valid"), "candidate_route_valid", case_id, allow_blank=True)
            candidate_cost = parse_number(row.get("candidate_generalized_cost"), "candidate_generalized_cost", case_id, allow_blank=True)
            reference_cost = parse_number(row.get("best_reference_cost"), "best_reference_cost", case_id, allow_blank=True)
            latency = parse_number(row.get("query_latency_ms"), "query_latency_ms", case_id)

            if latency is None or latency < 0:
                raise BenchmarkInputError(f"{case_id}: query_latency_ms must be >= 0")
            if returned and route_valid is None:
                raise BenchmarkInputError(f"{case_id}: candidate_route_valid is required when a route is returned")
            if not returned and route_valid is not None:
                raise BenchmarkInputError(f"{case_id}: candidate_route_valid must be blank when no route is returned")
            if not returned and (candidate_cost is not None or reference_cost is not None):
                raise BenchmarkInputError(f"{case_id}: route costs must be blank when no route is returned")
            if returned and route_valid is False and (candidate_cost is not None or reference_cost is not None):
                raise BenchmarkInputError(f"{case_id}: route costs must be blank for an invalid returned route")
            if route_valid is True and truth is False:
                raise BenchmarkInputError(f"{case_id}: candidate route marked valid conflicts with ground truth (no feasible journey)")
            if (candidate_cost is None) != (reference_cost is None):
                raise BenchmarkInputError(f"{case_id}: candidate and reference costs must both be present or both blank")
            if candidate_cost is not None and route_valid is not True:
                raise BenchmarkInputError(f"{case_id}: generalized costs require a valid returned route")
            if candidate_cost is not None and (candidate_cost < 0 or reference_cost is None or reference_cost <= 0):
                raise BenchmarkInputError(f"{case_id}: candidate cost must be >= 0 and reference cost > 0")

            records.append({
                "case_id": case_id,
                "stratum": stratum,
                "ground_truth_feasible": truth,
                "candidate_returned_route": returned,
                "candidate_route_valid": route_valid,
                "candidate_generalized_cost": candidate_cost,
                "best_reference_cost": reference_cost,
                "query_latency_ms": latency,
            })
    if not records:
        raise BenchmarkInputError("CSV contains no benchmark records")
    return records


def wilson_interval(successes: int, trials: int, z: float = Z_975) -> tuple[float, float] | None:
    """Two-sided 95% Wilson score interval for a binomial proportion."""
    if trials <= 0:
        return None
    if successes < 0 or successes > trials:
        raise ValueError("successes must be between zero and trials")
    p = successes / trials
    z2 = z * z
    denom = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denom
    half = (z * math.sqrt((p * (1.0 - p) / trials) + (z2 / (4.0 * trials * trials)))) / denom
    return max(0.0, center - half), min(1.0, center + half)


def percentile(values: Iterable[float], q: float) -> float | None:
    """Nearest-rank percentile; q must be between 0 and 1."""
    ordered = sorted(values)
    if not ordered:
        return None
    if not 0.0 <= q <= 1.0:
        raise ValueError("q must be in [0, 1]")
    index = max(0, math.ceil(q * len(ordered)) - 1)
    return ordered[index]


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(records)
    returned = [r for r in records if r["candidate_returned_route"]]
    valid_returned = [r for r in returned if r["candidate_route_valid"] is True]
    false_valid = [r for r in returned if r["candidate_route_valid"] is False]
    feasible_truth = [r for r in records if r["ground_truth_feasible"] is True]
    correct_feasible = [r for r in feasible_truth if r["candidate_returned_route"] and r["candidate_route_valid"] is True]
    false_negatives = [r for r in feasible_truth if not (r["candidate_returned_route"] and r["candidate_route_valid"] is True)]
    regrets = [
        (r["candidate_generalized_cost"] / r["best_reference_cost"]) - 1.0
        for r in valid_returned
        if r["candidate_generalized_cost"] is not None and r["best_reference_cost"] is not None
    ]
    latencies = [r["query_latency_ms"] for r in records]

    fv_ci = wilson_interval(len(false_valid), len(returned))
    recall_ci = wilson_interval(len(correct_feasible), len(feasible_truth))
    precision_ci = wilson_interval(len(valid_returned), len(returned))

    return {
        "case_count": n,
        "returned_route_count": len(returned),
        "valid_returned_route_count": len(valid_returned),
        "false_valid_count": len(false_valid),
        "false_valid_rate": (len(false_valid) / len(returned)) if returned else None,
        "false_valid_rate_ci95_wilson": list(fv_ci) if fv_ci else None,
        "ground_truth_feasible_count": len(feasible_truth),
        "correct_feasible_returned_count": len(correct_feasible),
        "false_negative_count": len(false_negatives),
        "feasibility_recall": (len(correct_feasible) / len(feasible_truth)) if feasible_truth else None,
        "feasibility_recall_ci95_wilson": list(recall_ci) if recall_ci else None,
        "route_precision": (len(valid_returned) / len(returned)) if returned else None,
        "route_precision_ci95_wilson": list(precision_ci) if precision_ci else None,
        "generalized_cost_regret": {
            "scored_case_count": len(regrets),
            "unscored_valid_route_count": len(valid_returned) - len(regrets),
            "median": statistics.median(regrets) if regrets else None,
            "p95_nearest_rank": percentile(regrets, 0.95),
        },
        "query_latency_ms": {
            "sample_count": len(latencies),
            "p50": statistics.median(latencies) if latencies else None,
            "p95_nearest_rank": percentile(latencies, 0.95),
        },
    }


def analyze(records: list[dict[str, Any]], *, candidate_name: str = "unspecified") -> dict[str, Any]:
    strata: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        strata[record["stratum"]].append(record)
    return {
        "benchmark": "OD journey quality",
        "candidate": candidate_name,
        "analysis_version": "0.1.0",
        "overall": summarize(records),
        "by_stratum": {name: summarize(strata[name]) for name in sorted(strata)},
        "method": {
            "false_valid_denominator": "returned routes",
            "feasibility_recall_denominator": "ground-truth feasible cases",
            "route_precision_denominator": "returned routes",
            "percentile_method": "nearest rank; p50 uses median",
            "confidence_interval": "two-sided 95% Wilson score interval for binomial rates",
            "limitations": [
                "This analysis summarizes only the supplied adjudicated cases.",
                "Wilson intervals assume independent Bernoulli trials; clustered routes/time windows need cluster-aware methods.",
                "A 200-case pilot fixture is diagnostic and does not establish mature-system accuracy.",
                "Generalized-cost regret is reported only where both candidate and reference generalized costs are supplied.",
                "This tool does not establish that the source timetable, fare, access or ground-truth evidence is complete or correct.",
            ],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--candidate", default="unspecified", help="Candidate system/version, e.g. OpenTripPlanner 2.10.0")
    parser.add_argument("--output", type=Path, help="Output JSON path; stdout when omitted")
    args = parser.parse_args(argv)
    try:
        records = load_records(args.input_csv)
        result = analyze(records, candidate_name=args.candidate)
    except (OSError, BenchmarkInputError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    payload = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
