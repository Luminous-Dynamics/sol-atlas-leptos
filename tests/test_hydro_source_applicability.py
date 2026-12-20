"""Adversarial tests for task-specific hydrological source applicability."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/aquafabric-source-applicability"))
from validate import evaluate, validate_benchmark  # noqa: E402

SCHEMA_PATH = ROOT / "schemas/hydrological-source-applicability-benchmark-v0.1.schema.json"
FIXTURE_PATH = ROOT / "research/water-infrastructure/HYDROLOGICAL_SOURCE_APPLICABILITY_FIXTURE_V0_1.json"

class SourceApplicabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        cls.sources = {item["profile_id"]: item for item in cls.fixture["sources"]}
        cls.cases = {item["case_id"]: item for item in cls.fixture["cases"]}

    def source(self, profile_id: str) -> dict:
        return copy.deepcopy(self.sources[profile_id])

    def task(self, case_id: str) -> dict:
        return copy.deepcopy(self.cases[case_id]["task"])

    def test_schema_and_every_frozen_oracle_case_pass(self) -> None:
        self.assertEqual(validate_benchmark(self.schema, self.fixture), [])

    def test_source_and_case_ids_are_unique(self) -> None:
        source_ids = [item["profile_id"] for item in self.fixture["sources"]]
        case_ids = [item["case_id"] for item in self.fixture["cases"]]
        self.assertEqual(len(source_ids), len(set(source_ids)))
        self.assertEqual(len(case_ids), len(set(case_ids)))

    def test_metadata_only_never_exceeds_metadata_screening_claim_ceiling(self) -> None:
        for case in self.fixture["cases"]:
            source = self.sources[case["source_profile_id"]]
            if source["source_state"] == "metadata_only":
                result = evaluate(source, case["task"])
                self.assertEqual(result["claim_ceiling"], "SOURCE_METADATA_SCREENING_ONLY")

    def test_replay_is_deterministic(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        self.assertEqual(evaluate(source, task), evaluate(source, task))

    def test_removing_required_version_pin_cannot_improve_disposition(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        source["version_pinned"] = False
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("product_version_unpinned", result["reason_codes"])

    def test_coarsening_spatial_support_cannot_improve_disposition(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        source["nominal_spatial_resolution_m"] = 20000
        self.assertEqual(evaluate(source, task)["disposition"], "REJECT")

    def test_coarsening_temporal_support_cannot_improve_disposition(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        source["temporal_support_seconds"] = 8640000
        self.assertEqual(evaluate(source, task)["disposition"], "REJECT")

    def test_partial_region_coverage_requires_investigation(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        source["coverage_status"] = "partial"
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("region_coverage_partial", result["reason_codes"])

    def test_removing_coverage_cannot_preserve_candidate_status(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        source["coverage_regions"] = []
        self.assertEqual(evaluate(source, task)["disposition"], "REJECT")

    def test_metadata_only_cannot_satisfy_download_requirement(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        task["minimum_source_state"] = "sample_downloaded"
        self.assertEqual(evaluate(source, task)["disposition"], "INVESTIGATE")

    def test_unresolved_licence_blocks_payload_access(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        task["payload_access_requested"] = True
        self.assertEqual(evaluate(source, task)["disposition"], "INVESTIGATE")

    def test_known_source_extent_rejects_out_of_period_request(self) -> None:
        source = self.source("jrc-global-surface-water-v1-5")
        task = self.task("jrc-historical-surface-water-extent")
        task["requested_period_start"] = "2025-01-01"
        task["requested_period_end"] = "2026-01-01"
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "REJECT")
        self.assertIn("requested_period_outside_source_extent", result["reason_codes"])

    def test_ongoing_but_unverified_source_end_requires_investigation(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        task["requested_period_start"] = "2026-01-01"
        task["requested_period_end"] = "2026-11-30"
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("temporal_extent_unknown", result["reason_codes"])

    def test_ongoing_source_rejects_period_before_known_start(self) -> None:
        source = self.source("chirps-v3-final-monthly")
        task = self.task("chirps-catchment-precipitation-context")
        task["requested_period_start"] = "1970-01-01"
        task["requested_period_end"] = "1980-01-01"
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "REJECT")
        self.assertIn("requested_period_outside_source_extent", result["reason_codes"])

    def test_reversed_requested_period_is_rejected_by_contract(self) -> None:
        mutated = copy.deepcopy(self.fixture)
        task = mutated["cases"][0]["task"]
        task["requested_period_start"] = "2026-12-01"
        task["requested_period_end"] = "2026-01-01"
        self.assertTrue(validate_benchmark(self.schema, mutated))

    def test_partial_requested_period_requires_investigation(self) -> None:
        source = self.source("jrc-global-surface-water-v1-5")
        task = self.task("jrc-historical-surface-water-extent")
        task["requested_period_end"] = None
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("requested_period_incomplete", result["reason_codes"])

    def test_known_extent_cannot_omit_its_end_date(self) -> None:
        mutated = copy.deepcopy(self.fixture)
        source = next(item for item in mutated["sources"] if item["profile_id"] == "jrc-global-surface-water-v1-5")
        source["temporal_extent_end"] = None
        self.assertTrue(validate_benchmark(self.schema, mutated))

    def test_missing_spatial_resolution_is_investigate_not_zero(self) -> None:
        source = self.source("bgs-africa-groundwater-atlas")
        task = self.task("bgs-regional-groundwater-context")
        task["max_spatial_resolution_m"] = 10000
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("spatial_resolution_unknown", result["reason_codes"])

    def test_jukskei_station_metadata_does_not_qualify_site_time_series(self) -> None:
        case = self.cases["jukskei-site-current-water-quality-not-yet-qualified"]
        source = self.source(case["source_profile_id"])
        result = evaluate(source, case["task"])
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("spatial_support_unknown", result["reason_codes"])
        self.assertIn("temporal_extent_unknown", result["reason_codes"])

    def test_national_dws_network_does_not_imply_jukskei_station_coverage(self) -> None:
        case = self.cases["dws-jukskei-parameter-time-series-not-yet-qualified"]
        source = self.source(case["source_profile_id"])
        result = evaluate(source, case["task"])
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("region_coverage_partial", result["reason_codes"])
        self.assertIn("product_version_unpinned", result["reason_codes"])

    def test_unknown_support_is_investigate(self) -> None:
        source = self.source("hydrobasins-v1")
        task = self.task("hydrobasins-catchment-topology")
        source["supported_target_scales"] = []
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "INVESTIGATE")
        self.assertIn("spatial_support_unknown", result["reason_codes"])

    def test_known_prohibition_wins_over_investigation_flags(self) -> None:
        source = self.source("grace-terrestrial-water-storage-monthly")
        task = self.task("grace-local-groundwater-yield")
        task["minimum_source_state"] = "sample_downloaded"
        task["payload_access_requested"] = True
        result = evaluate(source, task)
        self.assertEqual(result["disposition"], "REJECT")
        self.assertIn("scope_prohibited", result["reason_codes"])
        self.assertIn("source_state_below_minimum", result["reason_codes"])

    def test_no_composite_score_is_emitted(self) -> None:
        result = evaluate(
            self.source("chirps-v3-final-monthly"),
            self.task("chirps-catchment-precipitation-context"),
        )
        self.assertEqual(set(result), {"disposition", "reason_codes", "claim_ceiling"})

    def test_unknown_fields_fail_closed(self) -> None:
        mutated = copy.deepcopy(self.fixture)
        mutated["sources"][0]["sustainable_yield_m3"] = 1000000
        self.assertTrue(validate_benchmark(self.schema, mutated))

    def test_missing_required_support_is_not_inferred(self) -> None:
        mutated = copy.deepcopy(self.fixture)
        del mutated["sources"][0]["temporal_support_seconds"]
        self.assertTrue(validate_benchmark(self.schema, mutated))

if __name__ == "__main__":
    unittest.main(verbosity=2)
