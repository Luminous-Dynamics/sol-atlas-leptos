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
        self.assertGreaterEqual(len(ids), 7)
        self.assertEqual(len(ids), len(set(ids)))

    def test_all_initial_records_are_explicitly_metadata_only(self) -> None:
        # This is an initial source inventory, not a claim that payloads were ingested.
        self.assertTrue(
            all(record["ingestion_status"] == "metadata_only"
                for record in self.registry["records"])
        )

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


if __name__ == "__main__":
    unittest.main()
