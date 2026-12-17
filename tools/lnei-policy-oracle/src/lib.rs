//! LNEI policy oracle: a deterministic evaluator over declared configuration evidence.
//!
//! This crate does not inspect a live router, authenticate upstream evidence,
//! scan RF emissions, test a building, or certify a network as secure/legal.
//! It checks whether a declared profile has met the prerequisites for
//! professional review. "eligible_for_professional_review" is not a safety,
//! security, ICASA, building-code, or performance certification.

use std::collections::BTreeSet;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum EvidenceState {
    Verified,
    Missing,
    Unknown,
    Stale,
    Revoked,
    Invalid,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ExposureState {
    WithinDeclaredLimit,
    Unknown,
    ExceedsDeclaredLimit,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ConsentState {
    Granted,
    Unknown,
    Denied,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum NetworkServiceMode {
    PrivateDwelling,
    SharedCommunity,
    PublicServiceProvider,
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

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum ReasonCode {
    EmptyDeviceInventory,
    EmptyDeviceId,
    DuplicateDeviceId,
    DeviceOwnerUnknown,
    DeviceOwnerInvalid,
    DeviceSupportUnknown,
    DeviceSupportInvalid,
    DefaultCredentialPresent,
    WanAdminExposed,
    MissingRequiredTrustZone,
    SegmentationNotEnforced,
    UnauthorizedCrossZoneFlow,
    TelemetryConsentDenied,
    TelemetryConsentUnknown,
    EssentialControlNotLocal,
    ManualEgressUnavailable,
    CloudRequiredForEssentialControl,
    UnauthenticatedCommissioning,
    RadioTypeApprovalUnknown,
    RadioTypeApprovalInvalid,
    SpectrumAuthorizationUnknown,
    SpectrumAuthorizationInvalid,
    RfExposureUnknown,
    RfExposureExceeded,
    NetworkServiceAuthorizationUnknown,
    NetworkServiceAuthorizationInvalid,
    FarFieldPowerInOccupiedArea,
}

impl ReasonCode {
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::EmptyDeviceInventory => "empty_device_inventory",
            Self::EmptyDeviceId => "empty_device_id",
            Self::DuplicateDeviceId => "duplicate_device_id",
            Self::DeviceOwnerUnknown => "device_owner_unknown",
            Self::DeviceOwnerInvalid => "device_owner_invalid",
            Self::DeviceSupportUnknown => "device_support_unknown",
            Self::DeviceSupportInvalid => "device_support_invalid",
            Self::DefaultCredentialPresent => "default_credential_present",
            Self::WanAdminExposed => "wan_admin_exposed",
            Self::MissingRequiredTrustZone => "missing_required_trust_zone",
            Self::SegmentationNotEnforced => "segmentation_not_enforced",
            Self::UnauthorizedCrossZoneFlow => "unauthorized_cross_zone_flow",
            Self::TelemetryConsentDenied => "telemetry_consent_denied",
            Self::TelemetryConsentUnknown => "telemetry_consent_unknown",
            Self::EssentialControlNotLocal => "essential_control_not_local",
            Self::ManualEgressUnavailable => "manual_egress_unavailable",
            Self::CloudRequiredForEssentialControl => "cloud_required_for_essential_control",
            Self::UnauthenticatedCommissioning => "unauthenticated_commissioning",
            Self::RadioTypeApprovalUnknown => "radio_type_approval_unknown",
            Self::RadioTypeApprovalInvalid => "radio_type_approval_invalid",
            Self::SpectrumAuthorizationUnknown => "spectrum_authorization_unknown",
            Self::SpectrumAuthorizationInvalid => "spectrum_authorization_invalid",
            Self::RfExposureUnknown => "rf_exposure_unknown",
            Self::RfExposureExceeded => "rf_exposure_exceeded",
            Self::NetworkServiceAuthorizationUnknown => "network_service_authorization_unknown",
            Self::NetworkServiceAuthorizationInvalid => "network_service_authorization_invalid",
            Self::FarFieldPowerInOccupiedArea => "far_field_power_in_occupied_area",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DeviceRecord {
    pub id: String,
    pub zone: String,
    pub owner_evidence: EvidenceState,
    pub support_lifecycle_evidence: EvidenceState,
    pub has_default_credentials: bool,
    pub exposes_admin_to_wan: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct NetworkProfile {
    pub devices: Vec<DeviceRecord>,
    pub required_zones: Vec<String>,
    pub configured_zones: Vec<String>,
    pub segmentation_enforced: bool,
    pub unauthorized_cross_zone_flows: u32,
    pub commissioning_authenticated: bool,
    pub essential_controls_operate_locally: bool,
    pub cloud_required_for_essential_controls: bool,
    pub manual_egress_available: bool,
    pub telemetry_enabled: bool,
    pub telemetry_consent: ConsentState,
    pub radios_enabled: bool,
    pub radio_type_approval: EvidenceState,
    pub spectrum_authorization: EvidenceState,
    pub rf_exposure: ExposureState,
    pub service_mode: NetworkServiceMode,
    pub network_service_authorization: EvidenceState,
    pub far_field_power_transmitter_in_occupied_area: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Evaluation {
    pub disposition: Disposition,
    pub reason_codes: Vec<ReasonCode>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Case {
    pub id: &'static str,
    pub profile: NetworkProfile,
    pub expected: Disposition,
}

fn classify_evidence(
    state: EvidenceState,
    unknown_code: ReasonCode,
    invalid_code: ReasonCode,
    unknown: &mut BTreeSet<ReasonCode>,
    blocked: &mut BTreeSet<ReasonCode>,
) {
    match state {
        EvidenceState::Verified => {}
        EvidenceState::Missing | EvidenceState::Unknown | EvidenceState::Stale => {
            unknown.insert(unknown_code);
        }
        EvidenceState::Revoked | EvidenceState::Invalid => {
            blocked.insert(invalid_code);
        }
    }
}

/// Evaluate a declared LNEI profile. No live-device discovery or upstream
/// source authentication is performed; evidence states are caller assertions.
pub fn evaluate(profile: &NetworkProfile) -> Evaluation {
    let mut blocked = BTreeSet::new();
    let mut unknown = BTreeSet::new();

    if profile.devices.is_empty() {
        unknown.insert(ReasonCode::EmptyDeviceInventory);
    }

    let required: BTreeSet<&str> = profile.required_zones.iter().map(String::as_str).collect();
    let configured: BTreeSet<&str> = profile
        .configured_zones
        .iter()
        .map(String::as_str)
        .collect();

    if !profile.segmentation_enforced {
        blocked.insert(ReasonCode::SegmentationNotEnforced);
    }

    if !required.is_subset(&configured) {
        unknown.insert(ReasonCode::MissingRequiredTrustZone);
    }

    if profile.unauthorized_cross_zone_flows > 0 {
        blocked.insert(ReasonCode::UnauthorizedCrossZoneFlow);
    }

    let mut seen_ids = BTreeSet::new();
    for device in &profile.devices {
        if device.id.trim().is_empty() {
            blocked.insert(ReasonCode::EmptyDeviceId);
        } else if !seen_ids.insert(device.id.as_str()) {
            blocked.insert(ReasonCode::DuplicateDeviceId);
        }

        if !configured.contains(device.zone.as_str()) {
            unknown.insert(ReasonCode::MissingRequiredTrustZone);
        }

        classify_evidence(
            device.owner_evidence,
            ReasonCode::DeviceOwnerUnknown,
            ReasonCode::DeviceOwnerInvalid,
            &mut unknown,
            &mut blocked,
        );
        classify_evidence(
            device.support_lifecycle_evidence,
            ReasonCode::DeviceSupportUnknown,
            ReasonCode::DeviceSupportInvalid,
            &mut unknown,
            &mut blocked,
        );

        if device.has_default_credentials {
            blocked.insert(ReasonCode::DefaultCredentialPresent);
        }
        if device.exposes_admin_to_wan {
            blocked.insert(ReasonCode::WanAdminExposed);
        }
    }

    if !profile.commissioning_authenticated {
        blocked.insert(ReasonCode::UnauthenticatedCommissioning);
    }
    if !profile.essential_controls_operate_locally {
        blocked.insert(ReasonCode::EssentialControlNotLocal);
    }
    if profile.cloud_required_for_essential_controls {
        blocked.insert(ReasonCode::CloudRequiredForEssentialControl);
    }
    if !profile.manual_egress_available {
        blocked.insert(ReasonCode::ManualEgressUnavailable);
    }

    if profile.telemetry_enabled {
        match profile.telemetry_consent {
            ConsentState::Granted => {}
            ConsentState::Unknown => {
                unknown.insert(ReasonCode::TelemetryConsentUnknown);
            }
            ConsentState::Denied => {
                blocked.insert(ReasonCode::TelemetryConsentDenied);
            }
        }
    }

    if profile.radios_enabled {
        classify_evidence(
            profile.radio_type_approval,
            ReasonCode::RadioTypeApprovalUnknown,
            ReasonCode::RadioTypeApprovalInvalid,
            &mut unknown,
            &mut blocked,
        );
        classify_evidence(
            profile.spectrum_authorization,
            ReasonCode::SpectrumAuthorizationUnknown,
            ReasonCode::SpectrumAuthorizationInvalid,
            &mut unknown,
            &mut blocked,
        );
        match profile.rf_exposure {
            ExposureState::WithinDeclaredLimit => {}
            ExposureState::Unknown => {
                unknown.insert(ReasonCode::RfExposureUnknown);
            }
            ExposureState::ExceedsDeclaredLimit => {
                blocked.insert(ReasonCode::RfExposureExceeded);
            }
        }
    }

    if matches!(
        profile.service_mode,
        NetworkServiceMode::SharedCommunity | NetworkServiceMode::PublicServiceProvider
    ) {
        classify_evidence(
            profile.network_service_authorization,
            ReasonCode::NetworkServiceAuthorizationUnknown,
            ReasonCode::NetworkServiceAuthorizationInvalid,
            &mut unknown,
            &mut blocked,
        );
    }

    if profile.far_field_power_transmitter_in_occupied_area {
        blocked.insert(ReasonCode::FarFieldPowerInOccupiedArea);
    }

    let disposition = if !blocked.is_empty() {
        Disposition::Blocked
    } else if !unknown.is_empty() {
        Disposition::Unknown
    } else {
        Disposition::EligibleForProfessionalReview
    };

    let reason_codes = blocked.into_iter().chain(unknown).collect();
    Evaluation {
        disposition,
        reason_codes,
    }
}

fn device(id: &str, zone: &str) -> DeviceRecord {
    DeviceRecord {
        id: id.to_string(),
        zone: zone.to_string(),
        owner_evidence: EvidenceState::Verified,
        support_lifecycle_evidence: EvidenceState::Verified,
        has_default_credentials: false,
        exposes_admin_to_wan: false,
    }
}

pub fn reference_profile() -> NetworkProfile {
    NetworkProfile {
        devices: vec![
            device("gateway-01", "resident"),
            device("ap-01", "resident"),
            device("sensor-01", "iot"),
        ],
        required_zones: vec![
            "resident".to_string(),
            "iot".to_string(),
            "security".to_string(),
            "guest".to_string(),
        ],
        configured_zones: vec![
            "resident".to_string(),
            "iot".to_string(),
            "security".to_string(),
            "guest".to_string(),
        ],
        segmentation_enforced: true,
        unauthorized_cross_zone_flows: 0,
        commissioning_authenticated: true,
        essential_controls_operate_locally: true,
        cloud_required_for_essential_controls: false,
        manual_egress_available: true,
        telemetry_enabled: false,
        telemetry_consent: ConsentState::Unknown,
        radios_enabled: true,
        radio_type_approval: EvidenceState::Verified,
        spectrum_authorization: EvidenceState::Verified,
        rf_exposure: ExposureState::WithinDeclaredLimit,
        service_mode: NetworkServiceMode::PrivateDwelling,
        network_service_authorization: EvidenceState::Missing,
        far_field_power_transmitter_in_occupied_area: false,
    }
}

/// Frozen finite synthetic corpus. These are policy fixtures, not live
/// observations, network penetration tests, legal determinations or field
/// safety evidence.
pub fn fixtures() -> Vec<Case> {
    let mut cases = Vec::new();

    let mut p = reference_profile();
    cases.push(Case {
        id: "LNEI-01-baseline-private",
        profile: p.clone(),
        expected: Disposition::EligibleForProfessionalReview,
    });

    p = reference_profile();
    p.devices[0].has_default_credentials = true;
    cases.push(Case {
        id: "LNEI-02-default-credential",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.devices[1].exposes_admin_to_wan = true;
    cases.push(Case {
        id: "LNEI-03-wan-admin",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.unauthorized_cross_zone_flows = 1;
    cases.push(Case {
        id: "LNEI-04-cross-zone-flow",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.segmentation_enforced = false;
    cases.push(Case {
        id: "LNEI-05-no-segmentation",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.telemetry_enabled = true;
    p.telemetry_consent = ConsentState::Denied;
    cases.push(Case {
        id: "LNEI-06-telemetry-denied",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.telemetry_enabled = true;
    p.telemetry_consent = ConsentState::Unknown;
    cases.push(Case {
        id: "LNEI-07-telemetry-unknown",
        profile: p,
        expected: Disposition::Unknown,
    });

    p = reference_profile();
    p.essential_controls_operate_locally = false;
    cases.push(Case {
        id: "LNEI-08-no-local-controls",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.manual_egress_available = false;
    cases.push(Case {
        id: "LNEI-09-no-manual-egress",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.devices[0].owner_evidence = EvidenceState::Unknown;
    cases.push(Case {
        id: "LNEI-10-owner-unknown",
        profile: p,
        expected: Disposition::Unknown,
    });

    p = reference_profile();
    p.devices[1].support_lifecycle_evidence = EvidenceState::Stale;
    cases.push(Case {
        id: "LNEI-11-support-stale",
        profile: p,
        expected: Disposition::Unknown,
    });

    p = reference_profile();
    p.radio_type_approval = EvidenceState::Missing;
    cases.push(Case {
        id: "LNEI-12-type-approval-missing",
        profile: p,
        expected: Disposition::Unknown,
    });

    p = reference_profile();
    p.spectrum_authorization = EvidenceState::Revoked;
    cases.push(Case {
        id: "LNEI-13-spectrum-revoked",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.rf_exposure = ExposureState::ExceedsDeclaredLimit;
    cases.push(Case {
        id: "LNEI-14-exposure-exceeded",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.service_mode = NetworkServiceMode::SharedCommunity;
    p.network_service_authorization = EvidenceState::Unknown;
    cases.push(Case {
        id: "LNEI-15-community-authorization-unknown",
        profile: p,
        expected: Disposition::Unknown,
    });

    p = reference_profile();
    p.devices.push(p.devices[0].clone());
    cases.push(Case {
        id: "LNEI-16-duplicate-device-id",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.far_field_power_transmitter_in_occupied_area = true;
    cases.push(Case {
        id: "LNEI-17-far-field-power",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.devices[0].owner_evidence = EvidenceState::Missing;
    p.devices[0].has_default_credentials = true;
    cases.push(Case {
        id: "LNEI-18-blocked-overrides-unknown",
        profile: p,
        expected: Disposition::Blocked,
    });

    p = reference_profile();
    p.configured_zones.retain(|zone| zone != "guest");
    cases.push(Case {
        id: "LNEI-19-required-zone-missing",
        profile: p,
        expected: Disposition::Unknown,
    });

    p = reference_profile();
    p.devices.clear();
    cases.push(Case {
        id: "LNEI-20-empty-inventory",
        profile: p,
        expected: Disposition::Unknown,
    });

    cases
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn frozen_corpus_matches_expected_dispositions() {
        for case in fixtures() {
            assert_eq!(
                evaluate(&case.profile).disposition,
                case.expected,
                "fixture {}",
                case.id
            );
        }
    }

    #[test]
    fn blocked_conditions_take_precedence_over_unknown_evidence() {
        let mut profile = reference_profile();
        profile.devices[0].owner_evidence = EvidenceState::Unknown;
        profile.devices[0].has_default_credentials = true;
        assert_eq!(evaluate(&profile).disposition, Disposition::Blocked);
    }

    #[test]
    fn input_order_does_not_change_evaluation() {
        let mut profile = reference_profile();
        let first = evaluate(&profile);
        profile.devices.reverse();
        profile.configured_zones.reverse();
        profile.required_zones.reverse();
        assert_eq!(evaluate(&profile), first);
    }

    #[test]
    fn revoked_radio_authority_blocks() {
        let mut profile = reference_profile();
        profile.radio_type_approval = EvidenceState::Revoked;
        assert_eq!(evaluate(&profile).disposition, Disposition::Blocked);
    }

    #[test]
    fn unknown_radio_authority_does_not_pass() {
        let mut profile = reference_profile();
        profile.radio_type_approval = EvidenceState::Unknown;
        assert_eq!(evaluate(&profile).disposition, Disposition::Unknown);
    }

    #[test]
    fn telemetry_without_consent_does_not_pass() {
        let mut profile = reference_profile();
        profile.telemetry_enabled = true;
        profile.telemetry_consent = ConsentState::Unknown;
        assert_eq!(evaluate(&profile).disposition, Disposition::Unknown);
    }

    #[test]
    fn private_network_does_not_require_public_service_authorization() {
        let mut profile = reference_profile();
        profile.service_mode = NetworkServiceMode::PrivateDwelling;
        profile.network_service_authorization = EvidenceState::Missing;
        assert_eq!(
            evaluate(&profile).disposition,
            Disposition::EligibleForProfessionalReview
        );
    }

    #[test]
    fn far_field_transmitter_in_occupied_area_is_blocked() {
        let mut profile = reference_profile();
        profile.far_field_power_transmitter_in_occupied_area = true;
        assert_eq!(evaluate(&profile).disposition, Disposition::Blocked);
    }
}
