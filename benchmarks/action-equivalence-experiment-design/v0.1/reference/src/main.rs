use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, BTreeSet},
    env, fs,
    process::ExitCode,
};

#[derive(Clone)]
struct Context {
    id: String,
    family: String,
    nominal: bool,
    assumptions: BTreeMap<String, f64>,
    weights: BTreeMap<String, f64>,
}

struct BoundaryCandidate {
    distance: f64,
    context_id: String,
    actions: Vec<String>,
    delta: BTreeMap<String, f64>,
}

fn nonempty<'a>(value: &'a Value, key: &str) -> Result<&'a str, String> {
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
        .ok_or_else(|| format!("{key} must be numeric"))?;
    if result.is_finite() {
        Ok(result)
    } else {
        Err(format!("{key} must be finite"))
    }
}

fn finite_nonnegative(value: &Value, key: &str) -> Result<f64, String> {
    let result = number(value, key)?;
    if result >= 0.0 {
        Ok(result)
    } else {
        Err(format!("{key} must be non-negative"))
    }
}

fn numeric_map(value: &Value, path: &str, strictly_positive: bool) -> Result<BTreeMap<String, f64>, String> {
    let object = value
        .as_object()
        .ok_or_else(|| format!("{path} must be an object"))?;
    if object.is_empty() {
        return Err(format!("{path} must not be empty"));
    }
    let mut result = BTreeMap::new();
    for (key, raw) in object {
        if key.is_empty() {
            return Err(format!("{path} contains an empty dimension"));
        }
        let item = raw
            .as_f64()
            .filter(|value| value.is_finite())
            .ok_or_else(|| format!("{path}.{key} must be finite numeric"))?;
        if strictly_positive && item <= 0.0 {
            return Err(format!("{path}.{key} must be strictly positive"));
        }
        result.insert(key.clone(), item);
    }
    Ok(result)
}

fn parse_contexts(input: &Value) -> Result<Vec<Context>, String> {
    let rows = input
        .get("contexts")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or("contexts must be a non-empty array")?;
    let mut ids = BTreeSet::new();
    let mut family_weights = BTreeMap::<String, BTreeMap<String, f64>>::new();
    let mut nominal_counts = BTreeMap::<String, usize>::new();
    let mut result = Vec::new();

    for (index, row) in rows.iter().enumerate() {
        let path = format!("contexts[{index}]");
        let id = nonempty(row, "contextId")?.to_owned();
        let family = nonempty(row, "assumptionFamilyId")?.to_owned();
        if !ids.insert(id.clone()) {
            return Err(format!("duplicate contextId {id}"));
        }
        let nominal = row
            .get("nominal")
            .and_then(Value::as_bool)
            .ok_or_else(|| format!("{path}.nominal must be boolean"))?;
        if nominal {
            *nominal_counts.entry(family.clone()).or_default() += 1;
        }
        let assumptions = numeric_map(
            row.get("assumptions").ok_or_else(|| format!("{path}.assumptions is required"))?,
            &format!("{path}.assumptions"),
            false,
        )?;
        let weights = numeric_map(
            row.get("perturbationWeights").ok_or_else(|| format!("{path}.perturbationWeights is required"))?,
            &format!("{path}.perturbationWeights"),
            true,
        )?;
        if assumptions.keys().collect::<Vec<_>>() != weights.keys().collect::<Vec<_>>() {
            return Err(format!("{path} assumptions and perturbationWeights must declare identical dimensions"));
        }
        if let Some(existing) = family_weights.get(&family) {
            if existing != &weights {
                return Err(format!("assumption family {family} has inconsistent perturbation weights"));
            }
        } else {
            family_weights.insert(family.clone(), weights.clone());
        }
        result.push(Context {
            id,
            family,
            nominal,
            assumptions,
            weights,
        });
    }

    for family in family_weights.keys() {
        let count = nominal_counts.get(family).copied().unwrap_or(0);
        if count != 1 {
            return Err(format!("assumption family {family} must have exactly one nominal context"));
        }
    }
    result.sort_by(|left, right| left.id.cmp(&right.id));
    Ok(result)
}

