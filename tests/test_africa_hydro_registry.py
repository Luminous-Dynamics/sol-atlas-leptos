"""Adversarial tests for the AquaFabric Africa source registry contract."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/africa-hydrological-source-record-v0.1.schema.json"
REGISTRY_PATH = ROOT / "research/water-infrastructure/AFRICA_HYDROLOGICAL_SOURCE_REGISTRY_V0_1.json"


class AfricaHydroRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(
            cls.schema,
            format_checker=FormatChecker(),
        )

    def errors(self, registry: dict) -> list:
        return list(self.validator.iter_errors(registry))

    def test_checked_in_registry_is_valid(self) -> None:
        self.assertEqual(self.errors(self.registry), [])

    def test_registry_has_at_least_seven_distinct_sources(self) -> None:
        ids = [record["source_id"] for record in self.registry["records"]]
        self.assertGreaterEqual(len(ids), 19)
        self.assertEqual(len(ids), len(set(ids)))

    def test_each_source_has_explicit_licence_notes(self) -> None:
        for record in self.registry["records"]:
            self.assertTrue(record["licence_notes"].strip())

    def test_missing_source_freshness_field_is_rejected(self) -> None:
        mutated = copy.deepcopy(self.registry)
        del mutated["records"][0]["last_checked"]
        self.assertTrue(self.errors(mutated))

    def test_non_https_source_locator_is_rejected(self) -> None:
        mutated = copy.deepcopy(self.registry)
        mutated["records"][0]["landing_page"] = "http://example.invalid/source"
        self.assertTrue(self.errors(mutated))

    def test_unknown_source_field_is_rejected(self) -> None:
        mutated = copy.deepcopy(self.registry)
        mutated["records"][0]["claimed_sustainable_yield_m3"] = 1_000_000
        self.assertTrue(self.errors(mutated))

    def test_unknown_ingestion_state_is_rejected(self) -> None:
        mutated = copy.deepcopy(self.registry)
        mutated["records"][0]["ingestion_status"] = "field_verified"
        self.assertTrue(self.errors(mutated))

    def test_empty_registry_is_rejected(self) -> None:
        mutated = copy.deepcopy(self.registry)
        mutated["records"] = []
        self.assertTrue(self.errors(mutated))


    def test_jukskei_station_is_metadata_only_until_custodian_data_is_verified(self) -> None:
        station = next(
            record for record in self.registry["records"]
            if record["source_id"] == "jukskei-headwaters-wftf-station"
        )
        self.assertEqual(station["ingestion_status"], "metadata_only")
        self.assertTrue(any("does not establish" in item for item in station["known_limitations"]))
        self.assertTrue(any("machine-readable raw time series" in item for item in station["known_limitations"]))

    def test_south_african_water_quality_discovery_sources_are_distinguished(self) -> None:
        ids = {record["source_id"] for record in self.registry["records"]}
        self.assertIn("dws-rqis-surface-water-quality", ids)
        self.assertIn("water-research-observatory-sa-water-quality-discovery", ids)
        dws = next(record for record in self.registry["records"] if record["source_id"] == "dws-rqis-surface-water-quality")
        self.assertEqual(dws["licence_status"], "portal_or_request_terms")
        self.assertIn("DWS retains copyright", dws["licence_notes"])


    def test_campbell_case_study_is_not_mistaken_for_operational_validation(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "campbell-jukskei-integrated-monitoring-case-study"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertTrue(any("not a calibration certificate" in item for item in record["known_limitations"]))
        self.assertTrue(any("retired" in item for item in record["known_limitations"]))

    def test_historical_dws_flow_station_status_is_qualified(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "dws-a2h023-a2h047-jukskei-flow-network-review-2016"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertTrue(any("possibly redundant" in item for item in record["known_limitations"]))
        self.assertTrue(any("does not establish" in item for item in record["known_limitations"]))

    def test_historical_jukskei_quality_inventory_is_not_treated_as_current(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "dws-jukskei-water-quality-stations-historical-2013"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertTrue(any("end no later than 2012-04-12" in item for item in record["known_limitations"]))
        self.assertTrue(any("analyte list" in item for item in record["known_limitations"]))
        self.assertTrue(any("not pollutant loads" in item for item in record["known_limitations"]))

    def test_verified_jukskei_gauge_catalogue_distinguishes_level_from_discharge(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "dws-verified-jukskei-hydrology-gauge-catalogue-2025"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertTrue(any("not a verified discharge time series" in item for item in record["known_limitations"]))
        self.assertTrue(any("2025-09-15" in item for item in record["temporal_coverage"]))
        self.assertTrue(any("2016 report" in item for item in record["known_limitations"]))

    def test_dwj30_station_is_historical_metadata_not_current_monitoring(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "dws-rqis-dwj30-jukskei-upstream-crocodile-100000782"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertIn("2005-01-12 to 2010-02-23", record["temporal_coverage"])
        self.assertTrue(any("not evidence of current monitoring" in item for item in record["known_limitations"]))
        self.assertTrue(any("do not interpret 124 samples as regular cadence" in item for item in record["known_limitations"]))

    def test_nwu_historical_dataset_requires_station_id_match_before_coverage_claim(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "nwu-inorganic-south-africa-water-chemistry-dataset-1972-2011"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertTrue(any("does not prove exact matching station IDs" in item for item in record["known_limitations"]))
        self.assertTrue(any("does not provide discharge" in item for item in record["known_limitations"]))

    def test_jukskei_microbial_supplement_is_not_treated_as_ingested_or_openly_reusable(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "jukskei-2023-microbial-study-supplementary-raw-counts-2025"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertEqual(record["licence_status"], "product_specific_review_required")
        self.assertTrue(any("has not been downloaded" in item for item in record["known_limitations"]))
        self.assertTrue(any("Microbial counts" in item for item in record["known_limitations"]))

    def test_jukskei_genomic_follow_up_does_not_claim_transmission_direction(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "jukskei-2023-environmental-salmonella-typhi-genomic-surveillance-2026"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertTrue(any("does not establish transmission direction" in item for item in record["known_limitations"]))
        self.assertTrue(any("not a CFU time series" in item for item in record["known_limitations"]))

    def test_peer_reviewed_monthly_study_is_not_claimed_as_continuous_flux_data(self) -> None:
        record = next(
            item for item in self.registry["records"]
            if item["source_id"] == "jukskei-five-site-monthly-microbial-water-quality-study-2023"
        )
        self.assertEqual(record["ingestion_status"], "metadata_only")
        self.assertTrue(any("monthly grab samples" in item for item in record["known_limitations"]))
        self.assertTrue(any("cannot alone establish event pollutant loads" in item for item in record["known_limitations"]))


if __name__ == "__main__":
    unittest.main()
