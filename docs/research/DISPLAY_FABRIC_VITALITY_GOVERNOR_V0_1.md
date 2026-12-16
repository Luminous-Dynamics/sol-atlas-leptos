# Display Fabric × Sol Atlas: task-aware vitality governor

**Status:** implementation added on a feature branch; Rust CI and browser verification pending. No power-saving result or physical-display qualification is claimed.

## Purpose

Integrate the Display Fabric scheduling idea into Sol Atlas's existing `src/vitality` subsystem. This is not a new renderer and does not replace the existing WebGL2 pipeline.

The change replaces a battery-only frame-skip heuristic with a deterministic, fail-closed policy that considers:

- browser-reported battery level and charging state;
- whether the viewer is idle or interacting;
- whether the Emergency layer is visible;
- an explicit full-fidelity override in the policy API.

The implementation permits only one reduced cadence: render every other requested animation frame, and only for idle ambient work when the browser reports a valid low battery level and explicitly reports `charging == false`.

## Why the old heuristic needed refinement

The pre-existing Sol Atlas loop skipped every other animation callback when `torpor_level > 0.5`. That rule did not inspect the current work class or whether the viewer was interacting.

The Battery Status API is also not universally available. MDN classifies it as limited availability and secure-context-only. Its values are not metrology:

- `BatteryManager.level == 1.0` can mean full battery or that the user agent cannot report the level.
- `BatteryManager.charging == true` can mean charging or that the user agent cannot report charging status.

Accordingly, the code must not treat API presence as proof of fully measured device energy. The new policy only uses a low reported level together with an explicit `charging == false` as a conservative scheduling hint. Unknown, ambiguous or invalid telemetry never authorizes reduced cadence.

References:
- MDN Battery Status API: https://developer.mozilla.org/en-US/docs/Web/API/Battery_Status_API
- MDN BatteryManager: https://developer.mozilla.org/en-US/docs/Web/API/BatteryManager
- MDN BatteryManager.level: https://developer.mozilla.org/en-US/docs/Web/API/BatteryManager/level
- MDN BatteryManager.charging: https://developer.mozilla.org/en-US/docs/Web/API/BatteryManager/charging
- ITU-R BT.2540-0: https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2540-2024-PDF-E.pdf

## Policy contract

Pure policy module: `src/vitality/display_budget.rs`.

### Inputs

- `BatteryTelemetry::Unavailable`, or `Available { level, charging }`.
- `RenderWorkload::{Ambient, Interactive, Critical}`.
- `RenderPreference::{Adaptive, FullFidelity}`.

The GlobeCanvas adapter derives workload conservatively:

- `Critical`: the Emergency layer is visible.
- `Ambient`: the existing homeostasis state indicates that the viewer has been idle for its configured interval.
- `Interactive`: otherwise, including when homeostasis context is unavailable.

### Decision

| Condition | Frame divisor | Decision |
|---|---:|---|
| Full-fidelity preference | 1 | Always render |
| Critical workload | 1 | Always render |
| Interactive workload | 1 | Always render |
| Battery telemetry unavailable | 1 | Do not infer battery state |
| Non-finite or out-of-range level | 1 | Reject telemetry |
| Charging is true | 1 | Do not throttle (true may also mean status unavailable) |
| Charging state is not available | 1 | Do not throttle |
| Reported battery above 7.5% | 1 | Normal cadence |
| Idle ambient, reported battery at or below 7.5%, charging explicitly false | 2 | Render every other requested frame |

The 7.5% threshold preserves the former deep-torpor boundary implied by the existing 15% torpor scale and its 0.5 threshold. It is a UI policy parameter, not a battery-health or remaining-runtime estimate.

Every decision carries `EnergyClaimStatus::NotMeasured`. The policy has no physical power sensor and cannot claim watts or joules saved.

## Safety and information integrity

- Interactive and critical workload classes are non-compensatory gates.
- Battery API absence or ambiguity never grants a lower frame budget.
- The only reduced cadence is 2:1; no more aggressive divisor is exposed.
- The current critical sentinel is the visible Emergency layer. This is a conservative first integration, not a complete semantic criticality system. A future semantic-scene adapter should provide explicit priority tags for live alerts and time-bounded events, including critical data that is not currently in a visible layer.
- This change does not change layer contents, source data, epistemic labels or provenance.
- The renderer's vitality value remains a visual modulation input. A value of 1.0 when telemetry is unavailable is only a neutral aesthetic fallback, not a claim that the device is fully charged.

The `FullFidelity` policy variant exists for a future user-facing override. This PR does not yet add a settings control for it; the GlobeCanvas adapter currently selects `Adaptive`.

## Benchmark plan

This change is a policy implementation, not an energy benchmark. The next physical/browser evaluation should compare three policies on the same device, browser, GPU driver, panel, refresh rate, brightness, workload trace and environmental conditions:

1. Continuous full-cadence rendering.
2. The previous torpor-only 2:1 heuristic.
3. The new task-aware vitality governor.

Also record the browser's Page Visibility behaviour separately. Browsers commonly pause `requestAnimationFrame` in background tabs, so hidden-tab savings must not be credited to this policy.

### Non-compensatory acceptance gates

- Zero skipped frames for `Interactive` or `Critical` work.
- Zero skipped frames for unavailable, invalid, out-of-range or ambiguous telemetry.
- Zero skipped frames when the full-fidelity override is selected.
- Zero critical-data omissions or stale critical state caused by cadence reduction.
- No regression in the predeclared interaction-to-next-frame latency distribution.
- No energy-superiority claim without external, calibrated complete-system power measurement.

### Measurements

Report independently:

- callback count, delivered frame count and actual frame intervals;
- p50/p95/p99 input-to-next-frame latency;
- time-to-visible-update for critical and interactive changes;
- GPU frame time and CPU time as diagnostic metrics;
- complete-system power and energy on an explicitly defined measurement boundary;
- energy per correctly completed task;
- visual/task correctness and any missed or stale information.

Battery percentage, frame count and GPU utilization are not substitutes for a power measurement. The measurement boundary should include the host and panel (and any external display controller, if present). State whether the laptop is on battery or AC power and control charging state.

Study sample size and repeated sessions should be justified from pilot variance. Randomize or counterbalance policy order within device; treat devices and participants as independent clusters where applicable. Preserve all failed, skipped and interrupted runs.

## Relationship to the wider Luminous work

- **Display Fabric:** supplies the long-term semantic scene, surface profile and scheduler architecture. This PR is a small Sol Atlas-specific workload governor, not a second cross-device display stack.
- **Sol Atlas:** owns the WebGL2 renderer and existing Vitality context. The change reuses both.
- **Symthaea:** may eventually recommend presentation modes, but does not authorize criticality or override the deterministic policy.
- **Symtropy:** remains the owner of deterministic physical/optical models and physical qualification; this PR adds no optics model.
- **Photonic Mycelium / Mycelix:** remains the owner of optical event inference, provenance and evidence custody. This PR does not duplicate the E80–E87 programme or claim authenticated sensor evidence.

## Verification status

- Added 12 pure Rust unit tests covering low-battery ambient throttling, unknown telemetry, invalid values, charging/status ambiguity, interactive/critical gates, full-fidelity override, threshold boundary and non-measured energy status.
- Rust compilation, formatting, Clippy, browser integration and CI are pending.
- No physical power measurement, perceptual study or SOTA comparison is included.
