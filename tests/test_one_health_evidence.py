from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from tools.validate_one_health_evidence import validate


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/one-health-evidence-v0.1.schema.json"
FIXTURE_PATH = ROOT / "schemas/examples/one-health-evidence-synthetic-v0.1.json"


class OneHealthEvidenceContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def schema_errors(self, payload):
        return list(self.validator.iter_errors(payload))

    def test_synthetic_fixture_schema_and_reference_integrity_pass(self):
        self.assertEqual(self.schema_errors(self.fixture), [])
        self.assertEqual(validate(FIXTURE_PATH), [])

    def test_fixture_exercises_all_six_distinct_evidence_types(self):
        expected = {
            "environmental_sample",
            "chemical_observation",
            "microbial_observation",
            "pathogen_isolate",
            "genome_analysis",
            "epidemiological_comparison",
        }
        self.assertEqual({r["record_type"] for r in self.fixture["records"]}, expected)

    def test_microbial_counts_cannot_be_recorded_in_chemical_units(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "microbial_observation")
        record["unit"] = "mg/L"
        self.assertTrue(self.schema_errors(changed))

    def test_chemical_observations_cannot_use_cfu_units(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "chemical_observation")
        record["unit"] = "CFU/100 mL"
        self.assertTrue(self.schema_errors(changed))

    def test_transmission_direction_claim_is_forbidden(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "epidemiological_comparison")
        record["transmission_direction_asserted"] = True
        self.assertTrue(self.schema_errors(changed))

    def test_specific_source_claim_is_forbidden(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "epidemiological_comparison")
        record["specific_source_asserted"] = True
        self.assertTrue(self.schema_errors(changed))

    def test_patient_level_data_inclusion_is_forbidden(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "epidemiological_comparison")
        record["patient_level_data_included"] = True
        self.assertTrue(self.schema_errors(changed))

    def test_unresolved_sample_reference_blocks(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "microbial_observation")
        record["sample_ref"] = "MISSING.SAMPLE"
        path = ROOT / "schemas/examples/one-health-unresolved-ref-test.json"
        path.write_text(json.dumps(changed), encoding="utf-8")
        try:
            self.assertTrue(validate(path))
        finally:
            path.unlink(missing_ok=True)

    def test_wrong_type_reference_blocks(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "genome_analysis")
        record["isolate_ref"] = "SAMPLE.SYN.001"
        path = ROOT / "schemas/examples/one-health-wrong-ref-test.json"
        path.write_text(json.dumps(changed), encoding="utf-8")
        try:
            self.assertTrue(any("must reference pathogen_isolate" in e for e in validate(path)))
        finally:
            path.unlink(missing_ok=True)

    def test_duplicate_record_ids_block(self):
        changed = copy.deepcopy(self.fixture)
        changed["records"].append(copy.deepcopy(changed["records"][0]))
        path = ROOT / "schemas/examples/one-health-duplicate-id-test.json"
        path.write_text(json.dumps(changed), encoding="utf-8")
        try:
            self.assertIn("integrity: duplicate record_id", validate(path))
        finally:
            path.unlink(missing_ok=True)

    def test_synthetic_dataset_cannot_contain_field_observation(self):
        changed = copy.deepcopy(self.fixture)
        changed["records"][0]["evidence_class"] = "field_observation"
        self.assertTrue(self.schema_errors(changed))

    def test_chain_of_custody_reference_is_mandatory_for_sample(self):
        changed = copy.deepcopy(self.fixture)
        record = next(r for r in changed["records"] if r["record_type"] == "environmental_sample")
        del record["chain_of_custody_ref"]
        self.assertTrue(self.schema_errors(changed))


if __name__ == "__main__":
    unittest.main()
