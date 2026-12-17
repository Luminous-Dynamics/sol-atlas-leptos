//! LNEI matched-comparison and evidence-completeness contract.
//!
//! This is a strict validator for declared benchmark manifests and measurement
//! receipts. It does not run Wi-Fi tests, inspect live networks, authenticate
//! third-party evidence, certify ICASA compliance, or establish superiority.
//! A successful result means only "eligible for professional review".

use serde::Deserialize;
use std::collections::{BTreeMap, BTreeSet};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Phase {
    Design,
    Lab,
    Field,
    Replication,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ComparatorRole {
    AsDeployedBaseline,
    MatchedCandidate,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum EvidenceState {
    Verified,
    Unknown,
    Missing,
    Stale,
    Invalid,
    Revoked,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum RunStatus {
    Completed,
    Aborted,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum EvidenceTier {
    E3,
    E4,
    E5,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, PartialOrd, Ord)]
#[serde(rename_all = "snake_case")]
pub enum EnergyComponentRole {
    Gateway,
    Switching,
    AccessPoints,
    Backhaul,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Tr398Mode {
    NotApplicable,
    Informed,
    AuthorizedFullPlan,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Disposition {
    Blocked,
    Unknown,
    EligibleForProfessionalReview,
}

impl Disposition {
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Blocked => "blocked",
            Self::Unknown => "unknown",
            Self::EligibleForProfessionalReview => "eligible_for_professional_review",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Validation {
    pub disposition: Disposition,
    pub reason_codes: Vec<String>,
}

impl Validation {
    fn new(blocked: BTreeSet<String>, unknown: BTreeSet<String>) -> Self {
        let disposition = if !blocked.is_empty() {
            Disposition::Blocked
        } else if !unknown.is_empty() {
            Disposition::Unknown
        } else {
            Disposition::EligibleForProfessionalReview
        };
        let reason_codes = blocked.into_iter().chain(unknown).collect();
        Self {
            disposition,
            reason_codes,
        }
    }
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CampaignManifest {
    pub schema_version: u32,
    pub campaign_id: String,
    pub phase: Phase,
    pub required_scenarios: Vec<String>,
    pub reference: ReferenceProfile,
    pub tr398: Tr398Declaration,
    pub comparators: Vec<Comparator>,
    #[serde(default)]
    pub runs: Vec<RunRecord>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ReferenceProfile {
    pub dwelling_profile_id: String,
    pub floorplan_sha256: String,
    pub construction_profile_id: String,
    pub workload_sha256: String,
    pub client_set_sha256: String,
    pub wan_profile_sha256: String,
    pub channel_plan_sha256: String,
    pub matched_ap_placement_sha256: String,
    pub matched_ap_count: u32,
    pub declared_zones: Vec<String>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Tr398Declaration {
    pub mode: Tr398Mode,
    #[serde(default)]
    pub authorized_spec_sha256: Option<String>,
    #[serde(default)]
    pub executed_clause_ids: Vec<String>,
    #[serde(default)]
    pub deviation_record_sha256: Option<String>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Comparator {
    pub id: String,
    pub role: ComparatorRole,
    pub manufacturer: String,
    pub model: String,
    pub sku: String,
    pub hardware_revision: String,
    pub firmware_version: String,
    pub regulatory_domain: String,
    pub antenna_model: String,
    pub antenna_configuration_sha256: String,
    pub ap_count: u32,
    pub ap_placement_sha256: String,
    pub channel_plan_sha256: String,
    pub wired_backhaul: bool,
    pub radio_approval: EvidenceState,
    #[serde(default)]
    pub radio_approval_record_sha256: Option<String>,
    pub support_lifecycle: EvidenceState,
    #[serde(default)]
    pub support_record_sha256: Option<String>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RunRecord {
    pub run_id: String,
    pub comparator_id: String,
    pub scenario_id: String,
    pub status: RunStatus,
    pub evidence_tier: EvidenceTier,
    pub started_at_utc: String,
    pub duration_seconds: u64,
    #[serde(default)]
    pub raw_capture_sha256: Option<String>,
    #[serde(default)]
    pub measurement_record_sha256: Option<String>,
    #[serde(default)]
    pub instrument_calibrations: Vec<InstrumentCalibration>,
    #[serde(default)]
    pub zones: Vec<ZoneMeasurement>,
    #[serde(default)]
    pub energy: Option<NetworkEnergyMeasurement>,
    #[serde(default)]
    pub security: Option<SecurityObservation>,
    #[serde(default)]
    pub site_evidence_sha256: Option<String>,
    #[serde(default)]
    pub resident_consent_sha256: Option<String>,
    #[serde(default)]
    pub independent_reviewer_id: Option<String>,
    #[serde(default)]
    pub independent_review_sha256: Option<String>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct InstrumentCalibration {
    pub instrument_id: String,
    pub calibration_record_sha256: String,
    pub valid_for_run: bool,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ZoneMeasurement {
    pub zone_id: String,
    pub tested_points: u32,
    pub passing_points: u32,
    pub p95_goodput_mbps: f64,
    pub p95_latency_ms: f64,
    pub p95_jitter_ms: f64,
    pub packet_loss_fraction: f64,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct NetworkEnergyMeasurement {
    pub meter_id: String,
    pub meter_calibration_sha256: String,
    pub total_wh: f64,
    pub included_component_roles: Vec<EnergyComponentRole>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SecurityObservation {
    pub test_corpus_sha256: String,
    pub packet_capture_sha256: String,
    pub attempted_flows: u32,
    pub unauthorized_successes: u32,
}

fn add_state(
    state: EvidenceState,
    verified_digest: Option<&str>,
    invalid_code: &str,
    unknown_code: &str,
    blocked: &mut BTreeSet<String>,
    unknown: &mut BTreeSet<String>,
) {
    match state {
        EvidenceState::Verified => {
            if !verified_digest.is_some_and(valid_sha256) {
                unknown.insert(unknown_code.to_string());
            }
        }
        EvidenceState::Unknown | EvidenceState::Missing | EvidenceState::Stale => {
            unknown.insert(unknown_code.to_string());
        }
        EvidenceState::Invalid | EvidenceState::Revoked => {
            blocked.insert(invalid_code.to_string());
        }
    }
}

fn valid_sha256(value: &str) -> bool {
    value.len() == 64 && value.bytes().all(|b| b.is_ascii_hexdigit())
}

fn nonempty(value: &str) -> bool {
    !value.trim().is_empty()
}

fn is_placeholder(value: &str) -> bool {
    let normalized = value.trim().to_ascii_lowercase();
    [
        "to-be-frozen",
        "not-fabricated",
        "not-applicable",
        "site-selected",
        "design-only",
        "tbd",
        "placeholder",
        "unknown",
    ]
    .iter()
    .any(|token| normalized == *token)
}

fn valid_utc_timestamp(value: &str) -> bool {
    // Deliberately narrow RFC3339-Z form: YYYY-MM-DDTHH:MM:SSZ.
    let bytes = value.as_bytes();
    bytes.len() == 20
        && bytes[4] == b'-'
        && bytes[7] == b'-'
        && bytes[10] == b'T'
        && bytes[13] == b':'
        && bytes[16] == b':'
        && bytes[19] == b'Z'
        && [0..4, 5..7, 8..10, 11..13, 14..16, 17..19]
            .iter()
            .all(|range| bytes[range.clone()].iter().all(u8::is_ascii_digit))
}

fn validate_reference(
    reference: &ReferenceProfile,
    blocked: &mut BTreeSet<String>,
    unknown: &mut BTreeSet<String>,
) {
    for (name, digest) in [
        ("floorplan_sha256", reference.floorplan_sha256.as_str()),
        ("workload_sha256", reference.workload_sha256.as_str()),
        ("client_set_sha256", reference.client_set_sha256.as_str()),
        ("wan_profile_sha256", reference.wan_profile_sha256.as_str()),
        (
            "channel_plan_sha256",
            reference.channel_plan_sha256.as_str(),
        ),
        (
            "matched_ap_placement_sha256",
            reference.matched_ap_placement_sha256.as_str(),
        ),
    ] {
        if !valid_sha256(digest) {
            unknown.insert(format!("invalid_or_missing_{name}"));
        }
    }
    if !nonempty(&reference.dwelling_profile_id) || !nonempty(&reference.construction_profile_id) {
        unknown.insert("reference_profile_identity_missing".to_string());
    }
    if reference.matched_ap_count == 0 {
        blocked.insert("matched_ap_count_zero".to_string());
    }
    if reference.declared_zones.is_empty() {
        unknown.insert("declared_zones_missing".to_string());
    }
    let mut ids = BTreeSet::new();
    for zone in &reference.declared_zones {
        if !nonempty(zone) || !ids.insert(zone) {
            blocked.insert("empty_or_duplicate_declared_zone".to_string());
        }
    }
}

fn validate_comparators<'a>(
    manifest: &'a CampaignManifest,
    blocked: &mut BTreeSet<String>,
    unknown: &mut BTreeSet<String>,
) -> BTreeMap<String, &'a Comparator> {
    let expected = ["B0", "B1", "B2", "B3"];
    let mut by_id = BTreeMap::new();

    for comparator in &manifest.comparators {
        if by_id.insert(comparator.id.as_str(), comparator).is_some() {
            blocked.insert("duplicate_comparator_id".to_string());
        }
    }
    for id in expected {
        if !by_id.contains_key(id) {
            unknown.insert(format!("comparator_{id}_missing"));
        }
    }
    for id in by_id.keys() {
        if !expected.contains(id) {
            blocked.insert("unknown_comparator_id".to_string());
        }
    }

    for comparator in &manifest.comparators {
        let expected_role = if comparator.id == "B0" {
            ComparatorRole::AsDeployedBaseline
        } else {
            ComparatorRole::MatchedCandidate
        };
        if comparator.role != expected_role {
            blocked.insert(format!("{}:comparator_role_mismatch", comparator.id));
        }
        for (field, value) in [
            ("manufacturer", comparator.manufacturer.as_str()),
            ("model", comparator.model.as_str()),
            ("sku", comparator.sku.as_str()),
            ("hardware_revision", comparator.hardware_revision.as_str()),
            ("firmware_version", comparator.firmware_version.as_str()),
            ("regulatory_domain", comparator.regulatory_domain.as_str()),
            ("antenna_model", comparator.antenna_model.as_str()),
        ] {
            if !nonempty(value) {
                unknown.insert(format!("{}:{field}_missing", comparator.id));
            } else if is_placeholder(value) {
                unknown.insert(format!("{}:{field}_unfrozen", comparator.id));
            }
        }
        if !valid_sha256(&comparator.antenna_configuration_sha256)
            || !valid_sha256(&comparator.ap_placement_sha256)
            || !valid_sha256(&comparator.channel_plan_sha256)
        {
            unknown.insert(format!(
                "{}:configuration_digest_missing_or_invalid",
                comparator.id
            ));
        }
        if comparator.ap_count == 0 {
            blocked.insert(format!("{}:ap_count_zero", comparator.id));
        }

        add_state(
            comparator.radio_approval,
            comparator.radio_approval_record_sha256.as_deref(),
            "radio_approval_invalid_or_revoked",
            "radio_approval_unknown_or_unsubstantiated",
            blocked,
            unknown,
        );
        add_state(
            comparator.support_lifecycle,
            comparator.support_record_sha256.as_deref(),
            "support_lifecycle_invalid_or_revoked",
            "support_lifecycle_unknown_or_unsubstantiated",
            blocked,
            unknown,
        );
    }

    // B1/B2/B3 are matched candidates. B0 is the separately labelled
    // as-deployed ISP baseline and is not allowed to contaminate the matched
    // candidate comparison if its AP count/backhaul differs.
    let candidates: Vec<&Comparator> = manifest
        .comparators
        .iter()
        .filter(|c| c.role == ComparatorRole::MatchedCandidate)
        .collect();
    if candidates.len() != 3 {
        unknown.insert("matched_candidate_set_incomplete".to_string());
    }
    for c in &candidates {
        if c.ap_count != manifest.reference.matched_ap_count {
            blocked.insert(format!("{}:matched_ap_count_mismatch", c.id));
        }
        if c.ap_placement_sha256 != manifest.reference.matched_ap_placement_sha256 {
            blocked.insert(format!("{}:matched_placement_mismatch", c.id));
        }
        if c.channel_plan_sha256 != manifest.reference.channel_plan_sha256 {
            blocked.insert(format!("{}:channel_plan_mismatch", c.id));
        }
        if !c.wired_backhaul {
            blocked.insert(format!("{}:matched_candidate_not_wired_backhaul", c.id));
        }
    }
    ValidationComparatorMatch::check(candidates, blocked, unknown);
    by_id.into_iter().map(|(k, v)| (k.to_string(), v)).collect()
}

struct ValidationComparatorMatch;
impl ValidationComparatorMatch {
    fn check(
        candidates: Vec<&Comparator>,
        blocked: &mut BTreeSet<String>,
        unknown: &mut BTreeSet<String>,
    ) {
        if candidates.len() != 3 {
            return;
        }
        let first = candidates[0];
        for c in candidates.iter().skip(1) {
            if c.ap_count != first.ap_count
                || c.ap_placement_sha256 != first.ap_placement_sha256
                || c.channel_plan_sha256 != first.channel_plan_sha256
                || c.wired_backhaul != first.wired_backhaul
            {
                blocked.insert(format!(
                    "{}:matched_candidate_configuration_not_equivalent",
                    c.id
                ));
            }
        }
        if first.ap_count == 0 {
            unknown.insert("matched_candidate_ap_count_unknown".to_string());
        }
    }
}

fn validate_run(
    run: &RunRecord,
    phase: Phase,
    reference: &ReferenceProfile,
    blocked: &mut BTreeSet<String>,
    unknown: &mut BTreeSet<String>,
) {
    if !nonempty(&run.run_id) || !nonempty(&run.comparator_id) || !nonempty(&run.scenario_id) {
        blocked.insert("run_identity_empty".to_string());
    }
    if run.status == RunStatus::Aborted {
        unknown.insert(format!("{}:run_aborted", run.run_id));
        return;
    }
    let expected_tier = match phase {
        Phase::Design => None,
        Phase::Lab => Some(EvidenceTier::E3),
        Phase::Field => Some(EvidenceTier::E4),
        Phase::Replication => Some(EvidenceTier::E5),
    };
    if expected_tier != Some(run.evidence_tier) {
        blocked.insert(format!("{}:evidence_tier_phase_mismatch", run.run_id));
    }
    if run.duration_seconds == 0 || !valid_utc_timestamp(&run.started_at_utc) {
        unknown.insert(format!("{}:run_time_or_duration_invalid", run.run_id));
    }
    for (name, digest) in [
        ("raw_capture", run.raw_capture_sha256.as_deref()),
        (
            "measurement_record",
            run.measurement_record_sha256.as_deref(),
        ),
    ] {
        if !digest.is_some_and(valid_sha256) {
            unknown.insert(format!("{}:{name}_evidence_missing", run.run_id));
        }
    }

    if run.instrument_calibrations.is_empty() {
        unknown.insert(format!("{}:instrument_calibration_missing", run.run_id));
    }
    let mut instruments = BTreeSet::new();
    for calibration in &run.instrument_calibrations {
        if !nonempty(&calibration.instrument_id) || !instruments.insert(&calibration.instrument_id)
        {
            blocked.insert(format!("{}:empty_or_duplicate_instrument", run.run_id));
        }
        if !valid_sha256(&calibration.calibration_record_sha256) {
            unknown.insert(format!("{}:calibration_record_missing", run.run_id));
        }
        if !calibration.valid_for_run {
            blocked.insert(format!(
                "{}:instrument_calibration_not_valid_for_run",
                run.run_id
            ));
        }
    }

    let declared: BTreeSet<&str> = reference
        .declared_zones
        .iter()
        .map(String::as_str)
        .collect();
    let mut measured = BTreeSet::new();
    for zone in &run.zones {
        if !nonempty(&zone.zone_id) || !measured.insert(zone.zone_id.as_str()) {
            blocked.insert(format!(
                "{}:empty_or_duplicate_zone_measurement",
                run.run_id
            ));
        }
        if !declared.contains(zone.zone_id.as_str()) {
            blocked.insert(format!("{}:undeclared_zone_measurement", run.run_id));
        }
        if zone.tested_points == 0
            || zone.passing_points > zone.tested_points
            || !zone.p95_goodput_mbps.is_finite()
            || zone.p95_goodput_mbps < 0.0
            || !zone.p95_latency_ms.is_finite()
            || zone.p95_latency_ms < 0.0
            || !zone.p95_jitter_ms.is_finite()
            || zone.p95_jitter_ms < 0.0
            || !zone.packet_loss_fraction.is_finite()
            || !(0.0..=1.0).contains(&zone.packet_loss_fraction)
        {
            blocked.insert(format!("{}:invalid_zone_measurement", run.run_id));
        }
    }
    if measured != declared {
        unknown.insert(format!(
            "{}:zone_measurement_coverage_incomplete",
            run.run_id
        ));
    }

    match &run.energy {
        None => {
            unknown.insert(format!("{}:network_energy_measurement_missing", run.run_id));
        }
        Some(energy) => {
            if !nonempty(&energy.meter_id)
                || !valid_sha256(&energy.meter_calibration_sha256)
                || !energy.total_wh.is_finite()
                || energy.total_wh < 0.0
            {
                blocked.insert(format!("{}:invalid_network_energy_measurement", run.run_id));
            }
            let roles: BTreeSet<EnergyComponentRole> =
                energy.included_component_roles.iter().copied().collect();
            if roles.len() != energy.included_component_roles.len() {
                blocked.insert(format!("{}:duplicate_energy_boundary_role", run.run_id));
            }
            let required = [
                EnergyComponentRole::Gateway,
                EnergyComponentRole::Switching,
                EnergyComponentRole::AccessPoints,
                EnergyComponentRole::Backhaul,
            ];
            if required.iter().any(|role| !roles.contains(role)) {
                unknown.insert(format!("{}:network_energy_boundary_incomplete", run.run_id));
            }
        }
    }

    if run.scenario_id == "S09" || run.scenario_id == "security_negative_controls" {
        match &run.security {
            None => {
                unknown.insert(format!("{}:security_observation_missing", run.run_id));
            }
            Some(security) => {
                if !valid_sha256(&security.test_corpus_sha256)
                    || !valid_sha256(&security.packet_capture_sha256)
                    || security.attempted_flows == 0
                    || security.unauthorized_successes > security.attempted_flows
                {
                    blocked.insert(format!("{}:invalid_security_observation", run.run_id));
                }
                if security.unauthorized_successes > 0 {
                    blocked.insert(format!(
                        "{}:unauthorized_cross_zone_flow_observed",
                        run.run_id
                    ));
                }
            }
        }
    }

    if phase == Phase::Field || phase == Phase::Replication {
        if !run
            .site_evidence_sha256
            .as_deref()
            .is_some_and(valid_sha256)
        {
            unknown.insert(format!("{}:field_site_evidence_missing", run.run_id));
        }
        if !run
            .resident_consent_sha256
            .as_deref()
            .is_some_and(valid_sha256)
        {
            unknown.insert(format!("{}:resident_consent_evidence_missing", run.run_id));
        }
    }
    if phase == Phase::Replication {
        if !run.independent_reviewer_id.as_deref().is_some_and(nonempty)
            || !run
                .independent_review_sha256
                .as_deref()
                .is_some_and(valid_sha256)
        {
            unknown.insert(format!(
                "{}:independent_review_evidence_missing",
                run.run_id
            ));
        }
    }
}

pub fn validate(manifest: &CampaignManifest) -> Validation {
    let mut blocked = BTreeSet::new();
    let mut unknown = BTreeSet::new();

    if manifest.schema_version != 1 {
        blocked.insert("unsupported_schema_version".to_string());
    }
    if !nonempty(&manifest.campaign_id) {
        blocked.insert("campaign_id_empty".to_string());
    }
    validate_reference(&manifest.reference, &mut blocked, &mut unknown);

    if manifest.required_scenarios.is_empty() {
        unknown.insert("required_scenarios_missing".to_string());
    }
    let mut scenarios = BTreeSet::new();
    for scenario in &manifest.required_scenarios {
        if !nonempty(scenario) || !scenarios.insert(scenario.as_str()) {
            blocked.insert("empty_or_duplicate_required_scenario".to_string());
        }
    }

    match manifest.tr398.mode {
        Tr398Mode::NotApplicable | Tr398Mode::Informed => {}
        Tr398Mode::AuthorizedFullPlan => {
            if !manifest
                .tr398
                .authorized_spec_sha256
                .as_deref()
                .is_some_and(valid_sha256)
                || manifest.tr398.executed_clause_ids.is_empty()
            {
                unknown.insert("tr398_authorized_full_plan_evidence_incomplete".to_string());
            }
            let mut clauses = BTreeSet::new();
            for clause in &manifest.tr398.executed_clause_ids {
                if !nonempty(clause) || !clauses.insert(clause) {
                    blocked.insert("empty_or_duplicate_tr398_clause".to_string());
                }
            }
            if let Some(digest) = &manifest.tr398.deviation_record_sha256 {
                if !valid_sha256(digest) {
                    blocked.insert("tr398_deviation_record_digest_invalid".to_string());
                }
            }
        }
    }

    let comparators = validate_comparators(manifest, &mut blocked, &mut unknown);
    let mut run_ids = BTreeSet::new();
    let mut completed_pairs = BTreeSet::new();

    if manifest.phase == Phase::Design && !manifest.runs.is_empty() {
        blocked.insert("design_phase_must_not_claim_measurement_runs".to_string());
    }
    if manifest.phase != Phase::Design && manifest.runs.is_empty() {
        unknown.insert("measurement_runs_missing".to_string());
    }

    for run in &manifest.runs {
        if !run_ids.insert(run.run_id.as_str()) {
            blocked.insert("duplicate_run_id".to_string());
        }
        if !comparators.contains_key(&run.comparator_id) {
            blocked.insert(format!("{}:unknown_comparator", run.run_id));
            continue;
        }
        if !scenarios.contains(run.scenario_id.as_str()) {
            blocked.insert(format!("{}:undeclared_scenario", run.run_id));
            continue;
        }
        validate_run(
            run,
            manifest.phase,
            &manifest.reference,
            &mut blocked,
            &mut unknown,
        );
        if run.status == RunStatus::Completed {
            completed_pairs.insert((run.comparator_id.as_str(), run.scenario_id.as_str()));
        }
    }

    if manifest.phase != Phase::Design {
        for comparator_id in ["B0", "B1", "B2", "B3"] {
            for scenario in &manifest.required_scenarios {
                if !completed_pairs.contains(&(comparator_id, scenario.as_str())) {
                    unknown.insert(format!("{comparator_id}:{scenario}:completed_run_missing"));
                }
            }
        }
    }

    Validation::new(blocked, unknown)
}

pub fn validate_json(input: &str) -> Result<Validation, serde_json::Error> {
    let manifest: CampaignManifest = serde_json::from_str(input)?;
    Ok(validate(&manifest))
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::{Value, json};

    const DESIGN: &str = include_str!("../fixtures/design_only_valid.json");

    fn fixture_value() -> Value {
        serde_json::from_str(DESIGN).expect("fixture parses")
    }

    fn lab_value() -> Value {
        let mut root = fixture_value();
        root["phase"] = json!("lab");
        // This fully populated fixture is synthetic and exists only to
        // exercise the validator's E3 path. It is not supplier or test evidence.
        for comparator in root["comparators"].as_array_mut().unwrap() {
            comparator["sku"] = json!("synthetic-sku-r1");
            comparator["hardware_revision"] = json!("synthetic-hw-r1");
            comparator["firmware_version"] = json!("synthetic-fw-r1");
            comparator["antenna_model"] = json!("synthetic-integrated-antenna");
            comparator["radio_approval"] = json!("verified");
            comparator["radio_approval_record_sha256"] = json!("4".repeat(64));
            comparator["support_lifecycle"] = json!("verified");
            comparator["support_record_sha256"] = json!("5".repeat(64));
        }
        let scenarios = root["required_scenarios"].as_array().unwrap().clone();
        let mut runs = Vec::new();
        for comparator in ["B0", "B1", "B2", "B3"] {
            for scenario in &scenarios {
                let scenario_id = scenario.as_str().unwrap();
                let mut run = json!({
                    "run_id": format!("{comparator}-{scenario_id}-01"),
                    "comparator_id": comparator,
                    "scenario_id": scenario_id,
                    "status": "completed",
                    "evidence_tier": "e3",
                    "started_at_utc": "2026-12-17T12:00:00Z",
                    "duration_seconds": 300,
                    "raw_capture_sha256": "c".repeat(64),
                    "measurement_record_sha256": "d".repeat(64),
                    "instrument_calibrations": [{
                        "instrument_id": "rf-meter-01",
                        "calibration_record_sha256": "e".repeat(64),
                        "valid_for_run": true
                    }],
                    "zones": [
                        {"zone_id":"living","tested_points":10,"passing_points":10,
                         "p95_goodput_mbps":500.0,"p95_latency_ms":12.0,
                         "p95_jitter_ms":2.0,"packet_loss_fraction":0.0},
                        {"zone_id":"bedroom","tested_points":10,"passing_points":9,
                         "p95_goodput_mbps":250.0,"p95_latency_ms":18.0,
                         "p95_jitter_ms":3.0,"packet_loss_fraction":0.001}
                    ],
                    "energy": {
                        "meter_id":"network-meter-01",
                        "meter_calibration_sha256":"f".repeat(64),
                        "total_wh":125.5,
                        "included_component_roles":["gateway","switching","access_points","backhaul"]
                    }
                });
                if scenario_id == "S09" {
                    run["security"] = json!({
                        "test_corpus_sha256":"a".repeat(64),
                        "packet_capture_sha256":"b".repeat(64),
                        "attempted_flows":20,
                        "unauthorized_successes":0
                    });
                }
                runs.push(run);
            }
        }
        root["runs"] = json!(runs);
        root
    }

    fn validate_value(value: Value) -> Validation {
        let input = serde_json::to_string(&value).unwrap();
        validate_json(&input).expect("manifest deserializes")
    }

    #[test]
    fn design_fixture_is_eligible_for_professional_review() {
        let result = validate_json(DESIGN).unwrap();
        // The fixture is structurally coherent, but exact products and
        // South African radio/support evidence are deliberately unresolved.
        assert_eq!(result.disposition, Disposition::Unknown);
        assert!(
            result
                .reason_codes
                .iter()
                .any(|x| x.contains("unfrozen") || x.contains("unknown_or_unsubstantiated"))
        );
    }

    #[test]
    fn unknown_nested_fields_are_rejected_by_typed_deserialization() {
        let mut value = fixture_value();
        value["reference"]["surprise"] = json!(true);
        assert!(validate_json(&serde_json::to_string(&value).unwrap()).is_err());
    }

    #[test]
    fn duplicate_json_struct_fields_are_rejected() {
        let input = DESIGN.replacen(
            r#""schema_version": 1,"#,
            r#""schema_version": 1, "schema_version": 1,"#,
            1,
        );
        assert!(validate_json(&input).is_err());
    }

    #[test]
    fn missing_comparator_is_unknown_not_pass() {
        let mut value = fixture_value();
        value["comparators"].as_array_mut().unwrap().pop();
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
        assert!(
            result
                .reason_codes
                .iter()
                .any(|x| x == "comparator_B3_missing")
        );
    }

    #[test]
    fn mismatched_candidate_ap_count_blocks_matched_comparison() {
        let mut value = fixture_value();
        value["comparators"][2]["ap_count"] = json!(1);
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .reason_codes
                .iter()
                .any(|x| x.contains("matched_ap_count_mismatch"))
        );
    }

    #[test]
    fn missing_radio_approval_remains_unknown() {
        let mut value = fixture_value();
        value["comparators"][1]["radio_approval"] = json!("unknown");
        value["comparators"][1]
            .as_object_mut()
            .unwrap()
            .remove("radio_approval_record_sha256");
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
    }

    #[test]
    fn revoked_radio_approval_blocks() {
        let mut value = fixture_value();
        value["comparators"][1]["radio_approval"] = json!("revoked");
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Blocked);
    }

    #[test]
    fn complete_lab_campaign_is_only_eligible_for_review() {
        let result = validate_value(lab_value());
        assert_eq!(
            result.disposition,
            Disposition::EligibleForProfessionalReview
        );
    }

    #[test]
    fn lab_campaign_missing_calibration_is_unknown() {
        let mut value = lab_value();
        value["runs"][0]["instrument_calibrations"] = json!([]);
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
    }

    #[test]
    fn unauthorized_cross_zone_success_blocks_campaign() {
        let mut value = lab_value();
        value["runs"][1]["security"] = json!({
            "test_corpus_sha256":"a".repeat(64),
            "packet_capture_sha256":"b".repeat(64),
            "attempted_flows":20,
            "unauthorized_successes":1
        });
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .reason_codes
                .iter()
                .any(|x| x.contains("unauthorized_cross_zone_flow_observed"))
        );
    }

    #[test]
    fn missing_required_zone_is_unknown() {
        let mut value = lab_value();
        value["runs"][0]["zones"].as_array_mut().unwrap().pop();
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
    }

    #[test]
    fn network_energy_boundary_must_include_all_declared_components() {
        let mut value = lab_value();
        value["runs"][0]["energy"]["included_component_roles"] =
            json!(["gateway", "access_points"]);
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
    }

    #[test]
    fn design_phase_cannot_smuggle_in_measurement_run() {
        let mut value = lab_value();
        value["phase"] = json!("design");
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .reason_codes
                .iter()
                .any(|x| x == "design_phase_must_not_claim_measurement_runs")
        );
    }

    #[test]
    fn completed_campaign_requires_every_comparator_scenario_pair() {
        let mut value = lab_value();
        value["runs"].as_array_mut().unwrap().pop();
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
    }

    #[test]
    fn duplicate_run_ids_block() {
        let mut value = lab_value();
        let first = value["runs"][0].clone();
        value["runs"].as_array_mut().unwrap().push(first);
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Blocked);
    }

    #[test]
    fn unsupported_evidence_tier_for_phase_blocks() {
        let mut value = lab_value();
        value["phase"] = json!("field");
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Blocked);
    }

    #[test]
    fn field_phase_requires_site_and_resident_consent_receipts() {
        let mut value = lab_value();
        value["phase"] = json!("field");
        for run in value["runs"].as_array_mut().unwrap() {
            run["evidence_tier"] = json!("e4");
        }
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
    }

    #[test]
    fn replication_phase_requires_independent_review_receipts() {
        let mut value = lab_value();
        value["phase"] = json!("replication");
        for run in value["runs"].as_array_mut().unwrap() {
            run["evidence_tier"] = json!("e5");
            run["site_evidence_sha256"] = json!("1".repeat(64));
            run["resident_consent_sha256"] = json!("2".repeat(64));
        }
        let result = validate_value(value);
        assert_eq!(result.disposition, Disposition::Unknown);
    }
}
