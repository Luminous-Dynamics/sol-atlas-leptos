#!/usr/bin/env python3
"""Validate the global hydrometric portability design matrix."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/global-hydrometric-portability-matrix-v0.1.schema.json"
FIXTURE = ROOT / "schemas/examples/global-hydrometric-portability-matrix-synthetic-v0.1.json"
REQUIRED_CONTINENTS = {"Africa", "Asia", "Europe", "North America", "South America", "Oceania"}
REQUIRED_REGIMES = {
    "perennial_stable", "flashy_storm", "ephemeral_intermittent",
    "snowmelt_ice_affected", "glacial_braided", "urban_regulated",
    "tidal_backwater", "braided_multichannel", "low_gradient_floodplain",
    "karst_spring",
}
REQUIRED_HOLDOUTS = {
    "chronological_holdout", "whole_event_holdout", "leave_one_station_out",
    "leave_one_basin_out", "leave_one_region_out",
}

def validate(payload: dict) -> list[str]:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = [
        f"schema: {'/'.join(str(p) for p in err.absolute_path)}: {err.message}"
        for err in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(payload)
    ]
    if errors:
        return errors
    coverage = payload["minimum_global_claim_coverage"]
    profiles = payload["profiles"]
    ids = [p["profile_id"] for p in profiles]
    if len(ids) != len(set(ids)):
        errors.append("profiles: duplicate profile_id")
    regime_coverage = {p["hydrologic_regime"] for p in profiles}
    if len(regime_coverage) < coverage["minimum_distinct_hydrologic_regimes"]:
        errors.append("profiles: does not meet distinct hydrologic regime coverage minimum")
    if not REQUIRED_REGIMES.issubset(regime_coverage):
        errors.append("profiles: required high-diversity regime set is incomplete")
    climate_coverage = {p["climate_family"] for p in profiles}
    if not set(coverage["climate_families"]).issubset(climate_coverage):
        errors.append("profiles: declared climate families lack corresponding profile coverage")
    source_ids = [s["source_id"] for s in payload["source_landscape"]]
    if len(source_ids) != len(set(source_ids)):
        errors.append("source_landscape: duplicate source_id")
    if not REQUIRED_CONTINENTS.issubset(set(coverage["continents_to_recruit"])):
        errors.append("coverage: all six continental regions must be recruitment targets")
    if not REQUIRED_HOLDOUTS.issubset(set(payload["benchmark_protocol"]["split_policy"])):
        errors.append("benchmark_protocol: required leakage-resistant split policy is incomplete")
    if payload["evidence_class"] != "synthetic_design_profile":
        errors.append("claim_ceiling: only synthetic design profiles are accepted")
    if "not a global station sample" not in payload["claim_ceiling"]:
        errors.append("claim_ceiling: design profiles must not be represented as station observations")
    return errors

def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FIXTURE
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        errors = validate(payload)
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("BLOCKED: " + "; ".join(errors), file=sys.stderr)
        return 1
    print(json.dumps({
        "status": "DESIGN_PROFILE_ONLY",
        "matrix_id": payload["matrix_id"],
        "profile_count": len(payload["profiles"]),
        "hydrologic_regime_count": len({p["hydrologic_regime"] for p in payload["profiles"]}),
        "climate_family_count": len({p["climate_family"] for p in payload["profiles"]}),
        "source_landscape_count": len(payload["source_landscape"]),
        "claim_ceiling": payload["claim_ceiling"],
    }, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
