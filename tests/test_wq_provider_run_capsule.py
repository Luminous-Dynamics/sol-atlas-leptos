"""Adversarial tests for provider-run benchmark capsule policy."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/wq-provider-run-capsule"))
from validate import validate_capsule  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/wq-provider-run-capsule-v0.1.schema.json").read_text())
CAPSULE = json.loads((ROOT / "research/water-infrastructure/WQ_PROVIDER_RUN_CAPSULE_FIXTURE_V0_1.json").read_text())


class ProviderRunCapsuleTests(unittest.TestCase):
    def test_frozen_limited_local_run_is_valid(self) -> None:
        self.assertEqual(validate_capsule(SCHEMA, CAPSULE), [])

    def test_policy_must_bind_exact_provider_local_snapshot(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["policy"]["resource_scope_subject_id"] = "different-snapshot"
        self.assertTrue(any("must match the exact provider-local snapshot" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_limited_rights_cannot_authorize_commercial_research(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["purpose"] = "commercial_research"
        capsule["execution"]["purpose"] = "commercial_research"
        capsule["policy"]["authorized_purpose"] = "commercial_research"
        self.assertTrue(any("LIMITED data are restricted to noncommercial research" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_signature_envelope_must_have_ed25519_signature_length(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["policy"]["signature"]["value_base64"] = "A" * 88
        self.assertTrue(any("must decode to 64 bytes" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_policy_purpose_downgrade_blocks_export(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["purpose"] = "commercial_research"
        errors = validate_capsule(SCHEMA, capsule)
        self.assertTrue(any("authorized_purpose" in error for error in errors))
        self.assertTrue(any("execution.purpose" in error for error in errors))

    def test_expired_policy_blocks_run(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["policy"]["valid_until"] = "2026-12-20T09:00:00Z"
        self.assertTrue(any("outside policy validity window" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_revoked_policy_blocks_export(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["policy"]["approval_status"] = "REVOKED"
        self.assertTrue(any("APPROVED" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_unknown_rights_never_authorize_export(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["policy"]["rights_classification"] = "UNKNOWN"
        self.assertTrue(any("UNKNOWN is never" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_unpermitted_output_class_is_blocked(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["output"]["exported_output_classes"].append("confusion_matrix")
        self.assertTrue(any("not authorized" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_benchmark_evaluator_and_input_receipts_must_match(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["execution"]["evaluator_build_sha256"] = "f" * 64
        capsule["execution"]["input_commitment"] = "e" * 64
        capsule["execution"]["benchmark_fixture_sha256"] = "d" * 64
        errors = validate_capsule(SCHEMA, capsule)
        self.assertTrue(any("evaluator artifact" in error for error in errors))
        self.assertTrue(any("input commitment" in error for error in errors))
        self.assertTrue(any("benchmark fixture" in error for error in errors))

    def test_disabled_network_requires_empty_allowlist(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["execution"]["allowed_network_endpoints"] = ["https://provider.example/api"]
        self.assertTrue(any("must be empty" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_read_only_and_host_access_constraints_are_schema_enforced(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["execution"]["input_mount_read_only"] = False
        capsule["execution"]["host_filesystem_access"] = True
        errors = validate_capsule(SCHEMA, capsule)
        self.assertTrue(any("input_mount_read_only" in error for error in errors))
        self.assertTrue(any("host_filesystem_access" in error for error in errors))

    def test_small_cell_must_be_suppressed(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["output"]["cells"][2]["suppressed"] = False
        self.assertTrue(any("small cell must be suppressed" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_suppressed_cell_cannot_export_aggregate_value(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["output"]["cells"][2]["aggregate_value"] = 0.5
        self.assertTrue(any("suppressed cell must not export" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_exported_bytes_must_stay_within_quota(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["execution"]["exported_bytes"] = capsule["execution"]["max_output_bytes"] + 1
        self.assertTrue(any("exceeds max_output_bytes" in error for error in validate_capsule(SCHEMA, capsule)))

    def test_row_level_and_raw_identifier_export_are_schema_forbidden(self) -> None:
        capsule = copy.deepcopy(CAPSULE)
        capsule["output"]["raw_identifiers_exported"] = True
        self.assertTrue(validate_capsule(SCHEMA, capsule))


if __name__ == "__main__":
    unittest.main(verbosity=2)
