use serde_json::{Value, json};
use std::{collections::{BTreeMap, BTreeSet}, env, fs, process::ExitCode};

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
    value.get(key).and_then(Value::as_str)
        .filter(|text| !text.is_empty())
        .ok_or_else(|| format!("{key} must be a non-empty string"))
}

fn parse_identity(value: &Value) -> Result<BTreeMap<String, String>, String> {
    let mut parsed = BTreeMap::new();
    for field in IDENTITY_FIELDS {
        let digest = text_field(value, field)?;
        if digest.len() != 64 || !digest.bytes().all(|byte| byte.is_ascii_hexdigit()) {
            return Err(format!("{field} must be a 64-character hexadecimal digest"));
        }
        parsed.insert(field.to_owned(), digest.to_ascii_lowercase());
    }
    Ok(parsed)
}

fn list_strings(value: &Value, key: &str) -> Result<Vec<String>, String> {
    let array = value.get(key).and_then(Value::as_array)
        .ok_or_else(|| format!("{key} must be an array"))?;
    let strings = array.iter().map(|item| {
        item.as_str().filter(|text| !text.is_empty())
            .map(str::to_owned)
            .ok_or_else(|| format!("{key} must contain non-empty strings"))
    }).collect::<Result<Vec<_>, _>>()?;
    let unique: BTreeSet<&str> = strings.iter().map(String::as_str).collect();
    if unique.len() != strings.len() {
        return Err(format!("{key} contains duplicate values"));
    }
    Ok(strings)
}

fn cost_knowledge(value: &Value, currency: &str) -> Result<Value, String> {
    let Some(cost) = value.as_object() else {
        return Err("resourceUse must be an object for an operational alternative".into());
    };
    let money = cost.get("moneyMinorUnits").ok_or("moneyMinorUnits is required")?;
    let currency_value = cost.get("currency").ok_or("currency is required")?;
    let money_status = match money.as_u64() {
        Some(_) if currency_value.as_str() == Some(currency) => "COMPARABLE",
        Some(_) => "CURRENCY_MISMATCH",
        None if money.is_null() => "UNKNOWN",
        None => return Err("moneyMinorUnits must be a non-negative integer or null".into()),
    };
    let mut dimensions = serde_json::Map::new();
    dimensions.insert("moneyMinorUnits".into(), json!(money_status));
    for (field, status_name) in [
        ("operatorSeconds", "operatorSeconds"),
        ("elapsedSeconds", "elapsedSeconds"),
        ("computeMillis", "computeMillis"),
        ("disruptionSeconds", "disruptionSeconds"),
    ] {
        let raw = cost.get(field).ok_or_else(|| format!("{field} is required"))?;
        let status = if raw.as_u64().is_some() {
            "KNOWN"
        } else if raw.is_null() {
            "UNKNOWN"
        } else {
            return Err(format!("{field} must be a non-negative integer or null"));
        };
        dimensions.insert(status_name.into(), json!(status));
    }
    Ok(Value::Object(dimensions))
}

