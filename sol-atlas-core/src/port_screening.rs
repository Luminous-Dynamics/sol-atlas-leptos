// Copyright (C) 2024-2026 Tristan Stoltz / Luminous Dynamics
// SPDX-License-Identifier: AGPL-3.0-or-later

//! Evidence-gated coastal and harbour candidate screening.
//!
//! Mandatory legal, ecological, safety, hydrographic, water, community and
//! demand gates are non-compensatory. This module deliberately does not
//! calculate a weighted site score. Its strongest result advances a candidate
//! to detailed feasibility only; it is not a permit or construction approval.
//!
//! SHA-256 strings are format-checked only. Callers must hash immutable source
//! bytes and verify signatures / custody in their evidence store.

use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};

pub const REQUIRED_GATES: [ScreeningGate; 10] = [
    ScreeningGate::MarineEcology,
    ScreeningGate::LegalLandRights,
    ScreeningGate::HydrographicAdequacy,
    ScreeningGate::MetoceanCoastalProcesses,
    ScreeningGate::GeotechnicalStructural,
    ScreeningGate::NavigationOperability,
    ScreeningGate::CargoDemand,
    ScreeningGate::RailLogistics,
    ScreeningGate::UtilitiesWaterEnergy,
    ScreeningGate::CommunityHeritage,
];

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
pub enum ScreeningGate {
    MarineEcology,
    LegalLandRights,
    HydrographicAdequacy,
    MetoceanCoastalProcesses,
    GeotechnicalStructural,
    NavigationOperability,
    CargoDemand,
    RailLogistics,
    UtilitiesWaterEnergy,
    CommunityHeritage,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum EvidenceStatus {
    Verified,
    Provisional,
    Missing,
    Rejected,
    Conflicted,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct EvidenceReceipt {
    pub id: String,
    pub source_uri: String,
    pub version: String,
    /// 64 hexadecimal characters; this module checks format, not content digest.
    pub sha256_hex: String,
    pub acquired_at_unix_ms: u64,
    pub valid_until_unix_ms: Option<u64>,
    pub spatial_scope: String,
    pub horizontal_crs: String,
    pub vertical_datum: String,
    pub uncertainty_statement: String,
    pub custodian: String,
    pub independent_reviewer: Option<String>,
    pub status: EvidenceStatus,
}

impl EvidenceReceipt {
    pub fn is_decision_grade_at(&self, now_unix_ms: u64) -> bool {
        let reviewer_is_independent = self
            .independent_reviewer
            .as_ref()
            .map(|reviewer| {
                !reviewer.trim().is_empty() && reviewer.trim() != self.custodian.trim()
            })
            .unwrap_or(false);

        self.status == EvidenceStatus::Verified
            && !self.id.trim().is_empty()
            && self.source_uri.starts_with("https://")
            && !self.version.trim().is_empty()
            && is_sha256_hex(&self.sha256_hex)
            && self.acquired_at_unix_ms <= now_unix_ms
            && self.valid_until_unix_ms.map(|expiry| now_unix_ms < expiry).unwrap_or(true)
            && !self.spatial_scope.trim().is_empty()
            && !self.horizontal_crs.trim().is_empty()
            && !self.vertical_datum.trim().is_empty()
            && !self.uncertainty_statement.trim().is_empty()
            && !self.custodian.trim().is_empty()
            && reviewer_is_independent
    }
}

fn is_sha256_hex(value: &str) -> bool {
    value.len() == 64 && value.bytes().all(|byte| byte.is_ascii_hexdigit())
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum GateOutcome {
    Pass,
    Fail,
    Unknown,
    Conflict,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct GateAssessment {
    pub gate: ScreeningGate,
    pub outcome: GateOutcome,
    pub evidence_ids: Vec<String>,
    pub rationale: String,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum ScreeningDecision {
    Exclude,
    Conflicted,
    Incomplete,
    /// All mandatory gates pass; advance to detailed feasibility only.
    ReadyForDetailedFeasibility,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ScreeningReport {
    pub candidate_id: String,
    pub decision: ScreeningDecision,
    pub blockers: Vec<String>,
    pub warnings: Vec<String>,
}

/// Evaluate a candidate using a fail-closed, non-compensatory gate model.
///
/// A ReadyForDetailedFeasibility result is not an environmental approval,
/// navigation clearance, investment decision, permit or construction
/// authority. It means only that evidence is sufficiently complete to justify
/// the next, more detailed study stage.
pub fn evaluate_candidate(
    candidate_id: &str,
    now_unix_ms: u64,
    assessments: &[GateAssessment],
    receipts: &[EvidenceReceipt],
) -> ScreeningReport {
    let mut blockers = Vec::new();
    let mut warnings = Vec::new();

    if candidate_id.trim().is_empty() {
        blockers.push("candidate identifier is missing".to_string());
    }

    let mut gate_map: BTreeMap<ScreeningGate, &GateAssessment> = BTreeMap::new();
    let mut duplicate_gate = false;
    for assessment in assessments {
        if gate_map.insert(assessment.gate, assessment).is_some() {
            duplicate_gate = true;
            blockers.push(format!("duplicate assessment for {:?}", assessment.gate));
        }
        if assessment.rationale.trim().is_empty() {
            blockers.push(format!("gate {:?} has no rationale", assessment.gate));
        }
    }

    let mut receipt_map: BTreeMap<&str, &EvidenceReceipt> = BTreeMap::new();
    let mut duplicate_receipt = false;
    for receipt in receipts {
        if receipt_map.insert(receipt.id.as_str(), receipt).is_some() {
            duplicate_receipt = true;
            blockers.push(format!("duplicate evidence receipt id: {}", receipt.id));
        }
    }

    if duplicate_gate || duplicate_receipt {
        return ScreeningReport {
            candidate_id: candidate_id.to_string(),
            decision: ScreeningDecision::Conflicted,
            blockers,
            warnings,
        };
    }

    let mut has_failure = false;
    let mut has_conflict = false;
    let mut has_unknown = !blockers.is_empty();

    for required_gate in REQUIRED_GATES {
        let Some(assessment) = gate_map.get(&required_gate) else {
            has_unknown = true;
            blockers.push(format!("required gate {:?} has no assessment", required_gate));
            continue;
        };

        match assessment.outcome {
            GateOutcome::Fail => {
                has_failure = true;
                blockers.push(format!("hard gate {:?} failed", required_gate));
            }
            GateOutcome::Conflict => {
                has_conflict = true;
                blockers.push(format!("conflicting assessment for {:?}", required_gate));
            }
            GateOutcome::Unknown => {
                has_unknown = true;
                blockers.push(format!("required gate {:?} is unknown", required_gate));
            }
            GateOutcome::Pass => {
                if assessment.evidence_ids.is_empty() {
                    has_unknown = true;
                    blockers.push(format!("passing gate {:?} has no evidence receipts", required_gate));
                }

                let mut gate_receipt_ids = BTreeSet::new();
                for evidence_id in &assessment.evidence_ids {
                    if !gate_receipt_ids.insert(evidence_id) {
                        has_conflict = true;
                        blockers.push(format!(
                            "duplicate evidence reference {} in gate {:?}",
                            evidence_id, required_gate
                        ));
                        continue;
                    }

                    match receipt_map.get(evidence_id.as_str()) {
                        None => {
                            has_unknown = true;
                            blockers.push(format!(
                                "gate {:?} references missing receipt {}",
                                required_gate, evidence_id
                            ));
                        }
                        Some(receipt) if receipt.status == EvidenceStatus::Conflicted => {
                            has_conflict = true;
                            blockers.push(format!(
                                "receipt {} is explicitly conflicted",
                                evidence_id
                            ));
                        }
                        Some(receipt) if !receipt.is_decision_grade_at(now_unix_ms) => {
                            has_unknown = true;
                            blockers.push(format!(
                                "receipt {} is not decision-grade at evaluation time",
                                evidence_id
                            ));
                        }
                        Some(_) => {}
                    }
                }
            }
        }
    }

    let referenced_ids: BTreeSet<&str> = assessments
        .iter()
        .flat_map(|assessment| assessment.evidence_ids.iter().map(String::as_str))
        .collect();

    for receipt in receipts {
        if !referenced_ids.contains(receipt.id.as_str()) {
            warnings.push(format!("unreferenced evidence receipt {}", receipt.id));
        }
    }

    let decision = if has_failure {
        ScreeningDecision::Exclude
    } else if has_conflict {
        ScreeningDecision::Conflicted
    } else if has_unknown {
        ScreeningDecision::Incomplete
    } else {
        ScreeningDecision::ReadyForDetailedFeasibility
    };

    ScreeningReport {
        candidate_id: candidate_id.to_string(),
        decision,
        blockers,
        warnings,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const NOW: u64 = 1_800_000_000_000;

    fn receipt(id: &str) -> EvidenceReceipt {
        EvidenceReceipt {
            id: id.to_string(),
            source_uri: "https://example.org/evidence".to_string(),
            version: "fixture-v1".to_string(),
            sha256_hex: "a".repeat(64),
            acquired_at_unix_ms: NOW - 1_000,
            valid_until_unix_ms: Some(NOW + 1_000),
            spatial_scope: "synthetic candidate study polygon".to_string(),
            horizontal_crs: "EPSG:4326".to_string(),
            vertical_datum: "synthetic verified vertical datum".to_string(),
            uncertainty_statement: "synthetic 95% interval supplied".to_string(),
            custodian: "data-custodian".to_string(),
            independent_reviewer: Some("independent-reviewer".to_string()),
            status: EvidenceStatus::Verified,
        }
    }

    fn all_pass() -> (Vec<GateAssessment>, Vec<EvidenceReceipt>) {
        let assessments = REQUIRED_GATES
            .iter()
            .enumerate()
            .map(|(index, gate)| GateAssessment {
                gate: *gate,
                outcome: GateOutcome::Pass,
                evidence_ids: vec![format!("EV-{index:02}")],
                rationale: "independently reviewed synthetic fixture".to_string(),
            })
            .collect();

        let receipts = (0..REQUIRED_GATES.len())
            .map(|index| receipt(&format!("EV-{index:02}")))
            .collect();

        (assessments, receipts)
    }

    #[test]
    fn all_verified_gates_advance_to_detailed_feasibility_only() {
        let (assessments, receipts) = all_pass();
        let report = evaluate_candidate("TEST-READY", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::ReadyForDetailedFeasibility);
    }

    #[test]
    fn ecological_failure_is_non_compensatory() {
        let (mut assessments, receipts) = all_pass();
        assessments.iter_mut()
            .find(|item| item.gate == ScreeningGate::MarineEcology)
            .unwrap().outcome = GateOutcome::Fail;

        let report = evaluate_candidate("NEGATIVE-CONTROL-ECOLOGY", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Exclude);
    }

    #[test]
    fn missing_gate_is_incomplete() {
        let (mut assessments, receipts) = all_pass();
        assessments.retain(|item| item.gate != ScreeningGate::HydrographicAdequacy);
        let report = evaluate_candidate("TEST-MISSING-GATE", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn unknown_gate_is_incomplete() {
        let (mut assessments, receipts) = all_pass();
        assessments.iter_mut()
            .find(|item| item.gate == ScreeningGate::MetoceanCoastalProcesses)
            .unwrap().outcome = GateOutcome::Unknown;
        let report = evaluate_candidate("TEST-UNKNOWN", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn contradictory_gate_is_conflicted() {
        let (mut assessments, receipts) = all_pass();
        assessments.iter_mut()
            .find(|item| item.gate == ScreeningGate::NavigationOperability)
            .unwrap().outcome = GateOutcome::Conflict;
        let report = evaluate_candidate("TEST-CONFLICT", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Conflicted);
    }

    #[test]
    fn missing_receipt_is_incomplete() {
        let (assessments, mut receipts) = all_pass();
        receipts.pop();
        let report = evaluate_candidate("TEST-MISSING-RECEIPT", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn provisional_receipt_cannot_close_gate() {
        let (assessments, mut receipts) = all_pass();
        receipts[0].status = EvidenceStatus::Provisional;
        let report = evaluate_candidate("TEST-PROVISIONAL", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn expired_receipt_cannot_close_gate() {
        let (assessments, mut receipts) = all_pass();
        receipts[0].valid_until_unix_ms = Some(NOW);
        let report = evaluate_candidate("TEST-EXPIRED", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn conflicted_receipt_produces_conflicted_decision() {
        let (assessments, mut receipts) = all_pass();
        receipts[0].status = EvidenceStatus::Conflicted;
        let report = evaluate_candidate("TEST-CONFLICTED-RECEIPT", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Conflicted);
    }

    #[test]
    fn missing_gate_rationale_is_incomplete() {
        let (mut assessments, receipts) = all_pass();
        assessments[0].rationale.clear();
        let report = evaluate_candidate("TEST-NO-RATIONALE", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn future_dated_receipt_cannot_close_gate() {
        let (assessments, mut receipts) = all_pass();
        receipts[0].acquired_at_unix_ms = NOW + 1;
        let report = evaluate_candidate("TEST-FUTURE", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn custodian_cannot_independently_review_own_receipt() {
        let mut item = receipt("EV-SELF-REVIEW");
        item.independent_reviewer = Some(item.custodian.clone());
        assert!(!item.is_decision_grade_at(NOW));
    }

    #[test]
    fn invalid_digest_format_cannot_close_gate() {
        let (assessments, mut receipts) = all_pass();
        receipts[0].sha256_hex = "not-a-sha256".to_string();
        let report = evaluate_candidate("TEST-BAD-DIGEST", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }

    #[test]
    fn duplicate_gate_assessment_is_conflicted() {
        let (mut assessments, receipts) = all_pass();
        assessments.push(assessments[0].clone());
        let report = evaluate_candidate("TEST-DUPLICATE-GATE", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Conflicted);
    }

    #[test]
    fn duplicate_receipt_id_is_conflicted() {
        let (assessments, mut receipts) = all_pass();
        receipts.push(receipts[0].clone());
        let report = evaluate_candidate("TEST-DUPLICATE-RECEIPT", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Conflicted);
    }

    #[test]
    fn boegoebaai_point_negative_control_excludes() {
        let (mut assessments, receipts) = all_pass();
        assessments.iter_mut()
            .find(|item| item.gate == ScreeningGate::MarineEcology)
            .unwrap().outcome = GateOutcome::Fail;
        let report = evaluate_candidate("BOEGOEBAAI-POINT-NEGATIVE-CONTROL", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Exclude);
    }

    #[test]
    fn blank_candidate_id_is_incomplete() {
        let (assessments, receipts) = all_pass();
        let report = evaluate_candidate("", NOW, &assessments, &receipts);
        assert_eq!(report.decision, ScreeningDecision::Incomplete);
    }
}
