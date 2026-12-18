#!/usr/bin/env python3
"""Standard-library semantic checks for the synthetic UNDERLAND contract fixture."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "fixtures" / "underland-five-option-synthetic-v0.1.json"
CASES = ROOT / "fixtures" / "underland-adversarial-cases-v0.1.json"

EXPECTED_OPTIONS = {"O0", "O1", "O2", "O3", "O4"}
EXPECTED_GATES = {
    "LAND_RIGHTS", "PLANNING_HERITAGE", "COMMUNITY_TENURE", "ECOLOGY_FLOOD",
    "GEOLOGY_MINING", "HYDROLOGY_WATER", "UTILITIES_ACCESS",
    "OCCUPIED_ENVIRONMENT", "FIRE_LIFE_SAFETY", "LIFECYCLE_MAINTENANCE",
}

def load(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def validate() -> list[str]:
    bundle = load(BUNDLE)
    cases = load(CASES)
    errors: list[str] = []
    if bundle.get("schema_version") != "0.1":
        errors.append("unsupported bundle schema_version")
    if bundle.get("synthetic_only") is not True:
        errors.append("bundle must be synthetic_only")
    options = bundle.get("options")
    if not isinstance(options, list) or {o.get("option_id") for o in options} != EXPECTED_OPTIONS:
        errors.append("fixture must contain exactly O0-O4")
        return errors
    programme = bundle.get("programme_binding")
    for option in options:
        if option.get("synthetic_only") is not True:
            errors.append(f"{option.get('option_id')}: option is not synthetic_only")
        if option.get("programme_binding") != programme:
            errors.append(f"{option.get('option_id')}: functional programme binding mismatch")
        site = option.get("site_context", {})
        if site.get("site_state") != "NOT_SELECTED" or site.get("spatial_scope") != "NO_GEOGRAPHIC_SCOPE":
            errors.append(f"{option.get('option_id')}: fixture must not identify a site")
        if site.get("parcel_reference") is not None or site.get("geometry_reference") is not None:
            errors.append(f"{option.get('option_id')}: parcel/geometry references must remain null")
        gates = option.get("gate_assessments", [])
        ids = [g.get("gate_id") for g in gates]
        if len(ids) != len(EXPECTED_GATES) or set(ids) != EXPECTED_GATES or len(ids) != len(set(ids)):
            errors.append(f"{option.get('option_id')}: mandatory gates must appear exactly once")
        if any(g.get("disposition") != "UNKNOWN" for g in gates):
            errors.append(f"{option.get('option_id')}: all site gates must remain UNKNOWN in synthetic fixture")
        if option.get("performance_metrics") != []:
            errors.append(f"{option.get('option_id')}: no site performance metrics may be fabricated")
        decision = option.get("decision", {})
        if decision.get("state") != "HOLD":
            errors.append(f"{option.get('option_id')}: unresolved gates must keep HOLD")
        if decision.get("maximum_claim") != "NOT_SITE_ASSESSMENT_OR_CONSTRUCTION_AUTHORITY":
            errors.append(f"{option.get('option_id')}: claim ceiling missing or widened")
    adversarial = cases.get("cases", [])
    case_ids = [c.get("case_id") for c in adversarial]
    if len(case_ids) != 12 or len(case_ids) != len(set(case_ids)):
        errors.append("adversarial manifest must contain 12 unique cases")
    if cases.get("synthetic_only") is not True:
        errors.append("adversarial cases must be synthetic_only")
    return errors

if __name__ == "__main__":
    errors = validate()
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        raise SystemExit(1)
    print("PASS: five synthetic alternatives, common programme binding, 10 UNKNOWN hard gates per option, no site identifiers, no fabricated metrics, HOLD dispositions and 12 unique adversarial cases")
