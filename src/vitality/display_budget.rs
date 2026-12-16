// Copyright (C) 2024-2026 Tristan Stoltz / Luminous Dynamics
// SPDX-License-Identifier: AGPL-3.0-or-later
// Commercial licensing: see COMMERCIAL_LICENSE.md at repository root

//! Fail-closed render cadence policy for the Sol Atlas vitality layer.
//!
//! This is a scheduler decision, not an energy meter. A reduced frame cadence
//! is permitted only for idle ambient rendering when low battery telemetry is
//! actually available, valid, and explicitly reports that the device is not
//! charging. Unknown telemetry, interactive work, and critical work retain
//! full cadence.

/// Battery level below which idle ambient rendering may use reduced cadence.
/// This is a policy threshold, not an estimate of remaining operating time.
pub const AMBIENT_LOW_BATTERY_THRESHOLD: f64 = 0.075;

/// Browser-provided battery telemetry. This is not a calibrated power measurement.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum BatteryTelemetry {
    /// Battery Status API is unavailable or permission/platform support is absent.
    Unavailable,
    /// Battery Status API supplied a level and optional charging state.
    Available { level: f64, charging: Option<bool> },
}

/// Application-level urgency for the content currently being rendered.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RenderWorkload {
    /// No recent interaction; only ambient presentation is active.
    Ambient,
    /// User is interacting or a time-sensitive interaction is in progress.
    Interactive,
    /// A critical information layer is visible.
    Critical,
}

/// User-selected rendering preference.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum RenderPreference {
    /// Permit the conservative low-battery ambient policy.
    Adaptive,
    /// Preserve full frame cadence regardless of battery level.
    FullFidelity,
}

/// Why the frame scheduler selected its cadence.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BudgetReason {
    FullFidelityPreference,
    CriticalWorkload,
    InteractiveWorkload,
    BatteryTelemetryUnavailable,
    BatteryTelemetryInvalid,
    ChargingOrStatusUnknown,
    ChargingStateUnavailable,
    BatteryAboveThreshold,
    LowBatteryAmbient,
}

/// Energy evidence status for this decision.
///
/// The governor has no physical power meter. It must never imply that frame
/// skipping produced a measured energy saving.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum EnergyClaimStatus {
    NotMeasured,
}

/// Inputs to the pure render-budget decision.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct DisplayBudgetInput {
    pub battery: BatteryTelemetry,
    pub workload: RenderWorkload,
    pub preference: RenderPreference,
}

/// A deterministic frame-cadence decision.
///
/// A frame divisor of 1 means render every requested frame. A divisor of 2
/// means render every other requested frame. The initial implementation
/// intentionally exposes no more aggressive cadence.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct DisplayBudgetDecision {
    pub frame_divisor: u8,
    pub reason: BudgetReason,
    pub energy_claim_status: EnergyClaimStatus,
}

impl DisplayBudgetDecision {
    fn full_cadence(reason: BudgetReason) -> Self {
        Self {
            frame_divisor: 1,
            reason,
            energy_claim_status: EnergyClaimStatus::NotMeasured,
        }
    }
}