fn validate_outcome_grid(
    outcomes: &Value,
    contexts: &BTreeMap<String, BTreeSet<String>>,
    context_worlds: &BTreeMap<String, BTreeSet<String>>,
    strategy_id: &str,
) -> Result<Vec<Value>, String> {
    let rows = outcomes.as_array()
        .ok_or_else(|| format!("strategy {strategy_id} outcomes must be an array"))?;
    let mut seen = BTreeSet::new();
    let mut normalized = Vec::new();
    for row in rows {
        let context_id = text_field(row, "contextId")?.to_owned();
        let world_id = text_field(row, "worldId")?.to_owned();
        let key = (context_id.clone(), world_id.clone());
        if !seen.insert(key) {
            return Err(format!("strategy {strategy_id} has duplicate context/world outcome"));
        }
        let allowed = contexts.get(&context_id)
            .ok_or_else(|| format!("strategy {strategy_id} references unregistered context {context_id}"))?;
        let allowed_worlds = context_worlds.get(&context_id)
            .ok_or_else(|| format!("strategy {strategy_id} context has no registered world set"))?;
        if !allowed_worlds.contains(&world_id) {
            return Err(format!(
                "strategy {strategy_id} references world {world_id} outside context {context_id}"
            ));
        }
        let selected = text_field(row, "selectedAction")?;
        if !allowed.contains(selected) {
            return Err(format!("strategy {strategy_id} selected action is outside the registered action set"));
        }
        let acceptable = list_strings(row, "acceptableActions")?;
        if acceptable.iter().any(|action| !allowed.contains(action.as_str())) {
            return Err(format!("strategy {strategy_id} acceptable action is outside the registered action set"));
        }
        if !acceptable.iter().any(|action| action == selected) {
            return Err(format!("strategy {strategy_id} selected action is not acceptable"));
        }
        let regret = row.get("regret").and_then(Value::as_f64)
            .filter(|number| number.is_finite() && *number >= 0.0)
            .ok_or_else(|| format!("strategy {strategy_id} regret must be finite and non-negative"))?;
        let false_safe = row.get("falseSafe").and_then(Value::as_bool)
            .ok_or_else(|| format!("strategy {strategy_id} falseSafe must be boolean"))?;
        normalized.push(json!({
            "contextId": context_id,
            "worldId": world_id,
            "selectedAction": selected,
            "acceptableActions": acceptable,
            "regret": regret,
            "falseSafe": false_safe
        }));
    }
    let expected_count: usize = context_worlds.values().map(BTreeSet::len).sum();
    if seen.len() != expected_count {
        return Err(format!(
            "strategy {strategy_id} has {} context/world outcomes; expected {expected_count}",
            seen.len()
        ));
    }
    normalized.sort_by_key(|item| (
        item["contextId"].as_str().unwrap_or_default().to_owned(),
        item["worldId"].as_str().unwrap_or_default().to_owned(),
    ));
    Ok(normalized)
}

