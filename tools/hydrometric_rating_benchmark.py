#!/usr/bin/env python3
"""Hydrometric Rating Qualification Benchmark (HRQB) v0.1.

Synthetic software benchmark for rating-curve qualification, not a field rating tool.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/hydrometric-rating-qualification-v0.1.schema.json"
FIXTURE_PATH = ROOT / "schemas/examples/hydrometric-rating-qualification-synthetic-v0.1.json"
Z95 = 1.96


def _finite_number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label}: expected finite number")
    return float(value)


def validate_payload(payload):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"schema: {'/'.join(str(part) for part in error.absolute_path)}: {error.message}"
        for error in validator.iter_errors(payload)
    ]
    if errors:
        return errors
    if payload.get("evidence_class") != "synthetic":
        return ["claim: HRQB v0.1 accepts only an explicitly synthetic fixture"]

    global_ids = set()
    for scenario in payload["scenarios"]:
        local_ids = set()
        calibration = scenario["calibration_gaugings"]
        evaluation = scenario["evaluation_samples"]
        if len(calibration) < 3:
            errors.append(f"{scenario['scenario_id']}: at least three calibration gaugings are required")
        for group_name, records in (("calibration", calibration), ("evaluation", evaluation)):
            for record in records:
                rid = record["record_id"]
                if rid in local_ids or rid in global_ids:
                    errors.append(f"{scenario['scenario_id']}: duplicate record_id {rid}")
                local_ids.add(rid)
                for field in ("stage_m", "discharge_m3_s", "measurement_uncertainty_pct"):
                    try:
                        _finite_number(record[field], f"{rid}.{field}")
                    except ValueError as exc:
                        errors.append(str(exc))
                if record["stage_m"] <= scenario["h0_m"]:
                    errors.append(f"{rid}: stage_m must exceed the gauge-zero offset h0_m")
                if record["discharge_m3_s"] <= 0:
                    errors.append(f"{rid}: discharge must be positive")
                if record["measurement_uncertainty_pct"] <= 0:
                    errors.append(f"{rid}: measurement uncertainty must be positive")
        global_ids.update(local_ids)
        calibration_datums = {r["datum_id"] for r in calibration}
        if calibration_datums != {scenario["datum_id"]}:
            errors.append(f"{scenario['scenario_id']}: calibration datum does not match declared datum_id")
    return errors


def _percentile(values, probability):
    if not values:
        return None
    values = sorted(values)
    position = (len(values) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return values[lower]
    fraction = position - lower
    return values[lower] + fraction * (values[upper] - values[lower])


def fit_rating_curve(gaugings, h0_m, datum_id):
    """Fit weighted log-linear Q = a * (h - h0)^b within the calibration datum."""
    if len(gaugings) < 3:
        raise ValueError("at least three discharge gaugings are required")
    x_values = []
    y_values = []
    sigmas = []
    for i, point in enumerate(gaugings):
        stage = _finite_number(point.get("stage_m"), f"gauging[{i}].stage_m")
        discharge = _finite_number(point.get("discharge_m3_s"), f"gauging[{i}].discharge_m3_s")
        uncertainty = _finite_number(point.get("measurement_uncertainty_pct"), f"gauging[{i}].measurement_uncertainty_pct")
        if point.get("datum_id") != datum_id:
            raise ValueError("calibration gaugings use mixed or mismatched vertical datums")
        if stage <= h0_m or discharge <= 0 or uncertainty <= 0:
            raise ValueError("stage must exceed h0 and discharge/uncertainty must be positive")
        x_values.append(math.log(stage - h0_m))
        y_values.append(math.log(discharge))
        sigmas.append(max(uncertainty / 100.0, 0.005))

    weights = [1.0 / (sigma * sigma) for sigma in sigmas]
    sum_w = sum(weights)
    x_bar = sum(w * x for w, x in zip(weights, x_values)) / sum_w
    y_bar = sum(w * y for w, y in zip(weights, y_values)) / sum_w
    sxx = sum(w * (x - x_bar) ** 2 for w, x in zip(weights, x_values))
    if sxx <= 1e-12:
        raise ValueError("calibration gaugings do not span a usable stage range")
    slope = sum(
        w * (x - x_bar) * (y - y_bar)
        for w, x, y in zip(weights, x_values, y_values)
    ) / sxx
    intercept = y_bar - slope * x_bar
    residuals = [y - (intercept + slope * x) for x, y in zip(x_values, y_values)]
    standardized_sse = sum(w * residual * residual for w, residual in zip(weights, residuals))
    residual_scale = max(1.0, standardized_sse / (len(gaugings) - 2))
    return {
        "a": math.exp(intercept),
        "b": slope,
        "intercept": intercept,
        "h0_m": float(h0_m),
        "datum_id": datum_id,
        "stage_min_m": min(point["stage_m"] for point in gaugings),
        "stage_max_m": max(point["stage_m"] for point in gaugings),
        "calibration_count": len(gaugings),
        "sum_w": sum_w,
        "x_bar": x_bar,
        "sxx": sxx,
        "median_sigma_log": statistics.median(sigmas),
        "residual_scale": residual_scale,
    }


def predict_discharge(stage_m, model, datum_id, allow_extrapolation=False):
    stage = _finite_number(stage_m, "stage_m")
    if datum_id != model["datum_id"]:
        raise ValueError("vertical datum mismatch; discharge prediction blocked")
    if stage <= model["h0_m"]:
        raise ValueError("stage does not exceed gauge-zero offset; prediction blocked")
    if not allow_extrapolation and not model["stage_min_m"] <= stage <= model["stage_max_m"]:
        raise ValueError("stage is outside calibration domain; extrapolation blocked")
    x = math.log(stage - model["h0_m"])
    log_prediction = model["intercept"] + model["b"] * x
    leverage = (1.0 / model["sum_w"]) + ((x - model["x_bar"]) ** 2 / model["sxx"])
    sigma = math.sqrt(
        model["residual_scale"] * (model["median_sigma_log"] ** 2 + leverage)
    )
    prediction = math.exp(log_prediction)
    return {
        "discharge_m3_s": prediction,
        "lower_95_m3_s": math.exp(log_prediction - Z95 * sigma),
        "upper_95_m3_s": math.exp(log_prediction + Z95 * sigma),
        "prediction_sigma_log": sigma,
    }


def diagnose_persistent_shift(samples, model, window_size=4, consecutive_windows=2, threshold_log=0.08):
    """Detect sustained signed residuals using non-overlapping chronological windows."""
    ordered = sorted(samples, key=lambda p: p["time_index"])
    residuals = []
    for point in ordered:
        if point["datum_id"] != model["datum_id"]:
            continue
        if not model["stage_min_m"] <= point["stage_m"] <= model["stage_max_m"]:
            continue
        prediction = predict_discharge(point["stage_m"], model, point["datum_id"])
        residuals.append((point["time_index"], math.log(point["discharge_m3_s"] / prediction["discharge_m3_s"])))

    windows = []
    for start in range(0, len(residuals) - window_size + 1, window_size):
        chunk = residuals[start:start + window_size]
        mean_residual = statistics.mean(item[1] for item in chunk)
        windows.append({
            "start_time_index": chunk[0][0],
            "end_time_index": chunk[-1][0],
            "mean_log_residual": mean_residual,
            "exceeds_threshold": abs(mean_residual) >= threshold_log,
        })

    for i in range(len(windows) - consecutive_windows + 1):
        candidate = windows[i:i + consecutive_windows]
        if all(window["exceeds_threshold"] for window in candidate):
            return {
                "detected": True,
                "first_suspect_time_index": candidate[0]["start_time_index"],
                "confirmed_time_index": candidate[-1]["end_time_index"],
                "window_count": consecutive_windows,
                "threshold_log": threshold_log,
                "windows": windows,
            }
    return {
        "detected": False,
        "first_suspect_time_index": None,
        "confirmed_time_index": None,
        "window_count": consecutive_windows,
        "threshold_log": threshold_log,
        "windows": windows,
    }


def diagnose_hysteresis(evaluated_records, threshold_fraction=0.08):
    """Detect direction-dependent Q(h) residuals at the same stage."""
    groups = {"rising": [], "falling": []}
    for item in evaluated_records:
        phase = item["phase"]
        if phase in groups:
            groups[phase].append(item["log_residual"])
    if len(groups["rising"]) < 3 or len(groups["falling"]) < 3:
        return {
            "detected": False,
            "phase_effect_fraction": None,
            "rising_mean_log_residual": None,
            "falling_mean_log_residual": None,
        }
    rising = statistics.mean(groups["rising"])
    falling = statistics.mean(groups["falling"])
    effect = math.exp(rising - falling) - 1.0
    return {
        "detected": abs(effect) >= threshold_fraction,
        "phase_effect_fraction": effect,
        "rising_mean_log_residual": rising,
        "falling_mean_log_residual": falling,
    }


def evaluate_scenario(scenario, model):
    errors = []
    covered = []
    interval_widths = []
    evaluated_records = []
    blocked_datum = 0
    blocked_domain = 0
    for point in sorted(scenario["evaluation_samples"], key=lambda p: p["time_index"]):
        if point["datum_id"] != model["datum_id"]:
            blocked_datum += 1
            continue
        if not model["stage_min_m"] <= point["stage_m"] <= model["stage_max_m"]:
            blocked_domain += 1
            continue
        prediction = predict_discharge(point["stage_m"], model, point["datum_id"])
        observed = point["discharge_m3_s"]
        error = prediction["discharge_m3_s"] / observed - 1.0
        errors.append(error)
        covered.append(prediction["lower_95_m3_s"] <= observed <= prediction["upper_95_m3_s"])
        interval_widths.append(
            (prediction["upper_95_m3_s"] - prediction["lower_95_m3_s"]) /
            prediction["discharge_m3_s"]
        )
        evaluated_records.append({
            **point,
            "log_residual": math.log(observed / prediction["discharge_m3_s"]),
        })

    shift = diagnose_persistent_shift(scenario["evaluation_samples"], model)
    hysteresis = diagnose_hysteresis(evaluated_records)
    if shift["detected"]:
        status = "rating_shift_suspected"
    elif hysteresis["detected"]:
        status = "single_valued_stage_rating_inadequate"
    elif blocked_datum or blocked_domain:
        status = "prediction_blocked"
    else:
        status = "qualified_within_calibration_domain"

    abs_errors = [abs(error) for error in errors]
    return {
        "scenario_id": scenario["scenario_id"],
        "scenario_type": scenario["scenario_type"],
        "status": status,
        "evaluation_count": len(scenario["evaluation_samples"]),
        "prediction_count": len(errors),
        "blocked_datum_count": blocked_datum,
        "blocked_extrapolation_count": blocked_domain,
        "mean_signed_relative_error_pct": 100.0 * statistics.mean(errors) if errors else None,
        "median_absolute_relative_error_pct": 100.0 * statistics.median(abs_errors) if errors else None,
        "p95_absolute_relative_error_pct": 100.0 * _percentile(abs_errors, 0.95) if errors else None,
        "nominal_95_interval_coverage_pct": 100.0 * statistics.mean(covered) if covered else None,
        "mean_95_interval_width_pct_of_prediction": 100.0 * statistics.mean(interval_widths) if interval_widths else None,
        "shift_diagnostic": shift,
        "hysteresis_diagnostic": hysteresis,
    }


def benchmark_fixture(path=FIXTURE_PATH):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    errors = validate_payload(payload)
    if errors:
        raise ValueError("; ".join(errors))
    results = []
    for scenario in payload["scenarios"]:
        model = fit_rating_curve(scenario["calibration_gaugings"], scenario["h0_m"], scenario["datum_id"])
        result = evaluate_scenario(scenario, model)
        result["calibration"] = {
            "a": model["a"],
            "b": model["b"],
            "h0_m": model["h0_m"],
            "stage_min_m": model["stage_min_m"],
            "stage_max_m": model["stage_max_m"],
            "calibration_count": model["calibration_count"],
        }
        if scenario["scenario_type"] == "persistent_shift":
            expected = scenario["known_shift_time_index"]
            result["shift_diagnostic"]["known_shift_time_index"] = expected
            detected = result["shift_diagnostic"]["first_suspect_time_index"]
            result["shift_diagnostic"]["first_suspect_delay_samples"] = (
                None if detected is None else detected - expected
            )
        results.append(result)
    return {
        "status": "SYNTHETIC_ONLY",
        "benchmark_id": payload["benchmark_id"],
        "curve_model": "weighted log-linear power rating: Q = a * (stage - h0)^b",
        "calibration_weighting": "inverse square of reported relative discharge measurement uncertainty",
        "prediction_interval": "nominal 95%; measurement uncertainty plus weighted parameter uncertainty",
        "scenario_count": len(results),
        "results": results,
        "claim_ceiling": payload["claim_ceiling"],
    }


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE_PATH
    try:
        result = benchmark_fixture(path)
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
