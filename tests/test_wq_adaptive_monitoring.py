"""Adversarial tests for exact adaptive monitoring policy evaluation."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-adaptive-monitoring"))
from validate import evaluate_case, validate_case, validate_fixture  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-adaptive-monitoring-v0.1.schema.json").read_text())
FIXTURE = json.loads((ROOT / "research/water-infrastructure/WQ_ADAPTIVE_MONITORING_FIXTURE_V0_1.json").read_text())


class AdaptiveMonitoringTests(unittest.TestCase):
    def case(self, case_id: str) -> dict:
        return next(case for case in FIXTURE["cases"] if case["case_id"] == case_id)

    def test_frozen_four_case_dynamic_programming_oracle_passes(self) -> None:
        self.assertEqual(len(FIXTURE["cases"]), 4)
        self.assertEqual(validate_fixture(SCHEMA, FIXTURE), [])

    def test_policy_adapts_lab_panel_only_after_alert(self) -> None:
        result = evaluate_case(self.case("adaptive-screen-then-lab-only-after-alert"))
        self.assertAlmostEqual(result["baseline_value"], 0.0)
        self.assertAlmostEqual(result["adaptive_value"], 0.568)
        self.assertEqual(result["first_acquisition"], "screen")
        self.assertEqual(result["selected_acquisitions"], ["lab-panel", "screen"])

    def test_decision_irrelevant_perfect_sensor_is_not_purchased(self) -> None:
        result = evaluate_case(self.case("perfect-signal-with-no-decision-value-is-never-purchased"))
        self.assertAlmostEqual(result["baseline_value"], 8.0)
        self.assertAlmostEqual(result["adaptive_value"], 8.0)
        self.assertEqual(result["selected_acquisitions"], [])

    def test_rights_failed_option_is_excluded_from_every_policy_branch(self) -> None:
        result = evaluate_case(self.case("rights-failed-acquisition-is-excluded"))
        self.assertEqual(result["selected_acquisitions"], [])
        self.assertEqual(result["excluded_acquisitions"], ["limited-unapproved"])

    def test_high_aggregate_harm_shifting_action_fails_stakeholder_floor(self) -> None:
        result = evaluate_case(self.case("hard-stakeholder-floor-excludes-high-aggregate-action"))
        self.assertAlmostEqual(result["baseline_value"], 5.0)
        self.assertEqual(result["selected_acquisitions"], [])

    def test_unknown_rights_never_become_an_eligible_option(self) -> None:
        case = copy.deepcopy(self.case("adaptive-screen-then-lab-only-after-alert"))
        case["acquisitions"][0]["rights_status"] = "UNKNOWN"
        result = evaluate_case(case)
        self.assertNotIn("screen", result["selected_acquisitions"])
        self.assertIn("screen", result["excluded_acquisitions"])

    def test_signal_likelihood_must_be_normalized_per_state(self) -> None:
        case = copy.deepcopy(self.case("adaptive-screen-then-lab-only-after-alert"))
        case["acquisitions"][0]["signals"][0]["likelihood_by_state"]["incident"] = 0.7
        self.assertTrue(any("P(outcomes|incident) sums" in error for error in validate_case(case)))

    def test_stakeholder_hard_floor_is_not_averaged_away(self) -> None:
        case = copy.deepcopy(self.case("hard-stakeholder-floor-excludes-high-aggregate-action"))
        case["stakeholders"][1]["minimum_expected_utility"] = -20
        result = evaluate_case(case)
        self.assertGreater(result["baseline_value"], 5.0)

    def test_zero_weight_stakeholders_still_keep_hard_floors(self) -> None:
        case = copy.deepcopy(self.case("hard-stakeholder-floor-excludes-high-aggregate-action"))
        case["stakeholders"][1]["weight"] = 0
        result = evaluate_case(case)
        self.assertAlmostEqual(result["baseline_value"], 5.0)

    def test_missing_measurement_qualification_excludes_acquisition(self) -> None:
        case = copy.deepcopy(self.case("adaptive-screen-then-lab-only-after-alert"))
        case["acquisitions"][1]["measurement_status"] = "UNKNOWN"
        result = evaluate_case(case)
        self.assertNotIn("lab-panel", result["selected_acquisitions"])
        self.assertIn("lab-panel", result["excluded_acquisitions"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