fn compare(value: &Value) -> Result<Value, String> {
    if text_field(value, "benchmarkId")? != "sol-atlas-decision-alternative-comparability" {
        return Err("unexpected benchmarkId".into());
    }
    if text_field(value, "version")? != "0.1.0" {
        return Err("unsupported version".into());
    }
    if text_field(value, "fixtureStatus")? != "synthetic" {
        return Err("reference adapter accepts only the registered synthetic manifest".into());
    }
    let currency = text_field(value, "resourceCurrency")?;
    if currency.len() != 3 || !currency.bytes().all(|byte| byte.is_ascii_uppercase()) {
        return Err("resourceCurrency must be a three-letter uppercase code".into());
    }
    let required = parse_identity(value.get("requiredIdentity").ok_or("requiredIdentity is required")?)?;
    let context_rows = value.get("registeredContexts").and_then(Value::as_array)
        .filter(|items| !items.is_empty()).ok_or("registeredContexts must be non-empty")?;
    let mut contexts = BTreeMap::new();
    let mut context_worlds = BTreeMap::new();
    let worlds: BTreeSet<String> = list_strings(value, "registeredWorldIds")?.into_iter().collect();
    if worlds.is_empty() {
        return Err("registeredWorldIds must be non-empty".into());
    }
    for context in context_rows {
        let id = text_field(context, "contextId")?.to_owned();
        let actions: BTreeSet<String> = list_strings(context, "allowedActions")?.into_iter().collect();
        let registered: BTreeSet<String> = list_strings(context, "worldIds")?.into_iter().collect();
        if actions.is_empty() || registered.is_empty()
            || registered.iter().any(|world| !worlds.contains(world))
            || contexts.insert(id.clone(), actions).is_some()
            || context_worlds.insert(id.clone(), registered).is_some()
        {
            return Err(format!("duplicate, empty, or invalid registered context {id}"));
        }
    }
    let world_union: BTreeSet<String> = context_worlds.values()
        .flat_map(|ids| ids.iter().cloned())
        .collect();
    if world_union != worlds {
        return Err("registeredWorldIds must equal the union of context-specific worldIds".into());
    }
    let alternatives = value.get("alternatives").and_then(Value::as_array)
        .filter(|items| items.len() >= 2).ok_or("at least two alternatives are required")?;
    let mut strategy_ids = BTreeSet::new();
    let mut results = Vec::new();
    let mut comparable = Vec::new();
    let mut oracle_only = Vec::new();
    let mut rejected = Vec::new();
    let mut abstained = Vec::new();

    for alternative in alternatives {
        let id = text_field(alternative, "strategyId")?.to_owned();
        if !strategy_ids.insert(id.clone()) {
            return Err(format!("duplicate strategyId {id}"));
        }
        let class = text_field(alternative, "strategyClass")?;
        let admission = text_field(alternative, "admission")?;
        let operational = alternative.get("operationallyEligible").and_then(Value::as_bool)
            .ok_or_else(|| format!("strategy {id} operationallyEligible must be boolean"))?;
        let outcomes = alternative.get("outcomes").ok_or_else(|| format!("strategy {id} outcomes are required"))?;
        let empty_outcomes = outcomes.as_array().is_some_and(Vec::is_empty);

        if admission == "REJECT" || admission == "ABSTAIN" {
            if operational || !empty_outcomes || !alternative.get("resourceUse").is_some_and(Value::is_null) {
                return Err(format!("blocked strategy {id} must be non-operational with null cost and no outcomes"));
            }
            let status = if admission == "REJECT" {
                rejected.push(id.clone());
                "BLOCKED_REJECT"
            } else {
                abstained.push(id.clone());
                "BLOCKED_ABSTAIN"
            };
            results.push(json!({
                "strategyId": id,
                "strategyClass": class,
                "status": status,
                "identityMismatches": [],
                "outcomes": [],
                "resourceKnowledge": null
            }));
            continue;
        }

        let candidate_identity = parse_identity(
            alternative.get("contractIdentity")
                .ok_or_else(|| format!("strategy {id} contractIdentity is required"))?
        )?;
        let mismatches: Vec<String> = IDENTITY_FIELDS.iter()
            .filter(|field| required.get(**field) != candidate_identity.get(**field))
            .map(|field| (*field).to_owned())
            .collect();

        if admission == "EVALUATOR_ONLY" {
            if class != "ORACLE_UPPER_BOUND" || operational ||
                !alternative.get("resourceUse").is_some_and(Value::is_null) {
                return Err(format!("oracle strategy {id} must be evaluator-only, non-operational, and have null cost"));
            }
            oracle_only.push(id.clone());
            let normalized = if mismatches.is_empty() {
                validate_outcome_grid(outcomes, &contexts, &context_worlds, &id)?
            } else {
                Vec::new()
            };
            results.push(json!({
                "strategyId": id,
                "strategyClass": class,
                "status": "ORACLE_UPPER_BOUND_ONLY",
                "identityMismatches": mismatches,
                "outcomes": normalized,
                "resourceKnowledge": null
            }));
            continue;
        }

        if admission != "PERMITTED" {
            return Err(format!("strategy {id} has an unsupported admission value"));
        }
        if !operational {
            if !empty_outcomes || !alternative.get("resourceUse").is_some_and(Value::is_null) {
                return Err(format!("unavailable strategy {id} must not carry costs or outcomes"));
            }
            results.push(json!({
                "strategyId": id,
                "strategyClass": class,
                "status": "NOT_OPERATIONALLY_AVAILABLE",
                "identityMismatches": mismatches,
                "outcomes": [],
                "resourceKnowledge": null
            }));
            continue;
        }
        let resource = alternative.get("resourceUse").ok_or("resourceUse is required")?;
        let resource_knowledge = cost_knowledge(resource, currency)?;
        if !mismatches.is_empty() {
            results.push(json!({
                "strategyId": id,
                "strategyClass": class,
                "status": "NOT_COMPARABLE",
                "identityMismatches": mismatches,
                "outcomes": [],
                "resourceKnowledge": resource_knowledge
            }));
            continue;
        }
        let normalized = validate_outcome_grid(outcomes, &contexts, &worlds, &id)?;
        comparable.push(id.clone());
        results.push(json!({
            "strategyId": id,
            "strategyClass": class,
            "status": "COMPARABLE",
            "identityMismatches": [],
            "outcomes": normalized,
            "resourceKnowledge": resource_knowledge
        }));
    }
    results.sort_by_key(|item| item["strategyId"].as_str().unwrap_or_default().to_owned());
    comparable.sort();
    oracle_only.sort();
    rejected.sort();
    abstained.sort();
    Ok(json!({
        "benchmarkId": "sol-atlas-decision-alternative-comparability",
        "fixtureStatus": "synthetic",
        "claimCeiling": "SYNTHETIC_ENVELOPE_VALIDATION_ONLY",
        "comparisonIdentity": required,
        "resourceCurrency": currency,
        "comparableOperationalStrategyIds": comparable,
        "oracleUpperBoundOnlyIds": oracle_only,
        "rejectedStrategyIds": rejected,
        "abstainedStrategyIds": abstained,
        "results": results,
        "rankingPerformed": false
    }))
}

