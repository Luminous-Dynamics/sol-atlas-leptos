import copy
import json
import unittest
from pathlib import Path
from validate import validate, Blocked, ValidationError

FIXTURE = Path(__file__).resolve().parents[2] / "cross-scale" / "scenario-v0.1.json"
BASE = json.loads(FIXTURE.read_text(encoding="utf-8"))

class CrossScaleWaterTests(unittest.TestCase):
    def test_positive_synthetic_composition(self):
        result = validate(copy.deepcopy(BASE))
        self.assertEqual(result["status"], "PASS_SYNTHETIC_COMPOSITION_ONLY")
        self.assertEqual(result["control_volume_count"], 8)
        self.assertEqual(result["interface_count"], 18)
        self.assertAlmostEqual(result["system_balance"]["residual_m3"], 0.0)
        self.assertAlmostEqual(result["distribution_balance"]["non_revenue_water_m3"], 6000.0)

    def test_unknown_interface_volume_blocks_not_zero(self):
        d = copy.deepcopy(BASE)
        d["interfaces"][0]["volume_m3"] = None
        with self.assertRaises(Blocked): validate(d)

    def test_unknown_schema_field_rejected(self):
        d = copy.deepcopy(BASE); d["hidden_override"] = 0
        with self.assertRaises(ValidationError): validate(d)

    def test_duration_mismatch_rejected(self):
        d = copy.deepcopy(BASE); d["period"]["duration_seconds"] = 86400
        with self.assertRaises(ValidationError): validate(d)

    def test_non_string_period_boundary_rejected(self):
        d = copy.deepcopy(BASE); d["period"]["start"] = 20260101
        with self.assertRaises(ValidationError): validate(d)

    def test_mismatched_period_blocks(self):
        d = copy.deepcopy(BASE); d["interfaces"][0]["period_ref"] = "other_period"
        with self.assertRaises(ValidationError): validate(d)

    def test_wrong_unit_rejected(self):
        d = copy.deepcopy(BASE); d["interfaces"][0]["unit"] = "litre"
        with self.assertRaises(ValidationError): validate(d)

    def test_duplicate_interface_id_rejected(self):
        d = copy.deepcopy(BASE); d["interfaces"].append(copy.deepcopy(d["interfaces"][0]))
        with self.assertRaises(ValidationError): validate(d)

    def test_root_internal_transfer_double_count_blocked(self):
        d = copy.deepcopy(BASE); d["system_boundary"]["external_inflow_interface_ids"].append("source_abstraction")
        with self.assertRaises(ValidationError): validate(d)

    def test_dangling_endpoint_reference_rejected(self):
        d = copy.deepcopy(BASE); d["control_volumes"][0]["inflow_interface_ids"].append("ghost_edge")
        with self.assertRaises(ValidationError): validate(d)

    def test_local_nonclosure_blocks(self):
        d = copy.deepcopy(BASE); d["control_volumes"][0]["storage_observed_final_m3"] += 100
        with self.assertRaises(Blocked): validate(d)

    def test_system_storage_mismatch_blocks(self):
        d = copy.deepcopy(BASE); d["system_boundary"]["observed_final_storage_m3"] += 1
        with self.assertRaises(Blocked): validate(d)

    def test_unknown_authority_blocks(self):
        d = copy.deepcopy(BASE); d["allocation_and_environment"]["authority_evidence_state"] = "unknown"
        with self.assertRaises(Blocked): validate(d)

    def test_environmental_release_deficit_blocks(self):
        d = copy.deepcopy(BASE); d["interfaces"][11]["volume_m3"] = 34999
        d["allocation_and_environment"]["environmental_release_requirement_m3"] = 35000
        with self.assertRaises(Blocked): validate(d)

    def test_abstraction_over_limit_blocks(self):
        d = copy.deepcopy(BASE); d["interfaces"][2]["volume_m3"] = 21000
        d["allocation_and_environment"]["abstracted_volume_m3"] = 21000
        d["allocation_and_environment"]["authorised_volume_limit_m3"] = 20000
        with self.assertRaises(Blocked): validate(d)

    def test_distribution_gap_not_promoted_to_real_loss(self):
        d = copy.deepcopy(BASE); d["distribution_balance"]["real_losses_m3"] = 4000
        with self.assertRaises(Blocked): validate(d)

    def test_external_interface_omission_blocks(self):
        d = copy.deepcopy(BASE); d["system_boundary"]["external_outflow_interface_ids"].remove("reuse_export")
        with self.assertRaises(ValidationError): validate(d)

    def test_sub_tolerance_storage_perturbation_is_accepted(self):
        d = copy.deepcopy(BASE)
        d["control_volumes"][0]["storage_observed_final_m3"] += 0.0005
        result = validate(d)
        self.assertEqual(result["status"], "PASS_SYNTHETIC_COMPOSITION_ONLY")

    def test_just_over_tolerance_storage_perturbation_blocks(self):
        d = copy.deepcopy(BASE)
        d["control_volumes"][0]["storage_observed_final_m3"] += 0.01
        with self.assertRaises(Blocked): validate(d)

    def test_caller_cannot_inflate_tolerance_to_hide_error(self):
        d = copy.deepcopy(BASE)
        d["tolerances"]["absolute_m3"] = 1e9
        with self.assertRaises(Blocked): validate(d)

    def test_negative_volume_rejected(self):
        d = copy.deepcopy(BASE); d["interfaces"][0]["volume_m3"] = -1
        with self.assertRaises(ValidationError): validate(d)

    def test_external_endpoint_mismatch_rejected(self):
        d = copy.deepcopy(BASE); d["interfaces"][0]["from_cv"] = "source_river"
        with self.assertRaises(ValidationError): validate(d)

if __name__ == "__main__":
    unittest.main(verbosity=2)
