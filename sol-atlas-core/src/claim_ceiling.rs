// Copyright (C) 2026 Luminous Dynamics
// SPDX-License-Identifier: AGPL-3.0-or-later

//! Pure Rust evaluator for AquaFabric's non-compensatory claim-ceiling contract.
//!
//! This module composes already-qualified stage receipts. It does not fetch
//! evidence, run hydrology models, determine legal rights, calibrate instruments,
//! estimate causal effects, or establish scientific truth.
//!
//! An EligibleForIndependentReview result is always paired with
//! EligibleNotEstablished; it is not an accepted or proven claim.

use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;

/// Claim classes owned semantically by the intervention-outcome contract.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ClaimClass {
    MethodValidationOnly,
    ImplementationOutput,
    OperationalPerformance,
    ObservedPhysicalOutcome,
    AttributableInterventionEffect,
    ModelledBenefitProjection,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ScenarioClass {
    SyntheticMethodTest,
    SyntheticAdversarial,
    SyntheticPositiveControl,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ValidationStatus {
    Pass,
    Blocked,
    Unknown,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ApplicabilityDisposition {
    ScreeningCandidate,
    Investigate,
    Reject,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ClaimScopeStatus {
    Permitted,
    Unlisted,
    Prohibited,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SourceEvidenceState {
    MetadataOnly,
    SampleDownloaded,
    IngestedNotValidated,
    IndependentlyValidated,
}

impl SourceEvidenceState {
    const fn rank(self) -> u8 {
        match self {
            Self::MetadataOnly => 0,
            Self::SampleDownloaded => 1,
            Self::IngestedNotValidated => 2,
            Self::IndependentlyValidated => 3,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum RightsStatus {
    Passed,
    Failed,
    Unknown,
    Revoked,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum MeasurementQualificationStatus {
    Passed,
    Failed,
    Unknown,
    NotAssessed,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum SourceArtifactId {
    #[serde(rename = "hsacb")]
    Hsacb,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum PhysicalArtifactId {
    #[serde(rename = "xswc")]
    Xswc,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum OutcomeArtifactId {
    #[serde(rename = "aiob")]
    Aiob,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SourceStage {
    pub artifact_id: SourceArtifactId,
    pub validation_status: ValidationStatus,
    pub applicability_disposition: ApplicabilityDisposition,
    pub claim_scope_status: ClaimScopeStatus,
    pub source_state: SourceEvidenceState,
    pub rights_status: RightsStatus,
    pub measurement_qualification_status: MeasurementQualificationStatus,
    pub measurement_receipt_present: bool,
    pub source_record_digest_present: bool,
    pub implementation_record_present: bool,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum PhysicalResultStatus {
    PassSyntheticCompositionOnly,
    PassObservedComposition,
    PassModelledComposition,
    Blocked,
    Unknown,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum PhysicalEvidenceClass {
    Synthetic,
    Observed,
    FieldVerified,
    Modelled,
    Unknown,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum PhysicalClaimCeiling {
    SyntheticCompositionOnly,
    ObservedCompositionOnly,
    ModelledCompositionOnly,
    None,
    NotRequired,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct PhysicalStage {
    pub artifact_id: PhysicalArtifactId,
    pub validation_status: ValidationStatus,
    pub result_status: PhysicalResultStatus,
    pub evidence_class: PhysicalEvidenceClass,
    pub claim_ceiling: PhysicalClaimCeiling,
    pub receipt_digest_present: bool,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum OutcomeEvidenceTier {
    E0,
    E1,
    E2,
    E3,
    E4,
    E5,
    NotRequired,
}

impl OutcomeEvidenceTier {
    fn rank(self) -> Option<u8> {
        match self {
            Self::E0 => Some(0),
            Self::E1 => Some(1),
            Self::E2 => Some(2),
            Self::E3 => Some(3),
            Self::E4 => Some(4),
            Self::E5 => Some(5),
            Self::NotRequired => None,
        }
    }

    fn is_at_least(self, minimum: u8) -> bool {
        self.rank().is_some_and(|rank| rank >= minimum)
    }

    fn is_low_for_effect(self) -> bool {
        matches!(self, Self::E0 | Self::E1 | Self::E2)
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum OutcomeEvidenceClass {
    Synthetic,
    Desk,
    Modelled,
    Observed,
    QuasiExperimental,
    Experimental,
    Replicated,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum CounterfactualDesign {
    NoneDescriptiveOnly,
    Randomized,
    MatchedControl,
    DifferenceInDifferences,
    SyntheticControl,
    InterruptedTimeSeries,
    Other,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum CalibrationStatus {
    Verified,
    Partial,
    Unknown,
    NotApplicable,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ModelValidationStatus {
    Passed,
    Failed,
    Unknown,
    NotApplicable,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AdjudicationStatus {
    NotReviewed,
    InReview,
    AcceptedWithLimits,
    Rejected,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum GuardrailStatus {
    Passed,
    Failed,
    Unknown,
    NotApplicable,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct OutcomeGuardrails {
    pub authority_status: GuardrailStatus,
    pub environmental_flow_status: GuardrailStatus,
    pub water_quality_status: GuardrailStatus,
    pub rights_status: GuardrailStatus,
    pub service_floor_status: GuardrailStatus,
    pub lifecycle_funding_status: GuardrailStatus,
}

impl OutcomeGuardrails {
    fn statuses(&self) -> [GuardrailStatus; 6] {
        [
            self.authority_status,
            self.environmental_flow_status,
            self.water_quality_status,
            self.rights_status,
            self.service_floor_status,
            self.lifecycle_funding_status,
        ]
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct OutcomeStage {
    pub artifact_id: OutcomeArtifactId,
    pub validation_status: ValidationStatus,
    pub evidence_tier: OutcomeEvidenceTier,
    pub evidence_class: OutcomeEvidenceClass,
    pub counterfactual_design: CounterfactualDesign,
    pub pre_registered: Option<bool>,
    pub effect_estimate_present: bool,
    pub guardrails: OutcomeGuardrails,
    pub calibration_status: CalibrationStatus,
    pub uncertainty_present: bool,
    pub model_validation_status: ModelValidationStatus,
    pub assumptions_declared: bool,
    pub adjudication_status: AdjudicationStatus,
    pub independent_reviewer_present: bool,
    pub intervention_record_present: bool,
    pub receipt_digest_present: bool,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ClaimEvidence {
    pub claim_class: ClaimClass,
    pub scenario_class: ScenarioClass,
    pub source_stage: SourceStage,
    pub physical_stage: PhysicalStage,
    pub outcome_stage: OutcomeStage,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Disposition {
    MethodTestOnly,
    EligibleForIndependentReview,
    Investigate,
    Blocked,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ClaimStatus {
    MethodBehaviorTested,
    NotEstablished,
    EligibleNotEstablished,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum GateVectorStatus {
    Pass,
    Fail,
    Unknown,
    NotRequired,
    NotAssessedForFieldUse,
    NotAssessed,
    SyntheticOnly,
    BlockedAsExpected,
    Blocked,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct GateVector {
    pub source_applicability: GateVectorStatus,
    pub rights_and_purpose: GateVectorStatus,
    pub measurement: GateVectorStatus,
    pub physical_accounting: GateVectorStatus,
    pub outcome_identification: GateVectorStatus,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ReasonCode {
    SourceStageFailed,
    SourceRejected,
    SourceRequiresInvestigation,
    ClaimScopeProhibited,
    ClaimScopeUnlisted,
    RightsFailed,
    RightsUnknown,
    SourcePayloadNotDownloaded,
    SourceNotIndependentlyValidated,
    SourceRecordMissing,
    ImplementationRecordMissing,
    MeasurementFailed,
    MeasurementNotQualified,
    MeasurementReceiptMissing,
    PhysicalStageBlocked,
    PhysicalStageUnknown,
    PhysicalEvidenceSynthetic,
    PhysicalEvidenceClassMismatch,
    PhysicalReceiptMissing,
    OutcomeStageBlocked,
    OutcomeStageUnknown,
    OutcomeValidationNotPassed,
    OutcomeRecordMissing,
    OutcomeEvidenceTierInsufficient,
    OutcomeEvidenceClassMismatch,
    CalibrationNotVerified,
    UncertaintyMissing,
    GuardrailFailed,
    GuardrailUnknown,
    CounterfactualMissing,
    PreregistrationMissing,
    EffectEstimateMissing,
    EffectEstimateNotPermittedAtTier,
    IndependentReviewMissing,
    ModelNotValidated,
    ModelAssumptionsMissing,
    ModelledEvidenceRequired,
    ObservedEvidenceRequired,
    InterventionRecordMissing,
    ModelValidationUnknown,
    IndependentReviewRejected,
}

impl ReasonCode {
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::SourceStageFailed => "source_stage_failed",
            Self::SourceRejected => "source_rejected",
            Self::SourceRequiresInvestigation => "source_requires_investigation",
            Self::ClaimScopeProhibited => "claim_scope_prohibited",
            Self::ClaimScopeUnlisted => "claim_scope_unlisted",
            Self::RightsFailed => "rights_failed",
            Self::RightsUnknown => "rights_unknown",
            Self::SourcePayloadNotDownloaded => "source_payload_not_downloaded",
            Self::SourceNotIndependentlyValidated => "source_not_independently_validated",
            Self::SourceRecordMissing => "source_record_missing",
            Self::ImplementationRecordMissing => "implementation_record_missing",
            Self::MeasurementFailed => "measurement_failed",
            Self::MeasurementNotQualified => "measurement_not_qualified",
            Self::MeasurementReceiptMissing => "measurement_receipt_missing",
            Self::PhysicalStageBlocked => "physical_stage_blocked",
            Self::PhysicalStageUnknown => "physical_stage_unknown",
            Self::PhysicalEvidenceSynthetic => "physical_evidence_synthetic",
            Self::PhysicalEvidenceClassMismatch => "physical_evidence_class_mismatch",
            Self::PhysicalReceiptMissing => "physical_receipt_missing",
            Self::OutcomeStageBlocked => "outcome_stage_blocked",
            Self::OutcomeStageUnknown => "outcome_stage_unknown",
            Self::OutcomeValidationNotPassed => "outcome_validation_not_passed",
            Self::OutcomeRecordMissing => "outcome_record_missing",
            Self::OutcomeEvidenceTierInsufficient => "outcome_evidence_tier_insufficient",
            Self::OutcomeEvidenceClassMismatch => "outcome_evidence_class_mismatch",
            Self::CalibrationNotVerified => "calibration_not_verified",
            Self::UncertaintyMissing => "uncertainty_missing",
            Self::GuardrailFailed => "guardrail_failed",
            Self::GuardrailUnknown => "guardrail_unknown",
            Self::CounterfactualMissing => "counterfactual_missing",
            Self::PreregistrationMissing => "preregistration_missing",
            Self::EffectEstimateMissing => "effect_estimate_missing",
            Self::EffectEstimateNotPermittedAtTier => "effect_estimate_not_permitted_at_tier",
            Self::IndependentReviewMissing => "independent_review_missing",
            Self::ModelNotValidated => "model_not_validated",
            Self::ModelAssumptionsMissing => "model_assumptions_missing",
            Self::ModelledEvidenceRequired => "modelled_evidence_required",
            Self::ObservedEvidenceRequired => "observed_evidence_required",
            Self::InterventionRecordMissing => "intervention_record_missing",
            Self::ModelValidationUnknown => "model_validation_unknown",
            Self::IndependentReviewRejected => "independent_review_rejected",
        }
    }

    const fn is_hard(self) -> bool {
        matches!(
            self,
            Self::SourceStageFailed
                | Self::SourceRejected
                | Self::ClaimScopeProhibited
                | Self::RightsFailed
                | Self::MeasurementFailed
                | Self::PhysicalStageBlocked
                | Self::PhysicalEvidenceSynthetic
                | Self::PhysicalEvidenceClassMismatch
                | Self::OutcomeValidationNotPassed
                | Self::OutcomeEvidenceTierInsufficient
                | Self::OutcomeEvidenceClassMismatch
                | Self::GuardrailFailed
                | Self::CounterfactualMissing
                | Self::PreregistrationMissing
                | Self::EffectEstimateNotPermittedAtTier
                | Self::ModelNotValidated
                | Self::IndependentReviewRejected
                | Self::ModelledEvidenceRequired
                | Self::ObservedEvidenceRequired
        )
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct EvaluationDecision {
    pub disposition: Disposition,
    pub claim_status: ClaimStatus,
    pub reason_codes: Vec<ReasonCode>,
    pub gate_vector: GateVector,
}

const SOURCE_REASONS: &[ReasonCode] = &[
    ReasonCode::SourceStageFailed,
    ReasonCode::SourceRejected,
    ReasonCode::SourceRequiresInvestigation,
    ReasonCode::ClaimScopeProhibited,
    ReasonCode::ClaimScopeUnlisted,
    ReasonCode::RightsFailed,
    ReasonCode::RightsUnknown,
    ReasonCode::SourcePayloadNotDownloaded,
    ReasonCode::SourceNotIndependentlyValidated,
    ReasonCode::SourceRecordMissing,
];
const RIGHTS_REASONS: &[ReasonCode] = &[
    ReasonCode::RightsFailed,
    ReasonCode::RightsUnknown,
    ReasonCode::ClaimScopeProhibited,
    ReasonCode::ClaimScopeUnlisted,
];
const MEASUREMENT_REASONS: &[ReasonCode] = &[
    ReasonCode::MeasurementFailed,
    ReasonCode::MeasurementNotQualified,
    ReasonCode::MeasurementReceiptMissing,
    ReasonCode::CalibrationNotVerified,
    ReasonCode::UncertaintyMissing,
];
const PHYSICAL_REASONS: &[ReasonCode] = &[
    ReasonCode::PhysicalStageBlocked,
    ReasonCode::PhysicalStageUnknown,
    ReasonCode::PhysicalEvidenceSynthetic,
    ReasonCode::PhysicalEvidenceClassMismatch,
    ReasonCode::PhysicalReceiptMissing,
    ReasonCode::ModelledEvidenceRequired,
    ReasonCode::ObservedEvidenceRequired,
];
const OUTCOME_REASONS: &[ReasonCode] = &[
    ReasonCode::OutcomeStageBlocked,
    ReasonCode::OutcomeStageUnknown,
    ReasonCode::OutcomeValidationNotPassed,
    ReasonCode::OutcomeRecordMissing,
    ReasonCode::OutcomeEvidenceTierInsufficient,
    ReasonCode::OutcomeEvidenceClassMismatch,
    ReasonCode::GuardrailFailed,
    ReasonCode::GuardrailUnknown,
    ReasonCode::CounterfactualMissing,
    ReasonCode::PreregistrationMissing,
    ReasonCode::EffectEstimateMissing,
    ReasonCode::EffectEstimateNotPermittedAtTier,
    ReasonCode::IndependentReviewMissing,
    ReasonCode::ModelNotValidated,
    ReasonCode::ModelValidationUnknown,
    ReasonCode::ModelAssumptionsMissing,
    ReasonCode::InterventionRecordMissing,
    ReasonCode::IndependentReviewRejected,
];

fn gate_status(reasons: &BTreeSet<ReasonCode>, relevant: &[ReasonCode]) -> GateVectorStatus {
    let selected: Vec<ReasonCode> = relevant
        .iter()
        .copied()
        .filter(|reason| reasons.contains(reason))
        .collect();
    if selected.is_empty() {
        GateVectorStatus::Pass
    } else if selected.iter().any(|reason| reason.is_hard()) {
        GateVectorStatus::Fail
    } else {
        GateVectorStatus::Unknown
    }
}

fn build_gate_vector(
    reasons: &BTreeSet<ReasonCode>,
    needs_measurement: bool,
    needs_physical: bool,
    needs_outcome: bool,
) -> GateVector {
    GateVector {
        source_applicability: gate_status(reasons, SOURCE_REASONS),
        rights_and_purpose: gate_status(reasons, RIGHTS_REASONS),
        measurement: if needs_measurement {
            gate_status(reasons, MEASUREMENT_REASONS)
        } else {
            GateVectorStatus::NotRequired
        },
        physical_accounting: if needs_physical {
            gate_status(reasons, PHYSICAL_REASONS)
        } else {
            GateVectorStatus::NotRequired
        },
        outcome_identification: if needs_outcome {
            gate_status(reasons, OUTCOME_REASONS)
        } else {
            GateVectorStatus::NotRequired
        },
    }
}

fn method_test_decision(evidence: &ClaimEvidence) -> EvaluationDecision {
    let source = &evidence.source_stage;
    let physical = &evidence.physical_stage;
    let outcome = &evidence.outcome_stage;
    let valid = evidence.scenario_class == ScenarioClass::SyntheticMethodTest
        && source.validation_status == ValidationStatus::Pass
        && physical.validation_status == ValidationStatus::Pass
        && physical.result_status == PhysicalResultStatus::PassSyntheticCompositionOnly
        && physical.evidence_class == PhysicalEvidenceClass::Synthetic
        && outcome.evidence_class == OutcomeEvidenceClass::Synthetic
        && outcome.evidence_tier == OutcomeEvidenceTier::E1
        && !outcome.effect_estimate_present
        && outcome.receipt_digest_present;

    if valid {
        EvaluationDecision {
            disposition: Disposition::MethodTestOnly,
            claim_status: ClaimStatus::MethodBehaviorTested,
            reason_codes: Vec::new(),
            gate_vector: GateVector {
                source_applicability: GateVectorStatus::Pass,
                rights_and_purpose: GateVectorStatus::NotAssessedForFieldUse,
                measurement: GateVectorStatus::NotAssessed,
                physical_accounting: GateVectorStatus::SyntheticOnly,
                outcome_identification: GateVectorStatus::BlockedAsExpected,
            },
        }
    } else {
        EvaluationDecision {
            disposition: Disposition::Blocked,
            claim_status: ClaimStatus::NotEstablished,
            reason_codes: vec![ReasonCode::OutcomeValidationNotPassed],
            gate_vector: GateVector {
                source_applicability: GateVectorStatus::Unknown,
                rights_and_purpose: GateVectorStatus::NotAssessed,
                measurement: GateVectorStatus::NotAssessed,
                physical_accounting: GateVectorStatus::Unknown,
                outcome_identification: GateVectorStatus::Blocked,
            },
        }
    }
}

/// Evaluate already-produced receipts. Unknown mandatory gates never become
/// passes, and a hard failure in one dimension cannot be compensated elsewhere.
pub fn evaluate(evidence: &ClaimEvidence) -> EvaluationDecision {
    if evidence.claim_class == ClaimClass::MethodValidationOnly {
        return method_test_decision(evidence);
    }

    let claim = evidence.claim_class;
    let source = &evidence.source_stage;
    let physical = &evidence.physical_stage;
    let outcome = &evidence.outcome_stage;
    let mut reasons = BTreeSet::new();

    match source.validation_status {
        ValidationStatus::Blocked => {
            reasons.insert(ReasonCode::SourceStageFailed);
        }
        ValidationStatus::Unknown => {
            reasons.insert(ReasonCode::SourceRequiresInvestigation);
        }
        ValidationStatus::Pass | ValidationStatus::NotRequired => {}
    }
    match source.applicability_disposition {
        ApplicabilityDisposition::Reject => {
            reasons.insert(ReasonCode::SourceRejected);
        }
        ApplicabilityDisposition::Investigate => {
            reasons.insert(ReasonCode::SourceRequiresInvestigation);
        }
        ApplicabilityDisposition::ScreeningCandidate => {}
    }
    match source.claim_scope_status {
        ClaimScopeStatus::Prohibited => {
            reasons.insert(ReasonCode::ClaimScopeProhibited);
        }
        ClaimScopeStatus::Unlisted => {
            reasons.insert(ReasonCode::ClaimScopeUnlisted);
        }
        ClaimScopeStatus::Permitted => {}
    }
    match source.rights_status {
        RightsStatus::Failed | RightsStatus::Revoked => {
            reasons.insert(ReasonCode::RightsFailed);
        }
        RightsStatus::Unknown => {
            reasons.insert(ReasonCode::RightsUnknown);
        }
        RightsStatus::Passed => {}
    }

    let minimum_source_state = match claim {
        ClaimClass::OperationalPerformance
        | ClaimClass::ObservedPhysicalOutcome
        | ClaimClass::AttributableInterventionEffect => SourceEvidenceState::IndependentlyValidated,
        ClaimClass::ImplementationOutput | ClaimClass::ModelledBenefitProjection => {
            SourceEvidenceState::SampleDownloaded
        }
        ClaimClass::MethodValidationOnly => unreachable!("method claim returned above"),
    };
    if source.source_state.rank() < minimum_source_state.rank() {
        reasons.insert(
            if minimum_source_state == SourceEvidenceState::IndependentlyValidated {
                ReasonCode::SourceNotIndependentlyValidated
            } else {
                ReasonCode::SourcePayloadNotDownloaded
            },
        );
    }
    if !source.source_record_digest_present {
        reasons.insert(ReasonCode::SourceRecordMissing);
    }
    if claim == ClaimClass::ImplementationOutput && !source.implementation_record_present {
        reasons.insert(ReasonCode::ImplementationRecordMissing);
    }

    let needs_measurement = matches!(
        claim,
        ClaimClass::OperationalPerformance
            | ClaimClass::ObservedPhysicalOutcome
            | ClaimClass::AttributableInterventionEffect
    );
    if needs_measurement {
        match source.measurement_qualification_status {
            MeasurementQualificationStatus::Failed => {
                reasons.insert(ReasonCode::MeasurementFailed);
            }
            MeasurementQualificationStatus::Unknown
            | MeasurementQualificationStatus::NotAssessed => {
                reasons.insert(ReasonCode::MeasurementNotQualified);
            }
            MeasurementQualificationStatus::Passed => {
                if !source.measurement_receipt_present {
                    reasons.insert(ReasonCode::MeasurementReceiptMissing);
                }
            }
        }
    }

    let needs_physical_observed = matches!(
        claim,
        ClaimClass::ObservedPhysicalOutcome | ClaimClass::AttributableInterventionEffect
    );
    let needs_physical_modelled = claim == ClaimClass::ModelledBenefitProjection;
    let needs_physical = needs_physical_observed || needs_physical_modelled;

    if needs_physical {
        if physical.validation_status == ValidationStatus::Blocked
            || physical.result_status == PhysicalResultStatus::Blocked
        {
            reasons.insert(ReasonCode::PhysicalStageBlocked);
        } else if physical.validation_status == ValidationStatus::Unknown
            || physical.result_status == PhysicalResultStatus::Unknown
        {
            reasons.insert(ReasonCode::PhysicalStageUnknown);
        }

        if needs_physical_observed {
            if physical.result_status == PhysicalResultStatus::PassSyntheticCompositionOnly
                || physical.evidence_class == PhysicalEvidenceClass::Synthetic
            {
                reasons.insert(ReasonCode::PhysicalEvidenceSynthetic);
            } else if physical.result_status != PhysicalResultStatus::PassObservedComposition
                || !matches!(
                    physical.evidence_class,
                    PhysicalEvidenceClass::Observed | PhysicalEvidenceClass::FieldVerified
                )
            {
                reasons.insert(ReasonCode::PhysicalEvidenceClassMismatch);
            }
        }

        if needs_physical_modelled
            && (physical.result_status != PhysicalResultStatus::PassModelledComposition
                || physical.evidence_class != PhysicalEvidenceClass::Modelled)
        {
            reasons.insert(ReasonCode::ModelledEvidenceRequired);
        }

        if physical.validation_status == ValidationStatus::Pass
            && matches!(
                physical.result_status,
                PhysicalResultStatus::PassObservedComposition
                    | PhysicalResultStatus::PassModelledComposition
                    | PhysicalResultStatus::PassSyntheticCompositionOnly
            )
            && !physical.receipt_digest_present
        {
            reasons.insert(ReasonCode::PhysicalReceiptMissing);
        }
    }

    let needs_outcome = matches!(
        claim,
        ClaimClass::OperationalPerformance
            | ClaimClass::ObservedPhysicalOutcome
            | ClaimClass::AttributableInterventionEffect
            | ClaimClass::ModelledBenefitProjection
    );
    if needs_outcome {
        match outcome.validation_status {
            ValidationStatus::Blocked => {
                reasons.insert(ReasonCode::OutcomeStageBlocked);
            }
            ValidationStatus::Unknown => {
                reasons.insert(ReasonCode::OutcomeStageUnknown);
            }
            ValidationStatus::NotRequired => {
                reasons.insert(ReasonCode::OutcomeValidationNotPassed);
            }
            ValidationStatus::Pass => {}
        }
        if !outcome.receipt_digest_present {
            reasons.insert(ReasonCode::OutcomeRecordMissing);
        }
        if !outcome.intervention_record_present {
            reasons.insert(ReasonCode::InterventionRecordMissing);
        }
    }

    if matches!(
        claim,
        ClaimClass::OperationalPerformance
            | ClaimClass::ObservedPhysicalOutcome
            | ClaimClass::AttributableInterventionEffect
    ) {
        if claim != ClaimClass::AttributableInterventionEffect
            && !outcome.evidence_tier.is_at_least(3)
        {
            reasons.insert(ReasonCode::OutcomeEvidenceTierInsufficient);
        }
        if claim != ClaimClass::AttributableInterventionEffect
            && !matches!(
                outcome.evidence_class,
                OutcomeEvidenceClass::Observed
                    | OutcomeEvidenceClass::Experimental
                    | OutcomeEvidenceClass::QuasiExperimental
                    | OutcomeEvidenceClass::Replicated
            )
        {
            reasons.insert(ReasonCode::OutcomeEvidenceClassMismatch);
        }
        if outcome.calibration_status != CalibrationStatus::Verified {
            reasons.insert(ReasonCode::CalibrationNotVerified);
        }
        if !outcome.uncertainty_present {
            reasons.insert(ReasonCode::UncertaintyMissing);
        }
    }

    if matches!(
        claim,
        ClaimClass::OperationalPerformance
            | ClaimClass::ObservedPhysicalOutcome
            | ClaimClass::AttributableInterventionEffect
    ) {
        for status in outcome.guardrails.statuses() {
            match status {
                GuardrailStatus::Failed => {
                    reasons.insert(ReasonCode::GuardrailFailed);
                }
                GuardrailStatus::Unknown => {
                    reasons.insert(ReasonCode::GuardrailUnknown);
                }
                GuardrailStatus::Passed | GuardrailStatus::NotApplicable => {}
            }
        }
    }

    if matches!(
        claim,
        ClaimClass::ObservedPhysicalOutcome | ClaimClass::AttributableInterventionEffect
    ) {
        match outcome.adjudication_status {
            AdjudicationStatus::Rejected => {
                reasons.insert(ReasonCode::IndependentReviewRejected);
            }
            AdjudicationStatus::AcceptedWithLimits if outcome.independent_reviewer_present => {}
            _ => {
                reasons.insert(ReasonCode::IndependentReviewMissing);
            }
        }
    }

    if outcome.effect_estimate_present && outcome.evidence_tier.is_low_for_effect() {
        reasons.insert(ReasonCode::EffectEstimateNotPermittedAtTier);
    }

    if claim == ClaimClass::AttributableInterventionEffect {
        if !outcome.evidence_tier.is_at_least(4) {
            reasons.insert(ReasonCode::OutcomeEvidenceTierInsufficient);
        }
        if !matches!(
            outcome.evidence_class,
            OutcomeEvidenceClass::QuasiExperimental
                | OutcomeEvidenceClass::Experimental
                | OutcomeEvidenceClass::Replicated
        ) {
            reasons.insert(ReasonCode::OutcomeEvidenceClassMismatch);
        }
        if outcome.counterfactual_design == CounterfactualDesign::NoneDescriptiveOnly {
            reasons.insert(ReasonCode::CounterfactualMissing);
        }
        if outcome.pre_registered != Some(true) {
            reasons.insert(ReasonCode::PreregistrationMissing);
        }
        if !outcome.effect_estimate_present {
            reasons.insert(ReasonCode::EffectEstimateMissing);
        }
    }

    if needs_physical_modelled {
        if !outcome.evidence_tier.is_at_least(2)
            || outcome.evidence_class != OutcomeEvidenceClass::Modelled
        {
            reasons.insert(ReasonCode::ModelledEvidenceRequired);
        }
        match outcome.model_validation_status {
            ModelValidationStatus::Failed => {
                reasons.insert(ReasonCode::ModelNotValidated);
            }
            ModelValidationStatus::Unknown
            | ModelValidationStatus::NotApplicable
            | ModelValidationStatus::NotRequired => {
                reasons.insert(ReasonCode::ModelValidationUnknown);
            }
            ModelValidationStatus::Passed => {}
        }
        if !outcome.assumptions_declared {
            reasons.insert(ReasonCode::ModelAssumptionsMissing);
        }
        if !outcome.uncertainty_present {
            reasons.insert(ReasonCode::UncertaintyMissing);
        }
        for status in outcome.guardrails.statuses() {
            match status {
                GuardrailStatus::Failed => {
                    reasons.insert(ReasonCode::GuardrailFailed);
                }
                GuardrailStatus::Unknown => {
                    reasons.insert(ReasonCode::GuardrailUnknown);
                }
                GuardrailStatus::Passed | GuardrailStatus::NotApplicable => {}
            }
        }
    }

    let hard_failure = reasons.iter().any(|reason| reason.is_hard());
    let disposition = if hard_failure {
        Disposition::Blocked
    } else if !reasons.is_empty() {
        Disposition::Investigate
    } else {
        Disposition::EligibleForIndependentReview
    };
    let claim_status = if disposition == Disposition::EligibleForIndependentReview {
        ClaimStatus::EligibleNotEstablished
    } else {
        ClaimStatus::NotEstablished
    };

    let mut reason_codes: Vec<_> = reasons.iter().copied().collect();
    reason_codes.sort_by_key(|reason| reason.as_str());

    EvaluationDecision {
        disposition,
        claim_status,
        reason_codes,
        gate_vector: build_gate_vector(&reasons, needs_measurement, needs_physical, needs_outcome),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde::Deserialize;

    #[derive(Debug, Deserialize)]
    struct FrozenFixture {
        cases: Vec<FrozenCase>,
    }

    #[derive(Debug, Deserialize)]
    struct FrozenCase {
        case_id: String,
        requested_claim_class: ClaimClass,
        scenario_class: ScenarioClass,
        source_stage: SourceStage,
        physical_stage: PhysicalStage,
        outcome_stage: OutcomeStage,
        expected_disposition: Disposition,
        expected_claim_status: ClaimStatus,
        expected_reason_codes: Vec<ReasonCode>,
        expected_gate_vector: GateVector,
    }

    impl FrozenCase {
        fn evidence(&self) -> ClaimEvidence {
            ClaimEvidence {
                claim_class: self.requested_claim_class,
                scenario_class: self.scenario_class,
                source_stage: self.source_stage.clone(),
                physical_stage: self.physical_stage.clone(),
                outcome_stage: self.outcome_stage.clone(),
            }
        }
    }

    fn frozen_fixture() -> FrozenFixture {
        serde_json::from_str(include_str!(
            "../tests/fixtures/aquafabric-claim-ceiling-composition-v0.1.json"
        ))
        .expect("frozen ACCC fixture must parse")
    }

    #[test]
    fn all_frozen_cases_match_reference_oracle() {
        let fixture = frozen_fixture();
        assert_eq!(fixture.cases.len(), 17);
        for case in fixture.cases {
            let actual = evaluate(&case.evidence());
            assert_eq!(
                actual.disposition, case.expected_disposition,
                "case {} disposition mismatch",
                case.case_id
            );
            assert_eq!(
                actual.claim_status, case.expected_claim_status,
                "case {} claim status mismatch",
                case.case_id
            );
            let mut expected_reason_codes = case.expected_reason_codes.clone();
            expected_reason_codes.sort_by_key(|reason| reason.as_str());
            assert_eq!(
                actual.reason_codes, expected_reason_codes,
                "case {} reason code mismatch",
                case.case_id
            );
            assert_eq!(
                actual.gate_vector, case.expected_gate_vector,
                "case {} gate vector mismatch",
                case.case_id
            );
        }
    }

    #[test]
    fn malformed_method_only_receipt_is_explicitly_blocked() {
        let fixture = frozen_fixture();
        let case = fixture
            .cases
            .iter()
            .find(|case| case.case_id == "method-test-only-baseline")
            .expect("method-only case exists");
        let mut evidence = case.evidence();
        evidence.outcome_stage.receipt_digest_present = false;

        let result = evaluate(&evidence);
        assert_eq!(result.disposition, Disposition::Blocked);
        assert_eq!(result.claim_status, ClaimStatus::NotEstablished);
        assert_eq!(
            result.gate_vector.outcome_identification,
            GateVectorStatus::Blocked
        );
    }

    #[test]
    fn wrong_stage_owner_ids_are_rejected_during_deserialization() {
        let mut fixture: serde_json::Value = serde_json::from_str(include_str!(
            "../tests/fixtures/aquafabric-claim-ceiling-composition-v0.1.json"
        ))
        .expect("frozen fixture parses");
        let case = &mut fixture["cases"][0];

        case["source_stage"]["artifact_id"] = serde_json::json!("xswc");
        assert!(serde_json::from_value::<FrozenCase>(case.clone()).is_err());

        let mut fixture: serde_json::Value = serde_json::from_str(include_str!(
            "../tests/fixtures/aquafabric-claim-ceiling-composition-v0.1.json"
        ))
        .expect("frozen fixture parses");
        let case = &mut fixture["cases"][0];
        case["physical_stage"]["artifact_id"] = serde_json::json!("hsacb");
        assert!(serde_json::from_value::<FrozenCase>(case.clone()).is_err());

        let mut fixture: serde_json::Value = serde_json::from_str(include_str!(
            "../tests/fixtures/aquafabric-claim-ceiling-composition-v0.1.json"
        ))
        .expect("frozen fixture parses");
        let case = &mut fixture["cases"][0];
        case["outcome_stage"]["artifact_id"] = serde_json::json!("xswc");
        assert!(serde_json::from_value::<FrozenCase>(case.clone()).is_err());
    }

    #[test]
    fn unknown_stage_fields_are_rejected_during_deserialization() {
        let mut fixture: serde_json::Value = serde_json::from_str(include_str!(
            "../tests/fixtures/aquafabric-claim-ceiling-composition-v0.1.json"
        ))
        .expect("frozen fixture parses");
        let case = &mut fixture["cases"][0];
        case["source_stage"]["silent_override"] = serde_json::json!(true);
        assert!(serde_json::from_value::<FrozenCase>(case.clone()).is_err());
    }

    #[test]
    fn rights_downgrade_never_preserves_causal_eligibility() {
        let fixture = frozen_fixture();
        let case = fixture
            .cases
            .iter()
            .find(|case| case.case_id == "causal-effect-eligible-for-review")
            .expect("positive causal case exists");
        let mut evidence = case.evidence();
        evidence.source_stage.rights_status = RightsStatus::Unknown;

        let result = evaluate(&evidence);
        assert_eq!(result.disposition, Disposition::Investigate);
        assert_eq!(result.claim_status, ClaimStatus::NotEstablished);
        assert!(result.reason_codes.contains(&ReasonCode::RightsUnknown));
    }

    #[test]
    fn synthetic_physical_result_never_satisfies_observed_outcome() {
        let fixture = frozen_fixture();
        let case = fixture
            .cases
            .iter()
            .find(|case| case.case_id == "causal-effect-eligible-for-review")
            .expect("positive causal case exists");
        let mut evidence = case.evidence();
        evidence.physical_stage.result_status = PhysicalResultStatus::PassSyntheticCompositionOnly;
        evidence.physical_stage.evidence_class = PhysicalEvidenceClass::Synthetic;
        evidence.physical_stage.claim_ceiling = PhysicalClaimCeiling::SyntheticCompositionOnly;

        let result = evaluate(&evidence);
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .reason_codes
                .contains(&ReasonCode::PhysicalEvidenceSynthetic)
        );
    }

    #[test]
    fn low_tier_effect_estimate_is_blocked() {
        let fixture = frozen_fixture();
        let case = fixture
            .cases
            .iter()
            .find(|case| case.case_id == "causal-effect-eligible-for-review")
            .expect("positive causal case exists");
        let mut evidence = case.evidence();
        evidence.outcome_stage.evidence_tier = OutcomeEvidenceTier::E1;
        evidence.outcome_stage.evidence_class = OutcomeEvidenceClass::Synthetic;

        let result = evaluate(&evidence);
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .reason_codes
                .contains(&ReasonCode::EffectEstimateNotPermittedAtTier)
        );
    }

    #[test]
    fn unknown_operational_guardrail_remains_investigable() {
        let fixture = frozen_fixture();
        let case = fixture
            .cases
            .iter()
            .find(|case| case.case_id == "operational-performance-eligible")
            .expect("positive operational case exists");
        let mut evidence = case.evidence();
        evidence.outcome_stage.validation_status = ValidationStatus::Blocked;
        evidence.outcome_stage.guardrails.environmental_flow_status = GuardrailStatus::Unknown;

        let result = evaluate(&evidence);
        assert_eq!(result.disposition, Disposition::Investigate);
        assert!(result.reason_codes.contains(&ReasonCode::GuardrailUnknown));
    }
}
