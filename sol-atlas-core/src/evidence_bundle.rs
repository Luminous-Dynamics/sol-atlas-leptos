// Copyright (C) 2026 Luminous Dynamics
// SPDX-License-Identifier: AGPL-3.0-or-later

//! Cross-stage evidence receipt composition for AquaFabric.
//!
//! This module binds independently qualified source, rights, sample-lineage,
//! observable-property, measurement, and provider-run receipts to one subject.
//! It performs deterministic structural checks only. It does not fetch bytes,
//! verify cryptographic signatures, adjudicate law, or establish scientific truth.

use crate::claim_ceiling::{
    ClaimClass, ClaimEvidence, ClaimStatus, Disposition, EvaluationDecision, evaluate,
};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, VecDeque};

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum IntendedPurpose {
    PublicCi,
    CommercialResearch,
    NoncommercialResearch,
    InternalQualityAssurance,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ReceiptStatus {
    Passed,
    Failed,
    Unknown,
    Expired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum RightsClassification {
    Open,
    Limited,
    Restricted,
    ExplicitPermission,
    Unknown,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum RightsScope {
    Artifact,
    Batch,
    Provider,
    Unknown,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ReceiptEnvelope {
    pub receipt_id: String,
    pub subject_id: String,
    pub payload_sha256: String,
    pub schema_version: String,
    pub issuer_id: String,
    pub parent_receipt_ids: Vec<String>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SourceSnapshotReceipt {
    pub envelope: ReceiptEnvelope,
    pub snapshot_id: String,
    pub artifact_sha256: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RightsDecisionReceipt {
    pub envelope: ReceiptEnvelope,
    pub snapshot_id: String,
    pub resource_scope: RightsScope,
    pub resource_id: String,
    pub classification: RightsClassification,
    pub permitted_purposes: Vec<IntendedPurpose>,
    pub status: ReceiptStatus,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum LineageEntityKind {
    Sample,
    CompositeSample,
    Aliquot,
    LabAccession,
    Observation,
    MonitoringStation,
    SampledFeature,
    SamplingFeature,
    SensorStream,
}

impl LineageEntityKind {
    const fn is_physical_sample(self) -> bool {
        matches!(self, Self::Sample | Self::CompositeSample | Self::Aliquot)
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct LineageEntity {
    pub entity_id: String,
    pub entity_kind: LineageEntityKind,
    pub provider_namespace: String,
    pub external_id: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct LineageEdge {
    pub source_entity_id: String,
    pub target_entity_id: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ResultSampleLink {
    pub observation_entity_id: String,
    pub sample_entity_id: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SampleLineageReceipt {
    pub envelope: ReceiptEnvelope,
    pub snapshot_id: String,
    pub graph_sha256: String,
    pub status: ReceiptStatus,
    pub entities: Vec<LineageEntity>,
    pub edges: Vec<LineageEdge>,
    pub result_links: Vec<ResultSampleLink>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum PropertyRelation {
    Exact,
    Equivalent,
    Narrower,
    Broader,
    Related,
    NotEquivalent,
    Unresolved,
    NotCovered,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum MappingReviewStatus {
    Approved,
    Proposed,
    Rejected,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ObservablePropertyReceipt {
    pub envelope: ReceiptEnvelope,
    pub snapshot_id: String,
    pub source_property_uri: String,
    pub target_property_uri: String,
    pub source_vocabulary_version: String,
    pub target_vocabulary_version: String,
    pub source_components_sha256: String,
    pub target_components_sha256: String,
    pub relation: PropertyRelation,
    pub review_status: MappingReviewStatus,
    pub rule_id: Option<String>,
    pub rule_version: Option<String>,
    pub evidence_uri: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct MeasurementQualificationReceipt {
    pub envelope: ReceiptEnvelope,
    pub snapshot_id: String,
    pub sample_entity_id: String,
    pub observation_entity_id: String,
    pub property_uri: String,
    pub unit_uri: String,
    pub method_uri: String,
    pub status: ReceiptStatus,
    pub sample_lineage_receipt_id: String,
    pub property_mapping_receipt_id: String,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ProviderExecutionAssurance {
    EnvelopeOnly,
    SignatureVerified,
    SandboxEnforced,
    IndependentlyReproduced,
}

/// Internal verification token attached only after an in-process trust verifier succeeds.
///
/// This token is never serialized or deserialized. A provider's JSON field claiming
/// "signature_verified" cannot create it.
#[derive(Debug, Clone, PartialEq, Eq)]
struct ProviderExecutionVerificationSeal {
    verifier_id: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ProviderExecutionReceipt {
    pub envelope: ReceiptEnvelope,
    pub snapshot_id: String,
    pub input_artifact_sha256: String,
    pub purpose: IntendedPurpose,
    pub rights_receipt_id: String,
    pub evaluator_build_sha256: String,
    pub status: ReceiptStatus,
    pub assurance: ProviderExecutionAssurance,
    pub raw_source_exported: bool,
    #[serde(skip)]
    verification_seal: Option<ProviderExecutionVerificationSeal>,
}

impl ProviderExecutionReceipt {
    /// Attach an in-process verification token after a trusted verifier succeeds.
    ///
    /// Callers must perform signature verification against a pinned trusted-key
    /// registry before invoking this method. The v0.1 crate does not ship that
    /// verifier, so deserialized receipts always remain unverified.
    #[cfg(test)]
    fn attach_verified_execution(&mut self, verifier_id: String) {
        self.verification_seal = Some(ProviderExecutionVerificationSeal { verifier_id });
    }

    fn has_verification_seal(&self) -> bool {
        self.verification_seal
            .as_ref()
            .is_some_and(|seal| !seal.verifier_id.trim().is_empty())
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct EvidenceBundle {
    pub source_snapshot: SourceSnapshotReceipt,
    pub rights_decision: Option<RightsDecisionReceipt>,
    pub sample_lineage: Option<SampleLineageReceipt>,
    pub observable_property: Option<ObservablePropertyReceipt>,
    pub measurement: Option<MeasurementQualificationReceipt>,
    pub provider_execution: Option<ProviderExecutionReceipt>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum EvidenceGateStatus {
    Pass,
    Fail,
    Unknown,
    NotRequired,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct EvidenceBundleGateVector {
    pub receipt_integrity: EvidenceGateStatus,
    pub rights_and_purpose: EvidenceGateStatus,
    pub sample_lineage: EvidenceGateStatus,
    pub observable_property: EvidenceGateStatus,
    pub measurement_qualification: EvidenceGateStatus,
    pub provider_execution: EvidenceGateStatus,
}

impl EvidenceBundleGateVector {
    const fn not_required() -> Self {
        Self {
            receipt_integrity: EvidenceGateStatus::NotRequired,
            rights_and_purpose: EvidenceGateStatus::NotRequired,
            sample_lineage: EvidenceGateStatus::NotRequired,
            observable_property: EvidenceGateStatus::NotRequired,
            measurement_qualification: EvidenceGateStatus::NotRequired,
            provider_execution: EvidenceGateStatus::NotRequired,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum EvidenceBundleReason {
    EvidenceBundleMissing,
    RequiredReceiptMissing,
    ReceiptIdCollision,
    ReceiptEnvelopeInvalid,
    ReceiptDigestMalformed,
    ParentReceiptMissing,
    SnapshotSubjectMismatch,
    SnapshotDigestMismatch,
    RightsScopeMismatch,
    RightsDenied,
    RightsUnknown,
    PurposeNotPermitted,
    LimitedPurposeMismatch,
    ProviderExecutionMissing,
    ProviderExecutionUnverified,
    ProviderExecutionFailed,
    ProviderExecutionBindingMismatch,
    ProviderRawExportDetected,
    SampleLineageFailed,
    SampleLineageUnknown,
    SampleEntityMissing,
    SampleIdentityCollision,
    LineageEndpointMissing,
    LineageCycle,
    ResultSampleLinkInvalid,
    ResultSampleNotReachable,
    PropertyMappingFailed,
    PropertyMappingUnknown,
    PropertyRelationNotUsable,
    PropertyMappingUnreviewed,
    PropertyComponentMismatch,
    PropertyRuleEvidenceMissing,
    MeasurementFailed,
    MeasurementUnknown,
    MeasurementSampleMismatch,
    MeasurementPropertyMismatch,
    MeasurementParentMismatch,
    MeasurementMetadataMissing,
}

impl EvidenceBundleReason {
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::EvidenceBundleMissing => "evidence_bundle_missing",
            Self::RequiredReceiptMissing => "required_receipt_missing",
            Self::ReceiptIdCollision => "receipt_id_collision",
            Self::ReceiptEnvelopeInvalid => "receipt_envelope_invalid",
            Self::ReceiptDigestMalformed => "receipt_digest_malformed",
            Self::ParentReceiptMissing => "parent_receipt_missing",
            Self::SnapshotSubjectMismatch => "snapshot_subject_mismatch",
            Self::SnapshotDigestMismatch => "snapshot_digest_mismatch",
            Self::RightsScopeMismatch => "rights_scope_mismatch",
            Self::RightsDenied => "rights_denied",
            Self::RightsUnknown => "rights_unknown",
            Self::PurposeNotPermitted => "purpose_not_permitted",
            Self::LimitedPurposeMismatch => "limited_purpose_mismatch",
            Self::ProviderExecutionMissing => "provider_execution_missing",
            Self::ProviderExecutionUnverified => "provider_execution_unverified",
            Self::ProviderExecutionFailed => "provider_execution_failed",
            Self::ProviderExecutionBindingMismatch => "provider_execution_binding_mismatch",
            Self::ProviderRawExportDetected => "provider_raw_export_detected",
            Self::SampleLineageFailed => "sample_lineage_failed",
            Self::SampleLineageUnknown => "sample_lineage_unknown",
            Self::SampleEntityMissing => "sample_entity_missing",
            Self::SampleIdentityCollision => "sample_identity_collision",
            Self::LineageEndpointMissing => "lineage_endpoint_missing",
            Self::LineageCycle => "lineage_cycle",
            Self::ResultSampleLinkInvalid => "result_sample_link_invalid",
            Self::ResultSampleNotReachable => "result_sample_not_reachable",
            Self::PropertyMappingFailed => "property_mapping_failed",
            Self::PropertyMappingUnknown => "property_mapping_unknown",
            Self::PropertyRelationNotUsable => "property_relation_not_usable",
            Self::PropertyMappingUnreviewed => "property_mapping_unreviewed",
            Self::PropertyComponentMismatch => "property_component_mismatch",
            Self::PropertyRuleEvidenceMissing => "property_rule_evidence_missing",
            Self::MeasurementFailed => "measurement_failed",
            Self::MeasurementUnknown => "measurement_unknown",
            Self::MeasurementSampleMismatch => "measurement_sample_mismatch",
            Self::MeasurementPropertyMismatch => "measurement_property_mismatch",
            Self::MeasurementParentMismatch => "measurement_parent_mismatch",
            Self::MeasurementMetadataMissing => "measurement_metadata_missing",
        }
    }

    const fn is_hard(self) -> bool {
        matches!(
            self,
            Self::ReceiptIdCollision
                | Self::ReceiptEnvelopeInvalid
                | Self::ReceiptDigestMalformed
                | Self::ParentReceiptMissing
                | Self::SnapshotSubjectMismatch
                | Self::SnapshotDigestMismatch
                | Self::RightsScopeMismatch
                | Self::RightsDenied
                | Self::PurposeNotPermitted
                | Self::LimitedPurposeMismatch
                | Self::ProviderExecutionFailed
                | Self::ProviderExecutionBindingMismatch
                | Self::ProviderRawExportDetected
                | Self::SampleLineageFailed
                | Self::SampleEntityMissing
                | Self::SampleIdentityCollision
                | Self::LineageEndpointMissing
                | Self::LineageCycle
                | Self::ResultSampleLinkInvalid
                | Self::ResultSampleNotReachable
                | Self::PropertyMappingFailed
                | Self::PropertyRelationNotUsable
                | Self::PropertyMappingUnreviewed
                | Self::PropertyComponentMismatch
                | Self::PropertyRuleEvidenceMissing
                | Self::MeasurementFailed
                | Self::MeasurementSampleMismatch
                | Self::MeasurementPropertyMismatch
                | Self::MeasurementParentMismatch
                | Self::MeasurementMetadataMissing
        )
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ComposedEvaluationDecision {
    pub base_decision: EvaluationDecision,
    pub disposition: Disposition,
    pub claim_status: ClaimStatus,
    pub bundle_reasons: Vec<EvidenceBundleReason>,
    pub evidence_gates: EvidenceBundleGateVector,
}

/// Evaluate the existing claim contract, then compose its independent evidence receipts.
pub fn evaluate_with_evidence_bundle(
    evidence: &ClaimEvidence,
    bundle: Option<&EvidenceBundle>,
    purpose: IntendedPurpose,
) -> ComposedEvaluationDecision {
    let base_decision = evaluate(evidence);
    if evidence.claim_class == ClaimClass::MethodValidationOnly && bundle.is_none() {
        return ComposedEvaluationDecision {
            disposition: base_decision.disposition,
            claim_status: base_decision.claim_status,
            base_decision,
            bundle_reasons: Vec::new(),
            evidence_gates: EvidenceBundleGateVector::not_required(),
        };
    }

    let Some(bundle) = bundle else {
        return compose_decisions(
            base_decision,
            vec![EvidenceBundleReason::EvidenceBundleMissing],
            EvidenceBundleGateVector {
                receipt_integrity: EvidenceGateStatus::Unknown,
                rights_and_purpose: EvidenceGateStatus::Unknown,
                sample_lineage: EvidenceGateStatus::Unknown,
                observable_property: EvidenceGateStatus::Unknown,
                measurement_qualification: EvidenceGateStatus::Unknown,
                provider_execution: EvidenceGateStatus::Unknown,
            },
        );
    };

    let (reasons, gates) = validate_bundle(bundle, purpose);
    compose_decisions(base_decision, reasons, gates)
}

fn compose_decisions(
    base_decision: EvaluationDecision,
    reasons: Vec<EvidenceBundleReason>,
    gates: EvidenceBundleGateVector,
) -> ComposedEvaluationDecision {
    let hard_failure = reasons.iter().any(|reason| reason.is_hard());
    let disposition = if base_decision.disposition == Disposition::Blocked || hard_failure {
        Disposition::Blocked
    } else if !reasons.is_empty() {
        Disposition::Investigate
    } else {
        base_decision.disposition
    };
    let claim_status = if disposition == Disposition::EligibleForIndependentReview {
        ClaimStatus::EligibleNotEstablished
    } else if base_decision.disposition == Disposition::MethodTestOnly
        && disposition == Disposition::MethodTestOnly
    {
        ClaimStatus::MethodBehaviorTested
    } else {
        ClaimStatus::NotEstablished
    };
    ComposedEvaluationDecision {
        base_decision,
        disposition,
        claim_status,
        bundle_reasons: reasons,
        evidence_gates: gates,
    }
}

fn valid_sha256(value: &str) -> bool {
    value.len() == 64
        && value
            .bytes()
            .all(|byte| byte.is_ascii_digit() || (b'a'..=b'f').contains(&byte))
}

fn envelope_is_well_formed(envelope: &ReceiptEnvelope) -> bool {
    !envelope.receipt_id.trim().is_empty()
        && !envelope.subject_id.trim().is_empty()
        && !envelope.schema_version.trim().is_empty()
        && !envelope.issuer_id.trim().is_empty()
        && valid_sha256(&envelope.payload_sha256)
        && !envelope
            .parent_receipt_ids
            .iter()
            .any(|parent| parent.trim().is_empty())
        && !envelope.parent_receipt_ids.contains(&envelope.receipt_id)
}

fn parent_is_bound(envelope: &ReceiptEnvelope, parent_id: &str) -> bool {
    envelope
        .parent_receipt_ids
        .iter()
        .any(|parent| parent == parent_id)
}

fn add_envelope(
    envelope: &ReceiptEnvelope,
    receipt_ids: &mut BTreeSet<String>,
    reasons: &mut BTreeSet<EvidenceBundleReason>,
) {
    if !envelope_is_well_formed(envelope) {
        reasons.insert(EvidenceBundleReason::ReceiptEnvelopeInvalid);
        if !valid_sha256(&envelope.payload_sha256) {
            reasons.insert(EvidenceBundleReason::ReceiptDigestMalformed);
        }
    }
    if !receipt_ids.insert(envelope.receipt_id.clone()) {
        reasons.insert(EvidenceBundleReason::ReceiptIdCollision);
    }
}

fn validate_bundle(
    bundle: &EvidenceBundle,
    requested_purpose: IntendedPurpose,
) -> (Vec<EvidenceBundleReason>, EvidenceBundleGateVector) {
    let mut reasons = BTreeSet::new();
    let mut receipt_ids = BTreeSet::new();
    let source = &bundle.source_snapshot;

    add_envelope(&source.envelope, &mut receipt_ids, &mut reasons);
    if !valid_sha256(&source.artifact_sha256) {
        reasons.insert(EvidenceBundleReason::ReceiptDigestMalformed);
    }
    if source.snapshot_id.trim().is_empty() || source.envelope.subject_id != source.snapshot_id {
        reasons.insert(EvidenceBundleReason::SnapshotSubjectMismatch);
    }

    let mut rights_gate = EvidenceGateStatus::Unknown;
    if let Some(rights) = &bundle.rights_decision {
        add_envelope(&rights.envelope, &mut receipt_ids, &mut reasons);
        if rights.snapshot_id != source.snapshot_id
            || rights.envelope.subject_id != source.snapshot_id
            || rights.resource_id != source.snapshot_id
            || !matches!(
                rights.resource_scope,
                RightsScope::Artifact | RightsScope::Batch
            )
            || !parent_is_bound(&rights.envelope, &source.envelope.receipt_id)
        {
            reasons.insert(EvidenceBundleReason::RightsScopeMismatch);
        }
        if !rights.permitted_purposes.contains(&requested_purpose) {
            reasons.insert(EvidenceBundleReason::PurposeNotPermitted);
        }
        if rights.classification == RightsClassification::Limited
            && requested_purpose != IntendedPurpose::NoncommercialResearch
        {
            reasons.insert(EvidenceBundleReason::LimitedPurposeMismatch);
        }
        match rights.status {
            ReceiptStatus::Passed => rights_gate = EvidenceGateStatus::Pass,
            ReceiptStatus::Failed | ReceiptStatus::Expired => {
                reasons.insert(EvidenceBundleReason::RightsDenied);
                rights_gate = EvidenceGateStatus::Fail;
            }
            ReceiptStatus::Unknown => {
                reasons.insert(EvidenceBundleReason::RightsUnknown);
            }
        }
        if rights.classification == RightsClassification::Unknown {
            reasons.insert(EvidenceBundleReason::RightsUnknown);
            rights_gate = EvidenceGateStatus::Unknown;
        }
    } else {
        reasons.insert(EvidenceBundleReason::RequiredReceiptMissing);
    }

    let mut lineage_gate = EvidenceGateStatus::Unknown;
    if let Some(lineage) = &bundle.sample_lineage {
        add_envelope(&lineage.envelope, &mut receipt_ids, &mut reasons);
        if lineage.snapshot_id != source.snapshot_id
            || lineage.envelope.subject_id != source.snapshot_id
            || !parent_is_bound(&lineage.envelope, &source.envelope.receipt_id)
            || !valid_sha256(&lineage.graph_sha256)
        {
            reasons.insert(EvidenceBundleReason::SnapshotSubjectMismatch);
        }
        match lineage.status {
            ReceiptStatus::Passed => lineage_gate = EvidenceGateStatus::Pass,
            ReceiptStatus::Failed | ReceiptStatus::Expired => {
                reasons.insert(EvidenceBundleReason::SampleLineageFailed);
                lineage_gate = EvidenceGateStatus::Fail;
            }
            ReceiptStatus::Unknown => {
                reasons.insert(EvidenceBundleReason::SampleLineageUnknown);
            }
        }
        validate_lineage(lineage, &mut reasons);
    } else {
        reasons.insert(EvidenceBundleReason::RequiredReceiptMissing);
    }

    let mut property_gate = EvidenceGateStatus::Unknown;
    if let Some(property) = &bundle.observable_property {
        add_envelope(&property.envelope, &mut receipt_ids, &mut reasons);
        if property.snapshot_id != source.snapshot_id
            || property.envelope.subject_id != source.snapshot_id
            || !parent_is_bound(&property.envelope, &source.envelope.receipt_id)
        {
            reasons.insert(EvidenceBundleReason::SnapshotSubjectMismatch);
        }
        if !valid_sha256(&property.source_components_sha256)
            || !valid_sha256(&property.target_components_sha256)
        {
            reasons.insert(EvidenceBundleReason::ReceiptDigestMalformed);
        }
        match property.relation {
            PropertyRelation::Exact => {
                if property.source_property_uri != property.target_property_uri
                    || property.source_vocabulary_version != property.target_vocabulary_version
                    || property.source_components_sha256 != property.target_components_sha256
                {
                    reasons.insert(EvidenceBundleReason::PropertyComponentMismatch);
                } else {
                    property_gate = EvidenceGateStatus::Pass;
                }
            }
            PropertyRelation::Equivalent => {
                let evidence_complete = property.rule_id.as_deref().is_some_and(|v| !v.is_empty())
                    && property
                        .rule_version
                        .as_deref()
                        .is_some_and(|v| !v.is_empty())
                    && property
                        .evidence_uri
                        .as_deref()
                        .is_some_and(|v| !v.is_empty());
                if property.source_components_sha256 != property.target_components_sha256 {
                    reasons.insert(EvidenceBundleReason::PropertyComponentMismatch);
                }
                if property.review_status != MappingReviewStatus::Approved {
                    reasons.insert(EvidenceBundleReason::PropertyMappingUnreviewed);
                }
                if !evidence_complete {
                    reasons.insert(EvidenceBundleReason::PropertyRuleEvidenceMissing);
                }
                if property.source_components_sha256 == property.target_components_sha256
                    && property.review_status == MappingReviewStatus::Approved
                    && evidence_complete
                {
                    property_gate = EvidenceGateStatus::Pass;
                }
            }
            PropertyRelation::Unresolved | PropertyRelation::NotCovered => {
                reasons.insert(EvidenceBundleReason::PropertyMappingUnknown);
            }
            PropertyRelation::Narrower
            | PropertyRelation::Broader
            | PropertyRelation::Related
            | PropertyRelation::NotEquivalent => {
                reasons.insert(EvidenceBundleReason::PropertyRelationNotUsable);
                property_gate = EvidenceGateStatus::Fail;
            }
        }
        if property.review_status == MappingReviewStatus::Rejected {
            reasons.insert(EvidenceBundleReason::PropertyMappingFailed);
            property_gate = EvidenceGateStatus::Fail;
        }
    } else {
        reasons.insert(EvidenceBundleReason::RequiredReceiptMissing);
    }

    let mut measurement_gate = EvidenceGateStatus::Unknown;
    if let Some(measurement) = &bundle.measurement {
        add_envelope(&measurement.envelope, &mut receipt_ids, &mut reasons);
        let lineage_parent_matches = bundle.sample_lineage.as_ref().is_some_and(|lineage| {
            parent_is_bound(&measurement.envelope, &lineage.envelope.receipt_id)
                && measurement.sample_lineage_receipt_id == lineage.envelope.receipt_id
        });
        let property_parent_matches = bundle.observable_property.as_ref().is_some_and(|property| {
            parent_is_bound(&measurement.envelope, &property.envelope.receipt_id)
                && measurement.property_mapping_receipt_id == property.envelope.receipt_id
        });
        if measurement.snapshot_id != source.snapshot_id
            || measurement.envelope.subject_id != measurement.sample_entity_id
            || !lineage_parent_matches
            || !property_parent_matches
        {
            reasons.insert(EvidenceBundleReason::MeasurementParentMismatch);
        }
        if let Some(property) = &bundle.observable_property
            && measurement.property_uri != property.target_property_uri
        {
            reasons.insert(EvidenceBundleReason::MeasurementPropertyMismatch);
        }
        if measurement.unit_uri.trim().is_empty() || measurement.method_uri.trim().is_empty() {
            reasons.insert(EvidenceBundleReason::MeasurementMetadataMissing);
        }
        if !bundle.sample_lineage.as_ref().is_some_and(|lineage| {
            lineage.result_links.iter().any(|link| {
                link.sample_entity_id == measurement.sample_entity_id
                    && link.observation_entity_id == measurement.observation_entity_id
            })
        }) {
            reasons.insert(EvidenceBundleReason::MeasurementSampleMismatch);
        }
        match measurement.status {
            ReceiptStatus::Passed => measurement_gate = EvidenceGateStatus::Pass,
            ReceiptStatus::Failed | ReceiptStatus::Expired => {
                reasons.insert(EvidenceBundleReason::MeasurementFailed);
                measurement_gate = EvidenceGateStatus::Fail;
            }
            ReceiptStatus::Unknown => {
                reasons.insert(EvidenceBundleReason::MeasurementUnknown);
            }
        }
    } else {
        reasons.insert(EvidenceBundleReason::RequiredReceiptMissing);
    }

    let requires_provider_execution = bundle.rights_decision.as_ref().is_some_and(|rights| {
        matches!(
            rights.classification,
            RightsClassification::Limited
                | RightsClassification::Restricted
                | RightsClassification::ExplicitPermission
        )
    });
    let mut provider_gate = if requires_provider_execution {
        EvidenceGateStatus::Unknown
    } else {
        EvidenceGateStatus::NotRequired
    };
    match (&bundle.provider_execution, requires_provider_execution) {
        (None, true) => {
            reasons.insert(EvidenceBundleReason::ProviderExecutionMissing);
        }
        (None, false) => {}
        (Some(execution), _) => {
            add_envelope(&execution.envelope, &mut receipt_ids, &mut reasons);
            let rights_id = bundle
                .rights_decision
                .as_ref()
                .map(|rights| rights.envelope.receipt_id.as_str());
            let binding_matches = execution.snapshot_id == source.snapshot_id
                && execution.envelope.subject_id == source.snapshot_id
                && execution.input_artifact_sha256 == source.artifact_sha256
                && execution.purpose == requested_purpose
                && rights_id == Some(execution.rights_receipt_id.as_str())
                && rights_id.is_some_and(|id| parent_is_bound(&execution.envelope, id))
                && parent_is_bound(&execution.envelope, &source.envelope.receipt_id)
                && valid_sha256(&execution.evaluator_build_sha256);
            if !binding_matches {
                reasons.insert(EvidenceBundleReason::ProviderExecutionBindingMismatch);
            }
            if execution.raw_source_exported {
                reasons.insert(EvidenceBundleReason::ProviderRawExportDetected);
                provider_gate = EvidenceGateStatus::Fail;
            } else if !requires_provider_execution {
                provider_gate = EvidenceGateStatus::NotRequired;
            } else {
                match execution.status {
                    ReceiptStatus::Failed | ReceiptStatus::Expired => {
                        reasons.insert(EvidenceBundleReason::ProviderExecutionFailed);
                        provider_gate = EvidenceGateStatus::Fail;
                    }
                    ReceiptStatus::Unknown => {
                        reasons.insert(EvidenceBundleReason::ProviderExecutionUnverified);
                    }
                    ReceiptStatus::Passed
                        if execution.assurance >= ProviderExecutionAssurance::SignatureVerified
                            && execution.has_verification_seal() =>
                    {
                        provider_gate = EvidenceGateStatus::Pass;
                    }
                    ReceiptStatus::Passed => {
                        reasons.insert(EvidenceBundleReason::ProviderExecutionUnverified);
                    }
                }
            }
        }
    }

    let known_receipt_ids = receipt_ids.clone();
    for envelope in [
        Some(&source.envelope),
        bundle
            .rights_decision
            .as_ref()
            .map(|receipt| &receipt.envelope),
        bundle
            .sample_lineage
            .as_ref()
            .map(|receipt| &receipt.envelope),
        bundle
            .observable_property
            .as_ref()
            .map(|receipt| &receipt.envelope),
        bundle.measurement.as_ref().map(|receipt| &receipt.envelope),
        bundle
            .provider_execution
            .as_ref()
            .map(|receipt| &receipt.envelope),
    ]
    .into_iter()
    .flatten()
    {
        if envelope
            .parent_receipt_ids
            .iter()
            .any(|parent| !known_receipt_ids.contains(parent))
        {
            reasons.insert(EvidenceBundleReason::ParentReceiptMissing);
        }
    }

    let integrity_failure = reasons.iter().any(|reason| {
        matches!(
            reason,
            EvidenceBundleReason::ReceiptIdCollision
                | EvidenceBundleReason::ReceiptEnvelopeInvalid
                | EvidenceBundleReason::ReceiptDigestMalformed
                | EvidenceBundleReason::ParentReceiptMissing
                | EvidenceBundleReason::SnapshotSubjectMismatch
                | EvidenceBundleReason::SnapshotDigestMismatch
                | EvidenceBundleReason::RightsScopeMismatch
                | EvidenceBundleReason::ProviderExecutionBindingMismatch
                | EvidenceBundleReason::MeasurementParentMismatch
        )
    });
    let receipt_integrity = if integrity_failure {
        EvidenceGateStatus::Fail
    } else if reasons.is_empty() {
        EvidenceGateStatus::Pass
    } else {
        EvidenceGateStatus::Unknown
    };

    let mut ordered: Vec<_> = reasons.into_iter().collect();
    ordered.sort_by_key(|reason| reason.as_str());
    (
        ordered,
        EvidenceBundleGateVector {
            receipt_integrity,
            rights_and_purpose: rights_gate,
            sample_lineage: lineage_gate,
            observable_property: property_gate,
            measurement_qualification: measurement_gate,
            provider_execution: provider_gate,
        },
    )
}

fn validate_lineage(lineage: &SampleLineageReceipt, reasons: &mut BTreeSet<EvidenceBundleReason>) {
    let mut entities: BTreeMap<&str, &LineageEntity> = BTreeMap::new();
    let mut provider_ids = BTreeSet::new();
    for entity in &lineage.entities {
        if entity.entity_id.trim().is_empty()
            || entity.provider_namespace.trim().is_empty()
            || entity.external_id.trim().is_empty()
        {
            reasons.insert(EvidenceBundleReason::SampleEntityMissing);
            continue;
        }
        if entities.insert(entity.entity_id.as_str(), entity).is_some() {
            reasons.insert(EvidenceBundleReason::SampleIdentityCollision);
        }
        let key = (
            entity.entity_kind as u8,
            entity.provider_namespace.as_str(),
            entity.external_id.as_str(),
        );
        if !provider_ids.insert(key) {
            reasons.insert(EvidenceBundleReason::SampleIdentityCollision);
        }
    }

    let mut graph: BTreeMap<&str, BTreeSet<&str>> = BTreeMap::new();
    for edge in &lineage.edges {
        if !entities.contains_key(edge.source_entity_id.as_str())
            || !entities.contains_key(edge.target_entity_id.as_str())
        {
            reasons.insert(EvidenceBundleReason::LineageEndpointMissing);
            continue;
        }
        graph
            .entry(edge.source_entity_id.as_str())
            .or_default()
            .insert(edge.target_entity_id.as_str());
    }
    if graph_has_cycle(&graph, entities.keys().copied().collect()) {
        reasons.insert(EvidenceBundleReason::LineageCycle);
    }

    for link in &lineage.result_links {
        let Some(sample) = entities.get(link.sample_entity_id.as_str()) else {
            reasons.insert(EvidenceBundleReason::ResultSampleLinkInvalid);
            continue;
        };
        let Some(observation) = entities.get(link.observation_entity_id.as_str()) else {
            reasons.insert(EvidenceBundleReason::ResultSampleLinkInvalid);
            continue;
        };
        if !sample.entity_kind.is_physical_sample()
            || observation.entity_kind != LineageEntityKind::Observation
        {
            reasons.insert(EvidenceBundleReason::ResultSampleLinkInvalid);
            continue;
        }
        if !graph_reaches(
            &graph,
            link.sample_entity_id.as_str(),
            link.observation_entity_id.as_str(),
        ) {
            reasons.insert(EvidenceBundleReason::ResultSampleNotReachable);
        }
    }
}

fn graph_reaches(graph: &BTreeMap<&str, BTreeSet<&str>>, start: &str, target: &str) -> bool {
    if start == target {
        return true;
    }
    let mut seen: BTreeSet<&str> = BTreeSet::new();
    let mut queue: VecDeque<&str> = VecDeque::new();
    seen.insert(start);
    queue.push_back(start);
    while let Some(current) = queue.pop_front() {
        if let Some(neighbors) = graph.get(current) {
            for neighbor in neighbors {
                if *neighbor == target {
                    return true;
                }
                if seen.insert(*neighbor) {
                    queue.push_back(*neighbor);
                }
            }
        }
    }
    false
}

fn graph_has_cycle(graph: &BTreeMap<&str, BTreeSet<&str>>, nodes: BTreeSet<&str>) -> bool {
    fn visit<'a>(
        node: &'a str,
        graph: &BTreeMap<&'a str, BTreeSet<&'a str>>,
        visiting: &mut BTreeSet<&'a str>,
        visited: &mut BTreeSet<&'a str>,
    ) -> bool {
        if visiting.contains(node) {
            return true;
        }
        if visited.contains(node) {
            return false;
        }
        visiting.insert(node);
        if let Some(neighbors) = graph.get(node) {
            for neighbor in neighbors {
                if visit(neighbor, graph, visiting, visited) {
                    return true;
                }
            }
        }
        visiting.remove(node);
        visited.insert(node);
        false
    }

    let mut visiting = BTreeSet::new();
    let mut visited = BTreeSet::new();
    nodes
        .into_iter()
        .any(|node| visit(node, graph, &mut visiting, &mut visited))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::claim_ceiling::{
        AdjudicationStatus, ApplicabilityDisposition, CalibrationStatus, ClaimScopeStatus,
        CounterfactualDesign, GuardrailStatus, MeasurementQualificationStatus,
        ModelValidationStatus, OutcomeEvidenceClass, OutcomeEvidenceTier, OutcomeGuardrails,
        OutcomeStage, PhysicalArtifactId, PhysicalClaimCeiling, PhysicalEvidenceClass,
        PhysicalResultStatus, PhysicalStage, RightsStatus, ScenarioClass, SourceArtifactId,
        SourceEvidenceState, SourceStage, ValidationStatus,
    };

    fn envelope(id: &str, subject: &str, digest: &str, parents: &[&str]) -> ReceiptEnvelope {
        ReceiptEnvelope {
            receipt_id: id.to_owned(),
            subject_id: subject.to_owned(),
            payload_sha256: digest.to_owned(),
            schema_version: "0.1.0".to_owned(),
            issuer_id: "test-issuer".to_owned(),
            parent_receipt_ids: parents.iter().map(|parent| (*parent).to_owned()).collect(),
        }
    }

    fn bundle(classification: RightsClassification) -> EvidenceBundle {
        let snapshot_id = "snapshot-r1";
        let source_receipt_id = "receipt-source";
        let rights_receipt_id = "receipt-rights";
        let lineage_receipt_id = "receipt-lineage";
        let property_receipt_id = "receipt-property";
        let artifact_digest = "a".repeat(64);
        EvidenceBundle {
            source_snapshot: SourceSnapshotReceipt {
                envelope: envelope(source_receipt_id, snapshot_id, &"b".repeat(64), &[]),
                snapshot_id: snapshot_id.to_owned(),
                artifact_sha256: artifact_digest.clone(),
            },
            rights_decision: Some(RightsDecisionReceipt {
                envelope: envelope(
                    rights_receipt_id,
                    snapshot_id,
                    &"c".repeat(64),
                    &[source_receipt_id],
                ),
                snapshot_id: snapshot_id.to_owned(),
                resource_scope: RightsScope::Artifact,
                resource_id: snapshot_id.to_owned(),
                classification,
                permitted_purposes: vec![IntendedPurpose::NoncommercialResearch],
                status: ReceiptStatus::Passed,
            }),
            sample_lineage: Some(SampleLineageReceipt {
                envelope: envelope(
                    lineage_receipt_id,
                    snapshot_id,
                    &"d".repeat(64),
                    &[source_receipt_id],
                ),
                snapshot_id: snapshot_id.to_owned(),
                graph_sha256: "e".repeat(64),
                status: ReceiptStatus::Passed,
                entities: vec![
                    LineageEntity {
                        entity_id: "sample-1".to_owned(),
                        entity_kind: LineageEntityKind::Sample,
                        provider_namespace: "provider-a".to_owned(),
                        external_id: "sample-1".to_owned(),
                    },
                    LineageEntity {
                        entity_id: "lab-1".to_owned(),
                        entity_kind: LineageEntityKind::LabAccession,
                        provider_namespace: "lab-a".to_owned(),
                        external_id: "lab-1".to_owned(),
                    },
                    LineageEntity {
                        entity_id: "observation-1".to_owned(),
                        entity_kind: LineageEntityKind::Observation,
                        provider_namespace: "lab-a".to_owned(),
                        external_id: "observation-1".to_owned(),
                    },
                ],
                edges: vec![
                    LineageEdge {
                        source_entity_id: "sample-1".to_owned(),
                        target_entity_id: "lab-1".to_owned(),
                    },
                    LineageEdge {
                        source_entity_id: "lab-1".to_owned(),
                        target_entity_id: "observation-1".to_owned(),
                    },
                ],
                result_links: vec![ResultSampleLink {
                    observation_entity_id: "observation-1".to_owned(),
                    sample_entity_id: "sample-1".to_owned(),
                }],
            }),
            observable_property: Some(ObservablePropertyReceipt {
                envelope: envelope(
                    property_receipt_id,
                    snapshot_id,
                    &"f".repeat(64),
                    &[source_receipt_id],
                ),
                snapshot_id: snapshot_id.to_owned(),
                source_property_uri: "https://example.org/property/nitrate".to_owned(),
                target_property_uri: "https://example.org/property/nitrate".to_owned(),
                source_vocabulary_version: "1.0".to_owned(),
                target_vocabulary_version: "1.0".to_owned(),
                source_components_sha256: "1".repeat(64),
                target_components_sha256: "1".repeat(64),
                relation: PropertyRelation::Exact,
                review_status: MappingReviewStatus::Approved,
                rule_id: None,
                rule_version: None,
                evidence_uri: None,
            }),
            measurement: Some(MeasurementQualificationReceipt {
                envelope: envelope(
                    "receipt-measurement",
                    "sample-1",
                    &"2".repeat(64),
                    &[lineage_receipt_id, property_receipt_id],
                ),
                snapshot_id: snapshot_id.to_owned(),
                sample_entity_id: "sample-1".to_owned(),
                observation_entity_id: "observation-1".to_owned(),
                property_uri: "https://example.org/property/nitrate".to_owned(),
                unit_uri: "http://qudt.org/vocab/unit/MilliGM-PER-L".to_owned(),
                method_uri: "https://example.org/method/ion-chromatography".to_owned(),
                status: ReceiptStatus::Passed,
                sample_lineage_receipt_id: lineage_receipt_id.to_owned(),
                property_mapping_receipt_id: property_receipt_id.to_owned(),
            }),
            provider_execution: None,
        }
    }

    fn claim_evidence() -> ClaimEvidence {
        ClaimEvidence {
            claim_class: ClaimClass::OperationalPerformance,
            scenario_class: ScenarioClass::SyntheticAdversarial,
            source_stage: SourceStage {
                artifact_id: SourceArtifactId::Hsacb,
                validation_status: ValidationStatus::Pass,
                applicability_disposition: ApplicabilityDisposition::ScreeningCandidate,
                claim_scope_status: ClaimScopeStatus::Permitted,
                source_state: SourceEvidenceState::IndependentlyValidated,
                rights_status: RightsStatus::Passed,
                measurement_qualification_status: MeasurementQualificationStatus::Passed,
                measurement_receipt_present: true,
                source_record_digest_present: true,
                implementation_record_present: true,
            },
            physical_stage: PhysicalStage {
                artifact_id: PhysicalArtifactId::Xswc,
                validation_status: ValidationStatus::NotRequired,
                result_status: PhysicalResultStatus::NotRequired,
                evidence_class: PhysicalEvidenceClass::NotRequired,
                claim_ceiling: PhysicalClaimCeiling::NotRequired,
                receipt_digest_present: false,
            },
            outcome_stage: OutcomeStage {
                artifact_id: crate::claim_ceiling::OutcomeArtifactId::Aiob,
                validation_status: ValidationStatus::Pass,
                evidence_tier: OutcomeEvidenceTier::E3,
                evidence_class: OutcomeEvidenceClass::Observed,
                counterfactual_design: CounterfactualDesign::NoneDescriptiveOnly,
                pre_registered: None,
                effect_estimate_present: false,
                guardrails: OutcomeGuardrails {
                    authority_status: GuardrailStatus::Passed,
                    environmental_flow_status: GuardrailStatus::Passed,
                    water_quality_status: GuardrailStatus::Passed,
                    rights_status: GuardrailStatus::Passed,
                    service_floor_status: GuardrailStatus::Passed,
                    lifecycle_funding_status: GuardrailStatus::Passed,
                },
                calibration_status: CalibrationStatus::Verified,
                uncertainty_present: true,
                model_validation_status: ModelValidationStatus::NotRequired,
                assumptions_declared: true,
                adjudication_status: AdjudicationStatus::NotRequired,
                independent_reviewer_present: false,
                intervention_record_present: true,
                receipt_digest_present: true,
            },
        }
    }

    fn valid_purpose() -> IntendedPurpose {
        IntendedPurpose::NoncommercialResearch
    }

    #[test]
    fn aligned_open_bundle_preserves_base_disposition() {
        let bundle = bundle(RightsClassification::Open);
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(
            result.disposition,
            Disposition::EligibleForIndependentReview
        );
        assert!(result.bundle_reasons.is_empty());
        assert_eq!(
            result.evidence_gates.receipt_integrity,
            EvidenceGateStatus::Pass
        );
        assert_eq!(
            result.evidence_gates.sample_lineage,
            EvidenceGateStatus::Pass
        );
        assert_eq!(
            result.evidence_gates.observable_property,
            EvidenceGateStatus::Pass
        );
        assert_eq!(
            result.evidence_gates.measurement_qualification,
            EvidenceGateStatus::Pass
        );
        assert_eq!(
            result.evidence_gates.provider_execution,
            EvidenceGateStatus::NotRequired
        );
    }

    #[test]
    fn method_only_synthetic_case_can_explicitly_omit_bundle() {
        let mut evidence = claim_evidence();
        evidence.claim_class = ClaimClass::MethodValidationOnly;
        evidence.scenario_class = ScenarioClass::SyntheticMethodTest;
        evidence.physical_stage.validation_status = ValidationStatus::Pass;
        evidence.physical_stage.result_status = PhysicalResultStatus::PassSyntheticCompositionOnly;
        evidence.physical_stage.evidence_class = PhysicalEvidenceClass::Synthetic;
        evidence.outcome_stage.evidence_tier = OutcomeEvidenceTier::E1;
        evidence.outcome_stage.evidence_class = OutcomeEvidenceClass::Synthetic;
        evidence.outcome_stage.effect_estimate_present = false;
        let result = evaluate_with_evidence_bundle(
            &evidence,
            None,
            IntendedPurpose::InternalQualityAssurance,
        );
        assert_eq!(result.disposition, Disposition::MethodTestOnly);
        assert!(result.bundle_reasons.is_empty());
    }

    #[test]
    fn higher_claim_without_bundle_is_investigate_not_pass() {
        let result = evaluate_with_evidence_bundle(&claim_evidence(), None, valid_purpose());
        assert_eq!(result.disposition, Disposition::Investigate);
        assert_eq!(
            result.bundle_reasons,
            vec![EvidenceBundleReason::EvidenceBundleMissing]
        );
    }

    #[test]
    fn cross_snapshot_rights_receipt_is_blocked() {
        let mut bundle = bundle(RightsClassification::Open);
        bundle.rights_decision.as_mut().unwrap().snapshot_id = "other-snapshot".to_owned();
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::RightsScopeMismatch)
        );
    }

    #[test]
    fn limited_data_requires_noncommercial_purpose_and_provider_run() {
        let bundle = bundle(RightsClassification::Limited);
        let result = evaluate_with_evidence_bundle(
            &claim_evidence(),
            Some(&bundle),
            IntendedPurpose::CommercialResearch,
        );
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::LimitedPurposeMismatch)
        );
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::ProviderExecutionMissing)
        );

        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Investigate);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::ProviderExecutionMissing)
        );
    }

    #[test]
    fn serialized_signature_claim_cannot_forge_internal_verification_seal() {
        let mut bundle = bundle(RightsClassification::Limited);
        let rights_id = bundle
            .rights_decision
            .as_ref()
            .unwrap()
            .envelope
            .receipt_id
            .clone();
        let source_id = bundle.source_snapshot.envelope.receipt_id.clone();
        let mut execution = ProviderExecutionReceipt {
            envelope: envelope(
                "receipt-provider-run",
                "snapshot-r1",
                &"9".repeat(64),
                &[&source_id, &rights_id],
            ),
            snapshot_id: "snapshot-r1".to_owned(),
            input_artifact_sha256: "a".repeat(64),
            purpose: IntendedPurpose::NoncommercialResearch,
            rights_receipt_id: rights_id,
            evaluator_build_sha256: "8".repeat(64),
            status: ReceiptStatus::Passed,
            assurance: ProviderExecutionAssurance::SignatureVerified,
            raw_source_exported: false,
            verification_seal: None,
        };
        execution.attach_verified_execution("test-trusted-keyring".to_owned());
        let serialized = serde_json::to_string(&execution).unwrap();
        assert!(!serialized.contains("verification_seal"));
        let deserialized: ProviderExecutionReceipt = serde_json::from_str(&serialized).unwrap();
        assert!(!deserialized.has_verification_seal());
        bundle.provider_execution = Some(deserialized);
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Investigate);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::ProviderExecutionUnverified)
        );
    }

    #[test]
    fn signature_verified_claim_without_internal_seal_is_not_authoritative() {
        let mut bundle = bundle(RightsClassification::Restricted);
        let rights_id = bundle
            .rights_decision
            .as_ref()
            .unwrap()
            .envelope
            .receipt_id
            .clone();
        let source_id = bundle.source_snapshot.envelope.receipt_id.clone();
        bundle.provider_execution = Some(ProviderExecutionReceipt {
            envelope: envelope(
                "receipt-provider-run",
                "snapshot-r1",
                &"9".repeat(64),
                &[&source_id, &rights_id],
            ),
            snapshot_id: "snapshot-r1".to_owned(),
            input_artifact_sha256: "a".repeat(64),
            purpose: IntendedPurpose::NoncommercialResearch,
            rights_receipt_id: rights_id,
            evaluator_build_sha256: "8".repeat(64),
            status: ReceiptStatus::Passed,
            assurance: ProviderExecutionAssurance::SignatureVerified,
            raw_source_exported: false,
            verification_seal: None,
        });
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Investigate);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::ProviderExecutionUnverified)
        );
    }

    #[test]
    fn signed_provider_run_binds_exact_snapshot_and_policy() {
        let mut bundle = bundle(RightsClassification::Limited);
        let rights_id = bundle
            .rights_decision
            .as_ref()
            .unwrap()
            .envelope
            .receipt_id
            .clone();
        let source_id = bundle.source_snapshot.envelope.receipt_id.clone();
        let mut execution = ProviderExecutionReceipt {
            envelope: envelope(
                "receipt-provider-run",
                "snapshot-r1",
                &"9".repeat(64),
                &[&source_id, &rights_id],
            ),
            snapshot_id: "snapshot-r1".to_owned(),
            input_artifact_sha256: "a".repeat(64),
            purpose: IntendedPurpose::NoncommercialResearch,
            rights_receipt_id: rights_id,
            evaluator_build_sha256: "8".repeat(64),
            status: ReceiptStatus::Passed,
            assurance: ProviderExecutionAssurance::SignatureVerified,
            raw_source_exported: false,
            verification_seal: None,
        };
        execution.attach_verified_execution("test-trusted-keyring".to_owned());
        bundle.provider_execution = Some(execution);
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(
            result.evidence_gates.provider_execution,
            EvidenceGateStatus::Pass
        );
        assert!(result.bundle_reasons.is_empty());
    }

    #[test]
    fn envelope_only_provider_capsule_does_not_authorize_restricted_evaluation() {
        let mut bundle = bundle(RightsClassification::Restricted);
        let rights_id = bundle
            .rights_decision
            .as_ref()
            .unwrap()
            .envelope
            .receipt_id
            .clone();
        let source_id = bundle.source_snapshot.envelope.receipt_id.clone();
        bundle.provider_execution = Some(ProviderExecutionReceipt {
            envelope: envelope(
                "receipt-provider-run",
                "snapshot-r1",
                &"9".repeat(64),
                &[&source_id, &rights_id],
            ),
            snapshot_id: "snapshot-r1".to_owned(),
            input_artifact_sha256: "a".repeat(64),
            purpose: IntendedPurpose::NoncommercialResearch,
            rights_receipt_id: rights_id,
            evaluator_build_sha256: "8".repeat(64),
            status: ReceiptStatus::Passed,
            assurance: ProviderExecutionAssurance::EnvelopeOnly,
            raw_source_exported: false,
            verification_seal: None,
        });
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Investigate);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::ProviderExecutionUnverified)
        );
    }

    #[test]
    fn wrong_existing_sample_cannot_be_joined_to_measurement() {
        let mut bundle = bundle(RightsClassification::Open);
        bundle.measurement.as_mut().unwrap().sample_entity_id = "sample-other".to_owned();
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::MeasurementSampleMismatch)
        );
    }

    #[test]
    fn non_equivalent_property_mapping_cannot_qualify_measurement() {
        let mut bundle = bundle(RightsClassification::Open);
        bundle.observable_property.as_mut().unwrap().relation = PropertyRelation::Related;
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::PropertyRelationNotUsable)
        );
    }

    #[test]
    fn approved_equivalence_cannot_override_component_digest_mismatch() {
        let mut bundle = bundle(RightsClassification::Open);
        let property = bundle.observable_property.as_mut().unwrap();
        property.relation = PropertyRelation::Equivalent;
        property.source_property_uri = "https://example.org/property/nitrate-source".to_owned();
        property.target_property_uri = "https://example.org/property/nitrate-target".to_owned();
        property.review_status = MappingReviewStatus::Approved;
        property.rule_id = Some("wq-equivalence-001".to_owned());
        property.rule_version = Some("1.0.0".to_owned());
        property.evidence_uri = Some("https://example.org/evidence/eq-001".to_owned());
        property.target_components_sha256 = "f".repeat(64);
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::PropertyComponentMismatch)
        );
    }

    #[test]
    fn cycle_and_provider_scoped_identity_collision_are_rejected() {
        let mut bundle = bundle(RightsClassification::Open);
        let lineage = bundle.sample_lineage.as_mut().unwrap();
        lineage.entities.push(LineageEntity {
            entity_id: "sample-duplicate".to_owned(),
            entity_kind: LineageEntityKind::Sample,
            provider_namespace: "provider-a".to_owned(),
            external_id: "sample-1".to_owned(),
        });
        lineage.edges.push(LineageEdge {
            source_entity_id: "observation-1".to_owned(),
            target_entity_id: "sample-1".to_owned(),
        });
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::SampleIdentityCollision)
        );
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::LineageCycle)
        );
    }

    #[test]
    fn missing_rights_receipt_never_passes() {
        let mut bundle = bundle(RightsClassification::Open);
        bundle.rights_decision = None;
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Investigate);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::RequiredReceiptMissing)
        );
    }

    #[test]
    fn malformed_digest_is_blocked() {
        let mut bundle = bundle(RightsClassification::Open);
        bundle.source_snapshot.artifact_sha256 = "not-a-digest".to_owned();
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::ReceiptDigestMalformed)
        );
    }

    #[test]
    fn measurement_requires_exact_property_and_parent_receipts() {
        let mut bundle = bundle(RightsClassification::Open);
        bundle.measurement.as_mut().unwrap().property_uri =
            "https://example.org/property/total-nitrogen".to_owned();
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::MeasurementPropertyMismatch)
        );
    }

    #[test]
    fn rights_unknown_remains_investigate() {
        let mut bundle = bundle(RightsClassification::Unknown);
        bundle.rights_decision.as_mut().unwrap().status = ReceiptStatus::Unknown;
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Investigate);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::RightsUnknown)
        );
    }

    #[test]
    fn receipt_id_collision_is_blocked() {
        let mut bundle = bundle(RightsClassification::Open);
        let source_id = bundle.source_snapshot.envelope.receipt_id.clone();
        bundle
            .observable_property
            .as_mut()
            .unwrap()
            .envelope
            .receipt_id = source_id;
        let result =
            evaluate_with_evidence_bundle(&claim_evidence(), Some(&bundle), valid_purpose());
        assert_eq!(result.disposition, Disposition::Blocked);
        assert!(
            result
                .bundle_reasons
                .contains(&EvidenceBundleReason::ReceiptIdCollision)
        );
    }
}