fn action_set(hypothesis: &Value, context_id: &str) -> Result<Option<Vec<String>>, String> {
    if hypothesis.get("supportStatus").and_then(Value::as_str) != Some("qualified") {
        return Ok(None);
    }
    let actions = hypothesis
        .get("actionsByContext")
        .and_then(Value::as_object)
        .ok_or("actionsByContext must be an object")?;
    let Some(values) = actions.get(context_id).and_then(Value::as_array) else {
        return Ok(None);
    };
    if values.is_empty() {
        return Ok(None);
    }
    let mut names = values
        .iter()
        .map(|value| {
            value
                .as_str()
                .filter(|item| !item.is_empty())
                .ok_or("action must be a non-empty string")
        })
        .collect::<Result<Vec<_>, _>>()?;
    names.sort_unstable();
    names.dedup();
    if names.len() != values.len() {
        return Err(format!("duplicate action in context {context_id}"));
    }
    Ok(Some(names.into_iter().map(str::to_owned).collect()))
}

fn action_signature(hypothesis: &Value, contexts: &[Context]) -> Result<Option<String>, String> {
    if hypothesis.get("supportStatus").and_then(Value::as_str) != Some("qualified") {
        return Ok(None);
    }
    let actions = hypothesis
        .get("actionsByContext")
        .and_then(Value::as_object)
        .ok_or("actionsByContext must be an object")?;
    let expected_contexts: BTreeSet<&str> = contexts.iter().map(|context| context.id.as_str()).collect();
    let actual_contexts: BTreeSet<&str> = actions.keys().map(String::as_str).collect();
    if actual_contexts.difference(&expected_contexts).next().is_some() {
        return Err("actionsByContext contains an unregistered context".into());
    }
    let mut parts = Vec::new();
    for context in contexts {
        let Some(actions) = action_set(hypothesis, &context.id)? else {
            return Ok(None);
        };
        parts.push(json!({"contextId": context.id, "actions": actions}));
    }
    Ok(Some(serde_json::to_string(&parts).map_err(|error| error.to_string())?))
}

fn weighted_distance(
    baseline: &BTreeMap<String, f64>,
    candidate: &BTreeMap<String, f64>,
    weights: &BTreeMap<String, f64>,
) -> Result<f64, String> {
    let mut total = 0.0;
    for (dimension, weight) in weights {
        let left = baseline
            .get(dimension)
            .ok_or_else(|| format!("baseline lacks assumption {dimension}"))?;
        let right = candidate
            .get(dimension)
            .ok_or_else(|| format!("candidate lacks assumption {dimension}"))?;
        total += (left - right).abs() * weight;
    }
    if total.is_finite() {
        Ok(total)
    } else {
        Err("weighted assumption distance is non-finite".into())
    }
}

