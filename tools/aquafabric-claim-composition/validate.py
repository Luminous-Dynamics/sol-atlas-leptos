#!/usr/bin/env python3
"""Non-compensatory AquaFabric claim-ceiling composition reference."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

STATE_RANK = {
    "metadata_only": 0,
    "sample_downloaded": 1,
    "ingested_not_validated": 2,
    "independently_validated": 3,
}
GUARDRAILS = (
    "authority_status",
    "environmental_flow_status",
    "water_quality_status",
    "rights_status",
    "service_floor_status",
    "lifecycle_funding_status",
)
HARD_REASONS = {
    "source_stage_failed",
    "source_rejected",
    "claim_scope_prohibited",
    "rights_failed",
    "measurement_failed",
    "physical_stage_blocked",
    "physical_evidence_synthetic",
    "physical_evidence_class_mismatch",
    "outcome_validation_not_passed",
    "outcome_evidence_tier_insufficient",
    "outcome_evidence_class_mismatch",
    "guardrail_failed",
    "counterfactual_missing",
    "preregistration_missing",
    "effect_estimate_not_permitted_at_tier",
    "model_not_validated",
    "independent_review_rejected",
    "modelled_evidence_required",
    "observed_evidence_required",
}
SOURCE_REASONS = {
    "source_stage_failed", "source_rejected", "source_requires_investigation",
    "claim_scope_prohibited", "claim_scope_unlisted", "rights_failed", "rights_unknown",
    "source_payload_not_downloaded", "source_not_independently_validated", "source_record_missing",
}
MEASUREMENT_REASONS = {
    "measurement_failed", "measurement_not_qualified", "measurement_receipt_missing",
    "calibration_not_verified", "uncertainty_missing",
}
PHYSICAL_REASONS = {
    "physical_stage_blocked", "physical_stage_unknown", "physical_evidence_synthetic",
    "physical_evidence_class_mismatch", "physical_receipt_missing",
    "modelled_evidence_required", "observed_evidence_required",
}
OUTCOME_REASONS = {
    "outcome_stage_blocked", "outcome_stage_unknown", "outcome_validation_not_passed",
    "outcome_record_missing", "outcome_evidence_tier_insufficient",
    "outcome_evidence_class_mismatch", "guardrail_failed", "guardrail_unknown",
    "counterfactual_missing", "preregistration_missing", "effect_estimate_missing",
    "effect_estimate_not_permitted_at_tier", "independent_review_missing",
    "model_not_validated", "model_validation_unknown", "model_assumptions_missing", "intervention_record_missing", "independent_review_rejected",
}

def _add(reasons: set[str], code: str) -> None:
    reasons.add(code)

def _method_test(case: dict[str, Any]) -> dict[str, Any]:
    source = case["source_stage"]
    physical = case["physical_stage"]
    outcome = case["outcome_stage"]
    valid = (
        case["scenario_class"] == "synthetic_method_test"
        and source["validation_status"] == "PASS"
        and physical["validation_status"] == "PASS"
        and physical["result_status"] == "PASS_SYNTHETIC_COMPOSITION_ONLY"
        and physical["evidence_class"] == "synthetic"
        and outcome["evidence_class"] == "synthetic"
        and outcome["evidence_tier"] == "E1"
        and not outcome["effect_estimate_present"]
        and outcome["receipt_digest_present"]
    )
    if valid:
        return {
            "disposition": "METHOD_TEST_ONLY",
            "claim_status": "METHOD_BEHAVIOR_TESTED",
            "reason_codes": [],
            "gate_vector": {
                "source_applicability": "PASS",
                "rights_and_purpose": "NOT_ASSESSED_FOR_FIELD_USE",
                "measurement": "NOT_ASSESSED",
                "physical_accounting": "SYNTHETIC_ONLY",
                "outcome_identification": "BLOCKED_AS_EXPECTED",
            },
        }
    return {
        "disposition": "BLOCKED",
        "claim_status": "NOT_ESTABLISHED",
        "reason_codes": ["outcome_validation_not_passed"],
        "gate_vector": {
            "source_applicability": "UNKNOWN",
            "rights_and_purpose": "NOT_ASSESSED",
            "measurement": "NOT_ASSESSED",
            "physical_accounting": "UNKNOWN",
            "outcome_identification": "BLOCKED",
        },
    }

def evaluate(case: dict[str, Any]) -> dict[str, Any]:
    claim = case["requested_claim_class"]
    if claim == "METHOD_VALIDATION_ONLY":
        return _method_test(case)

    source = case["source_stage"]
    physical = case["physical_stage"]
    outcome = case["outcome_stage"]
    reasons: set[str] = set()

    # Source applicability, scope and rights remain independent gates.
    if source["validation_status"] == "BLOCKED":
        _add(reasons, "source_stage_failed")
    elif source["validation_status"] == "UNKNOWN":
        _add(reasons, "source_requires_investigation")
    if source["applicability_disposition"] == "REJECT":
        _add(reasons, "source_rejected")
    elif source["applicability_disposition"] == "INVESTIGATE":
        _add(reasons, "source_requires_investigation")
    if source["claim_scope_status"] == "prohibited":
        _add(reasons, "claim_scope_prohibited")
    elif source["claim_scope_status"] == "unlisted":
        _add(reasons, "claim_scope_unlisted")
    if source["rights_status"] in {"failed", "revoked"}:
        _add(reasons, "rights_failed")
    elif source["rights_status"] == "unknown":
        _add(reasons, "rights_unknown")

    requires_payload = claim != "METHOD_VALIDATION_ONLY"
    if requires_payload:
        minimum = "sample_downloaded"
        if claim in {
            "OPERATIONAL_PERFORMANCE",
            "OBSERVED_PHYSICAL_OUTCOME",
            "ATTRIBUTABLE_INTERVENTION_EFFECT",
        }:
            minimum = "independently_validated"
        if STATE_RANK[source["source_state"]] < STATE_RANK[minimum]:
            _add(
                reasons,
                "source_not_independently_validated"
                if minimum == "independently_validated"
                else "source_payload_not_downloaded",
            )
        if not source["source_record_digest_present"]:
            _add(reasons, "source_record_missing")

    if claim == "IMPLEMENTATION_OUTPUT":
        if not source["implementation_record_present"]:
            _add(reasons, "implementation_record_missing")

    needs_measurement = claim in {
        "OPERATIONAL_PERFORMANCE",
        "OBSERVED_PHYSICAL_OUTCOME",
        "ATTRIBUTABLE_INTERVENTION_EFFECT",
    }
    if needs_measurement:
        if source["measurement_qualification_status"] == "failed":
            _add(reasons, "measurement_failed")
        elif source["measurement_qualification_status"] != "passed":
            _add(reasons, "measurement_not_qualified")
        if source["measurement_qualification_status"] == "passed" and not source["measurement_receipt_present"]:
            _add(reasons, "measurement_receipt_missing")

    # Physical composition is not interchangeable with the evidence class of the outcome.
    needs_physical_observed = claim in {
        "OBSERVED_PHYSICAL_OUTCOME",
        "ATTRIBUTABLE_INTERVENTION_EFFECT",
    }
    needs_physical_modelled = claim == "MODELLED_BENEFIT_PROJECTION"
    if needs_physical_observed or needs_physical_modelled:
        if physical["validation_status"] == "BLOCKED" or physical["result_status"] == "BLOCKED":
            _add(reasons, "physical_stage_blocked")
        elif physical["validation_status"] == "UNKNOWN" or physical["result_status"] == "UNKNOWN":
            _add(reasons, "physical_stage_unknown")
        if needs_physical_observed:
            if physical["result_status"] == "PASS_SYNTHETIC_COMPOSITION_ONLY" or physical["evidence_class"] == "synthetic":
                _add(reasons, "physical_evidence_synthetic")
            elif physical["result_status"] != "PASS_OBSERVED_COMPOSITION":
                _add(reasons, "physical_evidence_class_mismatch")
            elif physical["evidence_class"] not in {"observed", "field_verified"}:
                _add(reasons, "physical_evidence_class_mismatch")
        if needs_physical_modelled:
            if physical["result_status"] != "PASS_MODELLED_COMPOSITION" or physical["evidence_class"] != "modelled":
                _add(reasons, "modelled_evidence_required")
        if physical["validation_status"] == "PASS" and physical["result_status"] in {
            "PASS_OBSERVED_COMPOSITION", "PASS_MODELLED_COMPOSITION", "PASS_SYNTHETIC_COMPOSITION_ONLY"
        } and not physical["receipt_digest_present"]:
            _add(reasons, "physical_receipt_missing")

    # Outcome-stage validator remains authoritative for its own contract.
    needs_outcome = claim in {
        "OPERATIONAL_PERFORMANCE",
        "OBSERVED_PHYSICAL_OUTCOME",
        "ATTRIBUTABLE_INTERVENTION_EFFECT",
        "MODELLED_BENEFIT_PROJECTION",
    }
    if needs_outcome:
        if outcome["validation_status"] == "BLOCKED":
            _add(reasons, "outcome_stage_blocked")
        elif outcome["validation_status"] == "UNKNOWN":
            _add(reasons, "outcome_stage_unknown")
        elif outcome["validation_status"] != "PASS":
            _add(reasons, "outcome_validation_not_passed")
        if not outcome["receipt_digest_present"]:
            _add(reasons, "outcome_record_missing")
        if not outcome["intervention_record_present"]:
            _add(reasons, "intervention_record_missing")

    if claim in {"OPERATIONAL_PERFORMANCE", "OBSERVED_PHYSICAL_OUTCOME", "ATTRIBUTABLE_INTERVENTION_EFFECT"}:
        if claim != "ATTRIBUTABLE_INTERVENTION_EFFECT" and outcome["evidence_tier"] not in {"E3", "E4", "E5"}:
            _add(reasons, "outcome_evidence_tier_insufficient")
        if claim != "ATTRIBUTABLE_INTERVENTION_EFFECT" and outcome["evidence_class"] not in {"observed", "experimental", "quasi_experimental", "replicated"}:
            _add(reasons, "outcome_evidence_class_mismatch")
        if outcome["calibration_status"] != "verified":
            _add(reasons, "calibration_not_verified")
        if not outcome["uncertainty_present"]:
            _add(reasons, "uncertainty_missing")

    if claim in {"OPERATIONAL_PERFORMANCE", "OBSERVED_PHYSICAL_OUTCOME", "ATTRIBUTABLE_INTERVENTION_EFFECT"}:
        for gate in GUARDRAILS:
            status = outcome["guardrails"][gate]
            if status == "failed":
                _add(reasons, "guardrail_failed")
            elif status == "unknown":
                _add(reasons, "guardrail_unknown")

    if claim in {"OBSERVED_PHYSICAL_OUTCOME", "ATTRIBUTABLE_INTERVENTION_EFFECT"}:
        if outcome["adjudication_status"] == "rejected":
            _add(reasons, "independent_review_rejected")
        elif outcome["adjudication_status"] != "accepted_with_limits" or not outcome["independent_reviewer_present"]:
            _add(reasons, "independent_review_missing")

    if outcome["effect_estimate_present"] and outcome["evidence_tier"] in {"E0", "E1", "E2"}:
        _add(reasons, "effect_estimate_not_permitted_at_tier")

    if claim == "ATTRIBUTABLE_INTERVENTION_EFFECT":
        if outcome["evidence_tier"] not in {"E4", "E5"}:
            _add(reasons, "outcome_evidence_tier_insufficient")
        if outcome["evidence_class"] not in {"quasi_experimental", "experimental", "replicated"}:
            _add(reasons, "outcome_evidence_class_mismatch")
        if outcome["counterfactual_design"] == "none_descriptive_only":
            _add(reasons, "counterfactual_missing")
        if outcome["pre_registered"] is not True:
            _add(reasons, "preregistration_missing")
        if not outcome["effect_estimate_present"]:
            _add(reasons, "effect_estimate_missing")

    if claim == "MODELLED_BENEFIT_PROJECTION":
        if outcome["evidence_tier"] not in {"E2", "E3", "E4", "E5"} or outcome["evidence_class"] != "modelled":
            _add(reasons, "modelled_evidence_required")
        if outcome["model_validation_status"] == "failed":
            _add(reasons, "model_not_validated")
        elif outcome["model_validation_status"] != "passed":
            _add(reasons, "model_validation_unknown")
        if not outcome["assumptions_declared"]:
            _add(reasons, "model_assumptions_missing")
        if not outcome["uncertainty_present"]:
            _add(reasons, "uncertainty_missing")
        for gate in GUARDRAILS:
            status = outcome["guardrails"][gate]
            if status == "failed":
                _add(reasons, "guardrail_failed")
            elif status == "unknown":
                _add(reasons, "guardrail_unknown")

    ordered = sorted(reasons)
    if reasons & HARD_REASONS:
        disposition = "BLOCKED"
        claim_status = "NOT_ESTABLISHED"
    elif reasons:
        disposition = "INVESTIGATE"
        claim_status = "NOT_ESTABLISHED"
    else:
        disposition = "ELIGIBLE_FOR_INDEPENDENT_REVIEW"
        claim_status = "ELIGIBLE_NOT_ESTABLISHED"

    def gate(relevant: set[str]) -> str:
        selected = reasons & relevant
        if not selected:
            return "PASS"
        return "FAIL" if selected & HARD_REASONS else "UNKNOWN"

    return {
        "disposition": disposition,
        "claim_status": claim_status,
        "reason_codes": ordered,
        "gate_vector": {
            "source_applicability": gate(SOURCE_REASONS),
            "rights_and_purpose": gate({"rights_failed", "rights_unknown", "claim_scope_prohibited", "claim_scope_unlisted"}),
            "measurement": gate(MEASUREMENT_REASONS) if needs_measurement else "NOT_REQUIRED",
            "physical_accounting": gate(PHYSICAL_REASONS) if (needs_physical_observed or needs_physical_modelled) else "NOT_REQUIRED",
            "outcome_identification": gate(OUTCOME_REASONS) if needs_outcome else "NOT_REQUIRED",
        },
    }

def validate_benchmark(schema: dict[str, Any], fixture: dict[str, Any]) -> list[str]:
    from jsonschema import Draft202012Validator, FormatChecker

    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(fixture),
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

    artifact_ids = [item["artifact_id"] for item in fixture["upstream_artifacts"]]
    if len(artifact_ids) != len(set(artifact_ids)) or set(artifact_ids) != {"hsacb", "xswc", "aiob"}:
        return ["$.upstream_artifacts: exactly one pinned HSACB, XSWC and AIOB bundle is required"]

    for case in fixture["cases"]:
        if {case["source_stage"]["artifact_id"], case["physical_stage"]["artifact_id"], case["outcome_stage"]["artifact_id"]} != {"hsacb", "xswc", "aiob"}:
            messages.append(f"$.cases[{case['case_id']}]: stage artifact IDs do not bind all three owners")
            continue
        actual = evaluate(case)
        if actual["disposition"] != case["expected_disposition"]:
            messages.append(
                f"$.cases[{case['case_id']}]: disposition expected "
                f"{case['expected_disposition']} got {actual['disposition']}"
            )
        if actual["claim_status"] != case["expected_claim_status"]:
            messages.append(
                f"$.cases[{case['case_id']}]: claim_status expected "
                f"{case['expected_claim_status']} got {actual['claim_status']}"
            )
        if actual["reason_codes"] != sorted(case["expected_reason_codes"]):
            messages.append(
                f"$.cases[{case['case_id']}]: reason codes expected "
                f"{sorted(case['expected_reason_codes'])} got {actual['reason_codes']}"
            )
        if actual["gate_vector"] != case["expected_gate_vector"]:
            messages.append(
                f"$.cases[{case['case_id']}]: gate vector expected "
                f"{case['expected_gate_vector']} got {actual['gate_vector']}"
            )
    return messages

def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, default=root / "schemas/aquafabric-claim-ceiling-composition-v0.1.schema.json")
    parser.add_argument("--fixture", type=Path, default=root / "research/water-infrastructure/AQUAFABRIC_CLAIM_CEILING_COMPOSITION_FIXTURE_V0_1.json")
    args = parser.parse_args()
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        fixture = json.loads(args.fixture.read_text(encoding="utf-8"))
        errors = validate_benchmark(schema, fixture)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"AquaFabric claim-ceiling composition: ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("AquaFabric claim-ceiling composition: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    counts = {name: 0 for name in ("METHOD_TEST_ONLY", "ELIGIBLE_FOR_INDEPENDENT_REVIEW", "INVESTIGATE", "BLOCKED")}
    for case in fixture["cases"]:
        counts[case["expected_disposition"]] += 1
    print(
        "AquaFabric claim-ceiling composition: PASS "
        f"({len(fixture['upstream_artifacts'])} pinned owners; {len(fixture['cases'])} frozen cases; "
        f"{counts}; no claim is established by this validator)"
    )
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
