use serde_json::Value;

const SOURCE_PROFILE: &str = include_str!(
    "../../research/earth-observability/fixtures/earth-observability-profile-synthetic-v0.1.json"
);
const PILOT_MANIFEST: &str = include_str!(
    "../../research/earth-observability/oracle-attribution/eo-p-measurement-pilot-v0.1.json"
);
const INPUT_AMBER: &str = include_str!(
    "../../research/earth-observability/oracle-attribution/eo-p-measurement-candidate-input-amber.json"
);
const INPUT_COBALT: &str = include_str!(
    "../../research/earth-observability/oracle-attribution/eo-p-measurement-candidate-input-cobalt.json"
);
const EVALUATOR_TRUTH: &str = include_str!(
    "../../research/earth-observability/oracle-attribution/eo-p-measurement-evaluator-truth.json"
);

fn parse_json(source: &str) -> Value {
    serde_json::from_str(source).expect("committed Earth Observability pilot JSON must parse")
}

fn find_by_string<'a>(rows: &'a [Value], key: &str, value: &str) -> &'a Value {
    rows.iter()
        .find(|row| row[key].as_str() == Some(value))
        .expect("matching source/evaluator row must exist")
}

#[test]
fn p_only_pilot_binds_the_existing_synthetic_profile_revision() {
    let source = parse_json(SOURCE_PROFILE);
    let manifest = parse_json(PILOT_MANIFEST);

    assert_eq!(
        source["fixture_id"].as_str(),
        Some("EARTH-OBSERVABILITY-PROFILE-SYNTHETIC-001")
    );
    assert_eq!(
        source["status"].as_str(),
        Some("synthetic_generated_not_field_data")
    );
    assert_eq!(source["geography"].as_str(), Some("abstract_non_geographic"));
    assert_eq!(
        source["geophysical_observations"].as_array().unwrap().len(),
        22
    );
    assert_eq!(
        source["independent_validation_truth"].as_array().unwrap().len(),
        11
    );

    assert_eq!(
        manifest["source_profile"]["fixture_id"].as_str(),
        source["fixture_id"].as_str()
    );
    assert_eq!(
        manifest["source_profile"]["github_blob_sha1"].as_str(),
        Some("6e6351a565a4297387e8c960ac21d123d6a2ac11")
    );
    assert_eq!(
        manifest["source_profile"]["file_bytes"].as_u64(),
        Some(SOURCE_PROFILE.len() as u64)
    );
    assert_eq!(
        manifest["status"].as_str(),
        Some("synthetic_development_only_not_blind")
    );
    assert_eq!(
        manifest["evaluation_state"]["model_execution"].as_str(),
        Some("NOT_EXECUTED")
    );
}

