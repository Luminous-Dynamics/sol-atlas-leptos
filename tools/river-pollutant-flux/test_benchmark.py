import json
import unittest
from pathlib import Path

from benchmark import (
    benchmark_fixture,
    estimate_load_kg,
    evaluate_sentinel_seed_sweep,
    integrate_load_kg,
    interpolate_sparse_concentration,
    sample_equal_budget,
    sample_flow_stratified,
    sample_flow_plus_random_sentinels,
    validate_series,
)


def points(rows):
    return [
        {"time_minutes": t, "q_m3_s": q, "c_mg_l": c}
        for t, q, c in rows
    ]


class FluxBenchmarkTests(unittest.TestCase):
    def test_constant_q_and_c_unit_conversion(self):
        # 2 m3/s * 3 mg/L = 6 g/s; over one hour this is 21.6 kg.
        series = points([(0, 2.0, 3.0), (60, 2.0, 3.0)])
        self.assertAlmostEqual(integrate_load_kg(series), 21.6, places=12)

    def test_exact_integral_of_two_linear_signals(self):
        # Over one hour: Q=1+u and C=2+2u; integral(Q*C du)=14/3.
        series = points([(0, 1.0, 2.0), (60, 2.0, 4.0)])
        self.assertAlmostEqual(integrate_load_kg(series), (14.0 / 3.0) * 3.6, places=12)

    def test_piecewise_linear_sparse_samples_reconstruct_linear_concentration(self):
        series = points([(0, 1.0, 1.0), (30, 2.0, 2.0), (60, 3.0, 3.0)])
        estimated_c = interpolate_sparse_concentration(series, [0, 2])
        self.assertEqual(estimated_c, [1.0, 2.0, 3.0])
        self.assertAlmostEqual(
            estimate_load_kg(series, [0, 2], "piecewise_linear"),
            integrate_load_kg(series),
            places=12,
        )

    def test_mean_concentration_times_volume_is_not_general_identity(self):
        series = points([(0, 1.0, 1.0), (60, 3.0, 3.0)])
        exact = integrate_load_kg(series)
        mean_baseline = estimate_load_kg(series, [0, 1], "sample_mean_times_total_volume")
        self.assertGreater(abs(exact - mean_baseline), 0.1)

    def test_duplicate_or_reversed_timestamps_block(self):
        with self.assertRaises(ValueError):
            validate_series(points([(0, 1, 1), (0, 1, 1)]))
        with self.assertRaises(ValueError):
            validate_series(points([(10, 1, 1), (0, 1, 1)]))

    def test_negative_or_nonfinite_measurements_block(self):
        with self.assertRaises(ValueError):
            validate_series(points([(0, 1, 1), (10, -1, 1)]))
        with self.assertRaises(ValueError):
            validate_series(points([(0, 1, 1), (10, 1, float("nan"))]))

    def test_bool_is_not_numeric_measurement(self):
        with self.assertRaises(ValueError):
            validate_series([
                {"time_minutes": 0, "q_m3_s": True, "c_mg_l": 1},
                {"time_minutes": 10, "q_m3_s": 1, "c_mg_l": 1},
            ])

    def test_extrapolation_and_duplicate_sample_indices_block(self):
        series = points([(0, 1, 1), (10, 1, 2), (20, 1, 3)])
        with self.assertRaises(ValueError):
            estimate_load_kg(series, [1, 2], "piecewise_linear")
        with self.assertRaises(ValueError):
            estimate_load_kg(series, [0, 1, 1, 2], "piecewise_linear")

    def test_sampling_plans_respect_exact_equal_budget_and_endpoints(self):
        series = points([(i, 1.0 + i / 10, 2.0) for i in range(30)])
        for plan in (
            sample_equal_budget(series, 8),
            sample_flow_stratified(series, 8),
            sample_flow_plus_random_sentinels(series, 8),
        ):
            self.assertEqual(len(plan), 8)
            self.assertEqual(plan[0], 0)
            self.assertEqual(plan[-1], len(series) - 1)
            self.assertEqual(len(set(plan)), 8)

    def test_flow_only_sampling_can_miss_independent_point_source_pulse(self):
        fixture_path = Path(__file__).resolve().parents[2] / "research/water-infrastructure/RIVER_POLLUTANT_FLUX_SYNTHETIC_FIXTURE_V0_1.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        scenario = next(x for x in fixture["scenarios"] if x["scenario_id"] == "independent_point_source_pulse")
        indices = sample_flow_stratified(scenario["observations"], 13)
        sample_times = [scenario["observations"][i]["time_minutes"] for i in indices]
        self.assertNotIn(550, sample_times)
        self.assertEqual(len(sample_times), 13)

    def test_random_sentinels_are_deterministic_and_concentration_blind(self):
        series = points([(i, 0.5 + i / 50, 1.0 + i / 10) for i in range(80)])
        mutated = [dict(p, c_mg_l=p["c_mg_l"] + 1000.0) for p in series]
        first = sample_flow_plus_random_sentinels(series, 13, seed=20261220)
        second = sample_flow_plus_random_sentinels(series, 13, seed=20261220)
        concentration_mutated = sample_flow_plus_random_sentinels(mutated, 13, seed=20261220)
        hydro_only = [
            {"time_minutes": p["time_minutes"], "q_m3_s": p["q_m3_s"]}
            for p in series
        ]
        no_concentration_field = sample_flow_plus_random_sentinels(
            hydro_only, 13, seed=20261220
        )
        self.assertEqual(first, second)
        self.assertEqual(first, concentration_mutated)
        self.assertEqual(first, no_concentration_field)
        self.assertEqual(len(first), 13)
        self.assertEqual(first[0], 0)
        self.assertEqual(first[-1], len(series) - 1)

    def test_sampling_policies_require_only_time_and_discharge(self):
        hydrograph = [
            {"time_minutes": i * 10, "q_m3_s": 0.5 + i / 30}
            for i in range(40)
        ]
        for plan in (
            sample_equal_budget(hydrograph, 8),
            sample_flow_stratified(hydrograph, 8),
            sample_flow_plus_random_sentinels(hydrograph, 8),
        ):
            self.assertEqual(len(plan), 8)
            self.assertEqual(plan[0], 0)
            self.assertEqual(plan[-1], len(hydrograph) - 1)

    def test_sentinel_seed_sweep_reports_distribution_and_event_capture(self):
        series = points([
            (i * 10, 1.0, 1.0 + 10.0 * (1.0 if 20 <= i <= 22 else 0.0))
            for i in range(40)
        ])
        result = evaluate_sentinel_seed_sweep(
            series, 13, event_window=[200, 220], seed_start=0, seed_count=32
        )
        self.assertEqual(len(result["results"]), 3)
        self.assertTrue(all(item["seed_count"] == 32 for item in result["results"]))
        detection = result["event_detection"]
        self.assertEqual(detection["seed_count"], 32)
        self.assertEqual(detection["event_window_minutes"], [200, 220])
        for key in (
            "flow_core_capture_rate",
            "sentinel_only_capture_rate",
            "combined_capture_rate",
            "incremental_capture_rate",
        ):
            self.assertGreaterEqual(detection[key], 0.0)
            self.assertLessEqual(detection[key], 1.0)
        self.assertLessEqual(
            detection["incremental_detected_seed_count"],
            detection["sentinel_detected_seed_count"],
        )

    def test_hybrid_sampler_rejects_invalid_budget_and_seed(self):
        series = points([(i, 1.0, 1.0) for i in range(20)])
        with self.assertRaises(ValueError):
            sample_flow_plus_random_sentinels(series, 3)
        with self.assertRaises(ValueError):
            sample_flow_plus_random_sentinels(series, 8, seed=True)

    def test_fixture_is_synthetic_and_produces_all_comparisons(self):
        fixture_path = Path(__file__).resolve().parents[2] / "research/water-infrastructure/RIVER_POLLUTANT_FLUX_SYNTHETIC_FIXTURE_V0_1.json"
        result = benchmark_fixture(fixture_path)
        self.assertEqual(result["status"], "SYNTHETIC_ONLY")
        self.assertEqual(result["sentinel_seed"], 20261220)
        self.assertEqual(result["sentinel_fraction_target"], 0.25)
        self.assertEqual(result["sentinel_count"], 3)
        self.assertAlmostEqual(result["sentinel_fraction_actual"], 3 / 13)
        self.assertEqual(len(result["results"]), 27)
        self.assertTrue(all(r["sample_count"] == 13 for r in result["results"]))
        self.assertTrue(all(
            r["sampling_seed"] == 20261220
            for r in result["results"]
            if r["sampling_design"] == "flow_plus_random_sentinels"
        ))
        self.assertTrue(all(
            r["sampling_seed"] is None
            for r in result["results"]
            if r["sampling_design"] != "flow_plus_random_sentinels"
        ))
        sweep = result["sentinel_seed_sweep"]
        self.assertEqual(sweep["seed_range"], [0, 99])
        self.assertEqual(sweep["seed_count"], 100)
        self.assertEqual(sweep["sample_budget"], 13)
        self.assertEqual(len(sweep["results"]), 9)
        self.assertEqual(len(sweep["event_detection"]), 1)
        detection = sweep["event_detection"][0]
        for key in (
            "flow_core_capture_rate",
            "sentinel_only_capture_rate",
            "combined_capture_rate",
            "incremental_capture_rate",
        ):
            self.assertGreaterEqual(detection[key], 0.0)
            self.assertLessEqual(detection[key], 1.0)
        self.assertEqual(detection["combined_detected_seed_count"], 100)
        self.assertEqual(detection["flow_core_detected_seed_count"], 100)
        self.assertEqual(detection["sentinel_detected_seed_count"], 5)
        self.assertEqual(detection["incremental_detected_seed_count"], 0)


if __name__ == "__main__":
    unittest.main()
