#!/usr/bin/env python3
"""Validate federated hydrometric receipts and global coverage gates.

v0.1 intentionally cannot authenticate provider signatures. It therefore emits
coverage status only and never certifies global empirical performance.
"""
from __future__ import annotations
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
RECEIPT_SCHEMA = ROOT / "schemas/federated-hydrometric-evaluation-receipt-v0.1.schema.json"
BUNDLE_SCHEMA = ROOT / "schemas/federated-hydrometric-receipt-bundle-v0.1.schema.json"
FIXTURE = ROOT / "schemas/examples/federated-hydrometric-receipt-bundle-synthetic-v0.1.json"
PRIORITY_AFRICA = {"sub_saharan_africa", "mena"}


def validate_receipt(receipt):
    schema = json.loads(RECEIPT_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = [
        f"receipt: {'/'.join(str(p) for p in error.absolute_path)}: {error.message}"
        for error in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(receipt)
    ]
    if errors:
        return errors
    if "not an empirical station result" not in receipt["claim_ceiling"] and receipt["evidence_class"] == "synthetic":
        errors.append("synthetic receipt: claim ceiling must prohibit empirical interpretation")
    for metric in receipt["evaluation"]["metrics"]:
        if metric["p95_absolute_relative_error_pct"] < metric["median_absolute_relative_error_pct"]:
            errors.append("metric: p95 absolute error cannot be below median absolute error")
        if metric["sample_count"] > receipt["evaluation"]["evaluation_sample_count"]:
            errors.append("metric: metric sample_count cannot exceed evaluation_sample_count")
    return errors


def validate_bundle(payload):
    bundle_schema = json.loads(BUNDLE_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(bundle_schema)
    errors = [
        f"bundle: {'/'.join(str(p) for p in error.absolute_path)}: {error.message}"
        for error in Draft202012Validator(bundle_schema, format_checker=FormatChecker()).iter_errors(payload)
    ]
    if errors:
        return errors
    receipt_classes = {r["evidence_class"] for r in payload["receipts"]}
    if receipt_classes != {payload["evidence_class"]}:
        errors.append("bundle: evidence_class must match every receipt and may not mix synthetic and empirical evidence")
    if payload["evidence_class"] == "synthetic" and "not global empirical evidence" not in payload["claim_ceiling"]:
        errors.append("synthetic bundle: claim ceiling must prohibit global empirical interpretation")
    receipt_ids = [r["receipt_id"] for r in payload["receipts"]]
    if len(receipt_ids) != len(set(receipt_ids)):
        errors.append("bundle: duplicate receipt_id")

    manifest_hashes = [r["dataset"]["manifest_sha256"] for r in payload["receipts"]]
    if len(manifest_hashes) != len(set(manifest_hashes)):
        errors.append("bundle: duplicate dataset manifest fingerprint")

    for i, receipt in enumerate(payload["receipts"]):
        errors.extend(f"receipts[{i}]: {e}" for e in validate_receipt(receipt))

    benchmark_keys = {
        (r["benchmark"]["benchmark_id"], r["benchmark"]["release"], r["benchmark"]["commit_sha"])
        for r in payload["receipts"]
    }
    method_keys = {
        (r["method"]["method_id"], r["method"]["version"], r["method"]["commit_sha"])
        for r in payload["receipts"]
    }
    if len(benchmark_keys) != 1:
        errors.append("bundle: all receipts must use one frozen benchmark release and commit")
    if len(method_keys) != 1:
        errors.append("bundle: all receipts must use one frozen method release and commit")

    endpoint_sets = [tuple(sorted(m["endpoint"] for m in r["evaluation"]["metrics"])) for r in payload["receipts"]]
    if any(endpoints != endpoint_sets[0] for endpoints in endpoint_sets[1:]):
        errors.append("bundle: every receipt must report the same metric endpoints")
    if errors:
        return errors

    coverage = payload["minimum_global_claim_coverage"]
    receipt_data = [r["dataset"] for r in payload["receipts"]]
    continent_count = len({d["continent"] for d in receipt_data})
    climate_count = len({c for d in receipt_data for c in d["climate_families"]})
    regime_count = len({r for d in receipt_data for r in d["hydrologic_regimes"]})
    instrument_count = len({i for d in receipt_data for i in d["instrument_families"]})
    strata = {d["priority_region_stratum"] for d in receipt_data if d["priority_region_stratum"] != "other"}
    african_stratum_present = bool(strata & PRIORITY_AFRICA)
    all_region_holdouts = all(r["evaluation"]["holdout_type"] == "leave_region_out" for r in payload["receipts"])
    synthetic_only = all(r["evidence_class"] == "synthetic" for r in payload["receipts"])
    all_receipts_signed_or_audited = all(
        r["attestation"]["status"] in {"provider_signed_unverified", "independently_audited_unverified"}
        for r in payload["receipts"]
    )
    counts = {
        "receipt_count": len(payload["receipts"]),
        "continent_count": continent_count,
        "climate_family_count": climate_count,
        "hydrologic_regime_count": regime_count,
        "instrument_family_count": instrument_count,
        "priority_region_strata_count": len(strata),
        "african_priority_stratum_present": african_stratum_present,
        "all_leave_region_out": all_region_holdouts,
        "synthetic_only": synthetic_only,
        "all_attested": all_receipts_signed_or_audited,
    }
    coverage_passed = (
        continent_count >= coverage["min_continents"]
        and climate_count >= coverage["min_climate_families"]
        and regime_count >= coverage["min_hydrologic_regimes"]
        and instrument_count >= coverage["min_instrument_families"]
        and len(strata) >= coverage["min_priority_region_strata"]
        and (not coverage["require_african_priority_stratum"] or african_stratum_present)
        and all_region_holdouts
    )
    blockers = []
    if not coverage_passed:
        blockers.append("global coverage or leave-region-out thresholds are not met")
    if synthetic_only:
        blockers.append("all receipts are synthetic design examples")
    if not all_receipts_signed_or_audited:
        blockers.append("provider signature or independent audit status is not present")
    blockers.append("v0.1 does not cryptographically verify signatures or audit records")
    return {
        "status": "SYNTHETIC_COVERAGE_ONLY" if synthetic_only else "FEDERATED_COVERAGE_UNVERIFIED",
        "bundle_id": payload["bundle_id"],
        "coverage_thresholds_met": coverage_passed,
        "verified_global_performance_claim_eligible": False,
        "counts": counts,
        "blocking_reasons": blockers,
        "claim_ceiling": payload["claim_ceiling"],
    }


def main():
    try:
        payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
        result = validate_bundle(payload)
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"BLOCKED: {exc}")
    if isinstance(result, list):
        if result:
            raise SystemExit("BLOCKED: " + "; ".join(result))
        raise SystemExit("BLOCKED: validator returned no report and no errors")
    if not isinstance(result, dict):
        raise SystemExit("BLOCKED: unexpected validator result type")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
