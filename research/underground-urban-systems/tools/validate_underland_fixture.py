#!/usr/bin/env python3
"""Standard-library semantic checks for the synthetic UNDERLAND contract fixture."""
from __future__ import annotations
import json
import re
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
EXPECTED_CASES = {f"ADV-{i:02d}" for i in range(1, 13)}


def load(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_payloads(bundle: dict, cases: dict) -> list[str]:
    errors: list[str] = []
    if bundle.get("schema_version") != "0.1":
        errors.append("unsupported bundle schema_version")
    if bundle.get("fixture_kind") != "SYNTHETIC_CONFORMANCE_FIXTURE":
        errors.append("fixture_kind must identify the synthetic conformance fixture")
    if bundle.get("synthetic_only") is not True:
        errors.append("bundle must be synthetic_only")

    programme = bundle.get("programme_binding")
    if not isinstance(programme, dict):
        errors.append("programme_binding must be an object")
        programme = {}
    if programme.get("programme_id") != "UNDERLAND-CIVIC-PORTFOLIO-001":
        errors.append("wrong programme_id")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", str(programme.get("requirements_digest", ""))):
        errors.append("requirements_digest must be a SHA-256 sentinel or source digest")
    if not programme.get("functional_profile_id"):
        errors.append("functional_profile_id is required")
    if not isinstance(programme.get("analysis_horizon_years"), int) or programme["analysis_horizon_years"] < 1:
        errors.append("analysis_horizon_years must be a positive integer")

    options = bundle.get("options")
    if not isinstance(options, list) or {o.get("option_id") for o in options} != EXPECTED_OPTIONS:
        errors.append("fixture must contain exactly O0-O4")
        return errors

    for option in options:
        oid = option.get("option_id")
        if option.get("alternative_code") != oid:
            errors.append(f"{oid}: alternative_code must match option_id")
        if option.get("synthetic_only") is not True:
            errors.append(f"{oid}: option is not synthetic_only")
        if option.get("programme_binding") != programme:
            errors.append(f"{oid}: functional programme binding mismatch")
        site = option.get("site_context", {})
        if site.get("site_state") != "NOT_SELECTED" or site.get("spatial_scope") != "NO_GEOGRAPHIC_SCOPE":
            errors.append(f"{oid}: fixture must not identify a site")
        if site.get("parcel_reference") is not None or site.get("geometry_reference") is not None:
            errors.append(f"{oid}: parcel/geometry references must remain null")
        gates = option.get("gate_assessments", [])
        ids = [g.get("gate_id") for g in gates]
        if len(ids) != len(EXPECTED_GATES) or set(ids) != EXPECTED_GATES or len(ids) != len(set(ids)):
            errors.append(f"{oid}: mandatory gates must appear exactly once")
        if any(g.get("disposition") != "UNKNOWN" for g in gates):
            errors.append(f"{oid}: all site gates must remain UNKNOWN in synthetic fixture")
        if option.get("performance_metrics") != []:
            errors.append(f"{oid}: no site performance metrics may be fabricated")
        decision = option.get("decision", {})
        if decision.get("state") != "HOLD":
            errors.append(f"{oid}: unresolved gates must keep HOLD")
        if decision.get("maximum_claim") != "NOT_SITE_ASSESSMENT_OR_CONSTRUCTION_AUTHORITY":
            errors.append(f"{oid}: claim ceiling missing or widened")

    if cases.get("schema_version") != "0.1":
        errors.append("unsupported adversarial manifest schema_version")
    if cases.get("synthetic_only") is not True:
        errors.append("adversarial cases must be synthetic_only")
    adversarial = cases.get("cases", [])
    case_ids = [c.get("case_id") for c in adversarial]
    if len(case_ids) != len(EXPECTED_CASES) or set(case_ids) != EXPECTED_CASES or len(case_ids) != len(set(case_ids)):
        errors.append("adversarial manifest must contain ADV-01 through ADV-12 exactly once")
    if any(not c.get("property") or not c.get("expected") for c in adversarial):
        errors.append("every adversarial case requires a property and expected disposition")
    return errors


def validate() -> list[str]:
    return validate_payloads(load(BUNDLE), load(CASES))


if __name__ == "__main__":
    errors = validate()
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        raise SystemExit(1)
    print("PASS: five synthetic alternatives, common programme binding, 10 UNKNOWN hard gates per option, no site identifiers, no fabricated metrics, HOLD dispositions and 12 unique adversarial cases")
