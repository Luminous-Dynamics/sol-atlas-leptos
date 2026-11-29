use serde_json::{json, Value};
use std::{collections::BTreeSet, env, fs, process::ExitCode};

fn text_field<'a>(value: &'a Value, key: &str) -> Result<&'a str, String> {
    value
        .get(key)
        .and_then(Value::as_str)
        .filter(|text| !text.is_empty())
        .ok_or_else(|| format!("{key} must be a non-empty string"))
}

fn validate_digest(value: &Value, key: &str) -> Result<&str, String> {
    let digest = text_field(value, key)?;
    if digest.len() != 64 || !digest.bytes().all(|byte| byte.is_ascii_hexdigit()) {
        return Err(format!("{key} must be a 64-character hexadecimal digest"));
    }
    Ok(digest)
}

fn unique_mapping_strings(value: &Value, key: &str) -> Result<BTreeSet<String>, String> {
    let items = value
        .as_array()
        .ok_or_else(|| format!("{key} must be an array"))?
        .iter()
        .map(|item| {
            item.as_str()
                .filter(|text| !text.is_empty())
                .map(str::to_owned)
                .ok_or_else(|| format!("{key} must contain non-empty strings"))
        })
        .collect::<Result<Vec<_>, _>>()?;
    let unique: BTreeSet<String> = items.iter().cloned().collect();
    if items.len() != unique.len() {
        return Err(format!("{key} contains duplicate IDs"));
    }
    Ok(unique)
}

