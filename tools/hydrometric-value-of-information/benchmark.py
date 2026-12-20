#!/usr/bin/env python3
"""Synthetic value-of-information benchmark for discharge gauging design.

Policies choose stage-only candidate measurements. Hidden synthetic discharge
truth is used only after selection to simulate gaugings and score the result.
"""
from __future__ import annotations
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas/hydrometric-value-of-information-v0.1.schema.json"
FIXTURE_PATH = ROOT / "research/water-infrastructure/HYDROMETRIC_VALUE_OF_INFORMATION_SYNTHETIC_FIXTURE_V0_1.json"
POLICIES = ("uniform_stage", "random_seeded", "max_uncertainty", "d_optimal", "i_optimal_value")
RIDGE = 1e-9


def _finite(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label}: expected finite number")
    return float(value)


def _inverse_2x2(matrix):
    a, b = matrix[0]
    c, d = matrix[1]
    det = a * d - b * c
    if det <= 0 or not math.isfinite(det):
        raise ValueError("information matrix is not positive definite")
    return [[d / det, -b / det], [-c / det, a / det]]


def _det_2x2(matrix):
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def _logdet_2x2(matrix):
    det = _det_2x2(matrix)
    if det <= 0:
        raise ValueError("information determinant must be positive")
    return math.log(det)


def _feature(stage_m, h0_m):
    stage = _finite(stage_m, "stage_m")
    if stage <= h0_m:
        raise ValueError("stage must exceed gauge-zero offset")
    return [1.0, math.log(stage - h0_m)]


def _add_information(matrix, feature, uncertainty_pct):
    sigma = _finite(uncertainty_pct, "relative_uncertainty_pct") / 100.0
    if sigma <= 0:
        raise ValueError("relative uncertainty must be positive")
    weight = 1.0 / (sigma * sigma)
    return [
        [matrix[0][0] + weight * feature[0] * feature[0],
         matrix[0][1] + weight * feature[0] * feature[1]],
        [matrix[1][0] + weight * feature[1] * feature[0],
         matrix[1][1] + weight * feature[1] * feature[1]],
    ]


def information_matrix(gaugings, h0_m):
    matrix = [[RIDGE, 0.0], [0.0, RIDGE]]
    for item in gaugings:
        matrix = _add_information(
            matrix, _feature(item["stage_m"], h0_m), item["relative_uncertainty_pct"]
        )
    return matrix


def fit_rating_curve(gaugings, h0_m, datum_id=None):
    """Weighted least squares for log(Q)=alpha+b*log(stage-h0)."""
    if len(gaugings) < 3:
        raise ValueError("at least three gaugings are required")
    rows = []
    for i, item in enumerate(gaugings):
        if datum_id is not None and item["datum_id"] != datum_id:
            raise ValueError("mixed vertical datums block rating fit")
        x = _feature(item["stage_m"], h0_m)[1]
        y = math.log(_finite(item["discharge_m3_s"], f"gauging[{i}].discharge_m3_s"))
        sigma = _finite(item["relative_uncertainty_pct"], f"gauging[{i}].relative_uncertainty_pct") / 100.0
        if sigma <= 0:
            raise ValueError("gauging uncertainty must be positive")
        rows.append((x, y, 1.0 / (sigma * sigma)))
    sum_w = sum(row[2] for row in rows)
    x_bar = sum(w * x for x, y, w in rows) / sum_w
    y_bar = sum(w * y for x, y, w in rows) / sum_w
    sxx = sum(w * (x - x_bar) ** 2 for x, y, w in rows)
    if sxx <= 1e-12:
        raise ValueError("gaugings do not span a sufficient stage range")
    beta = sum(w * (x - x_bar) * (y - y_bar) for x, y, w in rows) / sxx
    alpha = y_bar - beta * x_bar
    info = information_matrix(gaugings, h0_m)
    covariance = _inverse_2x2(info)
    return {
        "a": math.exp(alpha), "b": beta, "h0_m": h0_m,
        "datum_id": datum_id,
        "stage_min_m": min(item["stage_m"] for item in gaugings),
        "stage_max_m": max(item["stage_m"] for item in gaugings),
        "information": info, "parameter_covariance": covariance,
        "gauging_count": len(gaugings),
    }


def predict_discharge(stage_m, model):
    feature = _feature(stage_m, model["h0_m"])
    return math.exp(math.log(model["a"]) + model["b"] * feature[1])