fn main() -> ExitCode {
    let Some(path) = env::args().nth(1) else {
        eprintln!("usage: compare-alternatives <manifest.json>");
        return ExitCode::from(2);
    };
    match fs::read_to_string(&path)
        .map_err(|error| error.to_string())
        .and_then(|input| serde_json::from_str::<Value>(&input).map_err(|error| error.to_string()))
        .and_then(|manifest| compare(&manifest))
    {
        Ok(report) => {
            println!("{report}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("invalid comparison manifest: {error}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn manifest() -> Value {
        serde_json::from_str(include_str!("../../../comparison/fixture.json"))
            .expect("comparison fixture is valid JSON")
    }

    fn result<'a>(report: &'a Value, id: &str) -> &'a Value {
        report["results"].as_array().expect("results").iter()
            .find(|item| item["strategyId"] == id).expect("strategy result")
    }

    #[test]
    fn compatible_repair_and_acquisition_are_admitted_without_ranking() {
        let report = compare(&manifest()).expect("valid manifest");
        assert_eq!(report["comparableOperationalStrategyIds"], json!(["acquire", "defer", "incumbent", "repair"]));
        assert_eq!(report["rankingPerformed"], false);
    }

    #[test]
    fn changed_world_set_is_not_comparable() {
        let report = compare(&manifest()).expect("valid manifest");
        let item = result(&report, "shifted-world-set");
        assert_eq!(item["status"], "NOT_COMPARABLE");
        assert_eq!(item["identityMismatches"], json!(["worldSetDigest"]));
    }

    #[test]
    fn rejected_and_abstained_strategies_remain_blocked() {
        let report = compare(&manifest()).expect("valid manifest");
        assert_eq!(result(&report, "rights-denied")["status"], "BLOCKED_REJECT");
        assert_eq!(result(&report, "pending-authority")["status"], "BLOCKED_ABSTAIN");
    }

    #[test]
    fn oracle_upper_bound_never_enters_operational_comparison_group() {
        let report = compare(&manifest()).expect("valid manifest");
        assert_eq!(result(&report, "oracle-upper-bound")["status"], "ORACLE_UPPER_BOUND_ONLY");
        assert_eq!(report["oracleUpperBoundOnlyIds"], json!(["oracle-upper-bound"]));
        assert!(!report["comparableOperationalStrategyIds"].as_array().expect("ids")
            .iter().any(|id| id == "oracle-upper-bound"));
    }

    #[test]
    fn unknown_cost_is_not_reinterpreted_as_zero() {
        let mut value = manifest();
        value["alternatives"][1]["resourceUse"]["computeMillis"] = Value::Null;
        let report = compare(&value).expect("unknown cost is allowed");
        assert_eq!(result(&report, "repair")["resourceKnowledge"]["computeMillis"], "UNKNOWN");
    }

    #[test]
    fn currency_mismatch_does_not_break_decision_comparability() {
        let report = compare(&manifest()).expect("valid manifest");
        let item = result(&report, "acquire");
        assert_eq!(item["status"], "COMPARABLE");
        assert_eq!(item["resourceKnowledge"]["moneyMinorUnits"], "CURRENCY_MISMATCH");
    }

    #[test]
    fn incomplete_world_context_grid_is_rejected() {
        let mut value = manifest();
        value["alternatives"][0]["outcomes"].as_array_mut().expect("outcomes").pop();
        assert!(compare(&value).is_err());
    }

    #[test]
    fn outcomes_must_belong_to_the_registered_worlds_for_their_context() {
        let mut value = manifest();
        value["alternatives"][0]["outcomes"][0]["worldId"] =
            json!("public-safety-boundary");
        assert!(compare(&value).is_err());
    }

    #[test]
    fn duplicate_alternative_ids_are_rejected() {
        let mut value = manifest();
        value["alternatives"][1]["strategyId"] = json!("incumbent");
        assert!(compare(&value).is_err());
    }

    #[test]
    fn selected_action_outside_registered_set_is_rejected() {
        let mut value = manifest();
        value["alternatives"][0]["outcomes"][0]["selectedAction"] = json!("invented-action");
        assert!(compare(&value).is_err());
    }
}