/// Decide whether ambient rendering may be throttled.
///
/// Fail-closed rules:
/// - Unknown or invalid battery telemetry never authorizes throttling.
/// - Charging, or an unknown charging state, never authorizes throttling.
/// - Interactive and critical workloads always retain full cadence.
/// - Full-fidelity preference always overrides adaptation.
/// - Only idle ambient rendering with valid, low, non-charging telemetry may
///   use a 2:1 frame divisor.
pub fn decide_display_budget(input: DisplayBudgetInput) -> DisplayBudgetDecision {
    if input.preference == RenderPreference::FullFidelity {
        return DisplayBudgetDecision::full_cadence(BudgetReason::FullFidelityPreference);
    }

    match input.workload {
        RenderWorkload::Critical => {
            return DisplayBudgetDecision::full_cadence(BudgetReason::CriticalWorkload);
        }
        RenderWorkload::Interactive => {
            return DisplayBudgetDecision::full_cadence(BudgetReason::InteractiveWorkload);
        }
        RenderWorkload::Ambient => {}
    }

    let (level, charging) = match input.battery {
        BatteryTelemetry::Unavailable => {
            return DisplayBudgetDecision::full_cadence(
                BudgetReason::BatteryTelemetryUnavailable,
            );
        }
        BatteryTelemetry::Available { level, charging } => (level, charging),
    };

    if !level.is_finite() || !(0.0..=1.0).contains(&level) {
        return DisplayBudgetDecision::full_cadence(BudgetReason::BatteryTelemetryInvalid);
    }

    match charging {
        Some(true) => {
            return DisplayBudgetDecision::full_cadence(BudgetReason::ChargingOrStatusUnknown);
        }
        None => {
            return DisplayBudgetDecision::full_cadence(BudgetReason::ChargingStateUnavailable);
        }
        Some(false) => {}
    }

    if level >= AMBIENT_LOW_BATTERY_THRESHOLD {
        return DisplayBudgetDecision::full_cadence(BudgetReason::BatteryAboveThreshold);
    }

    DisplayBudgetDecision {
        frame_divisor: 2,
        reason: BudgetReason::LowBatteryAmbient,
        energy_claim_status: EnergyClaimStatus::NotMeasured,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn low_battery() -> BatteryTelemetry {
        BatteryTelemetry::Available {
            level: 0.05,
            charging: Some(false),
        }
    }

    fn decide(
        battery: BatteryTelemetry,
        workload: RenderWorkload,
        preference: RenderPreference,
    ) -> DisplayBudgetDecision {
        decide_display_budget(DisplayBudgetInput {
            battery,
            workload,
            preference,
        })
    }

    #[test]
    fn low_battery_idle_ambient_uses_two_to_one_cadence() {
        let result = decide(
            low_battery(),
            RenderWorkload::Ambient,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 2);
        assert_eq!(result.reason, BudgetReason::LowBatteryAmbient);
        assert_eq!(result.energy_claim_status, EnergyClaimStatus::NotMeasured);
    }

    #[test]
    fn unavailable_battery_telemetry_never_authorizes_throttling() {
        let result = decide(
            BatteryTelemetry::Unavailable,
            RenderWorkload::Ambient,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::BatteryTelemetryUnavailable);
    }

    #[test]
    fn non_finite_battery_level_never_authorizes_throttling() {
        for level in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            let result = decide(
                BatteryTelemetry::Available {
                    level,
                    charging: Some(false),
                },
                RenderWorkload::Ambient,
                RenderPreference::Adaptive,
            );
            assert_eq!(result.frame_divisor, 1);
            assert_eq!(result.reason, BudgetReason::BatteryTelemetryInvalid);
        }
    }

    #[test]
    fn out_of_range_battery_level_never_authorizes_throttling() {
        for level in [-0.01, 1.01] {
            let result = decide(
                BatteryTelemetry::Available {
                    level,
                    charging: Some(false),
                },
                RenderWorkload::Ambient,
                RenderPreference::Adaptive,
            );
            assert_eq!(result.frame_divisor, 1);
            assert_eq!(result.reason, BudgetReason::BatteryTelemetryInvalid);
        }
    }

    #[test]
    fn charging_device_keeps_full_cadence() {
        let result = decide(
            BatteryTelemetry::Available {
                level: 0.02,
                charging: Some(true),
            },
            RenderWorkload::Ambient,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::ChargingOrStatusUnknown);
    }

    #[test]
    fn unknown_charging_state_keeps_full_cadence() {
        let result = decide(
            BatteryTelemetry::Available {
                level: 0.02,
                charging: None,
            },
            RenderWorkload::Ambient,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::ChargingStateUnavailable);
    }

    #[test]
    fn interactive_work_keeps_full_cadence_even_on_low_battery() {
        let result = decide(
            low_battery(),
            RenderWorkload::Interactive,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::InteractiveWorkload);
    }

    #[test]
    fn critical_work_keeps_full_cadence_even_on_low_battery() {
        let result = decide(
            low_battery(),
            RenderWorkload::Critical,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::CriticalWorkload);
    }

    #[test]
    fn full_fidelity_preference_overrides_low_battery_policy() {
        let result = decide(
            low_battery(),
            RenderWorkload::Ambient,
            RenderPreference::FullFidelity,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::FullFidelityPreference);
    }

    #[test]
    fn battery_above_threshold_keeps_full_cadence() {
        let result = decide(
            BatteryTelemetry::Available {
                level: AMBIENT_LOW_BATTERY_THRESHOLD + 0.001,
                charging: Some(false),
            },
            RenderWorkload::Ambient,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::BatteryAboveThreshold);
    }

    #[test]
    fn threshold_boundary_retains_full_cadence() {
        let result = decide(
            BatteryTelemetry::Available {
                level: AMBIENT_LOW_BATTERY_THRESHOLD,
                charging: Some(false),
            },
            RenderWorkload::Ambient,
            RenderPreference::Adaptive,
        );
        assert_eq!(result.frame_divisor, 1);
        assert_eq!(result.reason, BudgetReason::BatteryAboveThreshold);
    }

    #[test]
    fn every_decision_is_explicitly_not_a_measured_energy_claim() {
        let cases = [
            BatteryTelemetry::Unavailable,
            low_battery(),
            BatteryTelemetry::Available {
                level: 0.9,
                charging: Some(false),
            },
        ];
        for battery in cases {
            for workload in [
                RenderWorkload::Ambient,
                RenderWorkload::Interactive,
                RenderWorkload::Critical,
            ] {
                let result = decide(battery, workload, RenderPreference::Adaptive);
                assert_eq!(result.energy_claim_status, EnergyClaimStatus::NotMeasured);
            }
        }
    }
}
