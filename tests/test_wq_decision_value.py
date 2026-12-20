"""Adversarial exact-oracle tests for decision-value of information."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-decision-value"))
from validate import evaluate_case, validate_case, validate_fixture  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-decision-value-v0.1.schema.json").read_text())
FIXTURE = json.loads((ROOT / "research/water-infrastructure/WQ_DECISION_VALUE_FIXTURE_V0_1.json").read_text())


class DecisionValueTests(unittest.TestCase):
    def case(self, case_id: str) -> dict:
        return next(case for case in FIXTURE["cases"] if case["case_id"] == case_id)

    def test_frozen_six_case_oracle_passes(self) -> None:
        self.assertEqual(len(FIXTURE["cases"]), 6)
        self.assertEqual(validate_fixture(SCHEMA, FIXTURE), [])

    def test_information_can_have_positive_net_decision_value(self) -> None:
        result = evaluate_case(self.case("qualified-signal-has-positive-net-decision-value"))
        self.assertAlmostEqual(result["baseline_utility"], 3.0)
        self.assertAlmostEqual(result["with_information_utility"], 4.3)
        self.assertAlmostEqual(result["evsi"], 1.3)
        self.assertAlmostEqual(result["net_evsi"], 0.8)

    def test_perfect_information_can_have_zero_evsi(self) -> None:
        result = evaluate_case(self.case("perfect-information-is-worthless-for-decision"))
        self.assertAlmostEqual(result["evsi"], 0.0)
        self.assertAlmostEqual(result["net_evsi"], -0.15)

    def test_rights_ineligible_information_is_blocked_not_scored(self) -> None:
        result = evaluate_case(self.case("rights-ineligible-information-is-not-used"))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(result["evsi"])

    def test_acquisition_cost_and_delay_are_subtracted_from_evsi(self) -> None:
        result = evaluate_case(self.case("acquisition-cost-exceeds-information-value"))
        self.assertAlmostEqual(result["evsi"], 1.3)
        self.assertAlmostEqual(result["net_evsi"], -0.4)

    def test_hard_stakeholder_floor_excludes_high_total_utility_action(self) -> None:
        result = evaluate_case(self.case("hard-stakeholder-floor-excludes-high-total-utility-action"))
        self.assertAlmostEqual(result["baseline_utility"], 5.0)
        self.assertAlmostEqual(result["with_information_utility"], 5.0)
        self.assertAlmostEqual(result["evsi"], 0.0)

    def test_unmodelled_missingness_remains_investigate(self) -> None:
        result = evaluate_case(self.case("unmodelled-missingness-remains-investigate"))
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIsNone(result["evsi"])

    def test_prior_must_sum_to_one(self) -> None:
        case = copy.deepcopy(self.case("qualified-signal-has-positive-net-decision-value"))
        case["states"][0]["probability"] = 0.6
        self.assertTrue(any("prior probabilities sum" in error for error in validate_case(case)))

    def test_signal_likelihoods_must_sum_to_one_per_state(self) -> None:
        case = copy.deepcopy(self.case("qualified-signal-has-positive-net-decision-value"))
        case["acquisition"]["signals"][0]["likelihood_by_state"]["event"] = 0.7
        self.assertTrue(any("P(outcomes|event) sums" in error for error in validate_case(case)))

    def test_missing_state_utility_is_not_silently_zero(self) -> None:
        case = copy.deepcopy(self.case("qualified-signal-has-positive-net-decision-value"))
        del case["actions"][0]["utility_by_state"]["normal"]
        self.assertTrue(any("utility_by_state keys must match" in error for error in validate_case(case)))

    def test_disabling_a_hard_constraint_cannot_improve_a_policy(self) -> None:
        case = copy.deepcopy(self.case("hard-stakeholder-floor-excludes-high-total-utility-action"))
        baseline = evaluate_case(case)
        case["actions"][0]["hard_constraints_pass"] = True
        changed = evaluate_case(case)
        self.assertGreaterEqual(changed["baseline_utility"], baseline["baseline_utility"])
        self.assertEqual(changed["status"], "EVALUATED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
