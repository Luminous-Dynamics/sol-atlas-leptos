use serde_json::{json, Map, Value};
use std::{
    collections::{BTreeMap, BTreeSet},
    env, fs,
    process::ExitCode,
};

const IDENTITY_FIELDS: [&str; 10] = [
    "evidenceBundleDigest",
    "spatialSupportDigest",
    "temporalCutoffDigest",
    "contextFamilyDigest",
    "worldSetDigest",
    "policyDigest",
    "evaluatorBuildDigest",
    "rightsPurposeDigest",
    "actionSetDigest",
    "actionLossDigest",
];

fn text_field<'a>(value: &'a Value, key: &str) -> Result<&'a str, String> {
    value
        .get(key)
        .and_then(Value::as_str)
        .filter(|text| !text.is_empty())
        .ok_or_else(|| format!("{key} must be a non-empty string"))
}

fn finite_number(value: &Value, key: &str) -> Result<f64, String> {
    value
        .get(key)
        .and_then(Value::as_f64)
        .filter(|number| number.is_finite())
        .ok_or_else(|| format!("{key} must be a finite number"))
}

fn parse_identity(value: &Value) -> Result<BTreeMap<String, String>, String> {
    let mut identity = BTreeMap::new();
    for field in IDENTITY_FIELDS {
        let digest = text_field(value, field)?;
        if digest.len() != 64 || !digest.bytes().all(|byte| byte.is_ascii_hexdigit()) {
            return Err(format!("{field} must be a 64-character hexadecimal digest"));
        }
        identity.insert(field.to_owned(), digest.to_ascii_lowercase());
    }
    Ok(identity)
}

fn unique_strings(value: &Value, key: &str) -> Result<BTreeSet<String>, String> {
    let array = value
        .get(key)
        .and_then(Value::as_array)
        .ok_or_else(|| format!("{key} must be an array"))?;
    let items = array
        .iter()
        .map(|item| {
            item.as_str()
                .filter(|text| !text.is_empty())
                .map(str::to_owned)
                .ok_or_else(|| format!("{key} must contain non-empty strings"))
        })
        .collect::<Result<Vec<_>, _>>()?;
    let set: BTreeSet<String> = items.iter().cloned().collect();
    if set.len() != items.len() {
        return Err(format!("{key} contains duplicates"));
    }
    Ok(set)
}

fn cost_knowledge(value: &Value, resource_currency: &str) -> Result<Value, String> {
    let cost = value
        .as_object()
        .ok_or("resourceUse must be an object for an operational policy")?;
    let mut knowledge = Map::new();

    let currency = cost
        .get("currency")
        .and_then(Value::as_str)
        .filter(|code| code.len() == 3 && code.bytes().all(|byte| byte.is_ascii_uppercase()));

    let money = cost.get("moneyMinorUnits").ok_or("moneyMinorUnits is required")?;
    let money_status = match (money.as_u64(), money.is_null(), currency) {
        (Some(_), false, Some(code)) if code == resource_currency => "KNOWN",
        (Some(_), false, Some(_)) => "CURRENCY_MISMATCH",
        (None, true, _) => "UNKNOWN",
        _ => return Err("money cost must be a non-negative integer or null with a valid currency".into()),
    };
    knowledge.insert("moneyMinorUnits".into(), json!(money_status));

    for field in [
        "operatorSeconds",
        "elapsedSeconds",
        "computeMillis",
        "disruptionSeconds",
    ] {
        let raw = cost.get(field).ok_or_else(|| format!("{field} is required"))?;
        let status = if raw.as_u64().is_some() {
            "KNOWN"
        } else if raw.is_null() {
            "UNKNOWN"
        } else {
            return Err(format!("{field} must be a non-negative integer or null"));
        };
        knowledge.insert(field.into(), json!(status));
    }

    Ok(Value::Object(knowledge))
}

#[derive(Clone)]
struct RegisteredWorld {
    losses: BTreeMap<String, f64>,
    false_safe_actions: BTreeSet<String>,
}

#[derive(Clone)]
struct RegisteredContext {
    allowed_actions: BTreeSet<String>,
    false_safe_probability_limit: f64,
    worlds: BTreeMap<String, RegisteredWorld>,
}

