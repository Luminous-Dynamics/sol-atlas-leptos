use serde_json::{Value, json};
use std::{collections::{BTreeMap, BTreeSet}, env, fs, process::ExitCode};

fn nonempty<'a>(v: &'a Value, key: &str) -> Result<&'a str, String> {
    v.get(key).and_then(Value::as_str).filter(|s| !s.is_empty())
        .ok_or_else(|| format!("{key} must be a non-empty string"))
}

fn finite_nonnegative(v: &Value, key: &str) -> Result<f64, String> {
    let n = v.get(key).and_then(Value::as_f64)
        .ok_or_else(|| format!("{key} must be numeric"))?;
    if n.is_finite() && n >= 0.0 { Ok(n) } else { Err(format!("{key} must be finite and non-negative")) }
}

fn action_signature(h: &Value, contexts: &[String]) -> Result<Option<String>, String> {
    if h.get("supportStatus").and_then(Value::as_str) != Some("qualified") {
        return Ok(None);
    }
    let actions = h.get("actionsByContext").and_then(Value::as_object)
        .ok_or("actionsByContext must be an object")?;
    let mut parts = Vec::new();
    for context in contexts {
        let Some(values) = actions.get(context).and_then(Value::as_array) else {
            return Ok(None);
        };
        if values.is_empty() { return Ok(None); }
        let mut names = values.iter().map(|v| v.as_str()
            .filter(|s| !s.is_empty()).ok_or("action must be a non-empty string"))
            .collect::<Result<Vec<_>, _>>()?;
        names.sort_unstable();
        names.dedup();
        if names.len() != values.len() { return Err(format!("duplicate action in context {context}")); }
        parts.push(json!({"context": context, "actions": names}));
    }
    Ok(Some(serde_json::to_string(&parts).map_err(|error| error.to_string())?))
}

