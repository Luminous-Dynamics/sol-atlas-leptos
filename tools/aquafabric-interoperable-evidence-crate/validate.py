#!/usr/bin/env python3
"""Validate Sol-Atlas interoperable evidence crate structure and domain invariants."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

RO_CRATE_CONTEXT = "https://w3id.org/ro/crate/1.3/context"
REQUIRED_CONTEXTS = {
    "http://www.w3.org/ns/prov#",
    "http://www.w3.org/ns/odrl/2/",
    "http://www.w3.org/ns/sosa/",
    "https://w3id.org/sol-atlas/evidence#",
}


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def _node_index(graph: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {node["@id"]: node for node in graph}


def _ids(value: Any) -> set[str]:
    if isinstance(value, dict):
        result: set[str] = set()
        identifier = value.get("@id")
        if isinstance(identifier, str):
            result.add(identifier)
        for key, nested in value.items():
            if key != "@id":
                result.update(_ids(nested))
        return result
    if isinstance(value, list):
        result: set[str] = set()
        for nested in value:
            result.update(_ids(nested))
        return result
    return set()


def validate_crate(schema: dict[str, Any], crate: dict[str, Any]) -> list[str]:
    errors = sorted(
        Draft202012Validator(schema).iter_errors(crate),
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

    contexts = crate["@context"]
    context_strings = {item for item in contexts if isinstance(item, str)}
    context_terms: dict[str, Any] = {}
    for context_item in contexts:
        if isinstance(context_item, dict):
            context_terms.update(context_item)
    declared_context_uris = {
        value for value in context_terms.values() if isinstance(value, str)
    }
    missing_contexts = REQUIRED_CONTEXTS - declared_context_uris
    if missing_contexts:
        messages.append("$.@context: missing standard prefix mappings " + ", ".join(sorted(missing_contexts)))
    if RO_CRATE_CONTEXT not in context_strings:
        messages.append("$.@context: RO-Crate 1.3 context is required")

    graph = crate["@graph"]
    graph_ids = [node["@id"] for node in graph]
    if len(graph_ids) != len(set(graph_ids)):
        messages.append("$.@graph: duplicate @id values")
    index = _node_index(graph)
    prefixes = set(context_terms)
    for node in graph:
        for target in _ids(node):
            if target.startswith("#") or target in {"./"}:
                continue
            compact_prefix = target.split(":", 1)[0] if ":" in target else None
            if "://" in target or compact_prefix in prefixes:
                continue
            if target not in index:
                messages.append(f"$.@graph[{node['@id']}]: unresolved local reference {target}")

    root = index.get("./")
    descriptor = index.get("ro-crate-metadata.json")
    if root is None or "Dataset" not in root.get("@type", []):
        messages.append("$.@graph: ./ must be the RO-Crate root Dataset")
    if descriptor is None or "CreativeWork" not in descriptor.get("@type", []):
        messages.append("$.@graph: ro-crate-metadata.json descriptor is required")
    elif descriptor.get("about", {}).get("@id") != "./":
        messages.append("$.@graph[ro-crate-metadata.json]: about must reference ./")
    elif descriptor.get("conformsTo", {}).get("@id") != "https://w3id.org/ro/crate/1.3":
        messages.append("$.@graph[ro-crate-metadata.json]: must declare RO-Crate 1.3 conformance")

    source = index.get("source/snapshot.json")
    rights = index.get("#rights-policy")
    activity = index.get("#ingest-activity")
    observation = index.get("#normalized-observation")
    sample = index.get("#sample-1")
    evidence = index.get("#evidence-bundle")
    attestation = index.get("#build-attestation")

    if source is None or "prov:Entity" not in source.get("@type", []):
        messages.append("$.@graph: source/snapshot.json must be a prov:Entity")
    if source is not None and source.get("sol:synthetic") is not True:
        messages.append("$.@graph[source/snapshot.json]: fixture source must remain explicitly synthetic")

    if rights is None or "odrl:Policy" not in rights.get("@type", []):
        messages.append("$.@graph: ODRL Policy node is required")
    else:
        permissions = rights.get("odrl:permission", [])
        prohibitions = rights.get("odrl:prohibition", [])
        if not any(
            permission.get("odrl:target", {}).get("@id") == "source/snapshot.json"
            and permission.get("odrl:assignee", {}).get("@id") == "#sol-atlas"
            and permission.get("odrl:assigner", {}).get("@id") == "#provider"
            for permission in permissions
        ):
            messages.append("$.@graph[#rights-policy]: permission must target exact source and parties")
        if not any(
            prohibition.get("odrl:target", {}).get("@id") == "source/snapshot.json"
            and prohibition.get("odrl:action", {}).get("@id") == "odrl:distribute"
            for prohibition in prohibitions
        ):
            messages.append("$.@graph[#rights-policy]: raw source distribution prohibition is required")

    if activity is None or "prov:Activity" not in activity.get("@type", []):
        messages.append("$.@graph: transformation must be a prov:Activity")
    else:
        if activity.get("prov:used", {}).get("@id") != "source/snapshot.json":
            messages.append("$.@graph[#ingest-activity]: prov:used must cite source snapshot")
        if activity.get("prov:wasAssociatedWith", {}).get("@id") != "#adapter":
            messages.append("$.@graph[#ingest-activity]: responsible adapter agent is required")

    if observation is None or "sosa:Observation" not in observation.get("@type", []):
        messages.append("$.@graph: normalized result must remain a SOSA Observation")
    else:
        if observation.get("prov:wasGeneratedBy", {}).get("@id") != "#ingest-activity":
            messages.append("$.@graph[#normalized-observation]: generatedBy activity missing")
        if observation.get("prov:wasDerivedFrom", {}).get("@id") != "source/snapshot.json":
            messages.append("$.@graph[#normalized-observation]: source derivation missing")
        if observation.get("sosa:hasFeatureOfInterest", {}).get("@id") != "#sample-1":
            messages.append("$.@graph[#normalized-observation]: sample/feature link missing")

    if sample is None or "sosa:Sample" not in sample.get("@type", []):
        messages.append("$.@graph: sample entity must be represented using SOSA Sample")

    if evidence is None or evidence.get("sol:claimCeiling") != "SYNTHETIC_ONLY":
        messages.append("$.@graph: evidence bundle must retain SYNTHETIC_ONLY claim ceiling")
    elif evidence.get("sol:claimStatus") != "NOT_ESTABLISHED":
        messages.append("$.@graph[#evidence-bundle]: claim status cannot be upgraded by packaging")

    if attestation is None or attestation.get("sol:attestationStatus") != "REFERENCE_ONLY_NOT_VERIFIED":
        messages.append("$.@graph: SLSA reference fixture must not claim verified attestation")
    elif attestation.get("sol:supplyChainPredicateType") != "https://slsa.dev/provenance/v1":
        messages.append("$.@graph[#build-attestation]: SLSA provenance predicate URI missing")

    if root is not None:
        parts = _ids(root.get("hasPart", []))
        required_parts = {
            "ro-crate-metadata.json",
            "source/snapshot.json",
            "receipts/rights-policy.json",
            "receipts/lineage.json",
            "receipts/observable-property.json",
            "receipts/measurement.json",
        }
        missing_parts = required_parts - parts
        if missing_parts:
            messages.append("$.@graph[./].hasPart: missing package resources " + ", ".join(sorted(missing_parts)))

    return messages


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema",
        type=Path,
        default=root / "schemas/aquafabric-interoperable-evidence-crate-v0.1.schema.json",
    )
    parser.add_argument(
        "--crate",
        type=Path,
        default=root / "research/water-infrastructure/AQUAFABRIC_INTEROPERABLE_EVIDENCE_CRATE_V0_1.json",
    )
    args = parser.parse_args()
    try:
        schema = load_json(args.schema)
        crate = load_json(args.crate)
        errors = validate_crate(schema, crate)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"AquaFabric evidence crate: ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("AquaFabric evidence crate: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        "AquaFabric evidence crate: PASS "
        "(RO-Crate/PROV-O/ODRL/SOSA/SLSA profile structure; synthetic claim ceiling retained)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
