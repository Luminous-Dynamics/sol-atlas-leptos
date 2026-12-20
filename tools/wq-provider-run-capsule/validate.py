#!/usr/bin/env python3
"""Fail-closed consistency validator for provider-run benchmark capsule receipts."""
from __future__ import annotations

import argparse
import base64
import binascii
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

REQUIRED_OPERATIONS = {"read_provider_local_input", "execute_benchmark"}
AGGREGATE_EXPORTS = {"aggregate_metrics", "disposition_counts", "confusion_matrix", "semantic_commitment"}
SOFTWARE_EXPORTS = {"software_provenance"}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def parse_time(value: str) -> datetime:
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    return datetime.fromisoformat(normalized)


def validate_capsule(schema: dict[str, Any], capsule: dict[str, Any]) -> list[str]:
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(capsule),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )
    messages: list[str] = []
    for error in errors:
        location = "$"
        for part in error.absolute_path:
            location += f"[{part}]" if isinstance(part, int) else f".{part}"
        messages.append(f"{location}: {error.message}")
    if messages:
        return messages

    policy = capsule["policy"]
    execution = capsule["execution"]
    evaluator = capsule["evaluator"]
    benchmark = capsule["benchmark"]
    source = capsule["input"]
    output = capsule["output"]

    if policy["approval_status"] != "APPROVED":
        messages.append("$.policy.approval_status: export requires APPROVED authority receipt")
    if policy["rights_classification"] == "UNKNOWN":
        messages.append("$.policy.rights_classification: UNKNOWN is never export-eligible")
    if policy["resource_scope_type"] != "provider_snapshot":
        messages.append("$.policy.resource_scope_type: v0.1 must scope approval to an exact provider snapshot")
    if policy["resource_scope_subject_id"] != source["local_snapshot_id"]:
        messages.append("$.policy.resource_scope_subject_id: must match the exact provider-local snapshot")
    if policy["rights_classification"] == "LIMITED" and policy["authorized_purpose"] != "noncommercial_research":
        messages.append("$.policy.authorized_purpose: LIMITED data are restricted to noncommercial research in this contract")
    if policy["authorized_purpose"] != capsule["purpose"]:
        messages.append("$.policy.authorized_purpose: does not match capsule purpose")
    if execution["purpose"] != capsule["purpose"]:
        messages.append("$.execution.purpose: does not match capsule purpose")

    operations = set(policy["permitted_operations"])
    missing_operations = REQUIRED_OPERATIONS - operations
    if missing_operations:
        messages.append(
            "$.policy.permitted_operations: missing " + ", ".join(sorted(missing_operations))
        )
    exported_classes = set(output["exported_output_classes"])
    permitted_exports = set(policy["permitted_exports"])
    if not exported_classes.issubset(permitted_exports):
        denied = sorted(exported_classes - permitted_exports)
        messages.append("$.output.exported_output_classes: not authorized: " + ", ".join(denied))
    if exported_classes.intersection(AGGREGATE_EXPORTS) and "export_aggregate_report" not in operations:
        messages.append("$.policy.permitted_operations: aggregate export operation is not authorized")
    if exported_classes.intersection(SOFTWARE_EXPORTS) and "export_software_provenance" not in operations:
        messages.append("$.policy.permitted_operations: software provenance export is not authorized")

    if execution["benchmark_fixture_sha256"] != benchmark["fixture_sha256"]:
        messages.append("$.execution.benchmark_fixture_sha256: does not match frozen benchmark fixture")
    if execution["evaluator_build_sha256"] != evaluator["build_artifact_sha256"]:
        messages.append("$.execution.evaluator_build_sha256: does not match evaluator artifact")
    if execution["input_commitment"] != source["provider_local_commitment"]:
        messages.append("$.execution.input_commitment: does not match provider-local input commitment")
    if execution["policy_receipt_id"] != policy["receipt_id"]:
        messages.append("$.execution.policy_receipt_id: does not match authority receipt")
    
    started = parse_time(execution["started_at"])
    ended = parse_time(execution["ended_at"])
    valid_from = parse_time(policy["valid_from"])
    valid_until = parse_time(policy["valid_until"])
    if ended < started:
        messages.append("$.execution: ended_at precedes started_at")
    if valid_until <= valid_from:
        messages.append("$.policy: valid_until must be after valid_from")
    if started < valid_from or ended > valid_until:
        messages.append("$.execution: execution falls outside policy validity window")

    if execution["network_mode"] == "disabled" and execution["allowed_network_endpoints"]:
        messages.append("$.execution.allowed_network_endpoints: must be empty when network is disabled")
    if execution["network_mode"] == "allowlisted" and not execution["allowed_network_endpoints"]:
        messages.append("$.execution.allowed_network_endpoints: allowlisted network mode requires endpoints")

    if execution["exported_bytes"] > execution["max_output_bytes"]:
        messages.append("$.execution.exported_bytes: exceeds max_output_bytes")
    if output["suppression_threshold"] < 10:
        messages.append("$.output.suppression_threshold: must be at least 10")
    for index, cell in enumerate(output["cells"]):
        prefix = f"$.output.cells[{index}]"
        if cell["record_count"] < output["suppression_threshold"]:
            if not cell["suppressed"]:
                messages.append(prefix + ".suppressed: small cell must be suppressed")
            if cell["aggregate_value"] is not None:
                messages.append(prefix + ".aggregate_value: suppressed cell must not export a value")
        if cell["suppressed"] and cell["aggregate_value"] is not None:
            messages.append(prefix + ".aggregate_value: suppressed cell must not export a value")

    signature = policy["signature"]["value_base64"]
    try:
        decoded = base64.b64decode(signature, validate=True)
        if len(decoded) != 64:
            messages.append("$.policy.signature.value_base64: Ed25519 signature must decode to 64 bytes")
    except (binascii.Error, ValueError):
        messages.append("$.policy.signature.value_base64: must be valid base64")
    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, default=root / "schemas/wq-provider-run-capsule-v0.1.schema.json")
    parser.add_argument("--fixture", type=Path, default=root / "research/water-infrastructure/WQ_PROVIDER_RUN_CAPSULE_FIXTURE_V0_1.json")
    args = parser.parse_args()
    try:
        schema = load_json(args.schema)
        capsule = load_json(args.fixture)
        errors = validate_capsule(schema, capsule)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"WQ-CAPSULE validation: ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("WQ-CAPSULE validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "WQ-CAPSULE validation: PASS "
        "(synthetic policy/export consistency only; no signature or sandbox verification)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