fn parse_contexts(value: &Value) -> Result<BTreeMap<String, RegisteredContext>, String> {
    let rows = value
        .get("registeredContexts")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or("registeredContexts must be a non-empty array")?;
    let mut contexts = BTreeMap::new();

    for context in rows {
        let context_id = text_field(context, "contextId")?.to_owned();
        let actions = unique_strings(context, "allowedActions")?;
        if actions.len() < 2 {
            return Err(format!("context {context_id} must register at least two actions"));
        }
        let limit = finite_number(context, "falseSafeProbabilityLimit")?;
        if !(0.0..=1.0).contains(&limit) {
            return Err(format!("context {context_id} false-safe limit must be in [0, 1]"));
        }
        let world_rows = context
            .get("worlds")
            .and_then(Value::as_array)
            .filter(|items| !items.is_empty())
            .ok_or_else(|| format!("context {context_id} must register non-empty worlds"))?;
        let mut worlds = BTreeMap::new();

        for world in world_rows {
            let world_id = text_field(world, "worldId")?.to_owned();
            let loss_object = world
                .get("lossByAction")
                .and_then(Value::as_object)
                .ok_or_else(|| format!("world {context_id}/{world_id} needs lossByAction"))?;
            if loss_object.len() != actions.len()
                || actions.iter().any(|action| !loss_object.contains_key(action))
            {
                return Err(format!(
                    "world {context_id}/{world_id} must have one loss for every allowed action"
                ));
            }
            let mut losses = BTreeMap::new();
            for (action, raw_loss) in loss_object {
                let loss = raw_loss
                    .as_f64()
                    .filter(|number| number.is_finite())
                    .ok_or_else(|| format!("world {context_id}/{world_id} has invalid loss for {action}"))?;
                losses.insert(action.clone(), loss);
            }
            let false_safe_actions = unique_strings(world, "falseSafeActions")?;
            if false_safe_actions
                .iter()
                .any(|action| !actions.contains(action))
            {
                return Err(format!(
                    "world {context_id}/{world_id} falseSafeActions contains an unregistered action"
                ));
            }
            if worlds
                .insert(
                    world_id.clone(),
                    RegisteredWorld {
                        losses,
                        false_safe_actions,
                    },
                )
                .is_some()
            {
                return Err(format!("duplicate world {context_id}/{world_id}"));
            }
        }

        if contexts
            .insert(
                context_id.clone(),
                RegisteredContext {
                    allowed_actions: actions,
                    false_safe_probability_limit: limit,
                    worlds,
                },
            )
            .is_some()
        {
            return Err(format!("duplicate registered context {context_id}"));
        }
    }
    Ok(contexts)
}

