#!/usr/bin/env python3
"""Exact finite-state EVSI oracle for evidence-constrained water decisions."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


TOLERANCE = 1e-9
RESULT_TOLERANCE = 1e-6


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def _close(left: float | None, right: float | None) -> bool:
    if left is None or right is None:
        return left is right
    return math.isclose(left, right, rel_tol=RESULT_TOLERANCE, abs_tol=RESULT_TOLERANCE)


def _decision_status(acquisition: dict[str, Any]) -> str:
    hard_failure = (
        acquisition["evidence_status"] == "BLOCKED"
        or acquisition["rights_status"] == "FAIL"
        or acquisition["measurement_status"] == "FAIL"
        or acquisition["modality_status"] == "FAIL"
    )
    if hard_failure:
        return "BLOCKED"

    unknown = (
        acquisition["evidence_status"] == "INVESTIGATE"
        or acquisition["rights_status"] == "UNKNOWN"
        or acquisition["measurement_status"] == "UNKNOWN"
        or acquisition["modality_status"] == "UNKNOWN"
        or not acquisition["missingness_modelled"]
    )
    if unknown:
        return "INVESTIGATE"
    return "EVALUATED"


def _expected_utility(
    probabilities: dict[str, float],
    action: dict[str, Any],
) -> float:
    return sum(
        probabilities[state_id] * action["utility_by_state"][state_id]
        for state_id in probabilities
    )


def evaluate_case(case: dict[str, Any]) -> dict[str, Any]:
    acquisition = case["acquisition"]
    status = _decision_status(acquisition)
    if status != "EVALUATED":
        return {
            "status": status,
            "baseline_utility": None,
            "with_information_utility": None,
            "evsi": None,
            "net_evsi": None,
            "selected_baseline_action": None,
        }

    states = case["states"]
    prior = {state["state_id"]: state["probability"] for state in states}
    state_ids = set(prior)
    feasible_actions = [
        action for action in case["actions"] if action["hard_constraints_pass"]
    ]
    if not feasible_actions:
        return {
            "status": "BLOCKED",
            "baseline_utility": None,
            "with_information_utility": None,
            "evsi": None,
            "net_evsi": None,
            "selected_baseline_action": None,
        }

    baseline_values = [
        (_expected_utility(prior, action), action["action_id"])
        for action in feasible_actions
    ]
    baseline_utility, baseline_action = max(baseline_values, key=lambda pair: pair[0])

    likelihood_by_outcome: dict[str, dict[str, float]] = {}
    for signal in acquisition["signals"]:
        likelihood_by_outcome[signal["outcome_id"]] = signal["likelihood_by_state"]

    with_information_utility = 0.0
    for outcome_id, likelihoods in likelihood_by_outcome.items():
        outcome_probability = sum(
            prior[state_id] * likelihoods[state_id] for state_id in state_ids
        )
        if outcome_probability <= TOLERANCE:
            continue
        posterior = {
            state_id: prior[state_id] * likelihoods[state_id] / outcome_probability
            for state_id in state_ids
        }
        posterior_best = max(
            _expected_utility(posterior, action) for action in feasible_actions
        )
        with_information_utility += outcome_probability * posterior_best

    evsi = with_information_utility - baseline_utility
    net_evsi = (
        evsi
        - acquisition["acquisition_cost"]
        - acquisition["delay_cost"]
    )
    return {
        "status": "EVALUATED",
        "baseline_utility": baseline_utility,
        "with_information_utility": with_information_utility,
        "evsi": evsi,
        "net_evsi": net_evsi,
        "selected_baseline_action": baseline_action,
    }


def validate_case(case: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    state_ids = [state["state_id"] for state in case["states"]]
    if len(state_ids) != len(set(state_ids)):
        errors.append("states: duplicate state_id")
    prior_total = sum(state["probability"] for state in case["states"])
    if not math.isclose(prior_total, 1.0, rel_tol=0.0, abs_tol=TOLERANCE):
        errors.append(f"states: prior probabilities sum to {prior_total}, expected 1")

    state_set = set(state_ids)
    action_ids = [action["action_id"] for action in case["actions"]]
    if len(action_ids) != len(set(action_ids)):
        errors.append("actions: duplicate action_id")
    for action in case["actions"]:
        if set(action["utility_by_state"]) != state_set:
            errors.append(
                f"actions[{action['action_id']}]: utility_by_state keys must match state IDs exactly"
            )

    outcome_ids = [signal["outcome_id"] for signal in case["acquisition"]["signals"]]
    if len(outcome_ids) != len(set(outcome_ids)):
        errors.append("acquisition.signals: duplicate outcome_id")
    if not errors:
        for state_id in state_ids:
            signal_total = sum(
                signal["likelihood_by_state"].get(state_id, 0.0)
                for signal in case["acquisition"]["signals"]
            )
            if not math.isclose(signal_total, 1.0, rel_tol=0.0, abs_tol=TOLERANCE):
                errors.append(
                    f"acquisition.signals: P(outcomes|{state_id}) sums to {signal_total}, expected 1"
                )
        for signal in case["acquisition"]["signals"]:
            if set(signal["likelihood_by_state"]) != state_set:
                errors.append(
                    f"acquisition.signals[{signal['outcome_id']}]: likelihood keys must match state IDs exactly"
                )

    return errors


def validate_fixture(schema: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    Draft202012Validator.check_schema(schema)
    schema_errors = sorted(
        Draft202012Validator(schema).iter_errors(fixture),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )
    messages: list[str] = []
    for error in schema_errors:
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
        prefix = f"$.cases[{case['case_id']}]"
        messages.extend(f"{prefix}.{error}" for error in validate_case(case))
        actual = evaluate_case(case)
        for field, expected_field in (
            ("status", "expected_status"),
            ("baseline_utility", "expected_baseline_utility"),
            ("with_information_utility", "expected_with_information_utility"),
            ("evsi", "expected_evsi"),
            ("net_evsi", "expected_net_evsi"),
        ):
            expected = case[expected_field]
            actual_value = actual[field]
            if field in {"status"}:
                if actual_value != expected:
                    messages.append(
                        f"{prefix}.{field}: expected {expected}, got {actual_value}"
                    )
            elif not _close(actual_value, expected):
                messages.append(
                    f"{prefix}.{field}: expected {expected}, got {actual_value}"
                )
        if actual["evsi"] is not None and actual["evsi"] < -RESULT_TOLERANCE:
            messages.append(f"{prefix}.evsi: information value must not be negative under this oracle")
    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema", type=Path,
        default=root / "schemas/wq-decision-value-v0.1.schema.json",
    )
    parser.add_argument(
        "--fixture", type=Path,
        default=root / "research/water-infrastructure/WQ_DECISION_VALUE_FIXTURE_V0_1.json",
    )
    args = parser.parse_args()
    try:
        schema = load_json(args.schema)
        fixture = load_json(args.fixture)
        errors = validate_fixture(schema, fixture)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"WQ-DVOI validation: ERROR: {exc}", file=sys.stderr)
        return 2

    if errors:
        print("WQ-DVOI validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        "WQ-DVOI validation: PASS "
        f"({len(fixture['cases'])} exact finite cases; EVSI and net EVSI match)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
