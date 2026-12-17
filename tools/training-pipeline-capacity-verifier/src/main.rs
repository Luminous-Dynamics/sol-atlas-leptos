use jsonschema::validator_for;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::collections::BTreeSet;
use std::env;
use std::fs;
use std::process::ExitCode;

const EXPECTED_SCHEMA_VERSION: &str = "0.1.0";
const EXPECTED_FIXTURE_ID: &str = "sa-training-pipeline-capacity-v0.1";
const EXPECTED_CASES: usize = 12;
const FIXTURE_DEFAULT: &str =
    "docs/research/fixtures/training_pipeline_capacity_v0_1.json";
const SCHEMA_DEFAULT: &str =
    "docs/research/schemas/training_pipeline_capacity_v0_1.schema.json";
const STAGE_ORDER: [&str; 8] = [
    "intake",
    "foundation",
    "theory",
    "workshop",
    "workplace_learning",
    "assessment",
    "qualification",
    "paid_work",
];

#[derive(Debug, Clone, PartialEq, Eq)]
struct Decision {
    disposition: String,
    binding_stage: Option<String>,
    paid_work_lower: Option<u64>,
    paid_work_upper: Option<u64>,
}

#[derive(Debug)]
struct CaseReceipt {
    case_id: String,
    decision: Decision,
}

fn sha256(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

fn string_at<'a>(value: &'a Value, key: &str) -> Option<&'a str> {
    value.get(key).and_then(Value::as_str)
}

fn u64_at(value: &Value, key: &str) -> Option<u64> {
    value.get(key).and_then(Value::as_u64)
}

fn period_index(value: &str) -> Option<i64> {
    let (year, quarter) = value.split_once("-Q")?;
    if year.len() != 4 || quarter.len() != 1 {
        return None;
    }
    let year = year.parse::<i64>().ok()?;
    let quarter = quarter.parse::<i64>().ok()?;
    if !(1..=4).contains(&quarter) {
        return None;
    }
    Some(year * 4 + quarter - 1)
}

fn error_if(condition: bool, errors: &mut Vec<String>, message: impl Into<String>) {
    if condition {
        errors.push(message.into());
    }
}

fn validate_json_schema(schema: &Value, fixture: &Value) -> Result<(), String> {
    let validator =
        validator_for(schema).map_err(|error| format!("schema compilation failed: {error}"))?;
    let errors: Vec<String> = validator
        .iter_errors(fixture)
        .map(|error| format!("{}: {error}", error.instance_path()))
        .collect();
    if errors.is_empty() {
        Ok(())
    } else {
        Err(format!("JSON Schema validation failed:\n{}", errors.join("\n")))
    }
}