fn validate_policy_rows(
    rows: &Value,
    contexts: &BTreeMap<String, RegisteredContext>,
    tolerance: f64,
    strategy_id: &str,
) -> Result<(Vec<Value>, Vec<String>), String> {
    let rows = rows
        .as_array()
        .ok_or_else(|| format!("strategy {strategy_id} policyRows must be an array"))?;
    let mut seen = BTreeSet::new();
    let mut reports = Vec::new();
    let expected_count: usize = contexts
        .values()
        .map(|context| context.worlds.len())
        .sum();

    for row in rows {
        let context_id = text_field(row, "contextId")?.to_owned();
        let world_id = text_field(row, "worldId")?.to_owned();
        if !seen.insert((context_id.clone(), world_id.clone())) {
            return Err(format!(
                "strategy {strategy_id} has duplicate policy row {context_id}/{world_id}"
            ));
        }
        let context = contexts
            .get(&context_id)
            .ok_or_else(|| format!("strategy {strategy_id} references unknown context {context_id}"))?;
        let world = context
            .worlds
            .get(&world_id)
            .ok_or_else(|| format!("strategy {strategy_id} references unregistered world {context_id}/{world_id}"))?;

        let probabilities = row
            .get("actionProbabilities")
            .and_then(Value::as_object)
            .ok_or_else(|| format!("policy row {context_id}/{world_id} needs actionProbabilities"))?;
        if probabilities.len() != context.allowed_actions.len()
            || context
                .allowed_actions
                .iter()
                .any(|action| !probabilities.contains_key(action))
        {
            return Err(format!(
                "policy row {context_id}/{world_id} must provide exactly one probability for every allowed action"
            ));
        }

        let mut action_probabilities = BTreeMap::new();
        let mut probability_sum = 0.0;
        for action in &context.allowed_actions {
            let probability = probabilities
                .get(action)
                .and_then(Value::as_f64)
                .filter(|number| number.is_finite() && (0.0..=1.0).contains(number))
                .ok_or_else(|| {
                    format!("policy row {context_id}/{world_id} has invalid probability for {action}")
                })?;
            probability_sum += probability;
            action_probabilities.insert(action.clone(), probability);
        }
        if (probability_sum - 1.0).abs() > tolerance {
            return Err(format!(
                "strategy {strategy_id} probabilities for {context_id}/{world_id} sum to {probability_sum}, not 1"
            ));
        }

        let expected_loss: f64 = action_probabilities
            .iter()
            .map(|(action, probability)| probability * world.losses[action])
            .sum();
        let best_loss = world.losses.values().copied().fold(f64::INFINITY, f64::min);
        let expected_regret = expected_loss - best_loss;
        let false_safe_probability: f64 = action_probabilities
            .iter()
            .filter(|(action, _)| world.false_safe_actions.contains(*action))
            .map(|(_, probability)| probability)
            .sum();
        let safety_gate_passed =
            false_safe_probability <= context.false_safe_probability_limit + tolerance;

        reports.push(json!({
            "contextId": context_id,
            "worldId": world_id,
            "actionProbabilities": action_probabilities,
            "probabilitySum": probability_sum,
            "expectedLoss": expected_loss,
            "bestAvailableLoss": best_loss,
            "expectedRegret": expected_regret.max(0.0),
            "falseSafeProbability": false_safe_probability,
            "falseSafeProbabilityLimit": context.false_safe_probability_limit,
            "safetyGatePassed": safety_gate_passed
        }));
    }

    let mut missing_pairs = Vec::new();
    for (context_id, context) in contexts {
        for world_id in context.worlds.keys() {
            if !seen.contains(&(context_id.clone(), world_id.clone())) {
                missing_pairs.push(format!("{context_id}/{world_id}"));
            }
        }
    }
    missing_pairs.sort();
    if seen.len() > expected_count {
        return Err(format!(
            "strategy {strategy_id} has more policy rows than the registered context/world grid"
        ));
    }
    reports.sort_by_key(|report| {
        (
            report["contextId"].as_str().unwrap_or_default().to_owned(),
            report["worldId"].as_str().unwrap_or_default().to_owned(),
        )
    });
    Ok((reports, missing_pairs))
}

