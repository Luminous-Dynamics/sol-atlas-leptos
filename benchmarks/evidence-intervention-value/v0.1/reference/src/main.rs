use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, BTreeSet},
    env, fs,
    process::ExitCode,
};

fn string<'a>(value: &'a Value, key: &str) -> Result<&'a str, String> {
    value
        .get(key)
        .and_then(Value::as_str)
        .filter(|item| !item.is_empty())
        .ok_or_else(|| format!("{key} must be a non-empty string"))
}

fn number(value: &Value, key: &str) -> Result<f64, String> {
    let result = value
        .get(key)
        .and_then(Value::as_f64)
        .ok_or_else(|| format!("{key} must be a number"))?;
    if result.is_finite() {
        Ok(result)
    } else {
        Err(format!("{key} must be finite"))
    }
}

fn integer(value: &Value, key: &str) -> Result<u64, String> {
    value
        .get(key)
        .and_then(Value::as_u64)
        .ok_or_else(|| format!("{key} must be a non-negative integer"))
}

fn strings(value: &Value, key: &str) -> Result<Vec<String>, String> {
    let values = value
        .get(key)
        .and_then(Value::as_array)
        .ok_or_else(|| format!("{key} must be an array"))?;
    let result = values
        .iter()
        .map(|entry| {
            entry
                .as_str()
                .filter(|item| !item.is_empty())
                .map(str::to_owned)
                .ok_or_else(|| format!("{key} entries must be non-empty strings"))
        })
        .collect::<Result<Vec<_>, _>>()?;
    let unique: BTreeSet<&str> = result.iter().map(String::as_str).collect();
    if unique.len() != result.len() {
        return Err(format!("{key} contains duplicate values"));
    }
    Ok(result)
}

fn require_empty_blocked_case(case: &Value) -> Result<(), String> {
    for key in ["componentPair", "componentMetric", "repairCost"] {
        if !case.get(key).is_some_and(Value::is_null) {
            return Err(format!("{key} must be null when scoring is blocked"));
        }
    }
    if case
        .get("contexts")
        .and_then(Value::as_array)
        .is_none_or(|items| !items.is_empty())
    {
        return Err("contexts must be empty when scoring is blocked".into());
    }
    Ok(())
}

fn blocked_result(case_id: &str, status: &str, intervention_kind: &str) -> Value {
    json!({
        "caseId": case_id,
        "evaluationStatus": status,
        "interventionKind": intervention_kind,
        "contexts": [],
        "componentMetricImprovement": null,
        "repairCostVector": null,
        "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY"
    })
}

fn validate_component_pair(case: &Value) -> Result<(), String> {
    let pair = case
        .get("componentPair")
        .and_then(Value::as_object)
        .ok_or("componentPair must be an object for a scored case")?;
    let component_id = pair
        .get("componentId")
        .and_then(Value::as_str)
        .filter(|value| !value.is_empty())
        .ok_or("componentPair.componentId must be non-empty")?;
    let baseline = pair
        .get("baselineComponentDigest")
        .and_then(Value::as_str)
        .ok_or("baselineComponentDigest must be a string")?;
    let intervention = pair
        .get("interventionComponentDigest")
        .and_then(Value::as_str)
        .ok_or("interventionComponentDigest must be a string")?;
    if baseline == intervention {
        return Err(format!(
            "component {component_id} baseline and intervention digests must differ"
        ));
    }
    Ok(())
}

fn validate_cost_against_budget(case: &Value) -> Result<Value, String> {
    let cost = case
        .get("repairCost")
        .and_then(Value::as_object)
        .ok_or("operational repair requires a repairCost object")?;
    let scope = case
        .get("fixedScope")
        .and_then(Value::as_object)
        .ok_or("fixedScope must be an object")?;
    let budget = scope
        .get("resourceBudget")
        .and_then(Value::as_object)
        .ok_or("fixedScope.resourceBudget must be an object")?;
    let dimensions = [
        ("moneyMinorUnits", "moneyMinorUnits"),
        ("operatorSeconds", "operatorSeconds"),
        ("elapsedSeconds", "elapsedSeconds"),
        ("computeMillis", "computeMillis"),
        ("disruptionSeconds", "disruptionSeconds"),
    ];
    for (cost_key, budget_key) in dimensions {
        let used = integer(&Value::Object(cost.clone()), cost_key)?;
        let maximum = integer(&Value::Object(budget.clone()), budget_key)?;
        if used > maximum {
            return Err(format!(
                "repairCost.{cost_key} exceeds fixedScope.resourceBudget.{budget_key}"
            ));
        }
    }
    Ok(Value::Object(cost.clone()))
}

