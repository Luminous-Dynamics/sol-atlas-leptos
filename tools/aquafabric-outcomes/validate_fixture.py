#!/usr/bin/env python3
"""Minimal stdlib contract gate; not a causal inference engine."""
import json
import sys
from pathlib import Path

BLOCKING_GATES = (
    "authority_status", "environmental_flow_status", "water_quality_status",
    "rights_status", "service_floor_status", "lifecycle_funding_status",
)

def validate(record):
    errors = []
    required = ("claim_id", "evidence_tier", "evidence_class", "estimand",
                "boundary", "period", "counterfactual", "measurement",
                "guardrails", "adjudication", "claim_ceiling")
    for key in required:
        if key not in record:
            errors.append(f"missing:{key}")
    if errors:
        return errors
    if record["evidence_tier"] in ("E0", "E1", "E2") and record.get("effect_estimate") is not None:
        errors.append("effect_estimate_not_permitted_at_E0_E2")
    cf = record["counterfactual"]
    if cf["design"] == "none_descriptive_only" and record.get("effect_estimate") is not None:
        errors.append("causal_effect_without_counterfactual")
    if record["evidence_tier"] in ("E3", "E4", "E5") and not cf["pre_registered"]:
        errors.append("E3_E5_requires_preregistration")
    effect = record.get("effect_estimate")
    if effect is not None:
        if not isinstance(effect, dict):
            errors.append("effect_estimate_must_be_object_or_null")
        else:
            required_effect = ("estimate", "lower", "upper", "confidence_level", "method")
            missing_effect = [key for key in required_effect if key not in effect]
            if missing_effect:
                errors.append("effect_estimate_missing:" + ",".join(missing_effect))
            elif all(isinstance(effect[key], (int, float)) and not isinstance(effect[key], bool) for key in ("estimate", "lower", "upper", "confidence_level")):
                if not (effect["lower"] <= effect["estimate"] <= effect["upper"]):
                    errors.append("effect_estimate_outside_interval")
                if not (0 < effect["confidence_level"] < 1):
                    errors.append("invalid_effect_confidence_level")
            else:
                errors.append("effect_estimate_values_must_be_numeric")
    for gate in BLOCKING_GATES:
        if record["guardrails"].get(gate) not in ("passed", "not_applicable"):
            errors.append(f"blocking_guardrail:{gate}:{record['guardrails'].get(gate)}")
    if record["adjudication"]["review_status"] == "accepted_with_limits":
        if not record["adjudication"].get("independent_reviewer"):
            errors.append("accepted_claim_requires_independent_reviewer")
    return errors

def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("research/water-infrastructure/AQUAFABRIC_OUTCOME_SYNTHETIC_FIXTURE_V0_1.json")
    record = json.loads(path.read_text())
    errors = validate(record)
    print(json.dumps({"status":"BLOCKED" if errors else "STRUCTURE_ONLY_PASS","errors":errors}, indent=2))
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