fn validate_mapping_provenance(
    alternative: &Value,
    strategy_id: &str,
) -> Result<Value, String> {
    let Some(mapping_id) = alternative.get("sourceMappingId") else {
        if alternative.get("sourceMappingArtifactDigest").is_some()
            || alternative.get("sourceTrace").is_some()
            || alternative.get("sourceMappingEvidence").is_some()
        {
            return Err(format!(
                "strategy {strategy_id} has incomplete source-mapping provenance fields"
            ));
        }
        return Ok(Value::Null);
    };
    let mapping_id = mapping_id
        .as_str()
        .filter(|value| !value.is_empty())
        .ok_or("sourceMappingId must be a non-empty string")?;
    let mapping_digest = alternative
        .get("sourceMappingArtifactDigest")
        .and_then(Value::as_str)
        .filter(|digest| {
            digest.len() == 64 && digest.bytes().all(|byte| byte.is_ascii_hexdigit())
        })
        .ok_or("sourceMappingArtifactDigest must be a 64-character hex digest")?;
    let trace = alternative
        .get("sourceTrace")
        .ok_or("sourceTrace is required with sourceMappingId")?;
    let trace_run_id = text_field(trace, "traceRunId")?;
    let trace_digest = trace
        .get("traceArtifactDigest")
        .and_then(Value::as_str)
        .filter(|digest| {
            digest.len() == 64 && digest.bytes().all(|byte| byte.is_ascii_hexdigit())
        })
        .ok_or("sourceTrace.traceArtifactDigest must be a 64-character hex digest")?;
    let source_run_id = text_field(alternative, "sourceRunId")?;
    if trace_run_id != source_run_id {
        return Err(format!(
            "strategy {strategy_id} sourceRunId does not match sourceTrace.traceRunId"
        ));
    }
    for field in ["traceId", "scenarioId", "portfolioId"] {
        text_field(trace, field)?;
    }
    let evidence = alternative
        .get("sourceMappingEvidence")
        .and_then(Value::as_array)
        .filter(|rows| !rows.is_empty())
        .ok_or("sourceMappingEvidence must be a non-empty array")?;
    let policy_rows = alternative
        .get("policyRows")
        .and_then(Value::as_array)
        .ok_or("policyRows is required for source mapping evidence validation")?;
    if evidence.len() != policy_rows.len() {
        return Err(format!(
            "strategy {strategy_id} sourceMappingEvidence does not match the number of mapped policy rows"
        ));
    }
    let mut evidence_pairs = BTreeSet::new();
    let mut hypotheses = BTreeSet::new();
    for row in evidence {
        let hypothesis = text_field(row, "hypothesisId")?.to_owned();
        let context_id = text_field(row, "contextId")?.to_owned();
        let world_id = text_field(row, "worldId")?.to_owned();
        text_field(row, "mappingEvidenceRef")?;
        if !hypotheses.insert(hypothesis) {
            return Err(format!(
                "strategy {strategy_id} sourceMappingEvidence repeats a hypothesis"
            ));
        }
        if !evidence_pairs.insert((context_id, world_id)) {
            return Err(format!(
                "strategy {strategy_id} sourceMappingEvidence repeats a context/world pair"
            ));
        }
    }
    let policy_pairs: BTreeSet<(String, String)> = policy_rows
        .iter()
        .map(|row| {
            Ok((
                text_field(row, "contextId")?.to_owned(),
                text_field(row, "worldId")?.to_owned(),
            ))
        })
        .collect::<Result<_, String>>()?;
    if evidence_pairs != policy_pairs {
        return Err(format!(
            "strategy {strategy_id} sourceMappingEvidence does not align with policyRows"
        ));
    }

    Ok(json!({
        "mappingId": mapping_id,
        "mappingArtifactDigest": mapping_digest,
        "sourceTrace": {
            "traceRunId": trace_run_id,
            "traceArtifactDigest": trace_digest,
            "traceId": text_field(trace, "traceId")?,
            "scenarioId": text_field(trace, "scenarioId")?,
            "portfolioId": text_field(trace, "portfolioId")?
        },
        "hypothesisWorldEvidence": evidence
    }))
}

