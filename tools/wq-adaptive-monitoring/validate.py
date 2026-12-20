#!/usr/bin/env python3
"""Exact dynamic-programming oracle for evidence-constrained adaptive monitoring."""
from __future__ import annotations

import argparse
import json
import math
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

TOLERANCE = 1e-10
RESULT_TOLERANCE = 1e-6


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def _eligible(acquisition: dict[str, Any]) -> bool:
    return (
        acquisition["evidence_status"] == "PASS"
        and acquisition["rights_status"] == "PASS"
        and acquisition["measurement_status"] == "PASS"
        and acquisition["modality_status"] == "PASS"
        and acquisition["missingness_modelled"]
    )


def _terminal_value(
    case: dict[str, Any],
    belief: dict[str, float],
) -> tuple[float, str | None, dict[str, float]]:
    stakeholders = case["stakeholders"]
    best_value = -math.inf
    best_action: str | None = None
    best_utilities: dict[str, float] = {}

    for action in case["actions"]:
        utility_vector: dict[str, float] = {}
        feasible = True
        weighted_total = 0.0
        for stakeholder in stakeholders:
            stakeholder_id = stakeholder["stakeholder_id"]
            expected = sum(
                belief[state_id]
                * action["utility_by_stakeholder"][stakeholder_id][state_id]
                for state_id in belief
            )
            utility_vector[stakeholder_id] = expected
            if expected < stakeholder["minimum_expected_utility"] - TOLERANCE:
                feasible = False
            weighted_total += stakeholder["weight"] * expected

        if feasible and weighted_total > best_value + TOLERANCE:
            best_value = weighted_total
            best_action = action["action_id"]
            best_utilities = utility_vector

    return best_value, best_action, best_utilities


def evaluate_case(case: dict[str, Any]) -> dict[str, Any]:
    states = [state["state_id"] for state in case["states"]]
    prior = {
        state["state_id"]: state["probability"]
        for state in case["states"]
    }
    acquisition_by_id = {
        acquisition["acquisition_id"]: acquisition
        for acquisition in case["acquisitions"]
    }
    eligible_ids = tuple(sorted(
        acquisition_id
        for acquisition_id, acquisition in acquisition_by_id.items()
        if _eligible(acquisition)
    ))
    excluded_ids = tuple(sorted(
        set(acquisition_by_id) - set(eligible_ids)
    ))

    baseline_value, baseline_action, baseline_utilities = _terminal_value(case, prior)

    @lru_cache(maxsize=None)
    def solve(
        belief_key: tuple[tuple[str, float], ...],
        available_ids: tuple[str, ...],
        remaining_slots: int,
    ) -> tuple[float, tuple[Any, ...], str | None, tuple[tuple[str, float], ...]]:
        belief = {state_id: probability for state_id, probability in belief_key}
        stop_value, stop_action, stop_utilities = _terminal_value(case, belief)
        best_value = stop_value
        best_tree: tuple[Any, ...] = (
            "STOP",
            stop_action,
            tuple(sorted(stop_utilities.items())),
        )
        best_first_acquisition: str | None = None
        best_selected: set[str] = set()

        if remaining_slots <= 0:
            return best_value, best_tree, best_first_acquisition, tuple()

        for acquisition_id in available_ids:
            acquisition = acquisition_by_id[acquisition_id]
            remaining_ids = tuple(
                item for item in available_ids if item != acquisition_id
            )
            expected_future = 0.0
            branches: list[tuple[str, float, tuple[Any, ...], tuple[str, ...]]] = []

            for signal in acquisition["signals"]:
                outcome_probability = sum(
                    belief[state_id]
                    * signal["likelihood_by_state"][state_id]
                    for state_id in states
                )
                if outcome_probability <= TOLERANCE:
                    continue
                posterior = {
                    state_id: (
                        belief[state_id]
                        * signal["likelihood_by_state"][state_id]
                        / outcome_probability
                    )
                    for state_id in states
                }
                posterior_key = tuple(
                    (state_id, round(posterior[state_id], 14))
                    for state_id in states
                )
                future_value, future_tree, _, future_selected = solve(
                    posterior_key,
                    remaining_ids,
                    remaining_slots - 1,
                )
                expected_future += outcome_probability * future_value
                branches.append((
                    signal["outcome_id"],
                    outcome_probability,
                    future_tree,
                    future_selected,
                ))

            candidate_value = (
                expected_future
                - acquisition["cost"]
                - acquisition["delay_cost"]
            )
            if candidate_value > best_value + TOLERANCE:
                selected = {acquisition_id}
                for _, _, _, future_selected in branches:
                    selected.update(future_selected)
                best_value = candidate_value
                best_first_acquisition = acquisition_id
                best_selected = selected
                best_tree = (
                    "ACQUIRE",
                    acquisition_id,
                    tuple(
                        (outcome_id, probability, tree)
                        for outcome_id, probability, tree, _ in branches
                    ),
                )

        return (
            best_value,
            best_tree,
            best_first_acquisition,
            tuple(sorted(best_selected)),
        )

    initial_key = tuple((state_id, prior[state_id]) for state_id in states)
    adaptive_value, policy_tree, first_acquisition, selected_ids = solve(
        initial_key,
        eligible_ids,
        case["max_acquisitions"],
    )
    return {
        "baseline_value": baseline_value,
        "baseline_action": baseline_action,
        "baseline_stakeholder_utilities": baseline_utilities,
        "adaptive_value": adaptive_value,
        "net_gain_over_baseline": adaptive_value - baseline_value,
        "selected_acquisitions": list(selected_ids),
        "excluded_acquisitions": list(excluded_ids),
        "first_acquisition": first_acquisition,
        "policy_tree": policy_tree,
    }


