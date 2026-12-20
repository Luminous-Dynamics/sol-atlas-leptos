from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path
from tools.validate_global_hydrometric_portability import validate

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "schemas/examples/global-hydrometric-portability-matrix-synthetic-v0.1.json"

class GlobalHydrometricPortabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_global_design_matrix_validates(self):
        self.assertEqual(validate(self.payload), [])

    def test_matrix_spans_ten_distinct_hydrologic_regimes(self):
        self.assertEqual(len({p["hydrologic_regime"] for p in self.payload["profiles"]}), 10)

    def test_matrix_spans_at_least_five_climate_families(self):
        self.assertGreaterEqual(len({p["climate_family"] for p in self.payload["profiles"]}), 5)

    def test_all_six_continental_regions_are_recruitment_targets(self):
        self.assertEqual(len(self.payload["minimum_global_claim_coverage"]["continents_to_recruit"]), 6)

    def test_underrepresented_regions_are_explicitly_included(self):
        regions = self.payload["minimum_global_claim_coverage"]["underrepresented_sampling_strata"]
        self.assertIn("Sub-Saharan Africa", regions)
        self.assertIn("Middle East and North Africa", regions)

    def test_design_profile_is_not_mislabelled_as_empirical_evidence(self):
        self.assertEqual(self.payload["evidence_class"], "synthetic_design_profile")
        self.assertIn("not a global station sample", self.payload["claim_ceiling"])

    def test_duplicate_profile_ids_fail(self):
        payload = copy.deepcopy(self.payload)
        payload["profiles"][1]["profile_id"] = payload["profiles"][0]["profile_id"]
        self.assertTrue(any("duplicate profile_id" in e for e in validate(payload)))

    def test_missing_regime_fails_closed(self):
        payload = copy.deepcopy(self.payload)
        payload["profiles"] = payload["profiles"][:-1]
        self.assertTrue(validate(payload))

    def test_missing_leave_region_out_split_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["benchmark_protocol"]["split_policy"].remove("leave_one_region_out")
        self.assertTrue(validate(payload))

    def test_repeated_source_ids_fail(self):
        payload = copy.deepcopy(self.payload)
        payload["source_landscape"][1]["source_id"] = payload["source_landscape"][0]["source_id"]
        self.assertTrue(any("duplicate source_id" in e for e in validate(payload)))

if __name__ == "__main__":
    unittest.main()
