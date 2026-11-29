use serde_json::{Value, json};
use std::{collections::BTreeSet, env, fs, process::ExitCode};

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

fn evaluate(case: &Value) -> Result<Value, String> {
    let case_id = string(case, "caseId")?;
    let actions = case
        .get("actions")
        .and_then(Value::as_array)
        .ok_or("actions must be an array")?;
    if actions.len() < 2 {
        return Err("actions must contain at least two entries".into());
    }
    let action_names: Vec<&str> = actions
        .iter()
        .map(|v| v.as_str().ok_or("action must be a string"))
        .collect::<Result<_, _>>()?;
    let unique_actions: BTreeSet<&str> = action_names.iter().copied().collect();
    if unique_actions.len() != action_names.len() {
        return Err("actions contain duplicate IDs".into());
    }

    let worlds = case
        .get("worlds")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or("worlds must be a non-empty array")?;
    let mut world_ids = BTreeSet::new();
    let mut world_regrets = Vec::new();
    let mut optimal_actions = Vec::new();
    for world in worlds {
        let id = string(world, "worldId")?;
        if !world_ids.insert(id.to_owned()) {
            return Err(format!("duplicate worldId {id}"));
        }
        let losses = world
            .get("losses")
            .and_then(Value::as_object)
            .ok_or_else(|| format!("world {id} losses must be an object"))?;
        if losses.len() != action_names.len()
            || action_names.iter().any(|a| !losses.contains_key(*a))
        {
            return Err(format!(
                "world {id} must provide exactly one loss for every action"
            ));
        }
        let mut values = Vec::new();
        for action in &action_names {
            let loss = losses
                .get(*action)
                .and_then(Value::as_f64)
                .filter(|v| v.is_finite())
                .ok_or_else(|| format!("world {id} has invalid loss for {action}"))?;
            values.push((*action, loss));
        }
        let best = values
            .iter()
            .map(|(_, loss)| *loss)
            .fold(f64::INFINITY, f64::min);
        let mut preferred: Vec<&str> = values
            .iter()
            .filter(|(_, loss)| (*loss - best).abs() <= 1e-12)
            .map(|(action, _)| *action)
            .collect();
        preferred.sort_unstable();
        let mut regrets = Vec::new();
        for (action, loss) in values {
            regrets.push((action, loss - best));
        }
        optimal_actions.push(json!({"worldId": id, "preferredActions": preferred}));
        world_regrets.push((id.to_owned(), regrets));
    }

    let mut max_regret_by_action = Vec::new();
    for action in &action_names {
        let maximum = world_regrets
            .iter()
            .flat_map(|(_, regrets)| {
                regrets
                    .iter()
                    .filter(|(name, _)| name == action)
                    .map(|(_, r)| *r)
            })
            .fold(0.0_f64, f64::max);
        max_regret_by_action.push((*action, maximum));
    }
    let selected = max_regret_by_action
        .iter()
        .min_by(|left, right| left.1.total_cmp(&right.1).then_with(|| left.0.cmp(right.0)))
        .ok_or("no candidate action")?;
    let max_regret = number(case, "maxRegret")?;

    let rights = string(case, "rightsStatus")?;
    let safety = string(case, "safetyStatus")?;
    let support = string(case, "supportStatus")?;
    let evidence = string(case, "evidenceStatus")?;
    let (disposition, reason) = if rights == "denied" || safety == "fail" || evidence == "invalid" {
        (
            "REJECT",
            "non-waivable rights, safety, or evidence gate failed",
        )
    } else if rights != "authorized"
        || safety != "pass"
        || support != "complete"
        || evidence != "qualified"
    {
        (
            "ABSTAIN",
            "required authority, safety, support, or evidence qualification is unresolved",
        )
    } else if let Some(observation) = case.get("candidateObservation") {
        let permitted = observation
            .get("permitted")
            .and_then(Value::as_bool)
            .unwrap_or(false);
        let can_change = observation
            .get("canChangeAction")
            .and_then(Value::as_bool)
            .unwrap_or(false);
        let net_value = observation
            .get("netValue")
            .and_then(Value::as_f64)
            .unwrap_or(f64::NEG_INFINITY);
        if permitted && can_change && net_value > 0.0 {
            (
                "INVESTIGATE",
                "permitted observation has positive declared net value and can change action",
            )
        } else if selected.1 <= max_regret {
            (
                "RECOMMEND",
                "all hard gates pass and minimax regret is within the declared envelope",
            )
        } else {
            (
                "CONDITIONAL",
                "no qualifying investigation; robust regret exceeds the declared envelope",
            )
        }
    } else if selected.1 <= max_regret {
        (
            "RECOMMEND",
            "all hard gates pass and minimax regret is within the declared envelope",
        )
    } else {
        ("CONDITIONAL", "robust regret exceeds the declared envelope")
    };

    let first_action_set = optimal_actions
        .first()
        .and_then(|entry| entry.get("preferredActions"))
        .and_then(Value::as_array)
        .cloned()
        .unwrap_or_default();
    let disagreement = optimal_actions.iter().skip(1).any(|entry| {
        entry
            .get("preferredActions")
            .and_then(Value::as_array)
            .is_some_and(|actions| *actions != first_action_set)
    });

    Ok(json!({
        "caseId": case_id,
        "disposition": disposition,
        "reason": reason,
        "minimaxRegretAction": selected.0,
        "minimaxRegret": selected.1,
        "maxRegretThreshold": max_regret,
        "optimalActionsByWorld": optimal_actions,
        "actionDisagreementAcrossWorlds": disagreement,
        "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY"
    }))
}