def validate_case(case: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    states = [state["state_id"] for state in case["states"]]
    state_set = set(states)
    if len(states) != len(state_set):
        errors.append("states: duplicate state_id")
    prior_total = sum(state["probability"] for state in case["states"])
    if not math.isclose(prior_total, 1.0, rel_tol=0.0, abs_tol=TOLERANCE):
        errors.append(f"states: prior probabilities sum to {prior_total}, expected 1")

    stakeholders = [item["stakeholder_id"] for item in case["stakeholders"]]
    stakeholder_set = set(stakeholders)
    if len(stakeholders) != len(stakeholder_set):
        errors.append("stakeholders: duplicate stakeholder_id")
    if not any(item["weight"] > 0 for item in case["stakeholders"]):
        errors.append("stakeholders: at least one objective weight must be positive")

    action_ids = [action["action_id"] for action in case["actions"]]
    if len(action_ids) != len(set(action_ids)):
        errors.append("actions: duplicate action_id")
    for action in case["actions"]:
        if set(action["utility_by_stakeholder"]) != stakeholder_set:
            errors.append(
                f"actions[{action['action_id']}]: utility stakeholder keys must match declarations"
            )
            continue
        for stakeholder_id, state_utilities in action["utility_by_stakeholder"].items():
            if set(state_utilities) != state_set:
                errors.append(
                    f"actions[{action['action_id']}].{stakeholder_id}: "
                    "utility state keys must match state IDs"
                )

    acquisition_ids = [
        acquisition["acquisition_id"] for acquisition in case["acquisitions"]
    ]
    if len(acquisition_ids) != len(set(acquisition_ids)):
        errors.append("acquisitions: duplicate acquisition_id")

    for acquisition in case["acquisitions"]:
        outcome_ids = [signal["outcome_id"] for signal in acquisition["signals"]]
        if len(outcome_ids) != len(set(outcome_ids)):
            errors.append(
                f"acquisitions[{acquisition['acquisition_id']}]: duplicate outcome_id"
            )
        for state_id in states:
            probability_sum = sum(
                signal["likelihood_by_state"].get(state_id, 0.0)
                for signal in acquisition["signals"]
            )
            if not math.isclose(probability_sum, 1.0, rel_tol=0.0, abs_tol=TOLERANCE):
                errors.append(
                    f"acquisitions[{acquisition['acquisition_id']}]: "
                    f"P(outcomes|{state_id}) sums to {probability_sum}, expected 1"
                )
        for signal in acquisition["signals"]:
            if set(signal["likelihood_by_state"]) != state_set:
                errors.append(
                    f"acquisitions[{acquisition['acquisition_id']}]."
                    f"{signal['outcome_id']}: likelihood state keys must match"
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
        errors = validate_case(case)
        messages.extend(f"{prefix}.{error}" for error in errors)
        if errors:
            continue
        actual = evaluate_case(case)
        for field, expected_field in (
            ("baseline_value", "expected_baseline_value"),
            ("adaptive_value", "expected_adaptive_value"),
            ("net_gain_over_baseline", "expected_net_gain"),
        ):
            expected = case[expected_field]
            value = actual[field]
            if not math.isclose(
                value, expected, rel_tol=RESULT_TOLERANCE, abs_tol=RESULT_TOLERANCE
            ):
                messages.append(
                    f"{prefix}.{field}: expected {expected}, got {value}"
                )
        if actual["selected_acquisitions"] != sorted(case["expected_selected_acquisitions"]):
            messages.append(
                f"{prefix}.selected_acquisitions: expected "
                f"{sorted(case['expected_selected_acquisitions'])}, got "
                f"{actual['selected_acquisitions']}"
            )
        if actual["excluded_acquisitions"] != sorted(case["expected_excluded_acquisitions"]):
            messages.append(
                f"{prefix}.excluded_acquisitions: expected "
                f"{sorted(case['expected_excluded_acquisitions'])}, got "
                f"{actual['excluded_acquisitions']}"
            )
    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema", type=Path,
        default=root / "schemas/wq-adaptive-monitoring-v0.1.schema.json",
    )
    parser.add_argument(
        "--fixture", type=Path,
        default=root / "research/water-infrastructure/WQ_ADAPTIVE_MONITORING_FIXTURE_V0_1.json",
    )
    args = parser.parse_args()
    try:
        schema = load_json(args.schema)
        fixture = load_json(args.fixture)
        errors = validate_fixture(schema, fixture)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"WQ-ADAPTIVE validation: ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("WQ-ADAPTIVE validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "WQ-ADAPTIVE validation: PASS "
        f"({len(fixture['cases'])} exact adaptive policy cases; "
        "stakeholder floors and evidence eligibility enforced)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