fn derive_case(case: &Value) -> Result<Decision, String> {
    let case_id = string_at(case, "case_id").unwrap_or("<missing-case-id>");
    let mode = string_at(case, "mode").unwrap_or("");

    if mode == "historical_outcomes" {
        return Ok(Decision {
            disposition: "historical_outcomes_only".to_string(),
            binding_stage: None,
            paid_work_lower: None,
            paid_work_upper: None,
        });
    }

    let evidence = string_at(case, "evidence_quality").unwrap_or("");
    if evidence == "not_comparable" {
        return Ok(Decision {
            disposition: "not_comparable".to_string(),
            binding_stage: None,
            paid_work_lower: None,
            paid_work_upper: None,
        });
    }
    if evidence != "complete" {
        return Ok(Decision {
            disposition: "indeterminate".to_string(),
            binding_stage: None,
            paid_work_lower: None,
            paid_work_upper: None,
        });
    }

    let funded_work = &case["funded_work"];
    let funded_status = string_at(funded_work, "status").unwrap_or("");
    let payer_status = string_at(funded_work, "payer_status").unwrap_or("");
    let rationale = string_at(funded_work, "strategic_training_rationale").unwrap_or("");
    let funded_slots = u64_at(funded_work, "funded_slots").unwrap_or(0);

    if funded_status == "absent" || payer_status == "absent" {
        return Ok(Decision {
            disposition: "do_not_expand".to_string(),
            binding_stage: Some("funded_work".to_string()),
            paid_work_lower: Some(0),
            paid_work_upper: Some(0),
        });
    }
    if funded_status != "confirmed" || payer_status != "confirmed" {
        return Ok(Decision {
            disposition: "indeterminate".to_string(),
            binding_stage: Some("funded_work".to_string()),
            paid_work_lower: None,
            paid_work_upper: None,
        });
    }
    if funded_slots == 0 && rationale != "confirmed" {
        return Ok(Decision {
            disposition: "do_not_expand".to_string(),
            binding_stage: Some("funded_work".to_string()),
            paid_work_lower: Some(0),
            paid_work_upper: Some(0),
        });
    }

    let protections = &case["worker_protections"];
    if protections["productive_work_in_pathway"] == Value::Bool(true) {
        let payment = string_at(protections, "payment_status").unwrap_or("unknown");
        let stipend = string_at(protections, "stipend_status").unwrap_or("unknown");
        let safety = string_at(protections, "safety_status").unwrap_or("unknown");
        let conditions = string_at(protections, "job_conditions_status").unwrap_or("unknown");

        if matches!(payment, "delayed" | "absent" | "unknown")
            || matches!(stipend, "delayed" | "absent" | "unknown")
            || matches!(safety, "failed" | "unknown")
        {
            return Ok(Decision {
                disposition: "hold_worker_protection".to_string(),
                binding_stage: Some("workplace_learning".to_string()),
                paid_work_lower: None,
                paid_work_upper: None,
            });
        }
        if matches!(conditions, "nonviable" | "unknown") {
            return Ok(Decision {
                disposition: "hold_job_quality".to_string(),
                binding_stage: Some("paid_work".to_string()),
                paid_work_lower: None,
                paid_work_upper: None,
            });
        }
    }

    let shared = case["shared_resource_requirements"]
        .as_array()
        .ok_or_else(|| format!("{case_id}: shared_resource_requirements must be an array"))?;
    if let Some(first) = shared.first() {
        let resource = string_at(first, "resource_id").unwrap_or("unknown_shared_resource");
        return Ok(Decision {
            disposition: "requires_shared_resource_allocation".to_string(),
            binding_stage: Some(resource.to_string()),
            paid_work_lower: None,
            paid_work_upper: None,
        });
    }

    let stages = case["stages"]
        .as_array()
        .ok_or_else(|| format!("{case_id}: stages must be an array"))?;
    let entrants = u64_at(&case["cohort"], "entrants")
        .ok_or_else(|| format!("{case_id}: cohort.entrants must be an unsigned integer"))?;

    let mut lower = entrants;
    let mut upper = entrants;
    let mut first_binding: Option<String> = None;

    for (index, stage) in stages.iter().enumerate() {
        let stage_kind = string_at(stage, "stage_kind").unwrap_or("unknown_stage");
        let status = string_at(stage, "capacity_status").unwrap_or("");
        if status == "unknown" {
            return Ok(Decision {
                disposition: "indeterminate".to_string(),
                binding_stage: Some(stage_kind.to_string()),
                paid_work_lower: None,
                paid_work_upper: None,
            });
        }

        let capacity = u64_at(stage, "capacity_slots")
            .ok_or_else(|| format!("{case_id}/{stage_kind}: known capacity must be an integer"))?;
        if capacity < lower || capacity < upper {
            if first_binding.is_none() {
                first_binding = Some(stage_kind.to_string());
            }
        }
        lower = lower.min(capacity);
        upper = upper.min(capacity);

        if index < stages.len().saturating_sub(1) {
            let yield_bounds = &stage["yield_to_next_basis_points"];
            let yield_lower = u64_at(yield_bounds, "lower")
                .ok_or_else(|| format!("{case_id}/{stage_kind}: yield lower bound missing"))?;
            let yield_upper = u64_at(yield_bounds, "upper")
                .ok_or_else(|| format!("{case_id}/{stage_kind}: yield upper bound missing"))?;
            lower = (u128::from(lower) * u128::from(yield_lower) / 10_000) as u64;
            upper = (u128::from(upper) * u128::from(yield_upper) / 10_000) as u64;
        }
    }

    lower = lower.min(funded_slots);
    upper = upper.min(funded_slots);
    if first_binding.is_none() && funded_slots < entrants {
        first_binding = Some("funded_work".to_string());
    }

    Ok(Decision {
        disposition: "constrained_throughput".to_string(),
        binding_stage: first_binding,
        paid_work_lower: Some(lower),
        paid_work_upper: Some(upper),
    })
}