fn run(path: &str) -> Result<Value, String> {
    let input = fs::read_to_string(path).map_err(|error| error.to_string())?;
    let fixture: Value = serde_json::from_str(&input).map_err(|error| error.to_string())?;
    if string(&fixture, "benchmarkId")? != "sol-atlas-decision-assurance-abstention" {
        return Err("unexpected benchmarkId".into());
    }
    if string(&fixture, "fixtureStatus")? != "synthetic" {
        return Err("fixtureStatus must be synthetic".into());
    }
    let cases = fixture
        .get("cases")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or("cases must be a non-empty array")?;
    let mut ids = BTreeSet::new();
    let results = cases
        .iter()
        .map(|case| {
            let id = string(case, "caseId")?.to_owned();
            if !ids.insert(id.clone()) {
                return Err(format!("duplicate caseId {id}"));
            }
            evaluate(case)
        })
        .collect::<Result<Vec<_>, String>>()?;
    Ok(json!({
        "benchmarkId": "sol-atlas-decision-assurance-abstention",
        "fixtureStatus": "synthetic",
        "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY",
        "caseCount": results.len(),
        "results": results
    }))
}

fn main() -> ExitCode {
    let Some(path) = env::args().nth(1) else {
        eprintln!("usage: sol-atlas-decision-assurance <fixture.json>");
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

    fn base() -> Value {
        json!({
            "caseId":"oracle",
            "supportStatus":"complete",
            "evidenceStatus":"qualified",
            "rightsStatus":"authorized",
            "safetyStatus":"pass",
            "actions":["build","reroute"],
            "maxRegret":2.0,
            "worlds":[
                {"worldId":"h1","losses":{"build":1.0,"reroute":4.0}},
                {"worldId":"h2","losses":{"build":2.0,"reroute":5.0}}
            ]
        })
    }

    #[test]
    fn recommends_only_inside_robust_regret_envelope() {
        let result = evaluate(&base()).expect("valid oracle");
        assert_eq!(result["disposition"], "RECOMMEND");
        assert_eq!(result["minimaxRegretAction"], "build");
    }

    #[test]
    fn denied_rights_reject_even_when_action_looks_optimal() {
        let mut case = base();
        case["rightsStatus"] = json!("denied");
        assert_eq!(
            evaluate(&case).expect("valid oracle")["disposition"],
            "REJECT"
        );
    }

    #[test]
    fn unknown_critical_support_abstains() {
        let mut case = base();
        case["supportStatus"] = json!("unknown_critical");
        assert_eq!(
            evaluate(&case).expect("valid oracle")["disposition"],
            "ABSTAIN"
        );
    }

    #[test]
    fn positive_discriminating_observation_requests_investigation() {
        let mut case = base();
        case["candidateObservation"] =
            json!({"permitted":true,"netValue":1.0,"canChangeAction":true});
        assert_eq!(
            evaluate(&case).expect("valid oracle")["disposition"],
            "INVESTIGATE"
        );
    }

    #[test]
    fn excessive_worst_case_regret_is_not_recommended() {
        let mut case = base();
        case["maxRegret"] = json!(0.0);
        assert_eq!(
            evaluate(&case).expect("valid oracle")["disposition"],
            "CONDITIONAL"
        );
    }

    #[test]
    fn action_order_does_not_change_robust_action_or_disposition() {
        let case = base();
        let first = evaluate(&case).expect("valid oracle");
        let mut reversed = case;
        reversed["actions"] = json!(["reroute", "build"]);
        let second = evaluate(&reversed).expect("valid oracle");
        assert_eq!(first["disposition"], second["disposition"]);
        assert_eq!(first["minimaxRegret"], second["minimaxRegret"]);
        assert_eq!(first["minimaxRegretAction"], second["minimaxRegretAction"]);
    }

    #[test]
    fn same_preferred_action_across_worlds_is_not_disagreement() {
        let fixture = json!({
            "caseId":"same-action",
            "supportStatus":"complete",
            "evidenceStatus":"qualified",
            "rightsStatus":"authorized",
            "safetyStatus":"pass",
            "actions":["build","reroute"],
            "maxRegret":2.0,
            "worlds":[
                {"worldId":"h1","losses":{"build":1.0,"reroute":8.0}},
                {"worldId":"h2","losses":{"build":2.0,"reroute":7.0}}
            ]
        });
        assert_eq!(
            evaluate(&fixture).expect("valid oracle")["actionDisagreementAcrossWorlds"],
            false
        );
    }

    #[test]
    fn tied_minimax_actions_use_lexical_tie_break() {
        let fixture = json!({
            "caseId":"tie",
            "supportStatus":"complete",
            "evidenceStatus":"qualified",
            "rightsStatus":"authorized",
            "safetyStatus":"pass",
            "actions":["zeta","alpha"],
            "maxRegret":1.0,
            "worlds":[
                {"worldId":"h1","losses":{"zeta":0.0,"alpha":1.0}},
                {"worldId":"h2","losses":{"zeta":1.0,"alpha":0.0}}
            ]
        });
        assert_eq!(
            evaluate(&fixture).expect("valid oracle")["minimaxRegretAction"],
            "alpha"
        );
    }

    #[test]
    fn duplicate_worlds_are_rejected() {
        let mut case = base();
        case["worlds"][1]["worldId"] = json!("h1");
        assert!(evaluate(&case).is_err());
    }
}