fn map_trace(trace_envelope: &Value, mapping: &Value) -> Result<Value, String> {
    if text_field(mapping, "benchmarkId")? != "sol-atlas-decision-policy-world-map" {
        return Err("unexpected mapping benchmarkId".into());
    }
    if text_field(mapping, "version")? != "0.1.0" {
        return Err("unsupported mapping version".into());
    }
    if text_field(trace_envelope, "benchmarkId")? != "sol-atlas-robust-decision-rule-trace" {
        return Err("unexpected source trace benchmarkId".into());
    }
    if text_field(trace_envelope, "fixtureStatus")? != "synthetic" {
        return Err("reference mapper accepts only the registered synthetic trace fixture".into());
    }

    let trace_digest = validate_digest(trace_envelope, "traceArtifactDigest")?;
    let mapping_trace_digest = validate_digest(mapping, "sourceTraceArtifactDigest")?;
    if trace_digest != mapping_trace_digest {
        return Err("mapping sourceTraceArtifactDigest does not match the trace envelope".into());
    }
    let mapping_digest = validate_digest(mapping, "mappingArtifactDigest")?;
    let trace = mapping
        .get("sourceSelector")
        .ok_or("sourceSelector is required")?;
    let source_trace = trace_envelope
        .get("trace")
        .ok_or("trace envelope is missing trace")?;

    for field in ["traceId", "scenarioId", "portfolioId"] {
        if text_field(trace, field)? != text_field(source_trace, field)? {
            return Err(format!("sourceSelector.{field} does not match the source trace"));
        }
    }
    let run_id = text_field(trace_envelope, "traceRunId")?;
    if run_id != text_field(mapping, "sourceTraceRunId")? {
        return Err("sourceTraceRunId does not match the trace envelope".into());
    }

    let distributions = source_trace
        .get("actionProbabilityByHypothesis")
        .and_then(Value::as_object)
        .ok_or("source trace actionProbabilityByHypothesis is required")?;
    let evaluations = source_trace
        .get("policyEvaluationByHypothesis")
        .and_then(Value::as_object)
        .ok_or("source trace policyEvaluationByHypothesis is required")?;
    if distributions.len() != evaluations.len()
        || distributions.keys().any(|hypothesis| !evaluations.contains_key(hypothesis))
    {
        return Err("trace action-distribution and policy-evaluation hypothesis keys differ".into());
    }

    let mappings = mapping
        .get("hypothesisWorldMap")
        .and_then(Value::as_array)
        .filter(|items| !items.is_empty())
        .ok_or("hypothesisWorldMap must be a non-empty array")?;
    let mut seen_hypotheses = BTreeSet::new();
    let mut seen_targets = BTreeSet::new();
    let mut policy_rows = Vec::new();
    let mut mapping_evidence = Vec::new();

    for entry in mappings {
        let hypothesis = text_field(entry, "hypothesisId")?.to_owned();
        let context_id = text_field(entry, "contextId")?.to_owned();
        let world_id = text_field(entry, "worldId")?.to_owned();
        let evidence_ref = text_field(entry, "mappingEvidenceRef")?.to_owned();
        if !distributions.contains_key(&hypothesis) {
            return Err(format!("mapping references unknown trace hypothesis {hypothesis}"));
        }
        if !seen_hypotheses.insert(hypothesis.clone()) {
            return Err(format!("hypothesis {hypothesis} is mapped more than once"));
        }
        if !seen_targets.insert((context_id.clone(), world_id.clone())) {
            return Err(format!("duplicate target context/world {context_id}/{world_id}"));
        }

        let evaluation = &evaluations[&hypothesis];
        if text_field(evaluation, "status")? != "COMPLETE" {
            return Err(format!(
                "hypothesis {hypothesis} is not policy-complete; SUPPORT_GAP cannot be mapped"
            ));
        }
        let distribution = &distributions[&hypothesis];
        if distribution.is_null() {
            return Err(format!("hypothesis {hypothesis} has no action distribution"));
        }
        let evaluation_distribution = evaluation
            .get("actionProbabilityByAction")
            .ok_or_else(|| format!("hypothesis {hypothesis} missing actionProbabilityByAction"))?;
        if evaluation_distribution != distribution {
            return Err(format!(
                "hypothesis {hypothesis} has inconsistent action distribution fields"
            ));
        }
        let actions = distribution
            .as_object()
            .ok_or_else(|| format!("hypothesis {hypothesis} action distribution must be an object"))?;
        let mut total = 0.0;
        for (action, probability) in actions {
            let p = probability
                .as_f64()
                .filter(|number| number.is_finite() && (0.0..=1.0).contains(number))
                .ok_or_else(|| {
                    format!("hypothesis {hypothesis} has invalid action probability for {action}")
                })?;
            total += p;
        }
        if (total - 1.0).abs() > 1e-12 {
            return Err(format!(
                "hypothesis {hypothesis} action distribution sums to {total}, not one"
            ));
        }

        policy_rows.push(json!({
            "contextId": context_id,
            "worldId": world_id,
            "actionProbabilities": distribution
        }));
        mapping_evidence.push(json!({
            "hypothesisId": hypothesis,
            "contextId": context_id,
            "worldId": world_id,
            "mappingEvidenceRef": evidence_ref
        }));
    }

    let trace_hypotheses: BTreeSet<String> = distributions.keys().cloned().collect();
    if seen_hypotheses != trace_hypotheses {
        let missing: Vec<String> = trace_hypotheses
            .difference(&seen_hypotheses)
            .cloned()
            .collect();
        return Err(format!(
            "hypothesisWorldMap must map every trace hypothesis exactly once; missing {missing:?}"
        ));
    }

    policy_rows.sort_by_key(|row| {
        (
            row["contextId"].as_str().unwrap_or_default().to_owned(),
            row["worldId"].as_str().unwrap_or_default().to_owned(),
        )
    });
    mapping_evidence.sort_by_key(|row| {
        row["hypothesisId"].as_str().unwrap_or_default().to_owned()
    });

    let strategy = mapping
        .get("targetStrategy")
        .ok_or("targetStrategy is required")?;
    let strategy_id = text_field(strategy, "strategyId")?;
    let source_owner = text_field(strategy, "sourceOwner")?;
    let source_run_id = text_field(strategy, "sourceRunId")?;
    let source_artifact_digest = validate_digest(strategy, "sourceArtifactDigest")?;
    let strategy_class = text_field(strategy, "strategyClass")?;
    let admission = text_field(strategy, "admission")?;
    let operational = strategy
        .get("operationallyEligible")
        .and_then(Value::as_bool)
        .ok_or("targetStrategy.operationallyEligible must be boolean")?;
    let contract_identity = strategy
        .get("contractIdentity")
        .ok_or("targetStrategy.contractIdentity is required")?;
    let resource_use = strategy
        .get("resourceUse")
        .ok_or("targetStrategy.resourceUse is required")?;

    Ok(json!({
        "benchmarkId": "sol-atlas-decision-policy-world-map",
        "mappingId": text_field(mapping, "mappingId")?,
        "mappingArtifactDigest": mapping_digest,
        "sourceTrace": {
            "traceRunId": run_id,
            "traceArtifactDigest": trace_digest,
            "traceId": text_field(source_trace, "traceId")?,
            "scenarioId": text_field(source_trace, "scenarioId")?,
            "portfolioId": text_field(source_trace, "portfolioId")?
        },
        "sourceMappingEvidence": mapping_evidence,
        "alternative": {
            "strategyId": strategy_id,
            "strategyClass": strategy_class,
            "sourceOwner": source_owner,
            "sourceRunId": source_run_id,
            "sourceArtifactDigest": source_artifact_digest,
            "contractIdentity": contract_identity,
            "admission": admission,
            "operationallyEligible": operational,
            "resourceUse": resource_use,
            "policyRows": policy_rows
        },
        "claimCeiling": "SYNTHETIC_EXPLICIT_MAPPING_ONLY"
    }))
}

