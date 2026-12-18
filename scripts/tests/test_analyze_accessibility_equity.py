"""Tests for accessibility/equity aggregation using synthetic-only fixtures."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze_accessibility_equity import (  # noqa: E402
    AccessibilityInputError,
    analyze,
    load_records,
    weighted_gini,
    weighted_quantile,
)

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / "fixtures/accessibility-equity.synthetic.csv"


class AccessibilityEquityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_records(FIXTURE)
        cls.result = analyze(cls.records, candidate_name="SYNTHETIC", reference_name="SYNTHETIC-BASELINE", thresholds=[15, 30, 45])

    def _category(self, category):
        return next(r for r in self.result["results"] if r["opportunity_type"] == category)

    def test_fixture_is_explicitly_small_and_synthetic(self):
        self.assertEqual(len(self.records), 4)
        self.assertEqual(self.result["candidate_system"], "SYNTHETIC")

    def test_candidate_access_is_compared_to_matched_reference(self):
        jobs = self._category("jobs")
        at_30 = jobs["thresholds"][1]["percentiles"]["p50"]
        self.assertAlmostEqual(at_30["candidate"]["population_weighted_mean_lower_bound"], 500.0)
        self.assertAlmostEqual(at_30["reference"]["population_weighted_mean_lower_bound"], 166.6666666667)
        self.assertAlmostEqual(at_30["comparison"]["mean_access_opportunity_delta"], 333.3333333333)

    def test_opportunity_types_are_not_combined(self):
        self.assertEqual({r["opportunity_type"] for r in self.result["results"]}, {"jobs", "healthcare"})

    def test_group_inequity_is_reported_without_hidden_weighting(self):
        jobs = self._category("jobs")["thresholds"][0]["percentiles"]["p50"]["candidate"]
        self.assertIn("low_income", jobs["by_equity_group"])
        self.assertIn("high_income", jobs["by_equity_group"])
        self.assertLess(jobs["equity_group_min_mean_to_max_mean_ratio"], 1.0)

    def test_p90_access_retention_is_reported_for_both_systems(self):
        jobs = self._category("jobs")["thresholds"][1]
        self.assertIn("candidate", jobs["p90_to_p50_access_retention"])
        self.assertIn("reference", jobs["p90_to_p50_access_retention"])

    def test_unknown_is_not_treated_as_unreachable(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("reachable,20,35,reachable,45,55", "unknown,,,reachable,45,55", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unknown.csv"
            path.write_text(text, encoding="utf-8")
            records = load_records(path)
            result = analyze(records, thresholds=[30])
            jobs = next(r for r in result["results"] if r["opportunity_type"] == "jobs")
            self.assertLess(jobs["candidate_known_population_opportunity_mass_share"], 1.0)
            self.assertLess(jobs["common_known_population_opportunity_mass_share"], 1.0)

    def test_duplicate_od_pair_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.csv"
            path.write_text(text + text.splitlines()[1] + "\n", encoding="utf-8")
            with self.assertRaises(AccessibilityInputError):
                load_records(path)

    def test_mismatched_opportunity_sets_rejected(self):
        lines = FIXTURE.read_text(encoding="utf-8").strip().splitlines()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "incomplete.csv"
            path.write_text("\n".join(lines[:4]) + "\n", encoding="utf-8")
            with self.assertRaises(AccessibilityInputError):
                load_records(path)

    def test_inconsistent_population_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("O1,1000,low_income,H1", "O1,999,low_income,H1")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "population.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(AccessibilityInputError):
                load_records(path)

    def test_reachable_requires_valid_p50_p90(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("reachable,20,35", "reachable,35,20", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid-times.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(AccessibilityInputError):
                load_records(path)

    def test_unreachable_requires_blank_times(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("reachable,20,35", "unreachable,20,35", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unreachable-times.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(AccessibilityInputError):
                load_records(path)

    def test_weighted_quantile(self):
        self.assertEqual(weighted_quantile([(1, 9), (10, 1)], 0.90), 1)
        self.assertEqual(weighted_quantile([(1, 9), (10, 1)], 0.95), 10)

    def test_weighted_gini(self):
        self.assertAlmostEqual(weighted_gini([(0, 1), (10, 1)]), 0.5)
        self.assertEqual(weighted_gini([(0, 3), (0, 5)]), 0.0)

    def test_no_common_known_support_rejected(self):
        text = FIXTURE.read_text(encoding="utf-8").replace("reachable,20,35,reachable,45,55", "unknown,,,unknown,,,", 1)
        text = text.replace("reachable,35,50,reachable,40,55", "unknown,,,unknown,,,", 1)
        text = text.replace("reachable,10,18,reachable,12,20", "unknown,,,unknown,,,", 1)
        text = text.replace("reachable,15,25,reachable,20,30", "unknown,,,unknown,,,", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "all-unknown.csv"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(AccessibilityInputError):
                analyze(load_records(path), thresholds=[30])


if __name__ == "__main__":
    unittest.main()