fn evaluate(input: &Value) -> Result<Value, String> {
    if nonempty(input, "benchmarkId")? != "sol-atlas-action-equivalence-experiment-design" {
        return Err("unexpected benchmarkId".into());
    }
    if nonempty(input, "fixtureStatus")? != "synthetic" {
        return Err("fixtureStatus must be synthetic".into());
    }
    let contexts = input.get("contexts").and_then(Value::as_array)
        .filter(|a| !a.is_empty()).ok_or("contexts must be non-empty")?
        .iter().map(|v| v.as_str().filter(|s| !s.is_empty())
            .map(str::to_owned).ok_or("context must be a non-empty string"))
        .collect::<Result<Vec<_>, _>>()?;
    let mut context_set = BTreeSet::new();
    if contexts.iter().any(|c| !context_set.insert(c.clone())) {
        return Err("duplicate context".into());
    }

    let hypotheses = input.get("hypotheses").and_then(Value::as_array)
        .filter(|a| !a.is_empty()).ok_or("hypotheses must be non-empty")?;
    let mut ids = BTreeSet::new();
    let mut signatures: BTreeMap<String, Vec<String>> = BTreeMap::new();
    let mut unresolved = Vec::new();
    for h in hypotheses {
        let id = nonempty(h, "hypothesisId")?.to_owned();
        if !ids.insert(id.clone()) { return Err(format!("duplicate hypothesisId {id}")); }
        match action_signature(h, &contexts)? {
            Some(signature) => signatures.entry(signature).or_default().push(id),
            None => unresolved.push(id),
        }
    }
    for members in signatures.values_mut() { members.sort(); }
    unresolved.sort();
    let mut classes: Vec<Value> = signatures.iter().map(|(signature, members)| {
        json!({"signature": signature, "hypothesisIds": members})
    }).collect();
    classes.sort_by(|a, b| {
        a["hypothesisIds"][0].as_str().cmp(&b["hypothesisIds"][0].as_str())
    });
    let mut class_by_id = BTreeMap::new();
    for (index, class) in classes.iter().enumerate() {
        for id in class["hypothesisIds"].as_array().expect("array") {
            class_by_id.insert(id.as_str().expect("string").to_owned(), index);
        }
    }

    let mut cross_class_pairs = 0_u64;
    let mut same_class_pairs = 0_u64;
    let mut hypothesis_ids: Vec<String> = ids.iter().cloned().collect();
    hypothesis_ids.sort();
    for (i, left) in hypothesis_ids.iter().enumerate() {
        for right in hypothesis_ids.iter().skip(i + 1) {
            let (Some(a), Some(b)) = (class_by_id.get(left), class_by_id.get(right)) else {
                continue;
            };
            if a == b { same_class_pairs += 1; } else { cross_class_pairs += 1; }
        }
    }

    let observations = input.get("observations").and_then(Value::as_array)
        .ok_or("observations must be an array")?;
    let cost_keys = ["acquisition", "access", "processing", "delay", "calibration", "fieldSafety", "humanReview", "disruption"];
    let mut observation_ids = BTreeSet::new();
    let mut scored = Vec::new();
    for observation in observations {
        let id = nonempty(observation, "observationId")?.to_owned();
        if !observation_ids.insert(id.clone()) { return Err(format!("duplicate observationId {id}")); }
        let costs = observation.get("costs").ok_or("observation costs are required")?;
        let mut total_cost = 0.0;
        for key in cost_keys { total_cost += finite_nonnegative(costs, key)?; }
        if !total_cost.is_finite() || total_cost <= 0.0 {
            return Err(format!("observation {id} total cost must be finite and positive"));
        }
        let outcomes = observation.get("outcomes").and_then(Value::as_object)
            .ok_or("outcomes must be an object")?;
        if outcomes.len() != ids.len() || ids.iter().any(|h| !outcomes.contains_key(h)) {
            return Err(format!("observation {id} must declare one outcome per hypothesis"));
        }
        let mut distinguished_cross = 0_u64;
        let mut distinguished_same = 0_u64;
        for (i, left) in hypothesis_ids.iter().enumerate() {
            for right in hypothesis_ids.iter().skip(i + 1) {
                let (Some(a), Some(b)) = (class_by_id.get(left), class_by_id.get(right)) else {
                    continue;
                };
                let lo = outcomes.get(left).ok_or("missing observation outcome")?;
                let ro = outcomes.get(right).ok_or("missing observation outcome")?;
                let ls = lo.as_str().filter(|value| !value.is_empty())
                    .ok_or("observation outcome must be a non-empty string")?;
                let rs = ro.as_str().filter(|value| !value.is_empty())
                    .ok_or("observation outcome must be a non-empty string")?;
                if ls != rs {
                    if a == b { distinguished_same += 1; }
                    else { distinguished_cross += 1; }
                }
            }
        }
        let discrimination = if cross_class_pairs == 0 { 0.0 } else {
            distinguished_cross as f64 / cross_class_pairs as f64
        };
        scored.push(json!({
            "observationId": id,
            "totalCost": total_cost,
            "crossClassPairs": cross_class_pairs,
            "distinguishedCrossClassPairs": distinguished_cross,
            "sameClassPairs": same_class_pairs,
            "distinguishedSameClassPairs": distinguished_same,
            "decisionClassDiscrimination": discrimination,
            "discriminationPerCost": discrimination / total_cost,
            "dependenceGroup": observation.get("dependenceGroup").and_then(Value::as_str),
            "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY"
        }));
    }
    scored.sort_by(|a, b| {
        b["discriminationPerCost"].as_f64().unwrap_or(0.0)
            .total_cmp(&a["discriminationPerCost"].as_f64().unwrap_or(0.0))
            .then_with(|| a["observationId"].as_str().cmp(&b["observationId"].as_str()))
    });
    Ok(json!({
        "benchmarkId": "sol-atlas-action-equivalence-experiment-design",
        "fixtureStatus": "synthetic",
        "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY",
        "contextCount": contexts.len(),
        "hypothesisCount": hypotheses.len(),
        "decisionClassCount": classes.len(),
        "decisionClasses": classes,
        "unresolvedHypothesisIds": unresolved,
        "knownCrossClassPairs": cross_class_pairs,
        "knownSameClassPairs": same_class_pairs,
        "observations": scored
    }))
}