fn run(trace_path: &str, mapping_path: &str) -> Result<Value, String> {
    let trace_input = fs::read_to_string(trace_path).map_err(|error| error.to_string())?;
    let mapping_input = fs::read_to_string(mapping_path).map_err(|error| error.to_string())?;
    let trace: Value =
        serde_json::from_str(&trace_input).map_err(|error| error.to_string())?;
    let mapping: Value =
        serde_json::from_str(&mapping_input).map_err(|error| error.to_string())?;
    map_trace(&trace, &mapping)
}

fn main() -> ExitCode {
    let mut args = env::args().skip(1);
    let Some(trace_path) = args.next() else {
        eprintln!("usage: map_trace_to_policy_rows <trace-envelope.json> <world-map.json>");
        return ExitCode::from(2);
    };
    let Some(mapping_path) = args.next() else {
        eprintln!("usage: map_trace_to_policy_rows <trace-envelope.json> <world-map.json>");
        return ExitCode::from(2);
    };
    match run(&trace_path, &mapping_path) {
        Ok(output) => {
            println!("{output}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("trace-to-policy mapping rejected: {error}");
            ExitCode::FAILURE
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn trace() -> Value {
        serde_json::from_str(include_str!("../../../policy-comparison/trace-envelope.json"))
            .expect("trace fixture")
    }

    fn mapping() -> Value {
        serde_json::from_str(include_str!("../../../policy-comparison/world-map.json"))
            .expect("mapping fixture")
    }

    #[test]
    fn maps_hypothesis_distributions_to_explicit_context_world_rows() {
        let result = map_trace(&trace(), &mapping()).expect("valid explicit mapping");
        let rows = result["alternative"]["policyRows"]
            .as_array()
            .expect("policy rows");
        assert_eq!(rows.len(), 2);
        assert_eq!(rows[0]["contextId"], "asset-owner");
        assert_eq!(rows[0]["worldId"], "later-repair");
        assert_eq!(rows[0]["actionProbabilities"]["preserve_in_situ"], 0.022058823529411766);
        assert_eq!(rows[1]["contextId"], "asset-owner");
        assert_eq!(rows[1]["worldId"], "original-fabric");
        assert_eq!(rows[1]["actionProbabilities"]["preserve_in_situ"], 0.9779411764705882);
    }

    #[test]
    fn trace_digest_and_run_id_must_match_mapping_receipt() {
        let mut input = mapping();
        input["sourceTraceArtifactDigest"] = json!("9".repeat(64));
        assert!(map_trace(&trace(), &input).is_err());
        let mut input = mapping();
        input["sourceTraceRunId"] = json!("different-run");
        assert!(map_trace(&trace(), &input).is_err());
    }

    #[test]
    fn selector_requires_exact_trace_scenario_and_portfolio() {
        let mut input = mapping();
        input["sourceSelector"]["portfolioId"] = json!("different-portfolio");
        assert!(map_trace(&trace(), &input).is_err());
    }

    #[test]
    fn every_hypothesis_must_have_exactly_one_mapping() {
        let mut input = mapping();
        input["hypothesisWorldMap"].as_array_mut().expect("map").pop();
        assert!(map_trace(&trace(), &input).is_err());
        let mut input = mapping();
        input["hypothesisWorldMap"][1]["hypothesisId"] = json!("original_fabric");
        assert!(map_trace(&trace(), &input).is_err());
    }

    #[test]
    fn support_gap_cannot_be_mapped_to_a_complete_policy_row() {
        let mut source = trace();
        source["trace"]["policyEvaluationByHypothesis"]["original_fabric"]["status"] =
            json!("SUPPORT_GAP");
        assert!(map_trace(&source, &mapping()).is_err());
    }

    #[test]
    fn world_map_rejects_duplicate_target_pairs() {
        let mut input = mapping();
        input["hypothesisWorldMap"][1]["worldId"] = json!("original-fabric");
        assert!(map_trace(&trace(), &input).is_err());
    }

    #[test]
    fn mapping_is_deterministic_under_entry_reordering() {
        let first = map_trace(&trace(), &mapping()).expect("valid mapping");
        let mut reordered = mapping();
        reordered["hypothesisWorldMap"].as_array_mut().expect("map").reverse();
        let second = map_trace(&trace(), &reordered).expect("reordered mapping");
        assert_eq!(first, second);
    }
}
