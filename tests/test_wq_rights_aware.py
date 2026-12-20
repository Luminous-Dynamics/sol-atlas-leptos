"""Adversarial tests for rights-aware water-quality snapshot eligibility."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-rights-aware"))
from validate import validate_manifest  # noqa: E402
from capture import build_snapshot  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-rights-aware-snapshot-v0.1.schema.json").read_text())
MANIFEST = json.loads((ROOT / "benchmark/wq-rights-aware-snapshot-manifest-v0.1.json").read_text())

VALID_SNAPSHOT = {
    "snapshot_id": "gfqa-v3-open-slice-001",
    "provider": "UNEP GEMS/Water Data Centre",
    "source_system": "GEMStat GFQA",
    "artifact_uri": "https://zenodo.org/records/18459694",
    "dataset_doi": "10.5281/zenodo.18459694",
    "version": "v3",
    "artifact_filename": "GFQA_v3.zip",
    "retrieved_at": "2026-12-20T00:00:00Z",
    "query_or_export_parameters": {"slice": "phase-1-placeholder-not-captured"},
    "record_count": 0,
    "artifact_size_bytes": 7,
    "sha256": "a" * 64,
    "media_type": "application/zip",
    "profile_name": "GEMStat GFQA",
    "profile_version": "v3",
    "rights": {
        "classification": "OPEN_CC_BY_4_0",
        "scope": "artifact",
        "license_uri": "https://creativecommons.org/licenses/by/4.0/",
        "evidence_uri": "https://gemstat.org/update-gfqa/",
        "intended_uses": ["public_ci", "commercial_research"]
    },
    "attribution_text": "Heinle, M., Lisniak, D., and Saile, P. (2026), UNEP GEMS/Water Global Freshwater Quality Archive, v3."
}


class RightsAwareSnapshotTests(unittest.TestCase):
    def test_query_receipt_provider_counts_reconcile_to_snapshot(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        snapshot = copy.deepcopy(VALID_SNAPSHOT)
        snapshot["record_count"] = 10
        snapshot["query_receipt"] = {
            "request_id": "wqp-request-123",
            "receipt_uri": "https://waterqualitydata.us/status/wqp-request-123",
            "captured_at": "2026-12-20T00:05:00Z",
            "reported_total_results": 10,
            "reported_provider_results": {"NWIS": 4, "WQX": 6}
        }
        manifest["snapshots"] = [snapshot]
        self.assertEqual(validate_manifest(SCHEMA, manifest), [])

    def test_query_receipt_count_mismatch_is_rejected(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        snapshot = copy.deepcopy(VALID_SNAPSHOT)
        snapshot["record_count"] = 10
        snapshot["query_receipt"] = {
            "request_id": "wqp-request-456",
            "receipt_uri": "https://waterqualitydata.us/status/wqp-request-456",
            "captured_at": "2026-12-20T00:05:00Z",
            "reported_total_results": 10,
            "reported_provider_results": {"NWIS": 4, "WQX": 5}
        }
        manifest["snapshots"] = [snapshot]
        errors = validate_manifest(SCHEMA, manifest)
        self.assertTrue(any("provider counts sum to 9" in error for error in errors))

    def test_capture_utility_hashes_exact_local_artifact_bytes(self) -> None:
        import hashlib
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            artifact = Path(temp_dir) / "payload.bin"
            payload = b"water-quality-evidence"
            artifact.write_bytes(payload)
            metadata = copy.deepcopy(VALID_SNAPSHOT)
            metadata.pop("sha256")
            metadata.pop("artifact_size_bytes")
            result = build_snapshot(metadata, artifact)
            self.assertEqual(result["sha256"], hashlib.sha256(payload).hexdigest())
            self.assertEqual(result["artifact_size_bytes"], len(payload))

    def test_capture_utility_does_not_accept_operator_supplied_digest(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            artifact = Path(temp_dir) / "payload.bin"
            artifact.write_bytes(b"abc")
            metadata = copy.deepcopy(VALID_SNAPSHOT)
            with self.assertRaises(ValueError):
                build_snapshot(metadata, artifact)

    def test_empty_manifest_is_valid_scaffold_not_a_field_data_claim(self) -> None:
        self.assertEqual(validate_manifest(SCHEMA, MANIFEST), [])
        self.assertEqual(MANIFEST["snapshots"], [])

    def test_explicit_open_artifact_with_direct_evidence_is_eligible(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        manifest["snapshots"] = [copy.deepcopy(VALID_SNAPSHOT)]
        self.assertEqual(validate_manifest(SCHEMA, manifest), [])

    def test_limited_noncommercial_snapshot_is_excluded_from_public_ci(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        snapshot = copy.deepcopy(VALID_SNAPSHOT)
        snapshot["rights"]["classification"] = "LIMITED_CC_BY_NC_4_0"
        snapshot["rights"]["license_uri"] = "https://creativecommons.org/licenses/by-nc/4.0/"
        snapshot["rights"]["intended_uses"] = ["noncommercial_research"]
        manifest["snapshots"] = [snapshot]
        errors = validate_manifest(SCHEMA, manifest)
        self.assertTrue(any("excluded from public CI" in error for error in errors))

    def test_restricted_and_unknown_snapshots_are_never_public_ci_eligible(self) -> None:
        for classification in ("RESTRICTED", "UNKNOWN"):
            with self.subTest(classification=classification):
                manifest = copy.deepcopy(MANIFEST)
                snapshot = copy.deepcopy(VALID_SNAPSHOT)
                snapshot["rights"]["classification"] = classification
                manifest["snapshots"] = [snapshot]
                errors = validate_manifest(SCHEMA, manifest)
                self.assertTrue(any("excluded from public CI" in error for error in errors))

    def test_provider_level_rights_do_not_establish_artifact_permission(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        snapshot = copy.deepcopy(VALID_SNAPSHOT)
        snapshot["rights"]["scope"] = "provider"
        manifest["snapshots"] = [snapshot]
        errors = validate_manifest(SCHEMA, manifest)
        self.assertTrue(any("exact artifact or batch" in error for error in errors))

    def test_missing_rights_evidence_is_blocked(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        snapshot = copy.deepcopy(VALID_SNAPSHOT)
        snapshot["rights"]["evidence_uri"] = None
        manifest["snapshots"] = [snapshot]
        errors = validate_manifest(SCHEMA, manifest)
        self.assertTrue(any("direct evidence is required" in error for error in errors))

    def test_public_download_url_does_not_replace_license_or_attribution(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        snapshot = copy.deepcopy(VALID_SNAPSHOT)
        snapshot["rights"]["license_uri"] = None
        snapshot["attribution_text"] = " "
        manifest["snapshots"] = [snapshot]
        errors = validate_manifest(SCHEMA, manifest)
        self.assertTrue(any("explicit CC BY 4.0" in error for error in errors))
        self.assertTrue(any("attribution cannot be blank" in error for error in errors))

    def test_duplicate_snapshot_identifiers_are_rejected(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        manifest["snapshots"] = [
            copy.deepcopy(VALID_SNAPSHOT),
            copy.deepcopy(VALID_SNAPSHOT)
        ]
        errors = validate_manifest(SCHEMA, manifest)
        self.assertTrue(any("duplicate snapshot_id" in error for error in errors))

    def test_malformed_sha256_is_rejected_by_schema(self) -> None:
        manifest = copy.deepcopy(MANIFEST)
        snapshot = copy.deepcopy(VALID_SNAPSHOT)
        snapshot["sha256"] = "not-a-digest"
        manifest["snapshots"] = [snapshot]
        self.assertTrue(validate_manifest(SCHEMA, manifest))


if __name__ == "__main__":
    unittest.main(verbosity=2)
