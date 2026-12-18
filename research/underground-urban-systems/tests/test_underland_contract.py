import copy
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from validate_underland_fixture import validate, validate_payloads, load, BUNDLE, CASES


class UnderlandContractTests(unittest.TestCase):
    def setUp(self):
        self.bundle = load(BUNDLE)
        self.cases = load(CASES)

    def test_bundle_semantics(self):
        self.assertEqual(validate(), [])

    def test_five_options(self):
        self.assertEqual({x["option_id"] for x in self.bundle["options"]}, {"O0", "O1", "O2", "O3", "O4"})

    def test_all_site_gates_unknown(self):
        for option in self.bundle["options"]:
            self.assertTrue(all(g["disposition"] == "UNKNOWN" for g in option["gate_assessments"]))

    def test_no_site_identity(self):
        for option in self.bundle["options"]:
            self.assertEqual(option["site_context"]["site_state"], "NOT_SELECTED")
            self.assertIsNone(option["site_context"]["parcel_reference"])
            self.assertIsNone(option["site_context"]["geometry_reference"])

    def test_no_fake_metrics(self):
        self.assertTrue(all(option["performance_metrics"] == [] for option in self.bundle["options"]))

    def test_no_promotion(self):
        self.assertTrue(all(option["decision"]["state"] == "HOLD" for option in self.bundle["options"]))

    def test_common_programme_binding(self):
        self.assertTrue(all(option["programme_binding"] == self.bundle["programme_binding"] for option in self.bundle["options"]))

    def test_adversarial_cases_unique(self):
        ids = [x["case_id"] for x in self.cases["cases"]]
        self.assertEqual(len(ids), 12)
        self.assertEqual(len(ids), len(set(ids)))

    def test_unknown_cannot_be_promoted(self):
        altered = copy.deepcopy(self.bundle)
        altered["options"][0]["decision"]["state"] = "ELIGIBLE_FOR_DETAILED_INVESTIGATION"
        self.assertTrue(any("unresolved gates must keep HOLD" in e for e in validate_payloads(altered, self.cases)))

    def test_verified_pass_cannot_be_claimed_in_synthetic_fixture(self):
        altered = copy.deepcopy(self.bundle)
        altered["options"][0]["gate_assessments"][0]["disposition"] = "VERIFIED_PASS"
        self.assertTrue(any("all site gates must remain UNKNOWN" in e for e in validate_payloads(altered, self.cases)))

    def test_duplicate_gate_rejected(self):
        altered = copy.deepcopy(self.bundle)
        altered["options"][0]["gate_assessments"][1]["gate_id"] = altered["options"][0]["gate_assessments"][0]["gate_id"]
        self.assertTrue(any("mandatory gates must appear exactly once" in e for e in validate_payloads(altered, self.cases)))

    def test_missing_gate_rejected(self):
        altered = copy.deepcopy(self.bundle)
        altered["options"][0]["gate_assessments"].pop()
        self.assertTrue(any("mandatory gates must appear exactly once" in e for e in validate_payloads(altered, self.cases)))

    def test_parcel_reference_rejected(self):
        altered = copy.deepcopy(self.bundle)
        altered["options"][0]["site_context"]["parcel_reference"] = "synthetic-looking-but-not-null"
        self.assertTrue(any("parcel/geometry references must remain null" in e for e in validate_payloads(altered, self.cases)))

    def test_unmatched_programme_rejected(self):
        altered = copy.deepcopy(self.bundle)
        altered["options"][1]["programme_binding"]["functional_profile_id"] = "DIFFERENT_PROFILE"
        self.assertTrue(any("functional programme binding mismatch" in e for e in validate_payloads(altered, self.cases)))

    def test_fabricated_metric_rejected(self):
        altered = copy.deepcopy(self.bundle)
        altered["options"][2]["performance_metrics"].append({"metric_id": "fake", "value": 123, "unit": "m2", "evidence_state": "SYNTHETIC", "functional_boundary": "none"})
        self.assertTrue(any("no site performance metrics may be fabricated" in e for e in validate_payloads(altered, self.cases)))

    def test_duplicate_adversarial_case_rejected(self):
        altered = copy.deepcopy(self.cases)
        altered["cases"][1]["case_id"] = altered["cases"][0]["case_id"]
        self.assertTrue(any("ADV-01 through ADV-12 exactly once" in e for e in validate_payloads(self.bundle, altered)))

    def test_invalid_digest_rejected(self):
        altered = copy.deepcopy(self.bundle)
        altered["programme_binding"]["requirements_digest"] = "sha256:invalid"
        for option in altered["options"]:
            option["programme_binding"] = altered["programme_binding"]
        self.assertTrue(any("requirements_digest" in e for e in validate_payloads(altered, self.cases)))


if __name__ == "__main__":
    unittest.main()
