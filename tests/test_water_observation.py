from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from tools.validate_water_observation import validate_payload


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/aquafabric-water-observation-v0.1.schema.json"
FIXTURE_PATH = ROOT / "schemas/examples/water-observation-synthetic-v0.1.json"


class WaterObservationProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def schema_errors(self, payload):
        return list(self.validator.iter_errors(payload))

    def test_synthetic_fixture_is_valid(self):
        self.assertEqual(self.schema_errors(self.fixture), [])
        self.assertEqual(validate_payload(self.fixture), [])

    def test_quantity_unit_pairings_are_dimensionally_validated(self):
        bad = copy.deepcopy(self.fixture)
        next(x for x in bad["observations"] if x["observed_property"] == "water_level")["unit"] = "m3/s"
        self.assertTrue(any(e.startswith("units:") for e in validate_payload(bad)))
        bad2 = copy.deepcopy(self.fixture)
        next(x for x in bad2["observations"] if x["observed_property"] == "microbial_indicator")["unit"] = "mg/L"
        self.assertTrue(any(e.startswith("units:") for e in validate_payload(bad2)))

    def test_rating_curve_derived_discharge_requires_metadata(self):
        bad = copy.deepcopy(self.fixture)
        record = next(x for x in bad["observations"] if x["observed_property"] == "discharge")
        del record["derivation"]
        self.assertTrue(self.schema_errors(bad))

    def test_rating_curve_validity_must_cover_observation_time(self):
        bad = copy.deepcopy(self.fixture)
        record = next(x for x in bad["observations"] if x["observed_property"] == "discharge")
        record["derivation"]["valid_to"] = "2025-12-31T00:00:00Z"
        self.assertTrue(any("outside curve validity" in e for e in validate_payload(bad)))

    def test_rating_curve_stage_datum_must_match_station(self):
        bad = copy.deepcopy(self.fixture)
        record = next(x for x in bad["observations"] if x["observed_property"] == "discharge")
        record["derivation"]["stage_datum"] = "UNRELATED-DATUM"
        self.assertTrue(any("datum does not match" in e for e in validate_payload(bad)))

    def test_rating_curve_source_must_be_same_station_water_level(self):
        bad = copy.deepcopy(self.fixture)
        record = next(x for x in bad["observations"] if x["observed_property"] == "discharge")
        record["derivation"]["source_stage_observation_ref"] = "SYN.CHEM.001"
        self.assertTrue(any("not water_level" in e for e in validate_payload(bad)))

    def test_rating_curve_must_not_reference_stage_from_another_station(self):
        bad = copy.deepcopy(self.fixture)
        stage = next(x for x in bad["observations"] if x["observed_property"] == "water_level")
        stage["station"]["station_id"] = "OTHER-GAUGE"
        record = next(x for x in bad["observations"] if x["observed_property"] == "discharge")
        self.assertTrue(any("station does not match" in e for e in validate_payload(bad)))

    def test_result_time_cannot_precede_phenomenon_time(self):
        bad = copy.deepcopy(self.fixture)
        record = next(x for x in bad["observations"] if x["observed_property"] == "chemical_concentration")
        record["result_time"] = "2026-01-01T09:00:00Z"
        self.assertTrue(any("result_time precedes" in e for e in validate_payload(bad)))

    def test_invalid_observation_cannot_be_used_in_estimation(self):
        bad = copy.deepcopy(self.fixture)
        record = bad["observations"][0]
        record["quality_flag"] = "invalid"
        record["used_in_estimation"] = True
        self.assertTrue(any("invalid but marked used" in e for e in validate_payload(bad)))

    def test_timezone_offset_is_required(self):
        bad = copy.deepcopy(self.fixture)
        bad["observations"][0]["phenomenon_time"] = "2026-01-01T10:00:00"
        self.assertTrue(self.schema_errors(bad))

    def test_duplicate_observation_ids_block(self):
        bad = copy.deepcopy(self.fixture)
        bad["observations"].append(copy.deepcopy(bad["observations"][0]))
        self.assertIn("integrity: duplicate record_id", validate_payload(bad))

    def test_synthetic_fixture_cannot_include_field_observation(self):
        bad = copy.deepcopy(self.fixture)
        bad["observations"][0]["evidence_class"] = "field_observation"
        self.assertTrue(self.schema_errors(bad))


if __name__ == "__main__":
    unittest.main()