fn validate_semantics(fixture: &Value) -> Result<Vec<CaseReceipt>, Vec<String>> {
    let mut errors = Vec::new();

    error_if(
        string_at(fixture, "schema_version") != Some(EXPECTED_SCHEMA_VERSION),
        &mut errors,
        format!("schema_version must be {EXPECTED_SCHEMA_VERSION}"),
    );
    error_if(
        string_at(fixture, "fixture_id") != Some(EXPECTED_FIXTURE_ID),
        &mut errors,
        format!("fixture_id must be {EXPECTED_FIXTURE_ID}"),
    );
    error_if(
        string_at(fixture, "evidence_class") != Some("SYNTHETIC_TEST_ONLY"),
        &mut errors,
        "only SYNTHETIC_TEST_ONLY fixtures are accepted",
    );
    error_if(
        string_at(fixture, "time_unit") != Some("quarter"),
        &mut errors,
        "time_unit must be quarter",
    );

    let Some(periods) = fixture.get("periods").and_then(Value::as_array) else {
        return Err(vec!["periods must be an array".to_string()]);
    };
    let mut period_ids = BTreeSet::new();
    let mut last_period = None;
    for value in periods {
        let Some(period) = value.as_str() else {
            errors.push("periods entries must be strings".to_string());
            continue;
        };
        let Some(index) = period_index(period) else {
            errors.push(format!("invalid period {period}"));
            continue;
        };
        if !period_ids.insert(period.to_string()) {
            errors.push(format!("duplicate period {period}"));
        }
        if last_period.is_some_and(|previous| index <= previous) {
            errors.push(format!("periods must be strictly chronological at {period}"));
        }
        last_period = Some(index);
    }

    let Some(cases) = fixture.get("cases").and_then(Value::as_array) else {
        return Err(vec!["cases must be an array".to_string()]);
    };
    if cases.len() != EXPECTED_CASES {
        errors.push(format!(
            "expected exactly {EXPECTED_CASES} cases, got {}",
            cases.len()
        ));
    }

    let mut case_ids = BTreeSet::new();
    let mut cohort_ids = BTreeSet::new();
    let mut receipts = Vec::new();

    for case in cases {
        let id = string_at(case, "case_id").unwrap_or("<missing-case-id>");
        if !case_ids.insert(id.to_string()) {
            errors.push(format!("{id}: duplicate case ID"));
        }
        let cohort_id = string_at(&case["cohort"], "cohort_id").unwrap_or("<missing-cohort-id>");
        if !cohort_ids.insert(cohort_id.to_string()) {
            errors.push(format!("{id}: duplicate cohort ID {cohort_id}"));
        }

        let mode = string_at(case, "mode").unwrap_or("");
        let evidence = string_at(case, "evidence_quality").unwrap_or("");
        if evidence == "not_comparable" && mode == "forward_plan" {
            // This is an intentional abstention case; it must not be silently scored.
        }

        if mode == "forward_plan" {
            let Some(stages) = case.get("stages").and_then(Value::as_array) else {
                errors.push(format!("{id}: stages must be an array"));
                continue;
            };
            if stages.len() != STAGE_ORDER.len() {
                errors.push(format!(
                    "{id}: forward plan must contain exactly {} ordered stages",
                    STAGE_ORDER.len()
                ));
            }
            let mut stage_ids = BTreeSet::new();
            let mut stage_resources = BTreeSet::new();
            let mut previous_period: Option<i64> = None;

            for (index, stage) in stages.iter().enumerate() {
                let stage_id = string_at(stage, "stage_id").unwrap_or("<missing-stage-id>");
                if !stage_ids.insert(stage_id.to_string()) {
                    errors.push(format!("{id}: duplicate stage ID {stage_id}"));
                }
                for resource in stage["resource_refs"]
                    .as_array()
                    .into_iter()
                    .flatten()
                    .filter_map(Value::as_str)
                {
                    stage_resources.insert(resource.to_string());
                }

                let kind = string_at(stage, "stage_kind").unwrap_or("<missing-stage-kind>");
                if STAGE_ORDER.get(index).copied() != Some(kind) {
                    errors.push(format!(
                        "{id}: stage index {index} must be {}, got {kind}",
                        STAGE_ORDER.get(index).copied().unwrap_or("<no-stage>")
                    ));
                }

                let period = string_at(stage, "scheduled_period").unwrap_or("");
                match period_index(period) {
                    Some(current) => {
                        if !period_ids.contains(period) {
                            errors.push(format!("{id}/{kind}: period {period} absent from fixture periods"));
                        }
                        if previous_period.is_some_and(|previous| current < previous) {
                            errors.push(format!("{id}/{kind}: stage schedule moves backwards"));
                        }
                        previous_period = Some(current);
                    }
                    None => errors.push(format!("{id}/{kind}: invalid scheduled_period {period}")),
                }

                let capacity_status = string_at(stage, "capacity_status").unwrap_or("");
                let capacity_is_null = stage.get("capacity_slots").is_some_and(Value::is_null);
                if capacity_status == "unknown" && !capacity_is_null {
                    errors.push(format!("{id}/{kind}: unknown capacity must remain null"));
                }
                if capacity_status != "unknown" && capacity_is_null {
                    errors.push(format!("{id}/{kind}: known/scenario capacity cannot be null"));
                }

                if index + 1 < stages.len() {
                    let next_period = string_at(&stages[index + 1], "scheduled_period")
                        .and_then(period_index);
                    let current_period = period_index(period);
                    let expected_lag = next_period.zip(current_period).map(|(n, c)| n - c);
                    let actual_lag = stage.get("lag_to_next_quarters").and_then(Value::as_i64);
                    if expected_lag != actual_lag {
                        errors.push(format!("{id}/{kind}: lag_to_next_quarters does not match next stage period"));
                    }
                    let bounds = &stage["yield_to_next_basis_points"];
                    let lower = u64_at(bounds, "lower");
                    let upper = u64_at(bounds, "upper");
                    if lower.zip(upper).is_none_or(|(lo, hi)| lo > hi) {
                        errors.push(format!("{id}/{kind}: yield bounds must satisfy 0 <= lower <= upper <= 10000"));
                    }
                } else {
                    if !stage.get("lag_to_next_quarters").is_some_and(Value::is_null)
                        || !stage.get("yield_to_next_basis_points").is_some_and(Value::is_null)
                    {
                        errors.push(format!("{id}/{kind}: terminal stage lag and yield must be null"));
                    }
                }
            }

            let shared = case["shared_resource_requirements"]
                .as_array()
                .cloned()
                .unwrap_or_default();
            let mut shared_keys = BTreeSet::new();
            for item in shared {
                let resource_id = string_at(&item, "resource_id").unwrap_or("");
                let period = string_at(&item, "period").unwrap_or("");
                let region = string_at(&item, "region").unwrap_or("");
                let unit = string_at(&item, "unit").unwrap_or("");
                let key = format!("{resource_id}|{period}|{region}|{unit}");
                if !shared_keys.insert(key) {
                    errors.push(format!("{id}: duplicate shared-resource request"));
                }
                if !stage_resources.contains(resource_id) {
                    errors.push(format!("{id}: shared resource {resource_id} is not bound to a stage resource_ref"));
                }
                if !period_ids.contains(period) {
                    errors.push(format!("{id}: shared-resource period {period} absent from fixture periods"));
                }
            }
        } else if mode == "historical_outcomes" {
            if case["stages"].as_array().is_none_or(|stages| !stages.is_empty()) {
                errors.push(format!("{id}: historical outcomes must not include forward stages"));
            }
            let outcomes = case["historical_outcomes"].as_array().cloned().unwrap_or_default();
            let mut milestones = BTreeSet::new();
            let mut paid_work_count = None;
            for outcome in &outcomes {
                let milestone = string_at(outcome, "milestone").unwrap_or("");
                if !milestones.insert(milestone.to_string()) {
                    errors.push(format!("{id}: duplicate historical milestone {milestone}"));
                }
                let count = outcome.get("count").and_then(Value::as_u64);
                let denominator = u64_at(outcome, "denominator").unwrap_or(0);
                let status = string_at(outcome, "followup_status").unwrap_or("");
                if count.is_some_and(|value| value > denominator) {
                    errors.push(format!("{id}/{milestone}: count exceeds denominator"));
                }
                if status == "observed" && count.is_none() {
                    errors.push(format!("{id}/{milestone}: observed outcome needs a count"));
                }
                if status == "not_yet_due" && count.is_some() {
                    errors.push(format!("{id}/{milestone}: not_yet_due outcome must have null count"));
                }
                if milestone == "paid_work_start" {
                    paid_work_count = count;
                }
                if matches!(milestone, "retained_6_months" | "retained_12_months" | "retained_24_months")
                    && paid_work_count.is_some_and(|paid| denominator != paid)
                {
                    errors.push(format!("{id}/{milestone}: retention denominator must equal paid-work starts"));
                }
                let period = string_at(outcome, "period").unwrap_or("");
                if period_index(period).is_none() || !period_ids.contains(period) {
                    errors.push(format!("{id}/{milestone}: outcome period {period} is not in fixture periods"));
                }
            }
        } else {
            errors.push(format!("{id}: unsupported mode {mode}"));
        }

        match derive_case(case) {
            Ok(decision) => {
                let expected = &case["expected"];
                let expected_disposition = string_at(expected, "disposition").unwrap_or("");
                let expected_stage = expected.get("binding_stage").and_then(Value::as_str);
                let expected_lower = expected.get("paid_work_lower").and_then(Value::as_u64);
                let expected_upper = expected.get("paid_work_upper").and_then(Value::as_u64);
                if decision.disposition != expected_disposition {
                    errors.push(format!(
                        "{id}: disposition mismatch, expected {expected_disposition}, derived {}",
                        decision.disposition
                    ));
                }
                if decision.binding_stage.as_deref() != expected_stage {
                    errors.push(format!(
                        "{id}: binding stage mismatch, expected {:?}, derived {:?}",
                        expected_stage, decision.binding_stage
                    ));
                }
                if decision.paid_work_lower != expected_lower || decision.paid_work_upper != expected_upper {
                    errors.push(format!(
                        "{id}: paid-work bounds mismatch, expected {:?}..{:?}, derived {:?}..{:?}",
                        expected_lower, expected_upper, decision.paid_work_lower, decision.paid_work_upper
                    ));
                }
                receipts.push(CaseReceipt {
                    case_id: id.to_string(),
                    decision,
                });
            }
            Err(error) => errors.push(error),
        }
    }

    receipts.sort_by(|a, b| a.case_id.cmp(&b.case_id));
    if errors.is_empty() {
        Ok(receipts)
    } else {
        Err(errors)
    }
}