#[test]
fn p_substitution_changes_only_six_present_measurement_values() {
    let source = parse_json(SOURCE_PROFILE);
    let manifest = parse_json(PILOT_MANIFEST);
    let amber = parse_json(INPUT_AMBER);
    let cobalt = parse_json(INPUT_COBALT);
    let truth = parse_json(EVALUATOR_TRUTH);

    for key in [
        "schema_version",
        "input_id",
        "geography",
        "source_fixture_id",
        "source_fixture_version",
        "source_profile_domain",
        "task",
        "resource_budget",
    ] {
        assert_eq!(amber[key], cobalt[key], "P-only contrast must preserve {key}");
    }

    let source_rows = source["geophysical_observations"].as_array().unwrap();
    let truth_rows = truth["truth_by_sample"].as_array().unwrap();
    let amber_rows = amber["observations"].as_array().unwrap();
    let cobalt_rows = cobalt["observations"].as_array().unwrap();
    assert_eq!(amber_rows.len(), 11);
    assert_eq!(cobalt_rows.len(), 11);

    let mut present_count = 0usize;
    let mut unobserved_count = 0usize;

    for (native, substituted) in amber_rows.iter().zip(cobalt_rows.iter()) {
        assert_eq!(
            native.as_object().unwrap().len(),
            substituted.as_object().unwrap().len()
        );
        for (key, value) in native.as_object().unwrap() {
            if key != "interface_depth_estimate_m" {
                assert_eq!(
                    value, &substituted[key],
                    "P-only contrast must preserve {key}"
                );
            }
        }

        let observation_id = native["observation_id"].as_str().unwrap();
        let source_row = find_by_string(source_rows, "observation_id", observation_id);
        let candidate_sample_id = native["candidate_sample_id"].as_str().unwrap();
        let truth_row = find_by_string(truth_rows, "candidate_sample_id", candidate_sample_id);

        assert_eq!(source_row["site_id"], native["site_id"]);
        assert_eq!(source_row["x_m"], native["x_m"]);
        assert_eq!(truth_row["site_id"], native["site_id"]);
        assert_eq!(truth_row["x_m"], native["x_m"]);

        match native["state"].as_str() {
            Some("present") => {
                present_count += 1;
                assert_eq!(
                    native["interface_depth_estimate_m"],
                    source_row["interface_depth_estimate_m"],
                    "native arm must preserve the source proxy measurement"
                );
                assert_eq!(
                    substituted["interface_depth_estimate_m"],
                    truth_row["true_interface_depth_m"],
                    "P substitution must use truth at the exact same site/chainage"
                );
                assert_eq!(
                    truth_row["acquisition_state"].as_str(),
                    Some("present")
                );
            }
            Some("unobserved") => {
                unobserved_count += 1;
                assert!(native["interface_depth_estimate_m"].is_null());
                assert!(substituted["interface_depth_estimate_m"].is_null());
                assert!(native["standard_uncertainty_m"].is_null());
                assert!(substituted["standard_uncertainty_m"].is_null());
                assert!(truth_row["true_interface_depth_m"].is_number());
                assert_eq!(
                    truth_row["acquisition_state"].as_str(),
                    Some("unobserved")
                );
            }
            other => panic!("unexpected observation state: {other:?}"),
        }
    }

    assert_eq!(present_count, 6);
    assert_eq!(unobserved_count, 5);
    assert_eq!(manifest["expected_counts"]["reference_values_injected"], 6);
}

#[test]
fn candidate_payloads_do_not_contain_evaluator_truth_or_arm_labels() {
    let amber = parse_json(INPUT_AMBER);
    let cobalt = parse_json(INPUT_COBALT);
    for candidate in [&amber, &cobalt] {
        let serialized = serde_json::to_string(candidate)
            .unwrap()
            .to_ascii_lowercase();
        assert!(!serialized.contains("oracle"));
        assert!(!serialized.contains("validation_id"));
        assert!(!serialized.contains("true_interface_depth_m"));
        assert!(!serialized.contains("evaluator_truth"));
        assert!(!serialized.contains("amber"));
        assert!(!serialized.contains("cobalt"));
    }
}

#[test]
fn unavailable_spatial_association_and_temporal_axes_remain_not_identifiable() {
    let manifest = parse_json(PILOT_MANIFEST);
    for axis in ["F", "A", "M"] {
        assert_eq!(
            manifest["axis_identifiability"][axis]["status"].as_str(),
            Some("NOT_IDENTIFIABLE"),
            "unavailable component boundary must not be treated as a zero-effect control"
        );
    }
    assert_eq!(
        manifest["axis_identifiability"]["P"]["status"].as_str(),
        Some("PARTIALLY_IDENTIFIABLE")
    );
    assert_eq!(
        manifest["evaluation_state"]["baseline_score"].as_str(),
        Some("NOT_REPORTED")
    );
    assert_eq!(
        manifest["evaluation_state"]["oracle_diagnostic_score"].as_str(),
        Some("NOT_REPORTED")
    );
    assert_eq!(
        manifest["evaluation_state"]["field_validation"].as_bool(),
        Some(false)
    );
    assert_eq!(
        manifest["evaluation_state"]["physical_sensor_validation"].as_bool(),
        Some(false)
    );
    assert_eq!(
        manifest["evaluation_state"]["official_benchmark_score"].as_bool(),
        Some(false)
    );
}
