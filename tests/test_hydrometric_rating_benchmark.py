from __future__ import annotations

import copy
import json
import math
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from tools.hydrometric_rating_benchmark import (
    benchmark_fixture,
    diagnose_hysteresis,
    diagnose_persistent_shift,
    fit_rating_curve,
    predict_discharge,
    validate_payload,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/hydrometric-rating-qualification-v0.1.schema.json"
FIXTURE_PATH = ROOT / "schemas/examples/hydrometric-rating-qualification-synthetic-v0.1.json"


class HydrometricRatingQualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)

    def scenario(self, name):
        return next(s for s in self.fixture["scenarios"] if s["scenario_type"] == name)

    def test_fixture_schema_and_semantic_validation_pass(self):
        self.assertEqual(validate_payload(self.fixture), [])

    def test_all_five_adversarial_scenarios_are_present(self):
        self.assertEqual(
            {s["scenario_type"] for s in self.fixture["scenarios"]},
            {"stable", "persistent_shift", "hysteresis", "out_of_domain", "datum_mismatch"},
        )

    def test_weighted_rating_recovers_synthetic_power_law(self):
        scenario = self.scenario("stable")
        model = fit_rating_curve(
            scenario["calibration_gaugings"], scenario["h0_m"], scenario["datum_id"]
        )
        self.assertLess(abs(model["a"] - 8.0) / 8.0, 0.02)
        self.assertLess(abs(model["b"] - 1.7), 0.03)

    def test_stable_domain_error_and_prediction_intervals_are_reported(self):
        result = benchmark_fixture()["results"]
        stable = next(r for r in result if r["scenario_type"] == "stable")
        self.assertEqual(stable["status"], "qualified_within_calibration_domain")
        self.assertLess(stable["median_absolute_relative_error_pct"], 5.0)
        self.assertLess(stable["p95_absolute_relative_error_pct"], 10.0)
        self.assertGreaterEqual(stable["nominal_95_interval_coverage_pct"], 90.0)
        self.assertGreater(stable["mean_95_interval_width_pct_of_prediction"], 0.0)

    def test_persistent_control_change_is_detected(self):
        results = benchmark_fixture()["results"]
        shifted = next(r for r in results if r["scenario_type"] == "persistent_shift")
        diagnostic = shifted["shift_diagnostic"]
        self.assertTrue(diagnostic["detected"])
        self.assertEqual(diagnostic["known_shift_time_index"], 8)
        self.assertLessEqual(diagnostic["first_suspect_delay_samples"], 4)
        self.assertEqual(shifted["status"], "rating_shift_suspected")

    def test_stable_rating_does_not_trigger_shift_alarm(self):
        scenario = self.scenario("stable")
        model = fit_rating_curve(scenario["calibration_gaugings"], scenario["h0_m"], scenario["datum_id"])
        diagnostic = diagnose_persistent_shift(scenario["evaluation_samples"], model)
        self.assertFalse(diagnostic["detected"])

    def test_hysteresis_is_not_misrepresented_as_single_valued_rating(self):
        results = benchmark_fixture()["results"]
        hysteresis = next(r for r in results if r["scenario_type"] == "hysteresis")
        self.assertTrue(hysteresis["hysteresis_diagnostic"]["detected"])
        self.assertGreater(abs(hysteresis["hysteresis_diagnostic"]["phase_effect_fraction"]), 0.08)
        self.assertEqual(hysteresis["status"], "single_valued_stage_rating_inadequate")

    def test_unqualified_extrapolation_is_blocked(self):
        results = benchmark_fixture()["results"]
        extrapolation = next(r for r in results if r["scenario_type"] == "out_of_domain")
        self.assertEqual(extrapolation["prediction_count"], 0)
        self.assertEqual(extrapolation["blocked_extrapolation_count"], extrapolation["evaluation_count"])
        self.assertEqual(extrapolation["status"], "prediction_blocked")

    def test_vertical_datum_mismatch_is_blocked(self):
        results = benchmark_fixture()["results"]
        mismatch = next(r for r in results if r["scenario_type"] == "datum_mismatch")
        self.assertEqual(mismatch["prediction_count"], 0)
        self.assertEqual(mismatch["blocked_datum_count"], mismatch["evaluation_count"])
        self.assertEqual(mismatch["status"], "prediction_blocked")

    def test_predict_discharge_refuses_wrong_datum(self):
        scenario = self.scenario("stable")
        model = fit_rating_curve(scenario["calibration_gaugings"], scenario["h0_m"], scenario["datum_id"])
        with self.assertRaisesRegex(ValueError, "datum mismatch"):
            predict_discharge(1.0, model, "OTHER-DATUM")

    def test_predict_discharge_refuses_extrapolation_by_default(self):
        scenario = self.scenario("stable")
        model = fit_rating_curve(scenario["calibration_gaugings"], scenario["h0_m"], scenario["datum_id"])
        with self.assertRaisesRegex(ValueError, "outside calibration domain"):
            predict_discharge(model["stage_max_m"] + 0.01, model, model["datum_id"])

    def test_stage_at_or_below_gauge_zero_is_rejected(self):
        scenario = self.scenario("stable")
        with self.assertRaisesRegex(ValueError, "exceed h0"):
            fit_rating_curve(scenario["calibration_gaugings"], scenario["h0_m"], scenario["datum_id"]) if False else predict_discharge(
                scenario["h0_m"], fit_rating_curve(scenario["calibration_gaugings"], scenario["h0_m"], scenario["datum_id"]), scenario["datum_id"]
            )

    def test_nonfinite_and_boolean_inputs_are_rejected(self):
        scenario = self.scenario("stable")
        bad = copy.deepcopy(scenario["calibration_gaugings"])
        bad[0]["stage_m"] = float("nan")
        with self.assertRaises(ValueError):
            fit_rating_curve(bad, scenario["h0_m"], scenario["datum_id"])
        bad2 = copy.deepcopy(scenario["calibration_gaugings"])
        bad2[0]["discharge_m3_s"] = True
        with self.assertRaises(ValueError):
            fit_rating_curve(bad2, scenario["h0_m"], scenario["datum_id"])

    def test_duplicate_record_ids_are_rejected(self):
        bad = copy.deepcopy(self.fixture)
        bad["scenarios"][0]["evaluation_samples"][0]["record_id"] = bad["scenarios"][0]["calibration_gaugings"][0]["record_id"]
        self.assertTrue(any("duplicate record_id" in e for e in validate_payload(bad)))

    def test_mixed_calibration_datums_are_rejected(self):
        scenario = self.scenario("stable")
        bad = copy.deepcopy(scenario["calibration_gaugings"])
        bad[-1]["datum_id"] = "OTHER"
        with self.assertRaisesRegex(ValueError, "mixed or mismatched vertical datums"):
            fit_rating_curve(bad, scenario["h0_m"], scenario["datum_id"])


if __name__ == "__main__":
    unittest.main()
