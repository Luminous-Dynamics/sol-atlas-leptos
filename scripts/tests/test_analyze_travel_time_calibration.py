"""Synthetic-only tests for observed journey quantile calibration."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze_travel_time_calibration import (  # noqa: E402
    CalibrationInputError,
    analyze,
    load_records,
    pinball_loss,
)

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / "fixtures/travel-time-calibration.synthetic.csv"


class TravelTimeCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.digest = load_records(FIXTURE)
        cls.result = analyze(cls.records, candidate_name="SYNTHETIC-CANDIDATE",
                             reference_name="SYNTHETIC-REFERENCE", min_cases_for_calibration_gate=5)

    def test_fixture_is_ten_synthetic_observed_cases(self):
        self.assertEqual(len(self.records), 10)
        self.assertEqual(len(self.digest), 64)

    def test_candidate_p50_and_p90_coverage_are_calibrated(self):
        candidate = self.result["overall"]["candidate"]
        self.assertEqual(candidate["p50_coverage"], 0.5)
        self.assertEqual(candidate["p90_coverage"], 0.9)
        self.assertEqual(candidate["p90_exceedance_rate"], 0.1)

    def test_candidate_calibration_error_is_zero_on_fixture(self):
        candidate = self.result["overall"]["candidate"]
        self.assertEqual(candidate["p50_calibration_error_abs"], 0.0)
        self.assertAlmostEqual(candidate["p90_calibration_error_abs"], 0.0)

    def test_reference_is_overconservative_on_fixture(self):
        reference = self.result["overall"]["reference"]
        self.assertEqual(reference["p50_coverage"], 1.0)
        self.assertEqual(reference["p90_coverage"], 1.0)
        self.assertEqual(reference["p50_mae_min"], 10.0)

    def test_candidate_has_lower_paired_pinball_loss(self):
        comparison = self.result["overall"]["comparison"]
        self.assertLess(comparison["candidate_minus_reference_mean_pinball_loss_min"], 0)
        self.assertGreater(comparison["candidate_pinball_skill_vs_reference"], 0)

    def test_paired_case_count_and_strata_are_preserved(self):
        self.assertEqual(self.result["overall"]["candidate"]["case_count"], 10)
        self.assertEqual(self.result["by_stratum"]["peak_transit"]["candidate"]["case_count"], 5)
        self.assertEqual(self.result["by_stratum"]["offpeak_transit"]["candidate"]["case_count"], 5)

    def test_calibration_gate_uses_sample_size_and_quantile_error(self):
        self.assertEqual(self.result["overall"]["candidate_calibration_gate"]["diagnostic_status"], "calibration_gate_met")
        small = analyze(self.records, min_cases_for_calibration_gate=11)
        self.assertEqual(small["overall"]["candidate_calibration_gate"]["diagnostic_status"], "insufficient_sample")

    def test_wilson_intervals_are_reported(self):
        ci = self.result["overall"]["candidate"]["p90_coverage_ci95_wilson"]
        self.assertEqual(len(ci), 2)
        self.assertLess(ci[0], 0.9)
        self.assertGreater(ci[1], 0.9)

    def test_pinball_loss_is_asymmetric(self):
        self.assertEqual(pinball_loss(10, 8, 0.9), 1.8)
        self.assertEqual(pinball_loss(10, 12, 0.9), 0.2)

    def test_duplicate_case_id_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8")
        lines = text.strip().splitlines()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.csv"
            path.write_text("\n".join([lines[0], lines[1], lines[1]]) + "\n", encoding="utf-8")
            with self.assertRaises(CalibrationInputError):
                load_records(path)

    def test_p50_above_p90_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("12,15,20,30", "16,15,20,30", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad-quantiles.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(CalibrationInputError):
                load_records(path)

    def test_non_finite_observation_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("C01,peak_transit,10,", "C01,peak_transit,nan,", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nan.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(CalibrationInputError):
                load_records(path)

    def test_negative_forecast_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("12,15,20,30", "-1,15,20,30", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "negative.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(CalibrationInputError):
                load_records(path)

    def test_empty_dataset_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "empty.csv"
            path.write_text(",".join([
                "case_id", "stratum", "observed_min", "candidate_p50_min",
                "candidate_p90_min", "reference_p50_min", "reference_p90_min"
            ]) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(CalibrationInputError, "no data rows"):
                load_records(path)


if __name__ == "__main__":
    unittest.main()
