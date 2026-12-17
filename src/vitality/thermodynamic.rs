// Copyright (C) 2024-2026 Tristan Stoltz / Luminous Dynamics
// SPDX-License-Identifier: AGPL-3.0-or-later
// Commercial licensing: see COMMERCIAL_LICENSE.md at repository root

//! Thermodynamic UI coupling: browser battery telemetry -> CSS variables + renderer.
//!
//! The Battery Status API is not universally available and is a privacy-sensitive
//! browser capability. Its absence is represented explicitly by battery_available
//! and battery_charging=None. The device_energy value remains a neutral visual
//! fallback only; it must not be interpreted as measured full battery energy.

use super::set_css_var;
use gloo_timers::callback::Interval;
use leptos::prelude::*;
use wasm_bindgen::prelude::*;
use wasm_bindgen_futures::spawn_local;

/// Below this battery level the UI enters torpor.
const TORPOR_BATTERY_THRESHOLD: f64 = 0.15;

/// Battery polling interval (ms).
const BATTERY_POLL_MS: u32 = 10_000;

/// Reactive state for thermodynamic coupling.
#[derive(Clone, Copy)]
pub struct ThermodynamicState {
    /// Battery level in [0, 1]. Check battery_available before interpreting it.
    /// When unavailable this remains 1.0 as a neutral visual fallback only.
    pub device_energy: ReadSignal<f64>,
    /// Torpor level 0.0-1.0 (0.0 = fully active, 1.0 = deep torpor).
    pub torpor_level: ReadSignal<f64>,
    /// Whether the Battery API is available.
    pub battery_available: ReadSignal<bool>,
    /// Charging state; None means the API is unavailable or has not initialized.
    pub battery_charging: ReadSignal<Option<bool>>,
}

/// Initialize thermodynamic coupling, provide it as context, and mirror it
/// into device-energy / torpor CSS variables.
pub fn provide_thermodynamic_context() -> ThermodynamicState {
    let (device_energy, set_device_energy) = signal(1.0_f64);
    let (torpor_level, set_torpor_level) = signal(0.0_f64);
    let (battery_available, set_battery_available) = signal(false);
    let (battery_charging, set_battery_charging) = signal(None::<bool>);

    spawn_local(async move {
        match try_get_battery().await {
            Some(battery) => {
                set_battery_available.set(true);
                let level = battery.level();
                set_device_energy.set(level);
                set_battery_charging.set(Some(battery.charging()));
                update_torpor(level, &set_torpor_level);

                let battery_clone = battery.clone();
                let set_charging = set_battery_charging;
                let interval = Interval::new(BATTERY_POLL_MS, move || {
                    let level = battery_clone.level();
                    set_device_energy.set(level);
                    set_charging.set(Some(battery_clone.charging()));
                    update_torpor(level, &set_torpor_level);
                });
                interval.forget(); // lives for app lifetime
            }
            None => {
                log::info!(
                    "vitality: Battery API unavailable — telemetry unknown; keeping neutral render defaults"
                );
                set_battery_available.set(false);
                set_battery_charging.set(None);
            }
        }
    });

    let state = ThermodynamicState {
        device_energy,
        torpor_level,
        battery_available,
        battery_charging,
    };

    provide_context(state);

    Effect::new(move |_| {
        set_css_var("--device-energy", &format!("{:.3}", device_energy.get()));
        set_css_var("--torpor-level", &format!("{:.3}", torpor_level.get()));
    });

    state
}

fn update_torpor(battery_level: f64, set_torpor: &WriteSignal<f64>) {
    if battery_level < TORPOR_BATTERY_THRESHOLD {
        let torpor = 1.0 - (battery_level / TORPOR_BATTERY_THRESHOLD);
        set_torpor.set(torpor.clamp(0.0, 1.0));
    } else {
        set_torpor.set(0.0);
    }
}

async fn try_get_battery() -> Option<web_sys::BatteryManager> {
    let window = web_sys::window()?;
    let navigator = window.navigator();
    let get_battery = js_sys::Reflect::get(&navigator, &JsValue::from_str("getBattery")).ok()?;
    if get_battery.is_undefined() || get_battery.is_null() {
        return None;
    }
    let func: js_sys::Function = get_battery.dyn_into().ok()?;
    let promise: js_sys::Promise = func.call0(&navigator).ok()?.dyn_into().ok()?;
    let result = wasm_bindgen_futures::JsFuture::from(promise).await.ok()?;
    result.dyn_into().ok()
}
