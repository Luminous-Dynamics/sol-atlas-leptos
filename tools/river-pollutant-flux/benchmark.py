#!/usr/bin/env python3
"""Deterministic pollutant mass-flux benchmark. Standard library only; not a field model."""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path


def _number(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{field}: expected finite number")
    return float(value)


def validate_hydrograph(points):
    """Validate only time and discharge; sampling policies must not require pollutant values."""
    if not isinstance(points, list) or len(points) < 2:
        raise ValueError("hydrograph: at least two observations required")
    previous = None
    for i, point in enumerate(points):
        if not isinstance(point, dict):
            raise ValueError(f"observation[{i}]: expected object")
        t = _number(point.get("time_minutes"), f"observation[{i}].time_minutes")
        q = _number(point.get("q_m3_s"), f"observation[{i}].q_m3_s")
        if q < 0:
            raise ValueError(f"observation[{i}]: negative discharge")
        if previous is not None and t <= previous:
            raise ValueError("timestamps must be strictly increasing")
        previous = t


def validate_series(points):
    validate_hydrograph(points)
    for i, point in enumerate(points):
        concentration = _number(point.get("c_mg_l"), f"observation[{i}].c_mg_l")
        if concentration < 0:
            raise ValueError(f"observation[{i}]: negative concentration")


def integrate_load_kg(points, concentrations=None):
    """Exact integral of piecewise-linear Q and C; mg/L == g/m3."""
    validate_series(points)
    if concentrations is None:
        concentrations = [p["c_mg_l"] for p in points]
    if len(concentrations) != len(points):
        raise ValueError("concentration vector length mismatch")
    total_grams = 0.0
    for i in range(len(points) - 1):
        q0 = _number(points[i]["q_m3_s"], f"q[{i}]")
        q1 = _number(points[i + 1]["q_m3_s"], f"q[{i+1}]")
        c0 = _number(concentrations[i], f"c[{i}]")
        c1 = _number(concentrations[i + 1], f"c[{i+1}]")
        if q0 < 0 or q1 < 0 or c0 < 0 or c1 < 0:
            raise ValueError("negative discharge or concentration")
        dt_seconds = (_number(points[i + 1]["time_minutes"], "time") -
                      _number(points[i]["time_minutes"], "time")) * 60.0
        dq, dc = q1 - q0, c1 - c0
        # Integral_0^1 (q0 + u*dq)(c0 + u*dc) du, then multiply by dt.
        grams = dt_seconds * (q0*c0 + 0.5*(q0*dc + c0*dq) + dq*dc/3.0)
        total_grams += grams
    return total_grams / 1000.0


def integrate_discharge_volume_m3(points):
    validate_hydrograph(points)
    volume = 0.0
    for left, right in zip(points, points[1:]):
        dt_seconds = (right["time_minutes"] - left["time_minutes"]) * 60.0
        volume += 0.5 * (left["q_m3_s"] + right["q_m3_s"]) * dt_seconds
    return volume


def validate_sample_indices(points, sample_indices):
    validate_series(points)
    if not isinstance(sample_indices, list) or len(sample_indices) < 2:
        raise ValueError("at least two concentration samples required")
    if sample_indices[0] != 0 or sample_indices[-1] != len(points) - 1:
        raise ValueError("samples must include both endpoints; extrapolation is forbidden")
    if any(isinstance(i, bool) or not isinstance(i, int) for i in sample_indices):
        raise ValueError("sample indices must be integers")
    if any(i < 0 or i >= len(points) for i in sample_indices):
        raise ValueError("sample index out of range")
    if any(a >= b for a, b in zip(sample_indices, sample_indices[1:])):
        raise ValueError("sample indices must be unique and strictly increasing")


def interpolate_sparse_concentration(points, sample_indices):
    validate_sample_indices(points, sample_indices)
    estimate = [None] * len(points)
    segment = 0
    for i, point in enumerate(points):
        while segment + 1 < len(sample_indices) - 1 and i > sample_indices[segment + 1]:
            segment += 1
        left_i, right_i = sample_indices[segment], sample_indices[segment + 1]
        left, right = points[left_i], points[right_i]
        fraction = ((point["time_minutes"] - left["time_minutes"]) /
                    (right["time_minutes"] - left["time_minutes"]))
        estimate[i] = left["c_mg_l"] + fraction * (right["c_mg_l"] - left["c_mg_l"])
    return estimate


def sample_equal_budget(points, budget):
    validate_hydrograph(points)
    n = len(points)
    if isinstance(budget, bool) or not isinstance(budget, int) or not 2 <= budget <= n:
        raise ValueError("budget must be an integer between 2 and the series length")
    return [int(math.floor(i * (n - 1) / (budget - 1) + 0.5)) for i in range(budget)]


def sample_flow_stratified(points, budget):
    """Equal-budget sampling using Q level and |dQ/dt|, never pollutant concentration."""
    validate_hydrograph(points)
    n = len(points)
    if isinstance(budget, bool) or not isinstance(budget, int) or not 2 <= budget <= n:
        raise ValueError("budget must be an integer between 2 and the series length")
    if budget == 2:
        return [0, n - 1]
    q = [p["q_m3_s"] for p in points]
    t = [p["time_minutes"] for p in points]
    slopes = [0.0] * n
    for i in range(1, n - 1):
        slopes[i] = abs(q[i + 1] - q[i - 1]) / (t[i + 1] - t[i - 1])
    max_q, max_slope = max(q), max(slopes)
    salience = [
        (q[i] / max_q if max_q > 0 else 0.0) +
        0.5 * (slopes[i] / max_slope if max_slope > 0 else 0.0)
        for i in range(n)
    ]
    interior_count = n - 2
    bins = budget - 2
    selected = [0]
    for j in range(bins):
        lo = 1 + j * interior_count // bins
        hi = 1 + (j + 1) * interior_count // bins
        selected.append(max(range(lo, hi), key=lambda i: (salience[i], -i)))
    selected.append(n - 1)
    return selected


def sample_flow_plus_random_sentinels(points, budget, seed=20261220):
    """Flow-selected core plus time-stratified random sentinels; never uses concentration values."""
    validate_hydrograph(points)
    n = len(points)
    if isinstance(budget, bool) or not isinstance(budget, int) or not 4 <= budget <= n:
        raise ValueError("hybrid budget must be an integer between 4 and the series length")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("sentinel seed must be an integer")

    sentinel_count = max(1, budget // 4)
    core_budget = budget - sentinel_count
    selected = set(sample_flow_stratified(points, core_budget))
    rng = random.Random(seed)
    interior_count = n - 2

    for j in range(sentinel_count):
        lo = 1 + j * interior_count // sentinel_count
        hi = 1 + (j + 1) * interior_count // sentinel_count
        candidates = [i for i in range(lo, hi) if i not in selected]
        if not candidates:
            candidates = [i for i in range(1, n - 1) if i not in selected]
        if not candidates:
            raise ValueError("no unused interior points available for sentinel sampling")
        selected.add(rng.choice(candidates))

    result = sorted(selected)
    if len(result) != budget or result[0] != 0 or result[-1] != n - 1:
        raise RuntimeError("hybrid sampler failed its exact-budget or endpoint invariant")
    return result


def estimate_load_kg(points, sample_indices, method):
    validate_sample_indices(points, sample_indices)
    if method == "piecewise_linear":
        concentrations = interpolate_sparse_concentration(points, sample_indices)
        return integrate_load_kg(points, concentrations)
    if method == "last_observation_carried_forward":
        latest = 0
        concentrations = []
        for i in range(len(points)):
            while latest + 1 < len(sample_indices) and i >= sample_indices[latest + 1]:
                latest += 1
            concentrations.append(points[sample_indices[latest]]["c_mg_l"])
        return integrate_load_kg(points, concentrations)
    if method == "sample_mean_times_total_volume":
        mean_c = sum(points[i]["c_mg_l"] for i in sample_indices) / len(sample_indices)
        return mean_c * integrate_discharge_volume_m3(points) / 1000.0
    raise ValueError(f"unknown estimator: {method}")


def benchmark_fixture(path):
    fixture = json.loads(Path(path).read_text(encoding="utf-8"))
    if fixture.get("evidence_class") != "synthetic":
        raise ValueError("this harness accepts only explicitly synthetic fixtures")
    sentinel_seed = 20261220
    output = {
        "status": "SYNTHETIC_ONLY",
        "benchmark_id": fixture.get("benchmark_id"),
        "sample_budget": 13,
        "sentinel_seed": sentinel_seed,
        "sentinel_fraction_target": 0.25,
        "sentinel_count": max(1, 13 // 4),
        "sentinel_fraction_actual": max(1, 13 // 4) / 13,
        "results": [],
        "sentinel_seed_sweep": {
            "seed_range": [0, 99],
            "seed_count": 100,
            "sample_budget": 13,
            "results": [],
            "event_detection": [],
        },
        "claim_ceiling": fixture.get("claim_ceiling"),
    }
    for scenario in fixture["scenarios"]:
        points = scenario["observations"]
        validate_series(points)
        budget = min(output["sample_budget"], len(points))
        reference = integrate_load_kg(points)
        seed_sweep = evaluate_sentinel_seed_sweep(
            points,
            budget,
            event_window=scenario.get("diagnostic_event_window_minutes"),
            seed_start=0,
            seed_count=100,
        )
        for item in seed_sweep["results"]:
            output["sentinel_seed_sweep"]["results"].append({
                "scenario_id": scenario["scenario_id"],
                **item,
            })
        if seed_sweep["event_detection"] is not None:
            output["sentinel_seed_sweep"]["event_detection"].append({
                "scenario_id": scenario["scenario_id"],
                **seed_sweep["event_detection"],
            })
        plans = {
            "equal_time": (sample_equal_budget(points, budget), None),
            "flow_stratified": (sample_flow_stratified(points, budget), None),
            "flow_plus_random_sentinels": (
                sample_flow_plus_random_sentinels(points, budget, seed=sentinel_seed),
                sentinel_seed,
            ),
        }
        for plan_name, (indices, sampling_seed) in plans.items():
            for estimator in ("piecewise_linear", "last_observation_carried_forward",
                              "sample_mean_times_total_volume"):
                estimate = estimate_load_kg(points, indices, estimator)
                rel = None if reference == 0 else (estimate - reference) / reference
                output["results"].append({
                    "scenario_id": scenario["scenario_id"],
                    "sampling_design": plan_name,
                    "sampling_seed": sampling_seed,
                    "estimator": estimator,
                    "sample_count": len(indices),
                    "sample_times_minutes": [points[i]["time_minutes"] for i in indices],
                    "reference_load_kg": reference,
                    "estimated_load_kg": estimate,
                    "signed_relative_error": rel,
                    "absolute_relative_error": None if rel is None else abs(rel),
                })
    return output


def _linear_percentile(values, probability):
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] + fraction * (ordered[upper] - ordered[lower])


def evaluate_sentinel_seed_sweep(points, budget, event_window=None, seed_start=0, seed_count=100):
    """Evaluate a frozen range of independent sentinel schedules without selecting a best seed."""
    validate_series(points)
    if isinstance(seed_start, bool) or not isinstance(seed_start, int) or seed_start < 0:
        raise ValueError("seed_start must be a non-negative integer")
    if isinstance(seed_count, bool) or not isinstance(seed_count, int) or seed_count < 1:
        raise ValueError("seed_count must be a positive integer")
    if event_window is not None:
        if (
            not isinstance(event_window, list)
            or len(event_window) != 2
            or any(isinstance(x, bool) or not isinstance(x, int) for x in event_window)
            or event_window[0] > event_window[1]
        ):
            raise ValueError("event_window must be a two-element increasing integer list")

    reference = integrate_load_kg(points)
    if reference <= 0:
        raise ValueError("seed sweep requires a positive reference load")
    methods = (
        "piecewise_linear",
        "last_observation_carried_forward",
        "sample_mean_times_total_volume",
    )
    signed_errors = {method: [] for method in methods}
    absolute_errors = {method: [] for method in methods}
    flow_core_budget = budget - max(1, budget // 4)
    flow_core_indices = set(sample_flow_stratified(points, flow_core_budget))
    flow_core_event_detections = 0
    sentinel_event_detections = 0
    combined_event_detections = 0
    incremental_event_detections = 0

    for seed in range(seed_start, seed_start + seed_count):
        indices = sample_flow_plus_random_sentinels(points, budget, seed=seed)
        sentinel_indices = set(indices) - flow_core_indices
        if event_window is not None:
            lo, hi = event_window
            core_hit = any(lo <= points[i]["time_minutes"] <= hi for i in flow_core_indices)
            sentinel_hit = any(lo <= points[i]["time_minutes"] <= hi for i in sentinel_indices)
            combined_hit = any(lo <= points[i]["time_minutes"] <= hi for i in indices)
            if core_hit:
                flow_core_event_detections += 1
            if sentinel_hit:
                sentinel_event_detections += 1
            if combined_hit:
                combined_event_detections += 1
            if not core_hit and combined_hit:
                incremental_event_detections += 1
        for method in methods:
            estimate = estimate_load_kg(points, indices, method)
            signed = (estimate - reference) / reference
            signed_errors[method].append(signed)
            absolute_errors[method].append(abs(signed))

    summaries = []
    for method in methods:
        abs_values = absolute_errors[method]
        signed_values = signed_errors[method]
        summaries.append({
            "estimator": method,
            "seed_count": seed_count,
            "mean_signed_relative_error": sum(signed_values) / seed_count,
            "mean_absolute_relative_error": sum(abs_values) / seed_count,
            "median_absolute_relative_error": _linear_percentile(abs_values, 0.50),
            "p95_absolute_relative_error": _linear_percentile(abs_values, 0.95),
            "worst_absolute_relative_error": max(abs_values),
        })

    detection = None
    if event_window is not None:
        detection = {
            "event_window_minutes": event_window,
            "flow_core_detected_seed_count": flow_core_event_detections,
            "flow_core_capture_rate": flow_core_event_detections / seed_count,
            "sentinel_detected_seed_count": sentinel_event_detections,
            "sentinel_only_capture_rate": sentinel_event_detections / seed_count,
            "combined_detected_seed_count": combined_event_detections,
            "combined_capture_rate": combined_event_detections / seed_count,
            "incremental_detected_seed_count": incremental_event_detections,
            "incremental_capture_rate": incremental_event_detections / seed_count,
            "seed_count": seed_count,
        }
    return {"results": summaries, "event_detection": detection}


def main():
    default = Path("research/water-infrastructure/RIVER_POLLUTANT_FLUX_SYNTHETIC_FIXTURE_V0_1.json")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    result = benchmark_fixture(path)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