fn decision_boundary_margins(hypotheses: &[Value], contexts: &[Context]) -> Result<Vec<Value>, String> {
    let mut families = BTreeMap::<String, Vec<&Context>>::new();
    for context in contexts {
        families.entry(context.family.clone()).or_default().push(context);
    }
    let mut reports = Vec::new();

    for hypothesis in hypotheses {
        let hypothesis_id = nonempty(hypothesis, "hypothesisId")?;
        for (family_id, family_contexts) in &families {
            if hypothesis.get("supportStatus").and_then(Value::as_str) != Some("qualified") {
                reports.push(json!({
                    "hypothesisId": hypothesis_id,
                    "assumptionFamilyId": family_id,
                    "status": "UNRESOLVED_SUPPORT",
                    "margin": null,
                    "boundaryWitness": null
                }));
                continue;
            }

            let nominal = family_contexts
                .iter()
                .find(|context| context.nominal)
                .ok_or_else(|| format!("assumption family {family_id} has no nominal context"))?;
            let Some(baseline_actions) = action_set(hypothesis, &nominal.id)? else {
                reports.push(json!({
                    "hypothesisId": hypothesis_id,
                    "assumptionFamilyId": family_id,
                    "status": "UNRESOLVED_CONTEXT_ACTIONS",
                    "margin": null,
                    "boundaryWitness": null
                }));
                continue;
            };

            let mut maximum_distance: f64 = 0.0;
            let mut best: Option<BoundaryCandidate> = None;
            let mut unresolved_candidate = false;

            for candidate in family_contexts.iter().filter(|context| !context.nominal) {
                let Some(candidate_actions) = action_set(hypothesis, &candidate.id)? else {
                    unresolved_candidate = true;
                    continue;
                };
                let distance = weighted_distance(
                    &nominal.assumptions,
                    &candidate.assumptions,
                    &nominal.weights,
                )?;
                maximum_distance = maximum_distance.max(distance);
                if candidate_actions == baseline_actions {
                    continue;
                }
                let delta = nominal
                    .assumptions
                    .iter()
                    .map(|(dimension, value)| {
                        let candidate_value = candidate.assumptions[dimension];
                        (dimension.clone(), candidate_value - value)
                    })
                    .collect::<BTreeMap<_, _>>();
                let replace = best.as_ref().is_none_or(|current| {
                    distance.total_cmp(&current.distance).is_lt()
                        || (distance == current.distance && candidate.id < current.context_id)
                });
                if replace {
                    best = Some(BoundaryCandidate {
                        distance,
                        context_id: candidate.id.clone(),
                        actions: candidate_actions,
                        delta,
                    });
                }
            }

            if unresolved_candidate {
                let known_witness = best.map(|candidate| {
                    json!({
                        "distanceUpperBound": candidate.distance,
                        "contextId": candidate.context_id,
                        "actions": candidate.actions,
                        "assumptionDelta": candidate.delta
                    })
                });
                reports.push(json!({
                    "hypothesisId": hypothesis_id,
                    "assumptionFamilyId": family_id,
                    "status": "UNRESOLVED_CONTEXT_ACTIONS",
                    "metric": "WEIGHTED_L1_FINITE_SCENARIO_MARGIN",
                    "margin": null,
                    "maximumEnumeratedPerturbationDistance": maximum_distance,
                    "knownBoundaryWitnessUpperBound": known_witness
                }));
            } else if let Some(candidate) = best {
                reports.push(json!({
                    "hypothesisId": hypothesis_id,
                    "assumptionFamilyId": family_id,
                    "status": "BOUNDARY_WITNESS_FOUND",
                    "metric": "WEIGHTED_L1_FINITE_SCENARIO_MARGIN",
                    "margin": candidate.distance,
                    "baselineContextId": nominal.id,
                    "baselineActions": baseline_actions,
                    "maximumEnumeratedPerturbationDistance": maximum_distance,
                    "boundaryWitness": {
                        "contextId": candidate.context_id,
                        "actions": candidate.actions,
                        "assumptionDelta": candidate.delta
                    }
                }));
            } else if unresolved_candidate {
                reports.push(json!({
                    "hypothesisId": hypothesis_id,
                    "assumptionFamilyId": family_id,
                    "status": "UNRESOLVED_CONTEXT_ACTIONS",
                    "metric": "WEIGHTED_L1_FINITE_SCENARIO_MARGIN",
                    "margin": null,
                    "maximumEnumeratedPerturbationDistance": maximum_distance,
                    "boundaryWitness": null
                }));
            } else {
                reports.push(json!({
                    "hypothesisId": hypothesis_id,
                    "assumptionFamilyId": family_id,
                    "status": "NO_SWITCH_IN_ENUMERATED_ENVELOPE",
                    "metric": "WEIGHTED_L1_FINITE_SCENARIO_MARGIN",
                    "margin": null,
                    "baselineContextId": nominal.id,
                    "baselineActions": baseline_actions,
                    "maximumEnumeratedPerturbationDistance": maximum_distance,
                    "boundaryWitness": null
                }));
            }
        }
    }
    reports.sort_by(|left, right| {
        left["hypothesisId"]
            .as_str()
            .cmp(&right["hypothesisId"].as_str())
            .then_with(|| left["assumptionFamilyId"].as_str().cmp(&right["assumptionFamilyId"].as_str()))
    });
    Ok(reports)
}

