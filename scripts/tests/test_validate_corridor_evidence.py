"""Offline tests for the corridor evidence contract."""
import copy
import json
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_corridor_evidence import validate_record

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "docs/research/africa-2050/corridor-feature-0.1.schema.json"
EXAMPLE_PATH = ROOT / "docs/research/africa-2050/examples/cape-town-southern-line.status.json"


class CorridorEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.valid = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))

    def test_sourced_reference_example_passes(self):
        self.assertEqual(validate_record(self.valid, self.schema), [])

    def test_scenario_cannot_be_operational(self):
        record = copy.deepcopy(self.valid)
        record["claim_status"] = "scenario"
        errors = validate_record(record, self.schema)
        self.assertTrue(any("scenario claim" in error for error in errors))

    def test_unknown_cannot_be_marked_operational(self):
        record = copy.deepcopy(self.valid)
        record["claim_status"] = "unknown"
        errors = validate_record(record, self.schema)
        self.assertTrue(any("unknown claim" in error for error in errors))

    def test_cost_ranges_must_be_ordered(self):
        record = copy.deepcopy(self.valid)
        record["cost"] = {"capex_low": 100, "capex_central": 80, "capex_high": 120}
        errors = validate_record(record, self.schema)
        self.assertTrue(any("capex_low" in error for error in errors))

    def test_p80_must_not_be_below_p50(self):
        record = copy.deepcopy(self.valid)
        record["cost"] = {"capex_p50": 120, "capex_p80": 100}
        errors = validate_record(record, self.schema)
        self.assertTrue(any("capex_p50" in error for error in errors))

    def test_failed_hard_gate_blocks_progression(self):
        record = copy.deepcopy(self.valid)
        record["assessment"]["decision"] = "proceed_to_next_gate"
        record["assessment"]["hard_gates"] = [{"gate_id": "water", "status": "failed"}]
        errors = validate_record(record, self.schema)
        self.assertTrue(any("hard_gates[0]" in error for error in errors))

    def test_waiver_requires_reason(self):
        record = copy.deepcopy(self.valid)
        record["assessment"]["decision"] = "proceed_to_next_gate"
        record["assessment"]["hard_gates"] = [{"gate_id": "water", "status": "waived_not_applicable"}]
        errors = validate_record(record, self.schema)
        self.assertTrue(any("waiver requires a reason" in error for error in errors))

    def test_surveyed_geometry_requires_actual_geometry(self):
        record = copy.deepcopy(self.valid)
        record["geometry_confidence"] = "surveyed"
        errors = validate_record(record, self.schema)
        self.assertTrue(any("requires geometry" in error for error in errors))

    def test_endpoint_source_reference_must_resolve(self):
        record = copy.deepcopy(self.valid)
        record["endpoints"] = [{"id": "A", "name": "Station A", "source_ids": ["missing-source"]}]
        errors = validate_record(record, self.schema)
        self.assertTrue(any("unknown source_id" in error for error in errors))

    def test_non_object_is_rejected(self):
        self.assertTrue(validate_record([], self.schema))


    def test_malformed_cost_object_fails_without_crashing(self):
        record = copy.deepcopy(self.valid)
        record["cost"] = "not-an-object"
        errors = validate_record(record, self.schema)
        self.assertTrue(any("cost" in error for error in errors))

    def test_malformed_provenance_fails_without_crashing(self):
        record = copy.deepcopy(self.valid)
        record["provenance"] = None
        errors = validate_record(record, self.schema)
        self.assertTrue(errors)

    def test_duplicate_source_ids_are_rejected(self):
        record = copy.deepcopy(self.valid)
        record["provenance"]["sources"].append(copy.deepcopy(record["provenance"]["sources"][0]))
        errors = validate_record(record, self.schema)
        self.assertTrue(any("source_id values must be unique" in error for error in errors))

    def test_source_retrieval_cannot_precede_publication(self):
        record = copy.deepcopy(self.valid)
        record["provenance"]["sources"][0]["publication_date"] = "2026-12-20"
        errors = validate_record(record, self.schema)
        self.assertTrue(any("retrieved_at precedes publication_date" in error for error in errors))

    def test_malformed_hard_gate_entry_fails_without_crashing(self):
        record = copy.deepcopy(self.valid)
        record["assessment"]["decision"] = "proceed_to_next_gate"
        record["assessment"]["hard_gates"] = [None]
        errors = validate_record(record, self.schema)
        self.assertTrue(any("hard_gates[0]" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
