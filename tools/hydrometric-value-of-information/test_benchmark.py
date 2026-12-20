from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path

from benchmark import (
    benchmark_fixture,
    evaluate_selection,
    fit_rating_curve,
    select_gaugings,
    validate_payload,
)

ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = ROOT / "research/water-infrastructure/HYDROMETRIC_VALUE_OF_INFORMATION_SYNTHETIC_FIXTURE_V0_1.json"


class HydrometricValueOfInformationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = validate_payload(json.loads(FIXTURE_PATH.read_text(encoding="utf-8")))

    def scenario(self, scenario_id="balanced_stable"):
        return copy.deepcopy(next(s for s in self.fixture["scenarios"] if s["scenario_id"] == scenario_id))

    def test_exact_power_law_is_recovered(self):
        scenario = self.scenario()
        exact = [
            {**g, "discharge_m3_s": 7.8 * (g["stage_m"] - scenario["h0_m"]) ** 1.65}
            for g in scenario["training_gaugings"]
        ]
        model = fit_rating_curve(exact, scenario["h0_m"], "SYN-DATUM-1")
        self.assertAlmostEqual(model["a"], 7.8, places=8)
        self.assertAlmostEqual(model["b"], 1.65, places=8)

    def test_all_five_policies_return_budgeted_designs(self):
        scenario = self.scenario()
        for policy in self.fixture["design_policies"]:
            result = select_gaugings(scenario, policy)
            self.assertLessEqual(result["selected_count"], scenario["max_new_gaugings"])
            self.assertLessEqual(result["cost_units"], scenario["design_budget_units"])
            self.assertEqual(len(result["selected_candidate_ids"]), len(set(result["selected_candidate_ids"])))

    def test_safety_and_access_constraints_are_noncompensable(self):
        scenario = self.scenario("field_cost_and_access_constraints")
        unsafe = {c["candidate_id"] for c in scenario["candidate_pool"] if not c["safety_approved"]}
        inaccessible = {c["candidate_id"] for c in scenario["candidate_pool"] if not c["access_authorized"]}
        for policy in self.fixture["design_policies"]:
            selected = set(select_gaugings(scenario, policy)["selected_candidate_ids"])
            self.assertFalse(selected & unsafe)
            self.assertFalse(selected & inaccessible)

    def test_expected_information_reduction_is_nonnegative(self):
        for scenario in self.fixture["scenarios"]:
            for policy in self.fixture["design_policies"]:
                result = select_gaugings(scenario, policy)
                self.assertGreaterEqual(result["expected_variance_reduction_fraction"], -1e-12)

    def test_i_optimal_selection_is_independent_of_hidden_truth(self):
        scenario = self.scenario()
        baseline = select_gaugings(scenario, "i_optimal_value")["selected_candidate_ids"]
        scenario["synthetic_truth"]["a"] *= 3.7
        scenario["synthetic_truth"]["b"] = 2.4
        for point in scenario["evaluation_points"]:
            point["true_discharge_m3_s"] *= 0.37
        changed = select_gaugings(scenario, "i_optimal_value")["selected_candidate_ids"]
        self.assertEqual(baseline, changed)

    def test_unsafe_or_inaccessible_candidates_are_never_selected(self):
        scenario = self.scenario()
        for candidate in scenario["candidate_pool"]:
            candidate["safety_approved"] = False
            candidate["access_authorized"] = False
        result = select_gaugings(scenario, "i_optimal_value")
        self.assertEqual(result["selected_count"], 0)

    def test_field_cost_is_never_exceeded(self):
        scenario = self.scenario()
        result = select_gaugings(scenario, "i_optimal_value")
        self.assertLessEqual(result["cost_units"], scenario["design_budget_units"])

    def test_realized_simulated_holdout_error_is_reported_separately(self):
        scenario = self.scenario("high_flow_gap")
        selection = select_gaugings(scenario, "d_optimal")
        result = evaluate_selection(scenario, selection)
        self.assertGreater(result["post_design_gauging_count"], len(scenario["training_gaugings"]))
        self.assertIn("p95_absolute_relative_error_pct", result)

    def test_candidate_stage_below_gauge_zero_blocks(self):
        scenario = self.scenario()
        scenario["candidate_pool"][0]["stage_m"] = scenario["h0_m"]
        with self.assertRaisesRegex(ValueError, "gauge-zero offset"):
            select_gaugings(scenario, "i_optimal_value")

    def test_duplicate_candidate_ids_block(self):
        scenario = self.scenario()
        scenario["candidate_pool"][1]["candidate_id"] = scenario["candidate_pool"][0]["candidate_id"]
        with self.assertRaisesRegex(ValueError, "duplicate candidate_id"):
            select_gaugings(scenario, "i_optimal_value")

    def test_mixed_vertical_datums_block_fit(self):
        scenario = self.scenario()
        bad = copy.deepcopy(scenario["training_gaugings"])
        bad[-1]["datum_id"] = "OTHER"
        with self.assertRaisesRegex(ValueError, "mixed vertical datums"):
            fit_rating_curve(bad, scenario["h0_m"], "SYN-DATUM-1")

    def test_candidate_pool_does_not_disclose_discharge_truth(self):
        scenario = self.scenario()
        self.assertTrue(all("discharge_m3_s" not in c for c in scenario["candidate_pool"]))
        self.assertTrue(all("true_discharge_m3_s" not in c for c in scenario["candidate_pool"]))

    def test_benchmark_is_synthetic_and_has_full_policy_matrix(self):
        result = benchmark_fixture()
        self.assertEqual(result["status"], "SYNTHETIC_ONLY")
        self.assertEqual(result["scenario_count"], 4)
        self.assertEqual(result["policy_count"], 5)
        self.assertEqual(len(result["results"]), 20)
        self.assertTrue(all(item["evaluation"]["post_design_gauging_count"] >= 3 for item in result["results"]))


if __name__ == "__main__":
    unittest.main()
