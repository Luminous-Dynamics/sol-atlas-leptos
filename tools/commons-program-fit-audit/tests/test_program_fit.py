import copy
import importlib.util
import unittest
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "tools/commons-program-fit-audit/verify_programs.py"
FIXTURE_PATH = ROOT / "docs/research/adaptive-commons-programming/COMMONS_PROGRAM_FIT_CASES_V0_1.json"

spec = importlib.util.spec_from_file_location("verify_programs", MODULE_PATH)
verify_programs = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(verify_programs)


class ProgramFitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = verify_programs.load_strict(FIXTURE_PATH)

    def test_closed_schema_matches_all_fixture_cases(self):
        schema_path = ROOT / "docs/research/adaptive-commons-programming/COMMONS_PROGRAM_FIT_CASES_V0_1.schema.json"
        schema = verify_programs.load_strict(schema_path)
        self.assertEqual([], verify_programs.validate_schema_instance(self.fixture, schema))

    def test_all_32_hand_authored_dispositions(self):
        results, failures = verify_programs.verify_fixture(self.fixture)
        self.assertEqual([], failures)
        self.assertEqual(32, len(results))

    def test_positive_controls_exist_for_every_arm(self):
        for arm in verify_programs.ARMS:
            self.assertTrue(any(
                case["arm"] == arm and verify_programs.evaluate_case(case)["disposition"] == "ACCEPT"
                for case in self.fixture["cases"]
            ), arm)

    def test_stale_compatibility_never_passes_shared_arms(self):
        group = [x for x in self.fixture["cases"]
                 if x["scenario_id"] == "SHARED_ROOM_COMPATIBILITY_EVIDENCE_STALE"]
        for case in group:
            actual = verify_programs.evaluate_case(case)["disposition"]
            expected = "ACCEPT" if case["arm"] == "DEDICATED_SINGLE_USE" else "UNKNOWN"
            self.assertEqual(expected, actual)

    def test_duplicate_activity_assignment_is_invalid(self):
        case = copy.deepcopy(self.fixture["cases"][0])
        case["assignments"].append(copy.deepcopy(case["assignments"][0]))
        self.assertEqual("INVALID", verify_programs.evaluate_case(case)["disposition"])

    def test_duplicate_json_object_keys_are_rejected(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write('{"state":"CURRENT","state":"STALE"}')
            path = Path(handle.name)
        try:
            with self.assertRaises(ValueError):
                verify_programs.load_strict(path)
        finally:
            path.unlink(missing_ok=True)

    def test_scope_mismatch_makes_arm_comparison_not_comparable(self):
        cases = [copy.deepcopy(x) for x in self.fixture["cases"]
                 if x["scenario_id"] == "ALL_COMPATIBLE"]
        cases[1]["scope"]["scope_id"] = "different-scope"
        self.assertIn("ALL_COMPATIBLE", verify_programs.suite_comparability(cases))

    def test_capacity_demand_is_not_silently_accepted(self):
        case = copy.deepcopy(next(x for x in self.fixture["cases"]
                                  if x["scenario_id"] == "ALL_COMPATIBLE"
                                  and x["arm"] == "CONCURRENT_CO_USE"))
        shared = next(x for x in case["rooms"] if x["room_id"] == "shared_hall")
        shared["capacity_evidence"]["max_people"] = 20
        self.assertEqual("BLOCK", verify_programs.evaluate_case(case)["disposition"])


if __name__ == "__main__":
    unittest.main()
