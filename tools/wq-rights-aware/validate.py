#!/usr/bin/env python3
"""Fail-closed validator for rights-aware water-quality snapshot manifests."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

CC_BY_4_0 = "https://creativecommons.org/licenses/by/4.0/"


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def validate_manifest(schema: dict[str, Any], manifest: dict[str, Any]) -> list[str]:
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(manifest),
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

    snapshot_ids = [item["snapshot_id"] for item in manifest["snapshots"]]
    if len(snapshot_ids) != len(set(snapshot_ids)):
        messages.append("$.snapshots: duplicate snapshot_id")

    for index, snapshot in enumerate(manifest["snapshots"]):
        rights = snapshot["rights"]
        prefix = f"$.snapshots[{index}]"
        if rights["classification"] != "OPEN_CC_BY_4_0":
            messages.append(
                f"{prefix}.rights.classification: {rights['classification']} "
                "is excluded from public CI"
            )
        if rights["scope"] not in {"artifact", "batch"}:
            messages.append(
                f"{prefix}.rights.scope: rights must cover the exact artifact or batch"
            )
        if rights["license_uri"] != CC_BY_4_0:
            messages.append(
                f"{prefix}.rights.license_uri: public CI requires explicit CC BY 4.0"
            )
        if not rights["evidence_uri"]:
            messages.append(f"{prefix}.rights.evidence_uri: direct evidence is required")
        required_uses = {"public_ci", "commercial_research"}
        if not required_uses.issubset(set(rights["intended_uses"])):
            messages.append(
                f"{prefix}.rights.intended_uses: must explicitly include "
                "public_ci and commercial_research"
            )
        if not snapshot["attribution_text"].strip():
            messages.append(f"{prefix}.attribution_text: attribution cannot be blank")

        receipt = snapshot.get("query_receipt")
        if receipt is not None:
            provider_total = sum(receipt["reported_provider_results"].values())
            if provider_total != receipt["reported_total_results"]:
                messages.append(
                    f"{prefix}.query_receipt: provider counts sum to {provider_total}, "
                    f"reported total is {receipt['reported_total_results']}"
                )
            if receipt["reported_total_results"] != snapshot["record_count"]:
                messages.append(
                    f"{prefix}.query_receipt: reported total does not match snapshot record_count"
                )

    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema",
        type=Path,
        default=root / "schemas/wq-rights-aware-snapshot-v0.1.schema.json",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=root / "benchmark/wq-rights-aware-snapshot-manifest-v0.1.json",
    )
    args = parser.parse_args()
    try:
        schema = load_json(args.schema)
        manifest = load_json(args.manifest)
        errors = validate_manifest(schema, manifest)
    except (OSError, ValueError) as exc:
        print(f"WQ-RDDB validation: ERROR: {exc}", file=sys.stderr)
        return 2

    if errors:
        print("WQ-RDDB validation: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    snapshots = manifest["snapshots"]
    print(
        "WQ-RDDB validation: PASS "
        f"({len(snapshots)} eligible snapshots; "
        f"{len(manifest['candidate_sources'])} source candidates; "
        "no raw source bytes are bundled by this manifest)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
