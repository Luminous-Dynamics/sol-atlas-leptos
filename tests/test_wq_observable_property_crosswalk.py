"""Adversarial tests for I-ADOPT observable-property crosswalk semantics."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-observable-property-crosswalk"))
from validate import validate_fixture  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-observable-property-crosswalk-v0.1.schema.json").read_text())
FIXTURE = json.loads((ROOT / "research/water-infrastructure/WQ_OBSERVABLE_PROPERTY_CROSSWALK_FIXTURE_V0_1.json").read_text())


class ObservablePropertyCrosswalkTests(unittest.TestCase):
    def test_frozen_eleven_case_corpus_passes(self) -> None:
        self.assertEqual(len(FIXTURE["mappings"]), 11)
        self.assertEqual(validate_fixture(SCHEMA, FIXTURE), [])

    def test_constraint_order_does_not_change_exact_component_signature(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "same-uri-version-is-exact")
        mapping["source"]["components"]["constraints"] = [
            "http://example.org/wq/constraint/a",
            "http://example.org/wq/constraint/b"
        ]
        mapping["target"]["components"]["constraints"] = [
            "http://example.org/wq/constraint/b",
            "http://example.org/wq/constraint/a"
        ]
        self.assertEqual(validate_fixture(SCHEMA, fixture), [])

    def test_same_uri_with_changed_component_signature_is_not_exact(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "same-uri-version-is-exact")
        mapping["target"]["components"]["matrix_uri"] = "http://example.org/wq/vocab/matrix/Sediment"
        self.assertTrue(any("identical component signatures" in e for e in validate_fixture(SCHEMA, fixture)))

    def test_different_uri_cannot_be_declared_exact_even_if_label_is_same(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "same-label-different-meaning")
        mapping["declared_relation"] = "EXACT"
        mapping["query_alignment_eligible"] = True
        errors = validate_fixture(SCHEMA, fixture)
        self.assertTrue(any("EXACT requires identical concept URIs" in e for e in errors))

    def test_unreviewed_cross_vocabulary_mapping_cannot_be_equivalent(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "unreviewed-cross-vocabulary-map-stays-unresolved")
        mapping["declared_relation"] = "EQUIVALENT"
        mapping["query_alignment_eligible"] = True
        errors = validate_fixture(SCHEMA, fixture)
        self.assertTrue(any("EQUIVALENT requires an approved" in e for e in errors))

    def test_reviewed_equivalence_cannot_override_component_mismatch(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "cross-vocabulary-reviewed-equivalence")
        mapping["target"]["components"]["matrix_uri"] = "http://example.org/wq/vocab/matrix/Groundwater"
        errors = validate_fixture(SCHEMA, fixture)
        self.assertTrue(any("EQUIVALENT requires identical decomposed" in error for error in errors))

    def test_equivalence_downgraded_rule_does_not_remain_query_eligible(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "cross-vocabulary-reviewed-equivalence")
        mapping["rule"]["review_status"] = "PROPOSED"
        errors = validate_fixture(SCHEMA, fixture)
        self.assertTrue(any("EQUIVALENT requires an approved" in e for e in errors))

    def test_directional_or_related_relations_cannot_enable_query_alignment(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "broader-nitrogen-species-concept")
        mapping["query_alignment_eligible"] = True
        errors = validate_fixture(SCHEMA, fixture)
        self.assertTrue(any("must be False" in e for e in errors))

    def test_unit_and_method_gates_remain_separate_from_variable_alignment(self) -> None:
        mapping = next(x for x in FIXTURE["mappings"] if x["case_id"] == "unit-and-method-remain-independent")
        self.assertEqual(mapping["declared_relation"], "EXACT")
        self.assertEqual(mapping["measurement_context_comparison"], "METHOD_REVIEW_REQUIRED")
        self.assertTrue(mapping["query_alignment_eligible"])

    def test_label_changes_do_not_change_identifier_based_semantics(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "same-uri-version-is-exact")
        mapping["source"]["label"] = "Completely different display text"
        mapping["target"]["label"] = "Another display string"
        self.assertEqual(validate_fixture(SCHEMA, fixture), [])

    def test_not_equivalent_requires_component_incompatibility_receipt(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        mapping = next(x for x in fixture["mappings"] if x["case_id"] == "nitrate-is-not-total-nitrogen")
        mapping["incompatibility_reasons"] = []
        self.assertTrue(any("incompatibility_reasons" in e for e in validate_fixture(SCHEMA, fixture)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