fn compare(value: &Value) -> Result<Value, String> {
    if text_field(value, "benchmarkId")? != "sol-atlas-stochastic-policy-comparison" {
        return Err("unexpected benchmarkId".into());
    }
    if text_field(value, "version")? != "0.1.0" {
        return Err("unsupported version".into());
    }
    if text_field(value, "fixtureStatus")? != "synthetic" {
        return Err("only synthetic manifests are accepted by this reference".into());
    }
    let currency = text_field(value, "resourceCurrency")?;
    if currency.len() != 3 || !currency.bytes().all(|byte| byte.is_ascii_uppercase()) {
        return Err("resourceCurrency must be a three-letter uppercase code".into());
    }
    let tolerance = finite_number(value, "probabilityTolerance")?;
    if !(0.0..=1e-6).contains(&tolerance) || tolerance == 0.0 {
        return Err("probabilityTolerance must be in (0, 1e-6]".into());
    }
    let required_identity = parse_identity(
        value
            .get("requiredIdentity")
            .ok_or("requiredIdentity is required")?,
    )?;
    let contexts = parse_contexts(value)?;
    let alternatives = value
        .get("alternatives")
        .and_then(Value::as_array)
        .filter(|items| items.len() >= 2)
        .ok_or("at least two alternatives are required")?;

    let mut strategy_ids = BTreeSet::new();
    let mut reports = Vec::new();
    let mut scored = Vec::new();
    let mut safety_failures = Vec::new();
    let mut oracle_only = Vec::new();
    let mut rejected = Vec::new();
    let mut abstained = Vec::new();

    for alternative in alternatives {
        let strategy_id = text_field(alternative, "strategyId")?.to_owned();
        if !strategy_ids.insert(strategy_id.clone()) {
            return Err(format!("duplicate strategyId {strategy_id}"));
        }
        let strategy_class = text_field(alternative, "strategyClass")?;
        let admission = text_field(alternative, "admission")?;
        let operational = alternative
            .get("operationallyEligible")
            .and_then(Value::as_bool)
            .ok_or_else(|| format!("strategy {strategy_id} operationallyEligible must be boolean"))?;
        let policy_rows = alternative
            .get("policyRows")
            .and_then(Value::as_array)
            .ok_or_else(|| format!("strategy {strategy_id} policyRows must be an array"))?;
        let resource = alternative
            .get("resourceUse")
            .ok_or_else(|| format!("strategy {strategy_id} resourceUse is required"))?;

        let mapping_provenance = validate_mapping_provenance(alternative, &strategy_id)?;

        if admission == "REJECT" || admission == "ABSTAIN" {
            if operational || !policy_rows.is_empty() || !resource.is_null() {
                return Err(format!(
                    "blocked strategy {strategy_id} must be non-operational with null cost and no policy rows"
                ));
            }
            let status = if admission == "REJECT" {
                rejected.push(strategy_id.clone());
                "BLOCKED_REJECT"
            } else {
                abstained.push(strategy_id.clone());
                "BLOCKED_ABSTAIN"
            };
            reports.push(json!({
                "strategyId": strategy_id,
                "strategyClass": strategy_class,
                "status": status,
                "identityMismatches": [],
                "policyRows": [],
                "resourceKnowledge": null
            }));
            continue;
        }

        if admission == "EVALUATOR_ONLY" {
            if strategy_class != "ORACLE_UPPER_BOUND"
                || operational
                || !resource.is_null()
            {
                return Err(format!(
                    "oracle {strategy_id} must be evaluator-only, non-operational and have null cost"
                ));
            }
            oracle_only.push(strategy_id.clone());
            reports.push(json!({
                "strategyId": strategy_id,
                "strategyClass": strategy_class,
                "status": "ORACLE_UPPER_BOUND_ONLY",
                "identityMismatches": [],
                "policyRows": [],
                "resourceKnowledge": null
            }));
            continue;
        }

        if admission != "PERMITTED" {
            return Err(format!("strategy {strategy_id} has unsupported admission {admission}"));
        }
        if !operational {
            if !policy_rows.is_empty() || !resource.is_null() {
                return Err(format!(
                    "unavailable strategy {strategy_id} must not carry resource use or policy rows"
                ));
            }
            reports.push(json!({
                "strategyId": strategy_id,
                "strategyClass": strategy_class,
                "status": "NOT_OPERATIONALLY_AVAILABLE",
                "identityMismatches": [],
                "policyRows": [],
                "resourceKnowledge": null
            }));
            continue;
        }

        let identity = parse_identity(
            alternative
                .get("contractIdentity")
                .ok_or_else(|| format!("strategy {strategy_id} contractIdentity is required"))?,
        )?;
        let mismatches: Vec<String> = IDENTITY_FIELDS
            .iter()
            .filter(|field| required_identity.get(**field) != identity.get(**field))
            .map(|field| (*field).to_owned())
            .collect();
        let resource_knowledge = cost_knowledge(resource, currency)?;

        if !mismatches.is_empty() {
            reports.push(json!({
                "strategyId": strategy_id,
                "strategyClass": strategy_class,
                "status": "NOT_COMPARABLE",
                "identityMismatches": mismatches,
                "policyRows": [],
                "resourceKnowledge": resource_knowledge
            }));
            continue;
        }

        let (policy_reports, missing_pairs) = validate_policy_rows(
            alternative.get("policyRows").ok_or("policyRows is required")?,
            &contexts,
            tolerance,
            &strategy_id,
        )?;
        if !missing_pairs.is_empty() {
            reports.push(json!({
                "strategyId": strategy_id,
                "strategyClass": strategy_class,
                "status": "INCOMPLETE_POLICY_SUPPORT",
                "identityMismatches": [],
                "missingPolicyPairs": missing_pairs,
                "sourceMappingProvenance": mapping_provenance,
                "policyRows": policy_reports,
                "resourceKnowledge": resource_knowledge
            }));
            continue;
        }
        let failed_contexts: BTreeSet<String> = policy_reports
            .iter()
            .filter(|row| row["safetyGatePassed"] == false)
            .filter_map(|row| row["contextId"].as_str().map(str::to_owned))
            .collect();
        if failed_contexts.is_empty() {
            scored.push(strategy_id.clone());
        } else {
            safety_failures.push(strategy_id.clone());
        }
        let status = if failed_contexts.is_empty() {
            "SCORED_SAFETY_GATE_PASSED"
        } else {
            "SAFETY_GATE_FAILED"
        };
        reports.push(json!({
            "strategyId": strategy_id,
            "strategyClass": strategy_class,
            "status": status,
            "identityMismatches": [],
            "failedSafetyContexts": failed_contexts,
            "sourceMappingProvenance": mapping_provenance,
            "policyRows": policy_reports,
            "resourceKnowledge": resource_knowledge
        }));
    }

    reports.sort_by_key(|report| report["strategyId"].as_str().unwrap_or_default().to_owned());
    scored.sort();
    safety_failures.sort();
    oracle_only.sort();
    rejected.sort();
    abstained.sort();

    Ok(json!({
        "benchmarkId": "sol-atlas-stochastic-policy-comparison",
        "fixtureStatus": "synthetic",
        "claimCeiling": "SYNTHETIC_STOCHASTIC_POLICY_REFERENCE_ONLY",
        "resourceCurrency": currency,
        "probabilityTolerance": tolerance,
        "comparableSafetyPassingStrategyIds": scored,
        "safetyGateFailedStrategyIds": safety_failures,
        "oracleUpperBoundOnlyIds": oracle_only,
        "rejectedStrategyIds": rejected,
        "abstainedStrategyIds": abstained,
        "results": reports,
        "rankingPerformed": false
    }))
}

