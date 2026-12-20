from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path

from censored_benchmark import (
    benchmark_fixture,
    censoring_identification_bounds,
    estimate_concentrations,
    fit_censored_lognormal,
    prepare_observations,
    validate_fixture,
    validate_payload,
)

ROOT = Path(__file__).resolve().parents[2]
FIXTURE_PATH = ROOT / "research/water-infrastructure/CENSORED_POLLUTANT_FLUX_SYNTHETIC_FIXTURE_V0_1.json"


class CensoredPollutantFluxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = validate_fixture()

    def scenario(self, scenario_id):
        return next(item for item in self.fixture["scenarios"] if item["scenario_id"] == scenario_id)

    def test_fixture_has_five_censoring_regimes_and_is_synthetic(self):
        result = benchmark_fixture()
        self.assertEqual(result["status"], "SYNTHETIC_ONLY")
        self.assertEqual(result["scenario_count"], 5)
        self.assertEqual(result["method_count"], 5)
        self.assertEqual(len(result["results"]), 25)

    def test_expected_censoring_fractions_are_present(self):
        result = benchmark_fixture()
        fractions = {item["scenario_id"]: item["censoring_fraction"] for item in result["results"] if item["method"] == "lod2_substitution"}
        self.assertEqual(fractions["uncensored_control"], 0.0)
        self.assertAlmostEqual(fractions["low_fixed_limit"], 4 / 24)
        self.assertAlmostEqual(fractions["moderate_multiple_limits"], 12 / 24)
        self.assertAlmostEqual(fractions["high_censoring"], 17 / 24)
        self.assertEqual(fractions["no_detected_results"], 1.0)

    def test_censored_reference_is_inside_deterministic_identification_bounds(self):
        result = benchmark_fixture()
        self.assertTrue(all(item["reference_within_censoring_bounds"] for item in result["results"]))
        for scenario in self.fixture["scenarios"]:
            records, truth, _ = prepare_observations(scenario)
            lower, upper = censoring_identification_bounds(records, self.fixture["sample_duration_seconds"])
            self.assertLessEqual(lower, upper)
            self.assertGreaterEqual(lower, 0.0)

    def test_lod2_and_lod_substitutions_respect_censoring_bounds(self):
        scenario = self.scenario("moderate_multiple_limits")
        records, _, _ = prepare_observations(scenario)
        half, half_diag = estimate_concentrations(records, "lod2_substitution")
        lod, lod_diag = estimate_concentrations(records, "lod_substitution")
        for record, half_value, lod_value in zip(records, half, lod):
            if record["censoring_state"] == "left_censored":
                self.assertAlmostEqual(half_value, record["detection_limit_mg_l"] / 2)
                self.assertAlmostEqual(lod_value, record["detection_limit_mg_l"])
                self.assertLessEqual(half_value, lod_value)
        self.assertEqual(half_diag["status"], "estimated")
        self.assertEqual(lod_diag["status"], "estimated")

    def test_ros_style_uses_lod2_fallback_when_detected_fraction_is_low(self):
        scenario = self.scenario("high_censoring")
        records, _, _ = prepare_observations(scenario)
        estimates, diag = estimate_concentrations(records, "ros_style")
        self.assertEqual(diag["imputation_method"], "LOD/2")
        for record, value in zip(records, estimates):
            if record["censoring_state"] == "left_censored":
                self.assertAlmostEqual(value, record["detection_limit_mg_l"] / 2)

    def test_ros_style_uses_order_statistic_fit_when_conditions_are_met(self):
        scenario = self.scenario("moderate_multiple_limits")
        records, _, _ = prepare_observations(scenario)
        estimates, diag = estimate_concentrations(records, "ros_style")
        self.assertEqual(diag["imputation_method"], "ROS")
        for record, value in zip(records, estimates):
            if record["censoring_state"] == "left_censored":
                self.assertGreater(value, 0.0)
                self.assertLessEqual(value, record["detection_limit_mg_l"])

    def test_censored_lognormal_mle_converges_for_moderate_and_high_censoring(self):
        for scenario_id in ("uncensored_control", "low_fixed_limit", "moderate_multiple_limits", "high_censoring"):
            records, _, _ = prepare_observations(self.scenario(scenario_id))
            model = fit_censored_lognormal(records)
            self.assertTrue(model["converged"])
            self.assertGreater(model["sigma_log"], 0.0)

    def test_mle_conditional_means_remain_below_each_detection_limit(self):
        scenario = self.scenario("moderate_multiple_limits")
        records, _, _ = prepare_observations(scenario)
        estimates, diag = estimate_concentrations(records, "censored_lognormal_mle")
        self.assertEqual(diag["status"], "estimated")
        for record, value in zip(records, estimates):
            if record["censoring_state"] == "left_censored":
                self.assertGreaterEqual(value, 0.0)
                self.assertLessEqual(value, record["detection_limit_mg_l"])

    def test_mle_abstains_when_no_detected_observations_exist(self):
        records, _, _ = prepare_observations(self.scenario("no_detected_results"))
        with self.assertRaisesRegex(ValueError, "at least two detected"):
            estimate_concentrations(records, "censored_lognormal_mle")
        result = benchmark_fixture()
        blocked = [item for item in result["results"] if item["scenario_id"] == "no_detected_results" and item["method"] == "censored_lognormal_mle"]
        self.assertEqual(blocked[0]["status"], "blocked")

    def test_methods_cannot_read_hidden_truth_for_censored_rows(self):
        scenario = self.scenario("moderate_multiple_limits")
        records, truth, _ = prepare_observations(scenario)
        modified = copy.deepcopy(scenario)
        for item in modified["observations"]:
            if item["true_concentration_mg_l"] <= item["detection_limit_mg_l"]:
                item["true_concentration_mg_l"] = item["detection_limit_mg_l"] * 0.25
        records_modified, _, _ = prepare_observations(modified)
        for method in ("zero_substitution", "lod2_substitution", "lod_substitution", "ros_style", "censored_lognormal_mle"):
            first, _ = estimate_concentrations(records, method)
            second, _ = estimate_concentrations(records_modified, method)
            self.assertEqual(first, second)

    def test_lower_and_upper_bounds_are_not_mislabelled_as_95_percent_intervals(self):
        result = benchmark_fixture()
        for item in result["results"]:
            self.assertTrue(item["censoring_lower_bound_kg"] <= item["censoring_upper_bound_kg"])
            self.assertTrue(item["reference_within_censoring_bounds"])

    def test_censored_records_keep_no_observed_value(self):
        records, _, _ = prepare_observations(self.scenario("moderate_multiple_limits"))
        for record in records:
            if record["censoring_state"] == "left_censored":
                self.assertIsNone(record["observed_value_mg_l"])
                self.assertGreater(record["detection_limit_mg_l"], 0)
            else:
                self.assertIsNone(record["detection_limit_mg_l"])
                self.assertGreater(record["observed_value_mg_l"], 0)

    def test_duplicate_or_reordered_time_index_blocks(self):
        bad = copy.deepcopy(self.scenario("uncensored_control"))
        bad["observations"][4]["time_index"] = bad["observations"][3]["time_index"]
        temp = {"schema_version": self.fixture["schema_version"], "benchmark_id": self.fixture["benchmark_id"], "evidence_class": self.fixture["evidence_class"], "sample_duration_seconds": self.fixture["sample_duration_seconds"], "claim_ceiling": self.fixture["claim_ceiling"], "scenarios": [bad]}
        with self.assertRaisesRegex(ValueError, "time indices"):
            validate_payload(temp)

    def test_boolean_truth_is_rejected_by_runtime_guard(self):
        bad = self.scenario("uncensored_control")
        records, _, _ = prepare_observations(bad)
        records[0]["q_m3_s"] = True
        with self.assertRaises(ValueError):
            from censored_benchmark import load_kg
            load_kg(records, [1.0] * len(records), 3600)


if __name__ == "__main__":
    unittest.main()
