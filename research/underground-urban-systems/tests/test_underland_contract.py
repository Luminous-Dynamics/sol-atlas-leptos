import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from validate_underland_fixture import validate, load, BUNDLE, CASES

class UnderlandContractTests(unittest.TestCase):
    def test_bundle_semantics(self):
        self.assertEqual(validate(), [])

    def test_five_options(self):
        bundle = load(BUNDLE)
        self.assertEqual({x["option_id"] for x in bundle["options"]}, {"O0","O1","O2","O3","O4"})

    def test_all_site_gates_unknown(self):
        bundle = load(BUNDLE)
        for option in bundle["options"]:
            self.assertTrue(all(g["disposition"] == "UNKNOWN" for g in option["gate_assessments"]))

    def test_no_site_identity(self):
        bundle = load(BUNDLE)
        for option in bundle["options"]:
            self.assertEqual(option["site_context"]["site_state"], "NOT_SELECTED")
            self.assertIsNone(option["site_context"]["parcel_reference"])
            self.assertIsNone(option["site_context"]["geometry_reference"])

    def test_no_fake_metrics(self):
        bundle = load(BUNDLE)
        self.assertTrue(all(option["performance_metrics"] == [] for option in bundle["options"]))

    def test_no_promotion(self):
        bundle = load(BUNDLE)
        self.assertTrue(all(option["decision"]["state"] == "HOLD" for option in bundle["options"]))

    def test_common_programme_binding(self):
        bundle = load(BUNDLE)
        self.assertTrue(all(option["programme_binding"] == bundle["programme_binding"] for option in bundle["options"]))

    def test_adversarial_cases_unique(self):
        cases = load(CASES)["cases"]
        ids = [x["case_id"] for x in cases]
        self.assertEqual(len(ids), 12)
        self.assertEqual(len(ids), len(set(ids)))

if __name__ == "__main__":
    unittest.main()