def log_prediction_variance(stage_m, model):
    feature = _feature(stage_m, model["h0_m"])
    covariance = model["parameter_covariance"]
    return (
        feature[0] * feature[0] * covariance[0][0]
        + 2.0 * feature[0] * feature[1] * covariance[0][1]
        + feature[1] * feature[1] * covariance[1][1]
    )


def _variance_for_information(risk_grid, information, h0_m):
    total_weight = sum(_finite(item["weight"], "risk_grid.weight") for item in risk_grid)
    if total_weight <= 0:
        raise ValueError("risk-grid weights must sum to a positive value")
    covariance = _inverse_2x2(information)
    result = 0.0
    for item in risk_grid:
        x = _feature(item["stage_m"], h0_m)[1]
        weight = _finite(item["weight"], "risk_grid.weight")
        result += weight * (
            covariance[0][0] + 2.0 * x * covariance[0][1] + x * x * covariance[1][1]
        )
    return result / total_weight


def _eligible_candidates(scenario):
    h0 = scenario["h0_m"]
    candidates, seen = [], set()
    for candidate in scenario["candidate_pool"]:
        cid = candidate["candidate_id"]
        if cid in seen:
            raise ValueError(f"duplicate candidate_id: {cid}")
        seen.add(cid)
        _feature(candidate["stage_m"], h0)
        cost = _finite(candidate["field_cost_units"], f"{cid}.field_cost_units")
        sigma = _finite(candidate["relative_uncertainty_pct"], f"{cid}.relative_uncertainty_pct")
        if cost <= 0 or sigma <= 0:
            raise ValueError(f"{cid}: cost and relative uncertainty must be positive")
        if not isinstance(candidate["safety_approved"], bool) or not isinstance(candidate["access_authorized"], bool):
            raise ValueError(f"{cid}: safety and access approvals must be explicit booleans")
        if candidate["safety_approved"] and candidate["access_authorized"]:
            candidates.append(candidate)
    return candidates


def select_gaugings(scenario, policy, seed=20261220):
    """Select candidates using only known design inputs, never synthetic truth."""
    if policy not in POLICIES:
        raise ValueError(f"unsupported design policy: {policy}")
    h0 = scenario["h0_m"]
    candidates = _eligible_candidates(scenario)
    selected, trace = [], []
    spent = 0.0
    budget = scenario["design_budget_units"]
    maximum = scenario["max_new_gaugings"]
    current_info = information_matrix(scenario["training_gaugings"], h0)
    initial_variance = _variance_for_information(scenario["risk_grid"], current_info, h0)

    def add(candidate, score):
        nonlocal current_info, spent
        current_info = _add_information(
            current_info, _feature(candidate["stage_m"], h0), candidate["relative_uncertainty_pct"]
        )
        spent += candidate["field_cost_units"]
        selected.append(candidate)
        trace.append({
            "candidate_id": candidate["candidate_id"],
            "score_per_cost": score,
            "field_cost_units": candidate["field_cost_units"],
            "cumulative_cost_units": spent,
        })

    if policy in {"uniform_stage", "random_seeded"}:
        pool = sorted(candidates, key=lambda c: c["stage_m"])
        if policy == "random_seeded":
            random.Random(seed).shuffle(pool)
        else:
            n = len(pool)
            indices = sorted({
                min(n - 1, max(0, int(math.floor((j + 0.5) * n / maximum))))
                for j in range(maximum)
            })
            preferred = [pool[i] for i in indices]
            pool = preferred + [c for c in pool if c not in preferred]
        for candidate in pool:
            if len(selected) >= maximum:
                break
            if spent + candidate["field_cost_units"] <= budget + 1e-12:
                add(candidate, None)
    else:
        while len(selected) < maximum:
            best, best_score = None, -math.inf
            for candidate in candidates:
                if candidate in selected:
                    continue
                cost = candidate["field_cost_units"]
                if spent + cost > budget + 1e-12:
                    continue
                feature = _feature(candidate["stage_m"], h0)
                trial_info = _add_information(current_info, feature, candidate["relative_uncertainty_pct"])
                if policy == "i_optimal_value":
                    before = _variance_for_information(scenario["risk_grid"], current_info, h0)
                    after = _variance_for_information(scenario["risk_grid"], trial_info, h0)
                    score = max(0.0, before - after) / cost
                elif policy == "d_optimal":
                    score = (_logdet_2x2(trial_info) - _logdet_2x2(current_info)) / cost
                else:
                    covariance = _inverse_2x2(current_info)
                    x = feature[1]
                    local_variance = covariance[0][0] + 2.0*x*covariance[0][1] + x*x*covariance[1][1]
                    score = local_variance / cost
                if score > best_score:
                    best_score, best = score, candidate
            if best is None or best_score <= 0:
                break
            add(best, best_score)

    final_variance = _variance_for_information(scenario["risk_grid"], current_info, h0)
    return {
        "policy": policy,
        "selected_candidate_ids": [c["candidate_id"] for c in selected],
        "selected_candidates": selected,
        "selected_count": len(selected),
        "cost_units": spent,
        "design_budget_units": budget,
        "initial_weighted_integrated_variance": initial_variance,
        "expected_weighted_integrated_variance": final_variance,
        "expected_variance_reduction_fraction": (
            0.0 if initial_variance <= 0 else (initial_variance - final_variance) / initial_variance
        ),
        "selection_trace": trace,
    }


