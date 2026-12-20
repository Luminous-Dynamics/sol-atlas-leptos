#!/usr/bin/env python3
"""Censored pollutant-flux benchmark.

Compares simple substitutions, ROS-style point imputation, and a censored
lognormal likelihood estimator on frozen synthetic ground truth. This is a
method benchmark, not a field-ready load model.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas/censored-pollutant-flux-v0.1.schema.json"
FIXTURE_PATH = ROOT / "research/water-infrastructure/CENSORED_POLLUTANT_FLUX_SYNTHETIC_FIXTURE_V0_1.json"
_NORMAL = NormalDist()


def _number(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{field}: expected finite number")
    return float(value)


def _normal_pdf(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def _normal_cdf(z):
    return max(1e-300, 0.5 * math.erfc(-z / math.sqrt(2.0)))


def prepare_observations(scenario):
    """Separate scoring truth from data visible to estimators."""
    q = _number(scenario["q_m3_s"], "q_m3_s")
    records = []
    truth = []
    previous = -1
    for i, item in enumerate(scenario["observations"]):
        index = item["time_index"]
        if isinstance(index, bool) or not isinstance(index, int) or index <= previous:
            raise ValueError("time_index values must be strictly increasing integers")
        previous = index
        true_value = _number(item["true_concentration_mg_l"], f"truth[{i}]")
        lod = _number(item["detection_limit_mg_l"], f"lod[{i}]")
        if true_value <= 0 or lod <= 0:
            raise ValueError("truth and detection limits must be positive")
        truth.append(true_value)
        detected = true_value > lod
        records.append({
            "time_index": index,
            "q_m3_s": q,
            "observed_value_mg_l": true_value if detected else None,
            "detection_limit_mg_l": lod if not detected else None,
            "censoring_state": "detected" if detected else "left_censored",
        })
    return records, truth, q


def fit_censored_lognormal(records, max_iterations=1000, tolerance=1e-10):
    """EM maximum-likelihood fit for a lognormal sample with left censoring.

    Detected log-values are exact. A censored value contributes the likelihood
    P(log(C) <= log(LOD)). This estimates a marginal concentration distribution;
    it does not model concentration-discharge or temporal dependence.
    """
    detected = [
        math.log(_number(r["observed_value_mg_l"], "observed_value_mg_l"))
        for r in records if r["censoring_state"] == "detected"
    ]
    censored = [
        math.log(_number(r["detection_limit_mg_l"], "detection_limit_mg_l"))
        for r in records if r["censoring_state"] == "left_censored"
    ]
    if len(detected) < 2:
        raise ValueError("censored lognormal MLE requires at least two detected observations")
    mu = sum(detected) / len(detected)
    variance = sum((value - mu) ** 2 for value in detected) / len(detected)
    sigma = max(math.sqrt(variance), 0.05)
    n = len(records)
    converged = False

    for iteration in range(1, max_iterations + 1):
        expected_sum = sum(detected)
        expected_square_sum = sum(value * value for value in detected)
        for log_lod in censored:
            z = (log_lod - mu) / sigma
            cdf = _normal_cdf(z)
            lam = _normal_pdf(z) / cdf
            expected_log = mu - sigma * lam
            conditional_variance = sigma * sigma * max(0.0, 1.0 - z * lam - lam * lam)
            expected_sum += expected_log
            expected_square_sum += conditional_variance + expected_log * expected_log

        new_mu = expected_sum / n
        new_variance = max(expected_square_sum / n - new_mu * new_mu, 1e-8)
        new_sigma = max(math.sqrt(new_variance), 1e-4)
        if abs(new_mu - mu) <= tolerance and abs(new_sigma - sigma) <= tolerance:
            mu, sigma = new_mu, new_sigma
            converged = True
            break
        mu, sigma = new_mu, new_sigma

    if not converged:
        raise ValueError("censored lognormal MLE did not converge")

    return {"mu_log": mu, "sigma_log": sigma, "iterations": iteration, "converged": converged}


def conditional_lognormal_mean_below_limit(lod, mu, sigma):
    """E[C | C <= LOD] under a fitted lognormal distribution."""
    lod = _number(lod, "detection_limit_mg_l")
    if lod <= 0:
        raise ValueError("detection limit must be positive")
    z = (math.log(lod) - mu) / sigma
    numerator = _normal_cdf(z - sigma)
    denominator = _normal_cdf(z)
    value = math.exp(mu + 0.5 * sigma * sigma) * numerator / denominator
    return min(lod, max(0.0, value))


def ros_style_imputation(records, min_detects=5, min_detect_fraction=0.5):
    """ROS-style point imputation with the Caravan-Qual documented fallback rule.

    This transparent implementation is a comparator, not a claim of exact
    byte-for-byte reproduction of the upstream pipeline.
    """
    detected = [
        (i, _number(r["observed_value_mg_l"], "observed_value_mg_l"))
        for i, r in enumerate(records) if r["censoring_state"] == "detected"
    ]
    censored = [
        (i, _number(r["detection_limit_mg_l"], "detection_limit_mg_l"))
        for i, r in enumerate(records) if r["censoring_state"] == "left_censored"
    ]
    n = len(records)
    if not censored:
        return [value if value is not None else 0.0 for value in [r["observed_value_mg_l"] for r in records]], "none"
    if len(detected) < min_detects or len(detected) / n < min_detect_fraction:
        return [
            (r["observed_value_mg_l"] if r["censoring_state"] == "detected"
             else r["detection_limit_mg_l"] * 0.5)
            for r in records
        ], "LOD/2"
    if len(detected) < 2:
        raise ValueError("ROS requires at least two detected values")

    sorted_detected = sorted(value for _, value in detected)
    z_values = [_NORMAL.inv_cdf((i + 1) / (len(sorted_detected) + 1)) for i in range(len(sorted_detected))]
    y_values = [math.log(value) for value in sorted_detected]
    z_bar = sum(z_values) / len(z_values)
    y_bar = sum(y_values) / len(y_values)
    sxx = sum((z - z_bar) ** 2 for z in z_values)
    if sxx <= 1e-12:
        return [
            (r["observed_value_mg_l"] if r["censoring_state"] == "detected"
             else r["detection_limit_mg_l"] * 0.5)
            for r in records
        ], "LOD/2"
    slope = sum((z - z_bar) * (y - y_bar) for z, y in zip(z_values, y_values)) / sxx
    intercept = y_bar - slope * z_bar

    combined = [value for _, value in detected] + [lod for _, lod in censored]
    ordering = sorted(range(len(combined)), key=lambda i: (combined[i], i))
    ranks = [0] * len(combined)
    for rank, original_index in enumerate(ordering):
        ranks[original_index] = rank

    estimates = [None] * n
    for index, value in detected:
        estimates[index] = value
    for j, (index, lod) in enumerate(censored):
        rank = ranks[len(detected) + j]
        p = (rank + 1) / (len(combined) + 1)
        estimate = math.exp(intercept + slope * _NORMAL.inv_cdf(p))
        estimates[index] = min(lod, max(0.0, estimate))
    return estimates, "ROS"


def estimate_concentrations(records, method):
    if method in {"zero_substitution", "lod2_substitution", "lod_substitution"}:
        estimates = []
        for record in records:
            if record["censoring_state"] == "detected":
                estimates.append(record["observed_value_mg_l"])
            else:
                lod = record["detection_limit_mg_l"]
                factor = {"zero_substitution": 0.0, "lod2_substitution": 0.5, "lod_substitution": 1.0}[method]
                estimates.append(lod * factor)
        return estimates, {"status": "estimated", "imputation_method": method}

    if method == "ros_style":
        estimates, actual_method = ros_style_imputation(records)
        return estimates, {"status": "estimated", "imputation_method": actual_method}

    if method == "censored_lognormal_mle":
        model = fit_censored_lognormal(records)
        estimates = []
        for record in records:
            if record["censoring_state"] == "detected":
                estimates.append(record["observed_value_mg_l"])
            else:
                estimates.append(conditional_lognormal_mean_below_limit(
                    record["detection_limit_mg_l"], model["mu_log"], model["sigma_log"]
                ))
        return estimates, {"status": "estimated", "imputation_method": "conditional_lognormal_mle", **model}

    raise ValueError(f"unknown censored estimator: {method}")


def load_kg(records, concentrations, duration_seconds):
    if len(records) != len(concentrations):
        raise ValueError("concentration vector length mismatch")
    total_grams = 0.0
    for i, (record, concentration) in enumerate(zip(records, concentrations)):
        q = _number(record["q_m3_s"], f"records[{i}].q_m3_s")
        c = _number(concentration, f"concentrations[{i}]")
        dt = _number(duration_seconds, "duration_seconds")
        if q < 0 or c < 0 or dt <= 0:
            raise ValueError("negative flow/concentration or nonpositive duration")
        total_grams += q * c * dt
    return total_grams / 1000.0


def censoring_identification_bounds(records, duration_seconds):
    lower = [
        record["observed_value_mg_l"] if record["censoring_state"] == "detected" else 0.0
        for record in records
    ]
    upper = [
        record["observed_value_mg_l"] if record["censoring_state"] == "detected" else record["detection_limit_mg_l"]
        for record in records
    ]
    return load_kg(records, lower, duration_seconds), load_kg(records, upper, duration_seconds)


def benchmark_fixture(path=FIXTURE_PATH):
    fixture = json.loads(Path(path).read_text(encoding="utf-8"))
    if fixture.get("evidence_class") != "synthetic":
        raise ValueError("censored benchmark accepts only synthetic fixtures")
    duration = fixture["sample_duration_seconds"]
    methods = ("zero_substitution", "lod2_substitution", "lod_substitution", "ros_style", "censored_lognormal_mle")
    output = {
        "status": "SYNTHETIC_ONLY",
        "benchmark_id": fixture["benchmark_id"],
        "scenario_count": len(fixture["scenarios"]),
        "method_count": len(methods),
        "results": [],
        "claim_ceiling": fixture["claim_ceiling"],
    }

    for scenario in fixture["scenarios"]:
        records, truth, _ = prepare_observations(scenario)
        reference = load_kg(records, truth, duration)
        lower, upper = censoring_identification_bounds(records, duration)
        censored_count = sum(r["censoring_state"] == "left_censored" for r in records)
        for method in methods:
            try:
                estimates, diagnostics = estimate_concentrations(records, method)
                estimate = load_kg(records, estimates, duration)
                error = None if reference == 0 else (estimate - reference) / reference
                output["results"].append({
                    "scenario_id": scenario["scenario_id"],
                    "method": method,
                    "status": diagnostics["status"],
                    "sample_count": len(records),
                    "detected_count": len(records) - censored_count,
                    "censored_count": censored_count,
                    "censoring_fraction": censored_count / len(records),
                    "reference_load_kg": reference,
                    "estimated_load_kg": estimate,
                    "signed_relative_error": error,
                    "absolute_relative_error": None if error is None else abs(error),
                    "censoring_lower_bound_kg": lower,
                    "censoring_upper_bound_kg": upper,
                    "reference_within_censoring_bounds": lower - 1e-12 <= reference <= upper + 1e-12,
                    "diagnostics": diagnostics,
                })
            except ValueError as exc:
                output["results"].append({
                    "scenario_id": scenario["scenario_id"],
                    "method": method,
                    "status": "blocked",
                    "block_reason": str(exc),
                    "sample_count": len(records),
                    "detected_count": len(records) - censored_count,
                    "censored_count": censored_count,
                    "censoring_fraction": censored_count / len(records),
                    "reference_load_kg": reference,
                    "estimated_load_kg": None,
                    "signed_relative_error": None,
                    "absolute_relative_error": None,
                    "censoring_lower_bound_kg": lower,
                    "censoring_upper_bound_kg": upper,
                    "reference_within_censoring_bounds": lower - 1e-12 <= reference <= upper + 1e-12,
                    "diagnostics": {"status": "blocked"},
                })
    return output


def validate_payload(payload):
    import jsonschema
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    errors = list(jsonschema.Draft202012Validator(schema).iter_errors(payload))
    if errors:
        raise ValueError("; ".join(error.message for error in errors))
    ids = [scenario["scenario_id"] for scenario in payload["scenarios"]]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate scenario_id")
    for scenario in payload["scenarios"]:
        times = [item["time_index"] for item in scenario["observations"]]
        if times != list(range(len(times))):
            raise ValueError(f"{scenario['scenario_id']}: time indices must be contiguous and ordered")
    return payload


def validate_fixture(path=FIXTURE_PATH):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_payload(payload)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE_PATH
    try:
        validate_fixture(path)
        result = benchmark_fixture(path)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