fn run(fixture_bytes: &[u8], schema_bytes: &[u8]) -> Result<Value, String> {
    let fixture: Value =
        serde_json::from_slice(fixture_bytes).map_err(|error| format!("fixture JSON: {error}"))?;
    let schema: Value =
        serde_json::from_slice(schema_bytes).map_err(|error| format!("schema JSON: {error}"))?;

    validate_json_schema(&schema, &fixture)?;
    let receipts = validate_semantics(&fixture).map_err(|errors| errors.join("\n"))?;

    let cases: Vec<Value> = receipts
        .into_iter()
        .map(|receipt| {
            json!({
                "case_id": receipt.case_id,
                "disposition": receipt.decision.disposition,
                "binding_stage": receipt.decision.binding_stage,
                "paid_work_lower": receipt.decision.paid_work_lower,
                "paid_work_upper": receipt.decision.paid_work_upper
            })
        })
        .collect();

    Ok(json!({
        "status": "SYNTHETIC_CONTRACT_PASS_NOT_FIELD_VALIDATION",
        "fixture_id": EXPECTED_FIXTURE_ID,
        "schema_version": EXPECTED_SCHEMA_VERSION,
        "case_count": cases.len(),
        "fixture_sha256": sha256(fixture_bytes),
        "schema_sha256": sha256(schema_bytes),
        "json_schema_validation": "passed_draft_2020_12",
        "cross_field_validation": "passed",
        "case_decisions": cases,
        "limitations": [
            "synthetic fixtures only",
            "one aggregate cohort per pathway; no queue carry-over or person-level allocation",
            "scenario_bound values are deterministic scenario inputs, not probabilities",
            "shared-resource allocation is delegated to Sol-Atlas portfolio owner #214",
            "qualification and execution authority remain with statutory and operational owners",
            "a digest proves byte identity, not source truth, permission, competence or payment"
        ],
        "claim_ceiling": "SYNTHETIC_TEST_ONLY: no real shortage, training efficacy, qualification, job creation, employment retention, causal impact, or SOTA claim"
    }))
}

