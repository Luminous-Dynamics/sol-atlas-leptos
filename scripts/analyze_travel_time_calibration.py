#!/usr/bin/env python3
"""Evaluate travel-time p50/p90 forecasts against observed journeys.

The paired CSV contains one observed trip per case and p50/p90 forecasts from a
candidate and reference system. This tool evaluates quantile calibration and
pinball loss; it is not a router, does not prove observations are representative,
and does not infer causal effects. Keep repeated trips from the same vehicle,
OD pair, day or driver clustered when constructing confidence intervals.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

REQUIRED_COLUMNS = {
    "case_id", "stratum", "observed_min",
    "candidate_p50_min", "candidate_p90_min",
    "reference_p50_min", "reference_p90_min",
}
QUANTILES = (0.50, 0.90)
Z_975 = 1.959963984540054


class CalibrationInputError(ValueError):
    """Raised when observed journey and forecast rows are invalid."""


def _number(raw: str | None, field: str, case_id: str) -> float:
    value = (raw or "").strip()
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise CalibrationInputError(f"{case_id}: {field} must be numeric") from exc
    if not math.isfinite(result) or result < 0:
        raise CalibrationInputError(f"{case_id}: {field} must be finite and >= 0")
    return result


def load_records(path: Path) -> tuple[list[dict[str, Any]], str]:
    if not path.is_file():
        raise CalibrationInputError(f"input CSV does not exist: {path}")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise CalibrationInputError("missing CSV columns: " + ", ".join(sorted(missing)))
        for row_number, row in enumerate(reader, start=2):
            case_id = (row.get("case_id") or "").strip()
            stratum = (row.get("stratum") or "").strip()
            if not case_id:
                raise CalibrationInputError(f"row {row_number}: case_id is required")
            if case_id in seen:
                raise CalibrationInputError(f"row {row_number}: duplicate case_id {case_id!r}")
            seen.add(case_id)
            if not stratum:
                raise CalibrationInputError(f"{case_id}: stratum is required")
            observed = _number(row.get("observed_min"), "observed_min", case_id)
            parsed: dict[str, float] = {}
            for system in ("candidate", "reference"):
                p50 = _number(row.get(f"{system}_p50_min"), f"{system}_p50_min", case_id)
                p90 = _number(row.get(f"{system}_p90_min"), f"{system}_p90_min", case_id)
                if p50 > p90:
                    raise CalibrationInputError(f"{case_id}: {system} requires p50 <= p90")
                parsed[f"{system}_p50_min"] = p50
                parsed[f"{system}_p90_min"] = p90
            records.append({
                "case_id": case_id,
                "stratum": stratum,
                "observed_min": observed,
                **parsed,
            })
    if not records:
        raise CalibrationInputError("input CSV contains no data rows")
    return records, digest


def pinball_loss(observed: float, forecast: float, quantile: float) -> float:
    error = observed - forecast
    return max(quantile * error, (quantile - 1.0) * error)


def wilson_interval(successes: int, trials: int, z: float = Z_975) -> tuple[float, float] | None:
    if trials <= 0:
        return None
    if not 0 <= successes <= trials:
        raise ValueError("successes must be between zero and trials")
    p = successes / trials
    z2 = z * z
    denominator = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denominator
    half = z * math.sqrt((p * (1.0 - p) / trials) + (z2 / (4.0 * trials * trials))) / denominator
    return max(0.0, center - half), min(1.0, center + half)


def _summarize(records: list[dict[str, Any]], system: str) -> dict[str, Any]:
    observed = [row["observed_min"] for row in records]
    p50 = [row[f"{system}_p50_min"] for row in records]
    p90 = [row[f"{system}_p90_min"] for row in records]
    n = len(records)
    hit50 = sum(actual <= forecast for actual, forecast in zip(observed, p50))
    hit90 = sum(actual <= forecast for actual, forecast in zip(observed, p90))
    within = sum(q50 < actual <= q90 for actual, q50, q90 in zip(observed, p50, p90))
    loss50 = [pinball_loss(actual, forecast, 0.50) for actual, forecast in zip(observed, p50)]
    loss90 = [pinball_loss(actual, forecast, 0.90) for actual, forecast in zip(observed, p90)]
    median_errors = [forecast - actual for actual, forecast in zip(observed, p50)]
    return {
        "case_count": n,
        "p50_coverage": hit50 / n,
        "p50_coverage_ci95_wilson": list(wilson_interval(hit50, n) or ()),
        "p50_calibration_error_abs": abs(hit50 / n - 0.50),
        "p50_mae_min": statistics.mean(abs(error) for error in median_errors),
        "p50_bias_min": statistics.mean(median_errors),
        "p50_pinball_loss_min": statistics.mean(loss50),
        "p90_coverage": hit90 / n,
        "p90_coverage_ci95_wilson": list(wilson_interval(hit90, n) or ()),
        "p90_calibration_error_abs": abs(hit90 / n - 0.90),
        "p90_exceedance_rate": 1.0 - hit90 / n,
        "p90_pinball_loss_min": statistics.mean(loss90),
        "between_p50_and_p90_share": within / n,
        "between_p50_and_p90_ci95_wilson": list(wilson_interval(within, n) or ()),
        "mean_pinball_loss_min": statistics.mean(loss50 + loss90),
    }


def analyze(
    records: list[dict[str, Any]],
    *,
    candidate_name: str = "candidate",
    reference_name: str = "reference",
    min_cases_for_calibration_gate: int = 200,
    calibration_tolerance: float = 0.05,
) -> dict[str, Any]:
    if min_cases_for_calibration_gate < 1:
        raise ValueError("min_cases_for_calibration_gate must be >= 1")
    if not 0 < calibration_tolerance < 0.5:
        raise ValueError("calibration_tolerance must be in (0, 0.5)")
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        groups[record["stratum"]].append(record)

    def score_group(items: list[dict[str, Any]]) -> dict[str, Any]:
        cand = _summarize(items, "candidate")
        ref = _summarize(items, "reference")
        cand_loss = cand["mean_pinball_loss_min"]
        ref_loss = ref["mean_pinball_loss_min"]
        skill = 1.0 - cand_loss / ref_loss if ref_loss > 0 else None
        gate = {
            "minimum_cases": min_cases_for_calibration_gate,
            "calibration_tolerance": calibration_tolerance,
            "p50_within_tolerance": cand["p50_calibration_error_abs"] <= calibration_tolerance,
            "p90_within_tolerance": cand["p90_calibration_error_abs"] <= calibration_tolerance,
            "sample_size_sufficient": cand["case_count"] >= min_cases_for_calibration_gate,
        }
        gate["diagnostic_status"] = (
            "calibration_gate_met"
            if gate["sample_size_sufficient"] and gate["p50_within_tolerance"] and gate["p90_within_tolerance"]
            else "insufficient_sample"
            if not gate["sample_size_sufficient"]
            else "calibration_outside_tolerance"
        )
        return {
            "candidate": cand,
            "reference": ref,
            "comparison": {
                "candidate_minus_reference_mean_pinball_loss_min": cand_loss - ref_loss,
                "candidate_pinball_skill_vs_reference": skill,
                "candidate_minus_reference_p50_mae_min": cand["p50_mae_min"] - ref["p50_mae_min"],
            },
            "candidate_calibration_gate": gate,
        }

    overall = score_group(records)
    by_stratum = {name: score_group(groups[name]) for name in sorted(groups)}
    return {
        "schema_version": "0.1.0",
        "benchmark": "observed journey-time quantile calibration",
        "candidate_system": candidate_name,
        "reference_system": reference_name,
        "overall": overall,
        "by_stratum": by_stratum,
        "method": {
            "quantiles": list(QUANTILES),
            "p50_coverage_target": 0.50,
            "p90_coverage_target": 0.90,
            "pinball_loss": "mean asymmetric quantile loss in minutes; lower is better",
            "p50_bias": "forecast median minus observed journey time; positive means overprediction",
            "p90_exceedance": "share of observed trips above the forecast p90; target is approximately 10%",
            "paired_design": "each case has one observed journey and both candidate/reference p50/p90 forecasts on the same case",
            "confidence_interval": "Wilson intervals are descriptive only and assume independent cases",
            "limitations": [
                "The sample may not be representative; selection, missing AVL and completed-trip bias must be audited separately.",
                "Repeated observations clustered by vehicle, day, route, OD pair or operator require cluster-aware bootstrap or hierarchical inference.",
                "A p90 forecast is not a guarantee that 90% of every subgroup will be on time.",
                "This evaluator does not route, validate GTFS, infer cancelled-trip time, or establish accessibility/fare/safety feasibility.",
                "The candidate calibration gate is diagnostic and does not establish SOTA superiority or production readiness.",
            ],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--candidate", default="candidate")
    parser.add_argument("--reference", default="reference")
    parser.add_argument("--min-cases", type=int, default=200)
    parser.add_argument("--calibration-tolerance", type=float, default=0.05)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        records, digest = load_records(args.input_csv)
        result = analyze(
            records,
            candidate_name=args.candidate,
            reference_name=args.reference,
            min_cases_for_calibration_gate=args.min_cases,
            calibration_tolerance=args.calibration_tolerance,
        )
    except (OSError, CalibrationInputError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    result["input_csv_sha256"] = digest
    payload = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