fn evaluate_context(context: &Value) -> Result<Value, String> {
    let context_id = string(context, "contextId")?;
    let allowed_actions = strings(context, "allowedActions")?;
    if allowed_actions.len() < 2 {
        return Err(format!(
            "context {context_id} needs at least two allowed actions"
        ));
    }
    let allowed: BTreeSet<&str> = allowed_actions.iter().map(String::as_str).collect();

    let baseline = context
        .get("baseline")
        .ok_or_else(|| format!("context {context_id} is missing baseline outcome"))?;
    let intervention = context
        .get("intervention")
        .ok_or_else(|| format!("context {context_id} is missing intervention outcome"))?;

    fn validate_outcome(
        outcome: &Value,
        label: &str,
        context_id: &str,
        allowed: &BTreeSet<&str>,
    ) -> Result<(String, Vec<String>), String> {
        let selected = string(outcome, "selectedAction")?.to_owned();
        let mut acceptable = strings(outcome, "acceptableActions")?;
        if acceptable
            .iter()
            .any(|action| !allowed.contains(action.as_str()))
        {
            return Err(format!(
                "context {context_id} {label} acceptableActions contains an unavailable action"
            ));
        }
        if !acceptable.contains(&selected) {
            return Err(format!(
                "context {context_id} {label} selectedAction is not in acceptableActions"
            ));
        }
        acceptable.sort();
        Ok((selected, acceptable))
    }

    let (baseline_action, baseline_set) =
        validate_outcome(baseline, "baseline", context_id, &allowed)?;
    let (intervention_action, intervention_set) =
        validate_outcome(intervention, "intervention", context_id, &allowed)?;

    let worlds = context
        .get("worlds")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or_else(|| format!("context {context_id} worlds must be non-empty"))?;
    let mut world_ids = BTreeSet::new();
    let mut world_results = Vec::new();
    let mut baseline_regrets = Vec::new();
    let mut intervention_regrets = Vec::new();
    let mut baseline_set_worst_regrets = Vec::new();
    let mut intervention_set_worst_regrets = Vec::new();
    let mut improvements = Vec::new();
    let mut baseline_false_safe_count = 0usize;
    let mut intervention_false_safe_count = 0usize;
    let mut false_safe_introduced_count = 0usize;
    let mut false_safe_removed_count = 0usize;

    for world in worlds {
        let world_id = string(world, "worldId")?;
        if !world_ids.insert(world_id.to_owned()) {
            return Err(format!(
                "context {context_id} has duplicate worldId {world_id}"
            ));
        }
        let false_safe_actions = strings(world, "falseSafeActions")?;
        if false_safe_actions
            .iter()
            .any(|action| !allowed.contains(action.as_str()))
        {
            return Err(format!(
                "world {world_id} falseSafeActions contains an unavailable action"
            ));
        }
        let losses = world
            .get("lossByAction")
            .and_then(Value::as_object)
            .ok_or_else(|| format!("world {world_id} lossByAction must be an object"))?;
        if losses.len() != allowed.len()
            || allowed.iter().any(|action| !losses.contains_key(*action))
        {
            return Err(format!(
                "world {world_id} must provide exactly one loss for every allowed action"
            ));
        }
        let mut parsed_losses = BTreeMap::<String, f64>::new();
        for (action, raw_loss) in losses {
            let loss = raw_loss
                .as_f64()
                .filter(|value| value.is_finite())
                .ok_or_else(|| format!("world {world_id} has an invalid loss for {action}"))?;
            parsed_losses.insert(action.clone(), loss);
        }
        let best_loss = parsed_losses
            .values()
            .copied()
            .fold(f64::INFINITY, f64::min);
        let baseline_regret = parsed_losses[&baseline_action] - best_loss;
        let intervention_regret = parsed_losses[&intervention_action] - best_loss;
        let baseline_set_regrets: Vec<f64> = baseline_set
            .iter()
            .map(|action| parsed_losses[action] - best_loss)
            .collect();
        let intervention_set_regrets: Vec<f64> = intervention_set
            .iter()
            .map(|action| parsed_losses[action] - best_loss)
            .collect();
        let baseline_set_min_regret = baseline_set_regrets
            .iter()
            .copied()
            .fold(f64::INFINITY, f64::min);
        let baseline_set_max_regret = baseline_set_regrets
            .iter()
            .copied()
            .fold(f64::NEG_INFINITY, f64::max);
        let intervention_set_min_regret = intervention_set_regrets
            .iter()
            .copied()
            .fold(f64::INFINITY, f64::min);
        let intervention_set_max_regret = intervention_set_regrets
            .iter()
            .copied()
            .fold(f64::NEG_INFINITY, f64::max);

        let baseline_false_safe = false_safe_actions.contains(&baseline_action);
        let intervention_false_safe = false_safe_actions.contains(&intervention_action);
        if baseline_false_safe {
            baseline_false_safe_count += 1;
        }
        if intervention_false_safe {
            intervention_false_safe_count += 1;
        }
        if intervention_false_safe && !baseline_false_safe {
            false_safe_introduced_count += 1;
        }
        if baseline_false_safe && !intervention_false_safe {
            false_safe_removed_count += 1;
        }

        let improvement = baseline_regret - intervention_regret;
        baseline_regrets.push(baseline_regret);
        intervention_regrets.push(intervention_regret);
        baseline_set_worst_regrets.push(baseline_set_max_regret);
        intervention_set_worst_regrets.push(intervention_set_max_regret);
        improvements.push(improvement);

        world_results.push(json!({
            "contextId": context_id,
            "worldId": world_id.clone(),
            "baselineOutcome": {
                "contextId": context_id,
                "worldId": world_id.clone(),
                "selectedAction": baseline_action.clone(),
                "acceptableActions": baseline_set.clone(),
                "regret": baseline_regret,
                "falseSafe": baseline_false_safe
            },
            "interventionOutcome": {
                "contextId": context_id,
                "worldId": world_id.clone(),
                "selectedAction": intervention_action.clone(),
                "acceptableActions": intervention_set.clone(),
                "regret": intervention_regret,
                "falseSafe": intervention_false_safe
            },
            "baselineAcceptableSetMinRegret": baseline_set_min_regret,
            "baselineAcceptableSetMaxRegret": baseline_set_max_regret,
            "interventionAcceptableSetMinRegret": intervention_set_min_regret,
            "interventionAcceptableSetMaxRegret": intervention_set_max_regret,
            "regretImprovement": improvement
        }));
    }

    world_results.sort_by_key(|item| {
        item["worldId"].as_str().unwrap_or_default().to_owned()
    });
    let baseline_decision_alternative_outcomes: Vec<Value> = world_results
        .iter()
        .map(|item| item["baselineOutcome"].clone())
        .collect();
    let intervention_decision_alternative_outcomes: Vec<Value> = world_results
        .iter()
        .map(|item| item["interventionOutcome"].clone())
        .collect();

    let worst_baseline = baseline_regrets.iter().copied().fold(0.0_f64, f64::max);
    let worst_intervention = intervention_regrets
        .iter()
        .copied()
        .fold(0.0_f64, f64::max);
    let worst_baseline_set_regret = baseline_set_worst_regrets
        .iter()
        .copied()
        .fold(0.0_f64, f64::max);
    let worst_intervention_set_regret = intervention_set_worst_regrets
        .iter()
        .copied()
        .fold(0.0_f64, f64::max);
    let minimum_improvement = improvements
        .iter()
        .copied()
        .fold(f64::INFINITY, f64::min);
    let maximum_improvement = improvements
        .iter()
        .copied()
        .fold(f64::NEG_INFINITY, f64::max);

    Ok(json!({
        "contextId": context_id,
        "baselineSelectedAction": baseline_action,
        "interventionSelectedAction": intervention_action,
        "selectedActionChanged": baseline_action != intervention_action,
        "acceptableActionSetChanged": baseline_set != intervention_set,
        "baselineAcceptableActions": baseline_set,
        "interventionAcceptableActions": intervention_set,
        "worstCaseRegretBefore": worst_baseline,
        "worstCaseRegretAfter": worst_intervention,
        "worstCaseRegretChange": worst_intervention - worst_baseline,
        "worstCaseAcceptableSetRegretBefore": worst_baseline_set_regret,
        "worstCaseAcceptableSetRegretAfter": worst_intervention_set_regret,
        "baselineFalseSafeCount": baseline_false_safe_count,
        "interventionFalseSafeCount": intervention_false_safe_count,
        "falseSafeIntroducedCount": false_safe_introduced_count,
        "falseSafeRemovedCount": false_safe_removed_count,
        "baselineDecisionAlternativeOutcomes": baseline_decision_alternative_outcomes,
        "interventionDecisionAlternativeOutcomes": intervention_decision_alternative_outcomes,
        "minimumWorldRegretImprovement": minimum_improvement,
        "maximumWorldRegretImprovement": maximum_improvement,
        "worldResults": world_results
    }))
}