fn main() -> ExitCode {
    let Some(path) = env::args().nth(1) else {
        eprintln!("usage: sol-atlas-action-equivalence <fixture.json>");
        return ExitCode::from(2);
    };
    let result = fs::read_to_string(path).map_err(|e| e.to_string())
        .and_then(|raw| serde_json::from_str::<Value>(&raw).map_err(|e| e.to_string()))
        .and_then(|input| evaluate(&input));
    match result {
        Ok(report) => { println!("{report}"); ExitCode::SUCCESS }
        Err(error) => { eprintln!("invalid fixture: {error}"); ExitCode::FAILURE }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn fixture() -> Value {
        json!({
            "benchmarkId":"sol-atlas-action-equivalence-experiment-design",
            "fixtureStatus":"synthetic",
            "contexts":["civil","safety"],
            "hypotheses":[
                {"hypothesisId":"h1","supportStatus":"qualified","actionsByContext":{"civil":["build"],"safety":["build"]}},
                {"hypothesisId":"h2","supportStatus":"qualified","actionsByContext":{"civil":["build"],"safety":["build"]}},
                {"hypothesisId":"h3","supportStatus":"qualified","actionsByContext":{"civil":["reroute"],"safety":["reroute"]}},
                {"hypothesisId":"h4","supportStatus":"unknown","actionsByContext":{"civil":["build"],"safety":["build"]}}
            ],
            "observations":[
                {"observationId":"physical-only","costs":{"acquisition":1,"access":0,"processing":0,"delay":0,"calibration":0,"fieldSafety":0,"humanReview":0,"disruption":0},"outcomes":{"h1":"a","h2":"b","h3":"c","h4":"d"}},
                {"observationId":"decision-relevant","costs":{"acquisition":1,"access":1,"processing":1,"delay":1,"calibration":1,"fieldSafety":1,"humanReview":1,"disruption":1},"outcomes":{"h1":"a","h2":"a","h3":"b","h4":"c"}},
                {"observationId":"no-decision-signal","costs":{"acquisition":1,"access":0,"processing":0,"delay":0,"calibration":0,"fieldSafety":0,"humanReview":0,"disruption":0},"outcomes":{"h1":"same","h2":"same","h3":"same","h4":"unknown"}}
            ]
        })
    }

    #[test]
    fn physical_disagreement_does_not_split_identical_action_classes() {
        let report = evaluate(&fixture()).unwrap();
        assert_eq!(report["decisionClassCount"], 2);
        assert_eq!(report["knownCrossClassPairs"], 2);
        assert_eq!(report["knownSameClassPairs"], 1);
    }

    #[test]
    fn unknown_support_never_establishes_equivalence() {
        let report = evaluate(&fixture()).unwrap();
        assert_eq!(report["unresolvedHypothesisIds"][0], "h4");
        assert_eq!(report["knownCrossClassPairs"], 2);
    }

    #[test]
    fn no_decision_signal_has_zero_discrimination() {
        let report = evaluate(&fixture()).unwrap();
        let obs = report["observations"].as_array().unwrap();
        let no_signal = obs.iter().find(|o| o["observationId"] == "no-decision-signal").unwrap();
        assert_eq!(no_signal["distinguishedCrossClassPairs"], 0);
        assert_eq!(no_signal["decisionClassDiscrimination"], 0.0);
    }

    #[test]
    fn physical_detail_is_reported_separately_from_action_class_disagreement() {
        let report = evaluate(&fixture()).unwrap();
        let obs = report["observations"].as_array().unwrap();
        let physical = obs.iter().find(|o| o["observationId"] == "physical-only").unwrap();
        assert_eq!(physical["distinguishedSameClassPairs"], 1);
        assert_eq!(physical["crossClassPairs"], 2);
    }

    #[test]
    fn input_order_does_not_change_class_partition() {
        let mut a = fixture();
        let mut b = fixture();
        b["hypotheses"].as_array_mut().unwrap().reverse();
        a["observations"].as_array_mut().unwrap().reverse();
        let ra = evaluate(&a).unwrap();
        let rb = evaluate(&b).unwrap();
        assert_eq!(ra, rb);
    }

    #[test]
    fn action_names_with_delimiters_do_not_collide() {
        let mut input = fixture();
        input["hypotheses"][1]["actionsByContext"]["civil"] = json!(["build|reroute"]);
        input["hypotheses"][1]["actionsByContext"]["safety"] = json!(["build|reroute"]);
        assert_eq!(evaluate(&input).unwrap()["decisionClassCount"], 3);
    }

    #[test]
    fn duplicate_hypothesis_ids_are_rejected() {
        let mut input = fixture();
        input["hypotheses"][1]["hypothesisId"] = json!("h1");
        assert!(evaluate(&input).unwrap_err().contains("duplicate hypothesisId"));
    }

    #[test]
    fn negative_investigation_cost_is_rejected() {
        let mut input = fixture();
        input["observations"][0]["costs"]["access"] = json!(-1.0);
        assert!(evaluate(&input).unwrap_err().contains("finite and non-negative"));
    }
}