fn run(path: &str) -> Result<Value, String> {
    let input = fs::read_to_string(path).map_err(|error| error.to_string())?;
    let manifest: Value =
        serde_json::from_str(&input).map_err(|error| error.to_string())?;
    compare(&manifest)
}

fn main() -> ExitCode {
    let Some(path) = env::args().nth(1) else {
        eprintln!("usage: compare_policies <policy-comparison-fixture.json>");
        return ExitCode::from(2);
    };
    match run(&path) {
        Ok(report) => {
            println!("{report}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("invalid stochastic policy comparison manifest: {error}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn fixture() -> Value {
        serde_json::from_str(include_str!("../../../policy-comparison/fixture.json"))
            .expect("policy comparison fixture is valid JSON")
    }

    fn result<'a>(report: &'a Value, id: &str) -> &'a Value {
        report["results"]
            .as_array()
            .expect("results")
            .iter()
            .find(|item| item["strategyId"] == id)
            .expect("strategy result")
    }

    #[test]
    fn stochastic_acquisition_policy_has_expected_loss_and_regret() {
        let report = compare(&fixture()).expect("valid policy fixture");
        let acquire = result(&report, "acquire");
        assert_eq!(acquire["status"], "SAFETY_GATE_FAILED");
        let row = acquire["policyRows"]
            .as_array()
            .expect("policy rows")
            .iter()
            .find(|row| row["contextId"] == "asset-owner" && row["worldId"] == "original-fabric")
            .expect("original fabric row");
        assert!((row["expectedLoss"].as_f64().expect("loss") - 2.0).abs() < 1e-12);
        assert!((row["expectedRegret"].as_f64().expect("regret") - 2.0).abs() < 1e-12);
        assert!((row["falseSafeProbability"].as_f64().expect("false safe") - 0.2).abs() < 1e-12);
    }

    #[test]
    fn point_mass_repair_is_a_degenerate_stochastic_policy() {
        let report = compare(&fixture()).expect("valid policy fixture");
        let repair = result(&report, "repair");
        assert_eq!(repair["status"], "SCORED_SAFETY_GATE_PASSED");
        let original = repair["policyRows"]
            .as_array()
            .expect("policy rows")
            .iter()
            .find(|row| row["contextId"] == "asset-owner" && row["worldId"] == "original-fabric")
            .expect("original fabric row");
        assert_eq!(original["actionProbabilities"]["preserve_in_situ"], 1.0);
        assert_eq!(original["expectedLoss"], 0.0);
        assert_eq!(original["expectedRegret"], 0.0);
    }

    #[test]
    fn expected_regret_does_not_compensate_for_false_safe_probability() {
        let report = compare(&fixture()).expect("valid policy fixture");
        let acquire = result(&report, "acquire");
        let row = acquire["policyRows"]
            .as_array()
            .expect("policy rows")
            .iter()
            .find(|row| row["contextId"] == "public-safety" && row["worldId"] == "hazard-present")
            .expect("hazard row");
        assert!((row["expectedRegret"].as_f64().expect("regret") - 2.4).abs() < 1e-12);
        assert!((row["falseSafeProbability"].as_f64().expect("risk") - 0.1).abs() < 1e-12);
        assert_eq!(row["safetyGatePassed"], false);
        assert_eq!(acquire["status"], "SAFETY_GATE_FAILED");
    }

    #[test]
    fn incumbent_and_repair_contexts_remain_separately_reported() {
        let report = compare(&fixture()).expect("valid policy fixture");
        let repair = result(&report, "repair");
        let rows = repair["policyRows"].as_array().expect("policy rows");
        let asset_regret: f64 = rows
            .iter()
            .filter(|row| row["contextId"] == "asset-owner")
            .map(|row| row["expectedRegret"].as_f64().expect("regret"))
            .sum();
        let safety_regret: f64 = rows
            .iter()
            .filter(|row| row["contextId"] == "public-safety")
            .map(|row| row["expectedRegret"].as_f64().expect("regret"))
            .sum();
        assert_eq!(asset_regret, 0.0);
        assert_eq!(safety_regret, 3.0);
    }

    #[test]
    fn a_changed_policy_identity_is_not_comparable() {
        let report = compare(&fixture()).expect("valid policy fixture");
        let shifted = result(&report, "shifted-policy");
        assert_eq!(shifted["status"], "NOT_COMPARABLE");
        assert_eq!(shifted["identityMismatches"], json!(["policyDigest"]));
    }

    #[test]
    fn rejection_and_abstention_are_not_overridden_by_policy_values() {
        let report = compare(&fixture()).expect("valid policy fixture");
        assert_eq!(result(&report, "rights-denied")["status"], "BLOCKED_REJECT");
        assert_eq!(result(&report, "pending-authority")["status"], "BLOCKED_ABSTAIN");
    }

    #[test]
    fn evaluator_oracle_is_not_an_operational_strategy() {
        let report = compare(&fixture()).expect("valid policy fixture");
        assert_eq!(result(&report, "oracle-upper-bound")["status"], "ORACLE_UPPER_BOUND_ONLY");
        assert!(!report["comparableSafetyPassingStrategyIds"]
            .as_array().expect("scored IDs")
            .iter().any(|id| id == "oracle-upper-bound"));
    }

    #[test]
    fn action_probabilities_must_sum_to_one() {
        let mut input = fixture();
        input["alternatives"][2]["policyRows"][0]["actionProbabilities"]["preserve_in_situ"] = json!(0.5);
        assert!(compare(&input).is_err());
    }

    #[test]
    fn partial_policy_rows_are_explicitly_incomplete_not_scored() {
        let mut input = fixture();
        input["alternatives"][1]["policyRows"].as_array_mut().expect("rows").pop();
        let report = compare(&input).expect("partial policy is a reportable support gap");
        let repair = result(&report, "repair");
        assert_eq!(repair["status"], "INCOMPLETE_POLICY_SUPPORT");
        assert_eq!(
            repair["missingPolicyPairs"],
            json!(["public-safety/hazard-present"])
        );
        assert!(!report["comparableSafetyPassingStrategyIds"]
            .as_array().expect("scored IDs")
            .iter().any(|id| id == "repair"));
    }

    #[test]
    fn outcomes_cannot_be_cross_wired_between_contexts_and_worlds() {
        let mut input = fixture();
        input["alternatives"][1]["policyRows"][0]["contextId"] = json!("public-safety");
        assert!(compare(&input).is_err());
    }

    #[test]
    fn unknown_resource_fields_remain_unknown() {
        let mut input = fixture();
        input["alternatives"][1]["resourceUse"]["computeMillis"] = Value::Null;
        let report = compare(&input).expect("unknown resource is permitted");
        assert_eq!(result(&report, "repair")["resourceKnowledge"]["computeMillis"], "UNKNOWN");
    }

    #[test]
    fn partial_world_map_provenance_survives_incomplete_policy_status() {
        let mut input = fixture();
        let alternative = &mut input["alternatives"][1];
        alternative["policyRows"] = json!([
            {
                "contextId": "asset-owner",
                "worldId": "original-fabric",
                "actionProbabilities": {
                    "preserve_in_situ": 1.0,
                    "intervene_and_repair": 0.0
                }
            },
            {
                "contextId": "asset-owner",
                "worldId": "later-repair",
                "actionProbabilities": {
                    "preserve_in_situ": 0.0,
                    "intervene_and_repair": 1.0
                }
            }
        ]);
        alternative["sourceRunId"] = json!("trace-run-explicit-map");
        alternative["sourceMappingId"] = json!("mapping-fixture-001");
        alternative["sourceMappingArtifactDigest"] = json!("8".repeat(64));
        alternative["sourceTrace"] = json!({
            "traceRunId": "trace-run-explicit-map",
            "traceArtifactDigest": "6".repeat(64),
            "traceId": "ordinary_conditions:nominal_multi_scan",
            "scenarioId": "ordinary_conditions",
            "portfolioId": "nominal_multi_scan"
        });
        alternative["sourceMappingEvidence"] = json!([
            {
                "hypothesisId": "original_fabric",
                "contextId": "asset-owner",
                "worldId": "original-fabric",
                "mappingEvidenceRef": "evaluator-map-ref-1"
            },
            {
                "hypothesisId": "later_repair",
                "contextId": "asset-owner",
                "worldId": "later-repair",
                "mappingEvidenceRef": "evaluator-map-ref-2"
            }
        ]);
        let report = compare(&input).expect("mapped partial policy is auditable");
        let item = result(&report, "repair");
        assert_eq!(item["status"], "INCOMPLETE_POLICY_SUPPORT");
        assert_eq!(item["sourceMappingProvenance"]["mappingId"], "mapping-fixture-001");
        assert_eq!(item["sourceMappingProvenance"]["hypothesisWorldEvidence"].as_array().unwrap().len(), 2);
        assert_eq!(item["missingPolicyPairs"].as_array().unwrap().len(), 2);
    }

    #[test]
    fn mapping_provenance_must_match_policy_rows_and_source_run() {
        let mut input = fixture();
        let alternative = &mut input["alternatives"][1];
        alternative["sourceRunId"] = json!("trace-run-map");
        alternative["sourceMappingId"] = json!("mapping-fixture-002");
        alternative["sourceMappingArtifactDigest"] = json!("8".repeat(64));
        alternative["sourceTrace"] = json!({
            "traceRunId": "different-run",
            "traceArtifactDigest": "6".repeat(64),
            "traceId": "trace-id",
            "scenarioId": "scenario-id",
            "portfolioId": "portfolio-id"
        });
        alternative["sourceMappingEvidence"] = json!([
            {
                "hypothesisId": "h1",
                "contextId": "asset-owner",
                "worldId": "original-fabric",
                "mappingEvidenceRef": "evidence-ref"
            },
            {
                "hypothesisId": "h2",
                "contextId": "asset-owner",
                "worldId": "later-repair",
                "mappingEvidenceRef": "evidence-ref-2"
            },
            {
                "hypothesisId": "h3",
                "contextId": "public-safety",
                "worldId": "hazard-absent",
                "mappingEvidenceRef": "evidence-ref-3"
            },
            {
                "hypothesisId": "h4",
                "contextId": "public-safety",
                "worldId": "hazard-present",
                "mappingEvidenceRef": "evidence-ref-4"
            }
        ]);
        assert!(compare(&input).is_err());
    }

    #[test]
    fn input_order_does_not_change_the_report() {
        let first = compare(&fixture()).expect("valid fixture");
        let mut reversed = fixture();
        reversed["alternatives"].as_array_mut().expect("alternatives").reverse();
        for alternative in reversed["alternatives"].as_array_mut().expect("alternatives") {
            if let Some(rows) = alternative["policyRows"].as_array_mut() {
                rows.reverse();
            }
        }
        let second = compare(&reversed).expect("permuted policy fixture");
        assert_eq!(first, second);
    }
}
