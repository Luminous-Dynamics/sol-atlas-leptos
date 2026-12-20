"""Adversarial tests for provider-scoped water-quality sample lineage."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-sample-lineage"))
from validate import evaluate_case, validate_fixture  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-sample-lineage-v0.1.schema.json").read_text())
FIXTURE = json.loads((ROOT / "research/water-infrastructure/WQ_SAMPLE_LINEAGE_FIXTURE_V0_1.json").read_text())


class SampleLineageTests(unittest.TestCase):
    def case(self, case_id: str) -> dict:
        return next(x for x in FIXTURE["cases"] if x["case_id"] == case_id)

    def test_frozen_thirteen_case_corpus_passes(self) -> None:
        self.assertEqual(len(FIXTURE["cases"]), 14)
        self.assertEqual(validate_fixture(SCHEMA, FIXTURE), [])

    def test_transfer_and_receipt_change_custody_not_sample_identity(self) -> None:
        case = self.case("transfer-and-lab-receipt-preserve-one-physical-sample")
        result = evaluate_case(case)
        self.assertEqual(result["status"], "PRESERVE")
        transfer = next(event for event in case["events"] if event["event_type"] == "TRANSFERRED")
        receipt = next(event for event in case["events"] if event["event_type"] == "RECEIVED")
        self.assertEqual(transfer["source_entity_ids"], transfer["target_entity_ids"])
        self.assertEqual(receipt["source_entity_ids"], receipt["target_entity_ids"])

    def test_result_link_to_different_existing_sample_is_rejected(self) -> None:
        case = copy.deepcopy(self.case("lab-accession-is-not-field-sample-identity"))
        case["entities"].append({
            "entity_id": "wrong-sample",
            "entity_type": "sample",
            "provider_namespace": "provider-A",
            "external_id": "different-physical-specimen"
        })
        case["result_links"][0]["sample_entity_id"] = "wrong-sample"
        result = evaluate_case(case)
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("result_sample_lineage_mismatch", result["reason_codes"])

    def test_provider_namespaces_prevent_false_local_id_collision(self) -> None:
        result = evaluate_case(self.case("provider-local-id-collision-is-namespaced"))
        self.assertEqual(result["status"], "PRESERVE")

    def test_duplicate_id_within_same_provider_is_rejected(self) -> None:
        result = evaluate_case(self.case("same-provider-duplicate-sample-id-is-rejected"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("entity_identity_collision", result["reason_codes"])

    def test_split_aliquots_keep_sibling_identity_and_parent(self) -> None:
        result = evaluate_case(self.case("split-parent-produces-distinct-sibling-aliquots"))
        self.assertEqual(result["status"], "PRESERVE")

    def test_composite_must_retain_every_parent(self) -> None:
        case = copy.deepcopy(self.case("composite-retains-all-parent-specimens"))
        case["events"][0]["source_entity_ids"].pop()
        result = evaluate_case(case)
        self.assertIn("event_cardinality_or_type_invalid", result["reason_codes"])

    def test_result_cannot_point_to_a_monitoring_station(self) -> None:
        result = evaluate_case(self.case("result-cannot-link-to-monitoring-station"))
        self.assertIn("result_link_not_physical_sample", result["reason_codes"])

    def test_missing_custody_events_are_investigate_not_preserve(self) -> None:
        result = evaluate_case(self.case("required-transfer-and-receipt-events-missing"))
        self.assertEqual(result["status"], "INVESTIGATE")
        self.assertIn("required_custody_event_missing", result["reason_codes"])

    def test_cyclic_lineage_is_rejected(self) -> None:
        result = evaluate_case(self.case("impossible-cyclic-sample-lineage-is-rejected"))
        self.assertEqual(result["status"], "REJECT")
        self.assertIn("lineage_cycle", result["reason_codes"])

    def test_assumed_timezone_is_rejected(self) -> None:
        result = evaluate_case(self.case("assumed-timezone-on-sampling-event-is-rejected"))
        self.assertIn("timezone_assumed_without_evidence", result["reason_codes"])
        self.assertEqual(result["status"], "REJECT")

    def test_missing_timezone_is_investigate(self) -> None:
        result = evaluate_case(self.case("missing-event-timezone-evidence-remains-investigate"))
        self.assertIn("timezone_evidence_missing", result["reason_codes"])
        self.assertEqual(result["status"], "INVESTIGATE")

    def test_event_chronology_inversion_is_rejected(self) -> None:
        result = evaluate_case(self.case("event-chronology-inversion-is-rejected"))
        self.assertIn("event_order_inversion", result["reason_codes"])
        self.assertEqual(result["status"], "REJECT")

    def test_result_link_to_wrong_physical_sample_is_rejected(self) -> None:
        case = copy.deepcopy(self.case("lab-accession-is-not-field-sample-identity"))
        case["result_links"][0]["sample_entity_id"] = "nonexistent"
        result = evaluate_case(case)
        self.assertIn("lineage_entity_reference_missing", result["reason_codes"])

    def test_multiple_analyses_remain_distinct(self) -> None:
        result = evaluate_case(self.case("multiple-analyses-remain-distinct-per-procedure"))
        self.assertEqual(result["status"], "PRESERVE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
