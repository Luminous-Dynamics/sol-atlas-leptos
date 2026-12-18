"""Adversarial tests for independent accessibility universe manifests."""
import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accessibility_manifest import ManifestAuditError, audit_input_manifest  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "scripts/tests/fixtures/accessibility-equity.synthetic.csv"
MANIFEST = ROOT / "docs/research/africa-2050/examples/accessibility-equity.synthetic.manifest.json"


class AccessibilityManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.csv_path = self.root / "matrix.csv"
        self.manifest_path = self.root / "manifest.json"
        self.csv_text = FIXTURE.read_text(encoding="utf-8")
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self._write()

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, *, text=None, manifest=None):
        payload = self.csv_text if text is None else text
        document = copy.deepcopy(self.manifest if manifest is None else manifest)
        document["input_csv_sha256"] = hashlib.sha256(payload.encode()).hexdigest()
        self.csv_path.write_text(payload, encoding="utf-8")
        self.manifest_path.write_text(json.dumps(document), encoding="utf-8")
        return document

    def test_complete_manifest_matches_exact_matrix(self):
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertEqual(result["expected_pair_count"], 4)
        self.assertEqual(result["actual_pair_count"], 4)
        self.assertEqual(result["cohorts"][0]["common_known_population_opportunity_mass_share"], 1.0)
        self.assertEqual(result["overall_decision_status"], "awaiting_independent_review")

    def test_independent_review_is_required_after_coverage_pass(self):
        document = self._write()
        document["independent_review"] = {"status": "reviewed", "reviewer": "independent-test-reviewer",
                                          "reviewed_at": "2026-12-18T10:00:00+02:00", "evidence_uri": "https://example.invalid/review-receipt"}
        self._write(manifest=document)
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertEqual(result["overall_decision_status"], "eligible_for_independent_decision_review")

    def test_exact_input_digest_mismatch_rejected(self):
        self._write()
        self.csv_path.write_text(self.csv_text + "\n", encoding="utf-8")
        with self.assertRaises(ManifestAuditError):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_entire_origin_omission_detected(self):
        lines = self.csv_text.strip().splitlines()
        text = "\n".join([lines[0], lines[1], lines[2]]) + "\n"
        self._write(text=text)
        with self.assertRaisesRegex(ManifestAuditError, "missing"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_single_missing_origin_opportunity_pair_detected(self):
        lines = self.csv_text.strip().splitlines()
        text = "\n".join([lines[0], lines[1], lines[2], lines[3]]) + "\n"
        self._write(text=text)
        with self.assertRaisesRegex(ManifestAuditError, "missing"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_unexpected_origin_rejected(self):
        row = "O3,10,remote,J1,jobs,500,transit,am_peak,reachable,12,20,reachable,14,22"
        self._write(text=self.csv_text + row + "\n")
        with self.assertRaisesRegex(ManifestAuditError, "not declared"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_population_mismatch_rejected(self):
        text = self.csv_text.replace("O1,1000,low_income", "O1,999,low_income", 1)
        self._write(text=text)
        with self.assertRaisesRegex(ManifestAuditError, "population does not match"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_opportunity_weight_mismatch_rejected(self):
        text = self.csv_text.replace("J1,jobs,500", "J1,jobs,501", 1)
        self._write(text=text)
        with self.assertRaisesRegex(ManifestAuditError, "opportunity_weight does not match"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_unknown_mass_blocks_comparison(self):
        text = self.csv_text.replace("reachable,20,35,reachable,45,55", "unknown,,,unknown,,,", 1)
        self._write(text=text)
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertEqual(result["overall_decision_status"], "insufficient_evidence")
        self.assertFalse(result["cohorts"][0]["coverage_gate_passed"])

    def test_group_specific_coverage_cannot_be_hidden_by_other_group(self):
        text = self.csv_text.replace("reachable,20,35,reachable,45,55", "unknown,,,unknown,,,", 1)
        self._write(text=text)
        document = json.loads(self.manifest_path.read_text())
        document["minimum_common_known_population_opportunity_mass_share"] = 0.3
        self._write(text=text, manifest=document)
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertFalse(result["cohorts"][0]["coverage_gate_passed"])
        low_income = next(g for g in result["cohorts"][0]["equity_group_coverage"] if g["equity_group"] == "low_income")
        self.assertFalse(low_income["meets_minimum_coverage"])

    def test_undeclared_opportunity_rejected(self):
        text = self.csv_text.replace("J1,jobs,500", "J9,jobs,500", 1)
        self._write(text=text)
        with self.assertRaisesRegex(ManifestAuditError, "not declared"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_rejected_manifest_never_passes(self):
        document = self._write()
        document["independent_review"] = {"status": "rejected", "reviewer": "independent-test-reviewer",
                                          "reviewed_at": "2026-12-18T10:00:00+02:00", "evidence_uri": "https://example.invalid/rejection-receipt"}
        self._write(manifest=document)
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertEqual(result["overall_decision_status"], "manifest_rejected")

    def test_reviewed_manifest_requires_reviewer_evidence(self):
        document = self._write()
        document["independent_review"] = {"status": "reviewed"}
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "reviewer"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_source_publication_cannot_follow_retrieval(self):
        document = self._write()
        document["provenance"]["population"]["publication_date"] = "2026-12-19"
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "cannot be after retrieved_at"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_all_declared_opportunities_must_belong_to_a_cohort(self):
        document = self._write()
        document["cohorts"][0]["opportunity_ids"] = ["J1"]
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "every declared opportunity"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_review_status_cannot_be_omitted(self):
        document = self._write()
        document["independent_review"] = {}
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "status is required"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_unknown_publication_date_is_supported(self):
        document = self._write()
        document["provenance"]["population"]["publication_date"] = None
        self._write(manifest=document)
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertIsNone(result["source_snapshots"]["population"]["publication_date"])

    def test_transit_requires_network_and_schedule_snapshots(self):
        document = self._write()
        document["routing_inputs"] = [item for item in document["routing_inputs"] if item["role"] != "transit_schedule"]
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "transit_schedule"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_route_graph_digest_is_required(self):
        document = self._write()
        document["routing"]["candidate"].pop("graph_snapshot_sha256")
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "graph_snapshot_sha256"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_duplicate_routing_input_id_rejected(self):
        document = self._write()
        document["routing_inputs"].append(copy.deepcopy(document["routing_inputs"][0]))
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "duplicate routing input_id"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_routing_input_used_by_must_be_declared(self):
        document = self._write()
        document["routing_inputs"][0]["used_by"] = ["candidate", "unknown"]
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "used_by"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_rejected_review_dominates_coverage_warning(self):
        matrix = self.csv_text.replace("reachable,20,35,reachable,45,55", "unknown,,,unknown,,,", 1)
        document = self._write(text=matrix)
        document["independent_review"] = {"status": "rejected", "reviewer": "independent-reviewer",
                                          "reviewed_at": "2026-12-18T11:00:00+02:00",
                                          "evidence_uri": "https://example.invalid/rejection"}
        self._write(text=matrix, manifest=document)
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertEqual(result["overall_decision_status"], "manifest_rejected")

    def test_schema_example_is_valid(self):
        from jsonschema import Draft202012Validator, FormatChecker
        schema_path = ROOT / "docs/research/africa-2050/accessibility-cohort-manifest-0.2.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(self.manifest))
        self.assertEqual(errors, [])

    def test_schema_requires_routing_inputs(self):
        from jsonschema import Draft202012Validator, FormatChecker
        schema_path = ROOT / "docs/research/africa-2050/accessibility-cohort-manifest-0.2.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        document = self._write()
        document.pop("routing_inputs")
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(document))
        self.assertTrue(errors)

    def test_duplicate_cohort_rejected(self):
        document = copy.deepcopy(self.manifest)
        document["cohorts"].append(copy.deepcopy(document["cohorts"][0]))
        self._write(manifest=document)
        with self.assertRaisesRegex(ManifestAuditError, "duplicate cohort"):
            audit_input_manifest(self.csv_path, self.manifest_path)

    def test_explicit_not_reviewed_never_passes_decision_gate(self):
        self._write()
        result = audit_input_manifest(self.csv_path, self.manifest_path)
        self.assertNotEqual(result["overall_decision_status"], "eligible_for_independent_decision_review")


if __name__ == "__main__":
    unittest.main()