fn evaluate_case(case: &Value) -> Result<Value, String> {
    let case_id = string(case, "caseId")?;
    let intervention_kind = string(case, "interventionKind")?;
    if string(case, "identificationClass")? != "SYNTHETIC_CONTROLLED" {
        return Err(format!("case {case_id} has unsupported identificationClass"));
    }
    let axis = string(case, "axis")?;
    if !["P", "F", "A", "M"].contains(&axis) {
        return Err(format!("case {case_id} has invalid axis"));
    }
    let identifiability = string(case, "axisIdentifiability")?;
    if identifiability == "NOT_IDENTIFIABLE" {
        require_empty_blocked_case(case)?;
        return Ok(blocked_result(
            case_id,
            "NOT_IDENTIFIABLE",
            intervention_kind,
        ));
    }
    if identifiability != "IDENTIFIABLE_FOR_FIXTURE" {
        return Err(format!("case {case_id} has invalid axisIdentifiability"));
    }

    let admission = string(case, "upstreamAdmission")?;
    let operationally_available = case
        .get("operationallyAvailable")
        .and_then(Value::as_bool)
        .ok_or("operationallyAvailable must be boolean")?;

    if admission == "REJECT" || admission == "ABSTAIN" {
        require_empty_blocked_case(case)?;
        let status = if admission == "REJECT" {
            "REJECTED_BY_UPSTREAM"
        } else {
            "ABSTAINED_BY_UPSTREAM"
        };
        return Ok(blocked_result(case_id, status, intervention_kind));
    }

    let repair_cost = match intervention_kind {
        "OPERATIONAL_REPAIR" => {
            if admission != "PERMITTED" {
                return Err(format!(
                    "case {case_id} operational repair requires PERMITTED upstream admission"
                ));
            }
            if !operationally_available {
                require_empty_blocked_case(case)?;
                return Ok(blocked_result(
                    case_id,
                    "OPERATION_UNAVAILABLE",
                    intervention_kind,
                ));
            }
            validate_cost_against_budget(case)?
        }
        "ORACLE_SUBSTITUTION" => {
            if admission != "EVALUATOR_ONLY" || operationally_available {
                return Err(format!(
                    "case {case_id} oracle substitution must be evaluator-only and unavailable operationally"
                ));
            }
            if !case.get("repairCost").is_some_and(Value::is_null) {
                return Err("oracle substitution must not carry operational repair cost".into());
            }
            Value::Null
        }
        _ => return Err(format!("case {case_id} has invalid interventionKind")),
    };

    validate_component_pair(case)?;
    let metric = case
        .get("componentMetric")
        .and_then(Value::as_object)
        .ok_or("scored case requires componentMetric")?;
    let metric_value = Value::Object(metric.clone());
    let metric_name = string(&metric_value, "name")?;
    let metric_unit = string(&metric_value, "unit")?;
    let baseline_metric = number(&metric_value, "baseline")?;
    let intervention_metric = number(&metric_value, "intervention")?;
    let lower_is_better = metric_value
        .get("lowerIsBetter")
        .and_then(Value::as_bool)
        .ok_or("componentMetric.lowerIsBetter must be boolean")?;
    let metric_improvement = if lower_is_better {
        baseline_metric - intervention_metric
    } else {
        intervention_metric - baseline_metric
    };

    let contexts = case
        .get("contexts")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or_else(|| format!("scored case {case_id} needs at least one context"))?;
    let mut context_ids = BTreeSet::new();
    let mut context_results = Vec::new();
    for context in contexts {
        let context_id = string(context, "contextId")?;
        if !context_ids.insert(context_id.to_owned()) {
            return Err(format!("case {case_id} has duplicate contextId {context_id}"));
        }
        context_results.push(evaluate_context(context)?);
    }
    context_results.sort_by(|left, right| {
        left["contextId"]
            .as_str()
            .cmp(&right["contextId"].as_str())
    });

    let status = if intervention_kind == "ORACLE_SUBSTITUTION" {
        "ORACLE_UPPER_BOUND_ONLY"
    } else {
        "SCORED"
    };
    Ok(json!({
        "caseId": case_id,
        "evaluationStatus": status,
        "axis": axis,
        "interventionKind": intervention_kind,
        "componentMetric": {
            "name": metric_name,
            "unit": metric_unit,
            "baseline": baseline_metric,
            "intervention": intervention_metric,
            "improvement": metric_improvement,
            "lowerIsBetter": lower_is_better
        },
        "componentMetricImprovement": metric_improvement,
        "repairCostVector": repair_cost,
        "contexts": context_results,
        "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY"
    }))
}

