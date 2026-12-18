"""Tests for the dependency-free OD benchmark evaluator."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze_od_benchmark import (  # noqa: E402
    BenchmarkInputError,
    analyze,
    load_records,
    wilson_interval,
)

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "scripts/tests/fixtures/od-benchmark.synthetic.csv"


class ODBenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_records(FIXTURE)
        cls.result = analyze(cls.records, candidate_name="SYNTHETIC-ONLY")

    def test_synthetic_fixture_has_six_cases(self):
        self.assertEqual(len(self.records), 6)

    def test_false_valid_rate_uses_returned_route_denominator(self):
        overall = self.result["overall"]
        self.assertEqual(overall["returned_route_count"], 4)
        self.assertEqual(overall["false_valid_count"], 2)
        self.assertAlmostEqual(overall["false_valid_rate"], 0.5)

    def test_feasibility_recall_uses_ground_truth_feasible_denominator(self):
        overall = self.result["overall"]
        self.assertEqual(overall["ground_truth_feasible_count"], 4)
        self.assertEqual(overall["correct_feasible_returned_count"], 2)
        self.assertEqual(overall["false_negative_count"], 2)
        self.assertAlmostEqual(overall["feasibility_recall"], 0.5)

    def test_route_precision_is_separate_from_recall(self):
        self.assertAlmostEqual(self.result["overall"]["route_precision"], 0.5)

    def test_generalized_cost_regret_uses_only_scored_valid_routes(self):
        regret = self.result["overall"]["generalized_cost_regret"]
        self.assertEqual(regret["scored_case_count"], 2)
        self.assertAlmostEqual(regret["median"], 0.05)
        self.assertAlmostEqual(regret["p95_nearest_rank"], 0.20)

    def test_latency_uses_all_cases_and_nearest_rank_p95(self):
        latency = self.result["overall"]["query_latency_ms"]
        self.assertEqual(latency["sample_count"], 6)
        self.assertEqual(latency["p50"], 250.0)
        self.assertEqual(latency["p95_nearest_rank"], 500.0)

    def test_strata_are_reported_separately(self):
        by_stratum = self.result["by_stratum"]
        self.assertEqual(by_stratum["Peak commute"]["case_count"], 3)
        self.assertEqual(by_stratum["Off-peak weekday"]["case_count"], 2)
        self.assertEqual(by_stratum["Tourist access"]["case_count"], 1)

    def test_wilson_interval_is_bounded(self):
        low, high = wilson_interval(0, 300)
        self.assertGreaterEqual(low, 0.0)
        self.assertLess(high, 0.02)

    def test_duplicate_case_ids_are_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8")
        lines = text.strip().splitlines()
        duplicated = "\n".join([lines[0], lines[1], lines[1]]) + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.csv"
            path.write_text(duplicated, encoding="utf-8")
            with self.assertRaises(BenchmarkInputError):
                load_records(path)

    def test_valid_flag_required_for_returned_route(self):
        text = FIXTURE.read_text(encoding="utf-8").replace(
            "SYN-001,Peak commute,true,true,true,120,100,100",
            "SYN-001,Peak commute,true,true,,120,100,100",
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing-validity.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(BenchmarkInputError):
                load_records(path)

    def test_infeasible_ground_truth_cannot_have_valid_candidate_route(self):
        text = FIXTURE.read_text(encoding="utf-8").replace(
            "SYN-004,Off-peak weekday,false,false,,,,400",
            "SYN-004,Off-peak weekday,false,true,true,100,100,400",
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "contradiction.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(BenchmarkInputError):
                load_records(path)


if __name__ == "__main__":
    unittest.main()