fn evaluate(input: &Value) -> Result<Value, String> {
    if nonempty(input, "benchmarkId")? != "sol-atlas-action-equivalence-experiment-design" {
        return Err("unexpected benchmarkId".into());
    }
    if nonempty(input, "fixtureStatus")? != "synthetic" {
        return Err("fixtureStatus must be synthetic".into());
    }
    let contexts = parse_contexts(input)?;
    let hypotheses = input
        .get("hypotheses")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or("hypotheses must be non-empty")?;

    let mut ids = BTreeSet::new();
    let mut signatures = BTreeMap::<String, Vec<String>>::new();
    let mut unresolved = Vec::new();
    for hypothesis in hypotheses {
        let id = nonempty(hypothesis, "hypothesisId")?.to_owned();
        if !ids.insert(id.clone()) {
            return Err(format!("duplicate hypothesisId {id}"));
        }
        match action_signature(hypothesis, &contexts)? {
            Some(signature) => signatures.entry(signature).or_default().push(id),
            None => unresolved.push(id),
        }
    }
    for members in signatures.values_mut() {
        members.sort();
    }
    unresolved.sort();
    let mut classes: Vec<Value> = signatures
        .iter()
        .map(|(signature, members)| json!({"signature": signature, "hypothesisIds": members}))
        .collect();
    classes.sort_by(|left, right| {
        left["hypothesisIds"][0]
            .as_str()
            .cmp(&right["hypothesisIds"][0].as_str())
    });
    let mut class_by_id = BTreeMap::new();
    for (index, class) in classes.iter().enumerate() {
        for id in class["hypothesisIds"].as_array().expect("array") {
            class_by_id.insert(id.as_str().expect("string").to_owned(), index);
        }
    }

    let mut hypothesis_ids: Vec<String> = ids.iter().cloned().collect();
    hypothesis_ids.sort();
    let mut cross_class_pairs = 0_u64;
    let mut same_class_pairs = 0_u64;
    for (index, left) in hypothesis_ids.iter().enumerate() {
        for right in hypothesis_ids.iter().skip(index + 1) {
            let (Some(left_class), Some(right_class)) = (class_by_id.get(left), class_by_id.get(right)) else {
                continue;
            };
            if left_class == right_class {
                same_class_pairs += 1;
            } else {
                cross_class_pairs += 1;
            }
        }
    }

    let observations = input
        .get("observations")
        .and_then(Value::as_array)
        .ok_or("observations must be an array")?;
    let cost_keys = [
        "acquisition", "access", "processing", "delay",
        "calibration", "fieldSafety", "humanReview", "disruption",
    ];
    let mut observation_ids = BTreeSet::new();
    let mut scored = Vec::new();
    for observation in observations {
        let id = nonempty(observation, "observationId")?.to_owned();
        if !observation_ids.insert(id.clone()) {
            return Err(format!("duplicate observationId {id}"));
        }
        let admission = nonempty(observation, "admissionDisposition")?;
        if admission != "PERMITTED" {
            let status = match admission {
                "REJECT" => "REJECTED_BY_UPSTREAM_ADMISSION",
                "ABSTAIN" => "ABSTAINED_BY_UPSTREAM_ADMISSION",
                _ => return Err(format!("observation {id} has unsupported admissionDisposition {admission}")),
            };
            scored.push(json!({
                "observationId": id,
                "observationStatus": status,
                "totalCost": null,
                "crossClassPairs": cross_class_pairs,
                "distinguishedCrossClassPairs": null,
                "sameClassPairs": same_class_pairs,
                "distinguishedSameClassPairs": null,
                "decisionClassDiscrimination": null,
                "discriminationPerCost": null,
                "dependenceGroup": observation.get("dependenceGroup").and_then(Value::as_str),
                "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY"
            }));
            continue;
        }
        let costs = observation.get("costs").ok_or("observation costs are required")?;
        let mut total_cost = 0.0;
        for key in cost_keys {
            total_cost += finite_nonnegative(costs, key)?;
        }
        if !total_cost.is_finite() || total_cost <= 0.0 {
            return Err(format!("observation {id} total cost must be finite and positive"));
        }
        let outcomes = observation
            .get("outcomes")
            .and_then(Value::as_object)
            .ok_or("outcomes must be an object")?;
        if outcomes.len() != ids.len() || ids.iter().any(|hypothesis| !outcomes.contains_key(hypothesis)) {
            return Err(format!("observation {id} must declare one outcome per hypothesis"));
        }

        let mut distinguished_cross = 0_u64;
        let mut distinguished_same = 0_u64;
        for (index, left) in hypothesis_ids.iter().enumerate() {
            for right in hypothesis_ids.iter().skip(index + 1) {
                let (Some(left_class), Some(right_class)) = (class_by_id.get(left), class_by_id.get(right)) else {
                    continue;
                };
                let left_outcome = outcomes
                    .get(left)
                    .and_then(Value::as_str)
                    .filter(|value| !value.is_empty())
                    .ok_or("observation outcome must be a non-empty string")?;
                let right_outcome = outcomes
                    .get(right)
                    .and_then(Value::as_str)
                    .filter(|value| !value.is_empty())
                    .ok_or("observation outcome must be a non-empty string")?;
                if left_outcome != right_outcome {
                    if left_class == right_class {
                        distinguished_same += 1;
                    } else {
                        distinguished_cross += 1;
                    }
                }
            }
        }
        let discrimination = if cross_class_pairs == 0 {
            0.0
        } else {
            distinguished_cross as f64 / cross_class_pairs as f64
        };
        scored.push(json!({
            "observationId": id,
            "observationStatus": "ELIGIBLE",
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
    scored.sort_by(|left, right| {
        let left_eligible = left["observationStatus"] == "ELIGIBLE";
        let right_eligible = right["observationStatus"] == "ELIGIBLE";
        right_eligible.cmp(&left_eligible).then_with(|| right["discriminationPerCost"]
            .as_f64()
            .unwrap_or(0.0)
            .total_cmp(&left["discriminationPerCost"].as_f64().unwrap_or(0.0))
            .then_with(|| left["observationId"].as_str().cmp(&right["observationId"].as_str()))
        )
    });

    let margins = decision_boundary_margins(hypotheses, &contexts)?;
    Ok(json!({
        "benchmarkId": "sol-atlas-action-equivalence-experiment-design",
        "fixtureStatus": "synthetic",
        "claimCeiling": "SYNTHETIC_FINITE_REFERENCE_ONLY",
        "contextCount": contexts.len(),
        "assumptionFamilyCount": contexts.iter().map(|context| context.family.clone()).collect::<BTreeSet<_>>().len(),
        "hypothesisCount": hypotheses.len(),
        "decisionClassCount": classes.len(),
        "decisionClasses": classes,
        "unresolvedHypothesisIds": unresolved,
        "decisionBoundaryMargins": margins,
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
    let result = fs::read_to_string(path)
        .map_err(|error| error.to_string())
        .and_then(|raw| serde_json::from_str::<Value>(&raw).map_err(|error| error.to_string()))
        .and_then(|input| evaluate(&input));
    match result {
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
        json!({
            "benchmarkId": "sol-atlas-action-equivalence-experiment-design",
            "fixtureStatus": "synthetic",
            "contexts": [
                {"contextId":"civil-nominal","assumptionFamilyId":"civil","nominal":true,"assumptions":{"utility_offset_m":0.0},"perturbationWeights":{"utility_offset_m":1.0}},
                {"contextId":"civil-shift","assumptionFamilyId":"civil","nominal":false,"assumptions":{"utility_offset_m":0.25},"perturbationWeights":{"utility_offset_m":1.0}},
                {"contextId":"civil-shift-far","assumptionFamilyId":"civil","nominal":false,"assumptions":{"utility_offset_m":0.5},"perturbationWeights":{"utility_offset_m":1.0}},
                {"contextId":"safety-nominal","assumptionFamilyId":"safety","nominal":true,"assumptions":{"risk_multiplier":1.0},"perturbationWeights":{"risk_multiplier":1.0}},
                {"contextId":"safety-shift","assumptionFamilyId":"safety","nominal":false,"assumptions":{"risk_multiplier":1.5},"perturbationWeights":{"risk_multiplier":1.0}}
            ],
            "hypotheses": [
                {"hypothesisId":"h1","supportStatus":"qualified","actionsByContext":{"civil-nominal":["build"],"civil-shift":["build"],"civil-shift-far":["build"],"safety-nominal":["build"],"safety-shift":["build"]}},
                {"hypothesisId":"h2","supportStatus":"qualified","actionsByContext":{"civil-nominal":["build"],"civil-shift":["build"],"civil-shift-far":["build"],"safety-nominal":["build"],"safety-shift":["build"]}},
                {"hypothesisId":"h3","supportStatus":"qualified","actionsByContext":{"civil-nominal":["reroute"],"civil-shift":["build"],"civil-shift-far":["build"],"safety-nominal":["reroute"],"safety-shift":["reroute"]}},
                {"hypothesisId":"h4","supportStatus":"unknown","actionsByContext":{"civil-nominal":["build"],"civil-shift":["build"],"civil-shift-far":["build"],"safety-nominal":["build"],"safety-shift":["build"]}}
            ],
            "observations": [
                {"observationId":"physical-only","admissionDisposition":"PERMITTED","costs":{"acquisition":1,"access":0,"processing":0,"delay":0,"calibration":0,"fieldSafety":0,"humanReview":0,"disruption":0},"outcomes":{"h1":"a","h2":"b","h3":"c","h4":"d"}},
                {"observationId":"decision-relevant","admissionDisposition":"PERMITTED","costs":{"acquisition":1,"access":1,"processing":1,"delay":1,"calibration":1,"fieldSafety":1,"humanReview":1,"disruption":1},"outcomes":{"h1":"a","h2":"a","h3":"b","h4":"c"}},
                {"observationId":"no-decision-signal","admissionDisposition":"PERMITTED","costs":{"acquisition":1,"access":0,"processing":0,"delay":0,"calibration":0,"fieldSafety":0,"humanReview":0,"disruption":0},"outcomes":{"h1":"same","h2":"same","h3":"same","h4":"unknown"}},
                {"observationId":"denied-high-signal","admissionDisposition":"REJECT","costs":{"acquisition":0,"access":0,"processing":0,"delay":0,"calibration":0,"fieldSafety":0,"humanReview":0,"disruption":0},"outcomes":{"h1":"x","h2":"y","h3":"z","h4":"w"}},
                {"observationId":"unresolved-permission","admissionDisposition":"ABSTAIN","costs":{"acquisition":1,"access":0,"processing":0,"delay":0,"calibration":0,"fieldSafety":0,"humanReview":0,"disruption":0},"outcomes":{"h1":"x","h2":"y","h3":"z","h4":"w"}}
            ]
        })
    }

    fn margin_report<'a>(report: &'a Value, hypothesis_id: &str, family_id: &str) -> &'a Value {
        report["decisionBoundaryMargins"]
            .as_array()
            .expect("boundary margins are an array")
            .iter()
            .find(|row| row["hypothesisId"] == hypothesis_id && row["assumptionFamilyId"] == family_id)
            .expect("boundary margin exists")
    }

    #[test]
    fn physical_disagreement_does_not_split_identical_action_classes() {
        let report = evaluate(&fixture()).unwrap();
        assert_eq!(report["decisionClassCount"], 2);
        assert_eq!(report["knownCrossClassPairs"], 2);
        assert_eq!(report["knownSameClassPairs"], 1);
    }

    #[test]
    fn unknown_support_never_establishes_equivalence_or_a_boundary_margin() {
        let report = evaluate(&fixture()).unwrap();
        assert_eq!(report["unresolvedHypothesisIds"][0], "h4");
        assert_eq!(report["knownCrossClassPairs"], 2);
        assert_eq!(margin_report(&report, "h4", "civil")["status"], "UNRESOLVED_SUPPORT");
    }

    #[test]
    fn no_decision_signal_has_zero_discrimination() {
        let report = evaluate(&fixture()).unwrap();
        let observations = report["observations"].as_array().unwrap();
        let no_signal = observations
            .iter()
            .find(|row| row["observationId"] == "no-decision-signal")
            .unwrap();
        assert_eq!(no_signal["distinguishedCrossClassPairs"], 0);
        assert_eq!(no_signal["decisionClassDiscrimination"], 0.0);
    }

    #[test]
    fn physical_detail_is_reported_separately_from_action_class_disagreement() {
        let report = evaluate(&fixture()).unwrap();
        let observations = report["observations"].as_array().unwrap();
        let physical = observations
            .iter()
            .find(|row| row["observationId"] == "physical-only")
            .unwrap();
        assert_eq!(physical["distinguishedSameClassPairs"], 1);
        assert_eq!(physical["crossClassPairs"], 2);
    }

    #[test]
    fn decision_boundary_margin_returns_the_nearest_switch_witness() {
        let report = evaluate(&fixture()).unwrap();
        let margin = margin_report(&report, "h3", "civil");
        assert_eq!(margin["status"], "BOUNDARY_WITNESS_FOUND");
        assert_eq!(margin["margin"], 0.25);
        assert_eq!(margin["boundaryWitness"]["contextId"], "civil-shift");
        assert_eq!(margin["boundaryWitness"]["assumptionDelta"]["utility_offset_m"], 0.25);
    }

    #[test]
    fn missing_candidate_actions_prevent_a_false_nearest_margin_claim() {
        let mut input = fixture();
        input["hypotheses"][2]["actionsByContext"].as_object_mut().unwrap().remove("civil-shift");
        let report = evaluate(&input).unwrap();
        let margin = margin_report(&report, "h3", "civil");
        assert_eq!(margin["status"], "UNRESOLVED_CONTEXT_ACTIONS");
        assert!(margin["margin"].is_null());
        assert!(margin["knownBoundaryWitnessUpperBound"].is_object());
    }

    #[test]
    fn unregistered_context_actions_are_rejected() {
        let mut input = fixture();
        input["hypotheses"][0]["actionsByContext"]["unregistered"] = json!(["build"]);
        assert!(evaluate(&input).unwrap_err().contains("unregistered context"));
    }

    #[test]
    fn no_switch_is_bounded_by_the_enumerated_envelope_not_claimed_global() {
        let report = evaluate(&fixture()).unwrap();
        let margin = margin_report(&report, "h1", "civil");
        assert_eq!(margin["status"], "NO_SWITCH_IN_ENUMERATED_ENVELOPE");
        assert!(margin["margin"].is_null());
        assert_eq!(margin["maximumEnumeratedPerturbationDistance"], 0.5);
    }

    #[test]
    fn upstream_admission_precedes_discrimination_and_cost_ranking() {
        let report = evaluate(&fixture()).unwrap();
        let observations = report["observations"].as_array().unwrap();
        let denied = observations.iter().find(|row| row["observationId"] == "denied-high-signal").unwrap();
        let unresolved = observations.iter().find(|row| row["observationId"] == "unresolved-permission").unwrap();
        assert_eq!(denied["observationStatus"], "REJECTED_BY_UPSTREAM_ADMISSION");
        assert_eq!(unresolved["observationStatus"], "ABSTAINED_BY_UPSTREAM_ADMISSION");
        assert!(denied["discriminationPerCost"].is_null());
        assert!(unresolved["discriminationPerCost"].is_null());
        assert_eq!(observations[0]["observationStatus"], "ELIGIBLE");
    }

    #[test]
    fn input_and_context_order_do_not_change_the_report() {
        let mut forward = fixture();
        let mut reversed = fixture();
        reversed["hypotheses"].as_array_mut().unwrap().reverse();
        reversed["contexts"].as_array_mut().unwrap().reverse();
        reversed["observations"].as_array_mut().unwrap().reverse();
        let left = evaluate(&forward).unwrap();
        let right = evaluate(&reversed).unwrap();
        assert_eq!(left, right);
        forward["contexts"].as_array_mut().unwrap().reverse();
        assert_eq!(left, evaluate(&forward).unwrap());
    }

    #[test]
    fn action_names_with_delimiters_do_not_collide() {
        let mut input = fixture();
        input["hypotheses"][1]["actionsByContext"]["civil-nominal"] = json!(["build|reroute"]);
        assert_eq!(evaluate(&input).unwrap()["decisionClassCount"], 3);
    }

    #[test]
    fn duplicate_hypothesis_ids_are_rejected() {
        let mut input = fixture();
        input["hypotheses"][1]["hypothesisId"] = json!("h1");
        assert!(evaluate(&input).unwrap_err().contains("duplicate hypothesisId"));
    }

    #[test]
    fn invalid_perturbation_weights_are_rejected() {
        let mut input = fixture();
        input["contexts"][1]["perturbationWeights"]["utility_offset_m"] = json!(0.0);
        assert!(evaluate(&input).unwrap_err().contains("strictly positive"));
    }

    #[test]
    fn negative_investigation_cost_is_rejected() {
        let mut input = fixture();
        input["observations"][0]["costs"]["access"] = json!(-1.0);
        assert!(evaluate(&input).unwrap_err().contains("non-negative"));
    }
}