def simulate_selected_gaugings(scenario, selection):
    """Only after selection, reveal synthetic truth to simulate field measurements."""
    truth = scenario["synthetic_truth"]
    rng = random.Random(truth["measurement_noise_seed"])
    selected_ids = set(selection["selected_candidate_ids"])
    simulated = {}
    for candidate in scenario["candidate_pool"]:
        sigma = candidate["relative_uncertainty_pct"] / 100.0
        noise = rng.gauss(0.0, sigma)
        if candidate["candidate_id"] in selected_ids:
            q = truth["a"] * (candidate["stage_m"] - scenario["h0_m"]) ** truth["b"] * math.exp(noise)
            simulated[candidate["candidate_id"]] = {
                "record_id": candidate["candidate_id"],
                "stage_m": candidate["stage_m"],
                "discharge_m3_s": q,
                "relative_uncertainty_pct": candidate["relative_uncertainty_pct"],
                "datum_id": scenario["training_gaugings"][0]["datum_id"],
            }
    return [simulated[cid] for cid in selection["selected_candidate_ids"]]


def _percentile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] + fraction * (ordered[upper] - ordered[lower])


def evaluate_selection(scenario, selection):
    new_gaugings = simulate_selected_gaugings(scenario, selection)
    combined = scenario["training_gaugings"] + new_gaugings
    model = fit_rating_curve(combined, scenario["h0_m"], combined[0]["datum_id"])
    errors = [
        abs(predict_discharge(point["stage_m"], model) / point["true_discharge_m3_s"] - 1.0)
        for point in scenario["evaluation_points"]
    ]
    errors_pct = [100.0 * error for error in errors]
    return {
        "median_absolute_relative_error_pct": _percentile(errors_pct, 0.5),
        "p95_absolute_relative_error_pct": _percentile(errors_pct, 0.95),
        "mean_absolute_relative_error_pct": sum(errors_pct) / len(errors_pct),
        "post_design_gauging_count": len(combined),
    }


def validate_payload(payload):
    import jsonschema
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    errors = list(jsonschema.Draft202012Validator(schema).iter_errors(payload))
    if errors:
        raise ValueError("; ".join(error.message for error in errors))
    if payload["evidence_class"] != "synthetic":
        raise ValueError("only synthetic design fixtures are accepted")
    seen_scenarios = set()
    for scenario in payload["scenarios"]:
        sid = scenario["scenario_id"]
        if sid in seen_scenarios:
            raise ValueError(f"duplicate scenario_id: {sid}")
        seen_scenarios.add(sid)
        ids = [g["record_id"] for g in scenario["training_gaugings"]]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{sid}: duplicate training record_id")
        _eligible_candidates(scenario)
        for point in scenario["risk_grid"] + scenario["evaluation_points"]:
            _feature(point["stage_m"], scenario["h0_m"])
    return payload


def benchmark_fixture(path=FIXTURE_PATH):
    payload = validate_payload(json.loads(Path(path).read_text(encoding="utf-8")))
    output = {
        "status": "SYNTHETIC_ONLY",
        "benchmark_id": payload["benchmark_id"],
        "scenario_count": len(payload["scenarios"]),
        "policy_count": len(payload["design_policies"]),
        "results": [],
        "claim_ceiling": payload["claim_ceiling"],
    }
    for scenario in payload["scenarios"]:
        for policy in payload["design_policies"]:
            selection = select_gaugings(scenario, policy)
            outcome = evaluate_selection(scenario, selection)
            output["results"].append({
                "scenario_id": scenario["scenario_id"],
                **{k: v for k, v in selection.items() if k != "selected_candidates"},
                "evaluation": outcome,
            })
    return output


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE_PATH
    try:
        result = benchmark_fixture(path)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