fn main() -> ExitCode {
    let args: Vec<String> = env::args().skip(1).collect();
    let fixture_path = args.get(0).map(String::as_str).unwrap_or(FIXTURE_DEFAULT);
    let schema_path = args.get(1).map(String::as_str).unwrap_or(SCHEMA_DEFAULT);

    let fixture_bytes = match fs::read(fixture_path) {
        Ok(bytes) => bytes,
        Err(error) => {
            eprintln!("cannot read fixture {fixture_path}: {error}");
            return ExitCode::FAILURE;
        }
    };
    let schema_bytes = match fs::read(schema_path) {
        Ok(bytes) => bytes,
        Err(error) => {
            eprintln!("cannot read schema {schema_path}: {error}");
            return ExitCode::FAILURE;
        }
    };

    match run(&fixture_bytes, &schema_bytes) {
        Ok(report) => {
            println!("{}", serde_json::to_string_pretty(&report).expect("JSON serialization"));
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("{error}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn base_fixture() -> Value {
        serde_json::from_str(include_str!(
            "../../../docs/research/fixtures/training_pipeline_capacity_v0_1.json"
        ))
        .expect("fixture JSON")
    }

    fn base_schema() -> Value {
        serde_json::from_str(include_str!(
            "../../../docs/research/schemas/training_pipeline_capacity_v0_1.schema.json"
        ))
        .expect("schema JSON")
    }

    fn validate_value(fixture: &Value) -> Result<Vec<CaseReceipt>, Vec<String>> {
        validate_json_schema(&base_schema(), fixture)
            .map_err(|error| vec![error])?;
        validate_semantics(fixture)
    }

    #[test]
    fn frozen_fixture_matches_all_twelve_expected_decisions() {
        let fixture = base_fixture();
        let receipts = validate_value(&fixture).expect("valid frozen fixture");
        assert_eq!(receipts.len(), 12);
        assert_eq!(
            receipts.iter().find(|item| item.case_id == "TP-02").unwrap().decision.paid_work_lower,
            Some(55)
        );
        assert_eq!(
            receipts.iter().find(|item| item.case_id == "TP-03").unwrap().decision.binding_stage.as_deref(),
            Some("workplace_learning")
        );
    }

    #[test]
    fn case_row_permutation_does_not_change_canonical_receipt() {
        let fixture = base_fixture();
        let original = validate_value(&fixture).expect("original fixture");
        let mut permuted = fixture.clone();
        permuted["cases"].as_array_mut().unwrap().reverse();
        let reordered = validate_value(&permuted).expect("permuted fixture");
        assert_eq!(
            original.iter().map(|item| (&item.case_id, &item.decision)).collect::<Vec<_>>(),
            reordered.iter().map(|item| (&item.case_id, &item.decision)).collect::<Vec<_>>()
        );
    }

    #[test]
    fn unknown_capacity_cannot_be_normalized_to_zero() {
        let mut fixture = base_fixture();
        let case = fixture["cases"].as_array_mut().unwrap()
            .iter_mut().find(|case| case["case_id"] == "TP-12").unwrap();
        case["stages"][3]["capacity_slots"] = json!(0);
        assert!(validate_value(&fixture).is_err());
    }

    #[test]
    fn delayed_stipend_cannot_be_promoted_to_compliant_productive_work() {
        let mut fixture = base_fixture();
        let case = fixture["cases"].as_array_mut().unwrap()
            .iter_mut().find(|case| case["case_id"] == "TP-05").unwrap();
        case["expected"]["disposition"] = json!("constrained_throughput");
        case["expected"]["binding_stage"] = Value::Null;
        case["expected"]["paid_work_lower"] = json!(50);
        case["expected"]["paid_work_upper"] = json!(50);
        assert!(validate_value(&fixture).is_err());
    }

    #[test]
    fn shared_assessor_pool_must_be_bound_to_a_stage() {
        let mut fixture = base_fixture();
        let case = fixture["cases"].as_array_mut().unwrap()
            .iter_mut().find(|case| case["case_id"] == "TP-07").unwrap();
        case["stages"][5]["resource_refs"] = json!(["resource-assessment"]);
        assert!(validate_value(&fixture).is_err());
    }

    #[test]
    fn invalid_transition_yield_bounds_fail_closed() {
        let mut fixture = base_fixture();
        let case = fixture["cases"].as_array_mut().unwrap()
            .iter_mut().find(|case| case["case_id"] == "TP-02").unwrap();
        case["stages"][2]["yield_to_next_basis_points"]["lower"] = json!(10_001);
        assert!(validate_value(&fixture).is_err());
    }

    #[test]
    fn retention_followup_cannot_exceed_paid_work_start_denominator() {
        let mut fixture = base_fixture();
        let case = fixture["cases"].as_array_mut().unwrap()
            .iter_mut().find(|case| case["case_id"] == "TP-11").unwrap();
        case["historical_outcomes"][1]["count"] = json!(41);
        assert!(validate_value(&fixture).is_err());
    }

    #[test]
    fn duplicate_case_ids_are_rejected() {
        let mut fixture = base_fixture();
        let first = fixture["cases"][0].clone();
        fixture["cases"][1]["case_id"] = first["case_id"].clone();
        assert!(validate_value(&fixture).is_err());
    }

    #[test]
    fn stage_lag_must_match_the_next_stage_period() {
        let mut fixture = base_fixture();
        let case = fixture["cases"].as_array_mut().unwrap()
            .iter_mut().find(|case| case["case_id"] == "TP-02").unwrap();
        case["stages"][2]["lag_to_next_quarters"] = json!(4);
        assert!(validate_value(&fixture).is_err());
    }

    #[test]
    fn historical_lost_or_not_yet_due_data_is_not_treated_as_zero() {
        let mut fixture = base_fixture();
        let case = fixture["cases"].as_array_mut().unwrap()
            .iter_mut().find(|case| case["case_id"] == "TP-11").unwrap();
        assert!(case["historical_outcomes"][3]["count"].is_null());
        assert_eq!(case["historical_outcomes"][3]["followup_status"], "not_yet_due");
        assert!(validate_value(&fixture).is_ok());
    }
}
