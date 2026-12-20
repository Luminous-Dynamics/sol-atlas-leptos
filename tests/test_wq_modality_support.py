"""Adversarial tests for modality, support and evidence-claim promotion."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-modality-support"))
from validate import evaluate_case, validate_fixture  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-modality-support-v0.1.schema.json").read_text())
FIXTURE = json.loads((ROOT / "research/water-infrastructure/WQ_MODALITY_SUPPORT_FIXTURE_V0_1.json").read_text())


class ModalitySupportTests(unittest.TestCase):
    def case(self, case_id: str) -> dict:
        return next(item for item in FIXTURE["cases"] if item["case_id"] == case_id)

    def test_frozen_seventeen_case_corpus_passes(self) -> None:
        self.assertEqual(len(FIXTURE["cases"]), 17)
        self.assertEqual(validate_fixture(SCHEMA, FIXTURE), [])

    def test_model_output_never_becomes_direct_observation(self) -> None:
        result = evaluate_case(self.case("model-output-promoted-to-direct-observation"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("model_output_promoted_to_direct_observation", result["reason_codes"])

    def test_remote_proxy_is_not_a_laboratory_result(self) -> None:
        result = evaluate_case(self.case("satellite-chlorophyll-proxy-promoted-to-lab-result"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("remote_product_promoted_to_direct_observation", result["reason_codes"])

    def test_area_pixel_cannot_become_station_point_without_receipt(self) -> None:
        result = evaluate_case(self.case("pixel-footprint-silently-collapsed-to-station-point"))
        self.assertIn("support_mismatch_without_transform_receipt", result["reason_codes"])

    def test_explicit_support_transform_needs_uncertainty_propagation(self) -> None:
        case = copy.deepcopy(self.case("explicit-support-transformation-with-uncertainty-receipt"))
        case["support"]["transformation"]["uncertainty_propagated"] = False
        result = evaluate_case(case)
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("support_mismatch_without_transform_receipt", result["reason_codes"])

    def test_model_assimilation_must_not_overlap_holdout(self) -> None:
        result = evaluate_case(self.case("assimilation-partition-leaks-into-heldout-evaluation"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("evaluation_partition_leakage", result["reason_codes"])

    def test_remote_quality_flags_cannot_be_discarded(self) -> None:
        result = evaluate_case(self.case("remote-quality-flags-were-discarded"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("remote_quality_flags_discarded", result["reason_codes"])

    def test_genus_does_not_promote_to_species(self) -> None:
        result = evaluate_case(self.case("genus-level-evidence-promoted-to-species"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("taxonomic_resolution_promoted", result["reason_codes"])

    def test_edna_detection_is_not_abundance_without_quantitative_method(self) -> None:
        result = evaluate_case(self.case("edna-detection-promoted-to-abundance-without-quantitation"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("edna_abundance_not_validated", result["reason_codes"])

    def test_ecological_index_is_not_a_constituent_result(self) -> None:
        result = evaluate_case(self.case("ecological-index-confused-with-single-chemical-result"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("ecological_index_not_constituent_measurement", result["reason_codes"])

    def test_unknown_support_remains_investigate(self) -> None:
        result = evaluate_case(self.case("unknown-spatial-and-temporal-support-remains-investigate"))
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("support_unknown", result["reason_codes"])

    def test_missing_model_provenance_cannot_be_preserved(self) -> None:
        case = copy.deepcopy(self.case("validated-model-grid-output-remains-modelled"))
        case["provenance"]["forcings_sha256"] = None
        result = evaluate_case(case)
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("model_provenance_incomplete", result["reason_codes"])

    def test_missing_remote_processing_provenance_cannot_be_preserved(self) -> None:
        case = copy.deepcopy(self.case("remote-pixel-derived-product-remains-remote-derived"))
        case["provenance"]["configuration_sha256"] = None
        result = evaluate_case(case)
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("remote_provenance_incomplete", result["reason_codes"])

    def test_adding_a_leakage_partition_never_improves_a_model_disposition(self) -> None:
        case = copy.deepcopy(self.case("validated-model-grid-output-remains-modelled"))
        baseline = evaluate_case(case)
        case["provenance"]["assimilation_partition_ids"].append("holdout-01")
        mutated = evaluate_case(case)
        rank = {"PRESERVE": 0, "INVESTIGATE": 1, "REJECT": 2}
        self.assertGreaterEqual(rank[mutated["status"]], rank[baseline["status"]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