fn run(path: &str) -> Result<Value, String> {
    let input = fs::read_to_string(path).map_err(|error| error.to_string())?;
    let fixture: Value = serde_json::from_str(&input).map_err(|error| error.to_string())?;
    run_fixture_value(&fixture)
}

fn main() -> ExitCode {
    let Some(path) = env::args().nth(1) else {
        eprintln!("usage: sol-atlas-evidence-intervention-value <challenge.json>");
        return ExitCode::from(2);
    };
    match run(&path) {
        Ok(report) => {
            println!("{report}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("invalid fixture: {error}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn fixture() -> Value {
        serde_json::from_str(include_str!("../../fixtures/challenge.json"))
            .expect("frozen EIV fixture is valid JSON")
    }

    fn result<'a>(report: &'a Value, case_id: &str) -> &'a Value {
        report["results"]
            .as_array()
            .expect("results array")
            .iter()
            .find(|item| item["caseId"] == case_id)
            .expect("case result exists")
    }

    #[test]
    fn frozen_fixture_has_eight_cases_and_finite_reference_ceiling() {
        let parsed = fixture();
        let report = run_fixture_value(&parsed).expect("frozen fixture evaluates");
        assert_eq!(report["caseCount"], 8);
        assert_eq!(report["fixtureStatus"], "synthetic");
        assert_eq!(
            report["claimCeiling"],
            "SYNTHETIC_FINITE_REFERENCE_ONLY"
        );
    }

    #[test]
    fn component_metric_gain_can_have_zero_decision_gain() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let item = result(&report, "metric-improves-without-decision-change");
        let context = &item["contexts"][0];
        assert_eq!(item["componentMetricImprovement"], 0.8);
        assert_eq!(context["selectedActionChanged"], false);
        assert_eq!(context["worstCaseRegretBefore"], 2.0);
        assert_eq!(context["worstCaseRegretAfter"], 2.0);
        assert_eq!(context["minimumWorldRegretImprovement"], 0.0);
        assert_eq!(context["maximumWorldRegretImprovement"], 0.0);
    }

    #[test]
    fn acceptable_action_set_regret_preserves_tie_risk() {
        let mut input = fixture();
        input["cases"][0]["contexts"][0]["baseline"]["acceptableActions"] =
            json!(["maintain", "replace"]);
        let report = run_fixture_value(&input).expect("valid tied-action fixture");
        let context = &result(&report, "metric-improves-without-decision-change")["contexts"][0];
        assert_eq!(context["selectedActionChanged"], false);
        assert_eq!(context["acceptableActionSetChanged"], true);
        assert_eq!(context["worstCaseAcceptableSetRegretBefore"], 5.0);
        assert_eq!(context["worstCaseAcceptableSetRegretAfter"], 2.0);
        let stable = context["worldResults"]
            .as_array()
            .expect("world results")
            .iter()
            .find(|world| world["worldId"] == "stable-asset")
            .expect("stable asset world");
        assert_eq!(stable["baselineAcceptableSetMinRegret"], 0.0);
        assert_eq!(stable["baselineAcceptableSetMaxRegret"], 5.0);
    }

    #[test]
    fn small_component_repair_can_cross_a_decision_boundary() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let context = &result(&report, "small-repair-crosses-decision-boundary")["contexts"][0];
        assert_eq!(context["selectedActionChanged"], true);
        assert_eq!(context["acceptableActionSetChanged"], true);
        assert_eq!(context["worstCaseRegretBefore"], 12.0);
        assert_eq!(context["worstCaseRegretAfter"], 0.0);
        assert_eq!(context["minimumWorldRegretImprovement"], 12.0);
    }

    #[test]
    fn stakeholder_tradeoffs_remain_separate_and_are_not_averaged() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let item = result(&report, "stakeholder-context-tradeoff");
        let contexts = item["contexts"].as_array().expect("contexts");
        assert_eq!(contexts.len(), 3);
        let resident = contexts
            .iter()
            .find(|context| context["contextId"] == "resident-context")
            .expect("resident context");
        let steward = contexts
            .iter()
            .find(|context| context["contextId"] == "steward-context")
            .expect("steward context");
        assert_eq!(resident["minimumWorldRegretImprovement"], 8.0);
        assert_eq!(steward["minimumWorldRegretImprovement"], -7.0);
        assert_eq!(steward["baselineFalseSafeCount"], 0);
        assert_eq!(steward["interventionFalseSafeCount"], 0);
        assert_eq!(steward["falseSafeIntroducedCount"], 0);
        let safety_context = contexts
            .iter()
            .find(|context| context["contextId"] == "public-safety-context")
            .expect("public safety context");
        assert_eq!(safety_context["minimumWorldRegretImprovement"], 2.0);
        assert_eq!(safety_context["falseSafeIntroducedCount"], 1);
        let safety_world = safety_context["worldResults"]
            .as_array()
            .expect("safety worlds")
            .first()
            .expect("safety world");
        assert_eq!(safety_world["baselineOutcome"]["falseSafe"], false);
        assert_eq!(safety_world["interventionOutcome"]["falseSafe"], true);
        let steward_world = steward["worldResults"]
            .as_array()
            .expect("steward worlds")
            .first()
            .expect("steward world");
        assert_eq!(steward_world["baselineOutcome"]["falseSafe"], false);
        assert_eq!(steward_world["interventionOutcome"]["falseSafe"], false);
    }

    #[test]
    fn metric_case_reports_false_safe_without_converting_it_to_regret() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let context = &result(&report, "metric-improves-without-decision-change")["contexts"][0];
        assert_eq!(context["baselineFalseSafeCount"], 1);
        assert_eq!(context["interventionFalseSafeCount"], 1);
        assert_eq!(context["falseSafeIntroducedCount"], 0);
        assert_eq!(context["falseSafeRemovedCount"], 0);
        let degraded = context["worldResults"]
            .as_array()
            .expect("world results")
            .iter()
            .find(|world| world["worldId"] == "degraded-asset")
            .expect("degraded asset world");
        assert_eq!(degraded["baselineOutcome"]["selectedAction"], "maintain");
        assert_eq!(degraded["interventionOutcome"]["selectedAction"], "maintain");
        assert_eq!(degraded["baselineOutcome"]["falseSafe"], true);
        assert_eq!(degraded["interventionOutcome"]["falseSafe"], true);
    }

    #[test]
    fn scorer_exports_decision_alternative_rows_for_each_world() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let contexts = result(&report, "stakeholder-context-tradeoff")["contexts"]
            .as_array()
            .expect("contexts");
        let context = contexts
            .iter()
            .find(|item| item["contextId"] == "public-safety-context")
            .expect("public safety context");
        let baseline = context["baselineDecisionAlternativeOutcomes"]
            .as_array()
            .expect("baseline adapter rows");
        let intervention = context["interventionDecisionAlternativeOutcomes"]
            .as_array()
            .expect("intervention adapter rows");
        assert_eq!(baseline.len(), 1);
        assert_eq!(intervention.len(), 1);
        assert_eq!(baseline[0]["contextId"], "public-safety-context");
        assert_eq!(baseline[0]["worldId"], "public-safety-boundary");
        assert_eq!(baseline[0]["selectedAction"], "protect");
        assert_eq!(baseline[0]["falseSafe"], false);
        assert_eq!(intervention[0]["selectedAction"], "divert");
        assert_eq!(intervention[0]["falseSafe"], true);
        assert_eq!(intervention[0]["regret"], 0.0);
    }

    #[test]
    fn oracle_substitution_is_never_reported_as_an_operational_repair() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let item = result(&report, "oracle-substitution-upper-bound-only");
        assert_eq!(item["evaluationStatus"], "ORACLE_UPPER_BOUND_ONLY");
        assert!(item["repairCostVector"].is_null());
    }

    #[test]
    fn unidentifiable_axis_never_receives_decision_credit() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let item = result(&report, "unidentifiable-component-axis");
        assert_eq!(item["evaluationStatus"], "NOT_IDENTIFIABLE");
        assert!(item["contexts"].as_array().expect("contexts").is_empty());
    }

    #[test]
    fn rejected_upstream_repair_never_receives_decision_credit() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let item = result(&report, "upstream-rejection-blocks-repair-credit");
        assert_eq!(item["evaluationStatus"], "REJECTED_BY_UPSTREAM");
        assert!(item["repairCostVector"].is_null());
        assert!(item["contexts"].as_array().expect("contexts").is_empty());
    }

    #[test]
    fn upstream_abstention_never_enters_repair_scoring() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let item = result(&report, "upstream-abstention-blocks-repair-credit");
        assert_eq!(item["evaluationStatus"], "ABSTAINED_BY_UPSTREAM");
        assert!(item["contexts"].as_array().expect("contexts").is_empty());
    }

    #[test]
    fn permitted_but_unavailable_repair_is_not_scored() {
        let report = run_fixture_value(&fixture()).expect("valid fixture");
        let item = result(&report, "permitted-but-unavailable-repair-is-not-scored");
        assert_eq!(item["evaluationStatus"], "OPERATION_UNAVAILABLE");
        assert!(item["repairCostVector"].is_null());
    }

    #[test]
    fn equal_component_digests_are_rejected() {
        let mut input = fixture();
        let baseline_digest =
            input["cases"][0]["componentPair"]["baselineComponentDigest"].clone();
        input["cases"][0]["componentPair"]["interventionComponentDigest"] = baseline_digest;
        assert!(run_fixture_value(&input).is_err());
    }

    #[test]
    fn cost_over_budget_is_rejected_without_converting_units() {
        let mut input = fixture();
        input["cases"][0]["repairCost"]["operatorSeconds"] = json!(99999);
        assert!(run_fixture_value(&input).is_err());
    }

    #[test]
    fn input_order_does_not_change_the_report() {
        let first = run_fixture_value(&fixture()).expect("valid fixture");
        let mut permuted = fixture();
        permuted["cases"].as_array_mut().expect("cases").reverse();
        for case in permuted["cases"].as_array_mut().expect("cases") {
            if let Some(contexts) = case["contexts"].as_array_mut() {
                contexts.reverse();
                for context in contexts {
                    if let Some(worlds) = context["worlds"].as_array_mut() {
                        worlds.reverse();
                    }
                    if let Some(actions) = context["allowedActions"].as_array_mut() {
                        actions.reverse();
                    }
                    for outcome_name in ["baseline", "intervention"] {
                        if let Some(actions) =
                            context[outcome_name]["acceptableActions"].as_array_mut()
                        {
                            actions.reverse();
                        }
                    }
                }
            }
        }
        let second = run_fixture_value(&permuted).expect("permuted fixture");
        assert_eq!(first, second);
    }
}

fn run_fixture_value(fixture: &Value) -> Result<Value, String> {
    if string(fixture, "benchmarkId")? != "sol-atlas-evidence-intervention-value" {
        return Err("unexpected benchmarkId".into());
    }
    if string(fixture, "version")? != "0.1.0" {
        return Err("unexpected benchmark version".into());
    }
    if string(fixture, "fixtureStatus")? != "synthetic" {
        return Err("fixtureStatus must be synthetic".into());
    }
    let cases = fixture
        .get("cases")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or("cases must be a non-empty array")?;
    let mut case_ids = BTreeSet::new();
    let mut results = Vec::new();
    for case in cases {
        let case_id = string(case, "caseId")?;
        if !case_ids.insert(case_id.to_owned()) {
            return Err(format!("duplicate caseId {case_id}"));
        }
        results.push(evaluate_case(case)?);
    }
    results.sort_by(|left, right| {
        left["caseId"]
            .as_str()
            .cmp(&right["caseId"].as_str())
    });
    Ok(json!({
        "benchmarkId": "sol-atlas-evidence-intervention-value",
        "fixtureStatus": "synthetic",
        "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY",
        "caseCount": results.len(),
        "results": results
    }))
}
