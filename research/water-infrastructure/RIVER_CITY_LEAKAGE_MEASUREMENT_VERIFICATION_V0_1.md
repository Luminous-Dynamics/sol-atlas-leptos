# River-City Atlas — leakage measurement and verification v0.1

**Status:** research protocol and synthetic contract proposal. No utility dataset, DMA, field trial, legal compliance or savings result is claimed.

## Ownership and composition

This is a bounded measurement/verification profile under WATER-LOCALIZATION-GEN-001 (#174). It composes, and does not replace:

- #174 / PR #112: hydraulic leak scenarios, held-out topology and simulation-to-field benchmark.
- #139: hydraulic reference-model comparison.
- #147: joint failure and service-floor evaluation.
- #338: preregistered benchmark run manifests.
- Mycelix #6927 and #6025/#6029/#6034/#6057: water observation, metrology, calibration and condition applicability.
- Mycelix #5431: Johannesburg water-service source/event ledger and provenance.
- Sol-Atlas #847/#852: Jukskei intervention outcomes and source admission, which are related watershed work but not the same estimand as distribution-network leakage.

No second hydraulic solver, sensor registry, source ledger, work-order lifecycle, causal engine or universal water score is proposed.

## Paradigm shift

Move from "detect a leak" to a verified operational chain:

`observation → qualified anomaly → localized hypothesis → authorized investigation → confirmed defect → repair → pressure/flow response → reconciled real-loss change`

Each arrow has its own denominator and failure state. Detection is not localization; localization is not confirmation; a work order is not a repair; a repair is not proof of water saved.

The benchmark therefore has separate lanes:

1. **Detection:** event-level precision/recall, PR-AUC, false alarms per zone-day and detection delay.
2. **Localization:** exact pipe/node, Top-3, graph distance, physical distance and uncertainty/abstention.
3. **Held-out topology:** entire network or hydraulically independent zones withheld before feature generation.
4. **Operating shift:** leak size, demand regime, pressure control, sensor density, missingness, clock drift, bias and topology error.
5. **Simulation-to-field:** separate synthetic, laboratory, pilot and utility-operational tiers.
6. **Intervention effect:** pressure-normalized MNF and matched controls; causal claims require pre-trend and placebo checks.
7. **Verified savings:** independent monthly water-balance reconciliation with meter and boundary uncertainty.

Never merge these lanes into a single accuracy or "leakage reduction" score.

## Correct HDF definition and implementation constraint

The South African WRC TT 184/02 guide defines HDF as:

`HDF = total daily pressure-dependent flow / pressure-dependent flow during the MNF hour`

The pressure-dependent component must first be separated from pressure-independent legitimate consumption using a declared method. The guide's example reports HDF 27.2 and explains that the N1 used for HDF is a lumped system parameter; it is not automatically the burst or background leakage exponent. The guide discusses local pressure step tests and advises against assuming a universal N1. See the WRC guide, especially its HDF and N1 sections: https://www.wrc.org.za/wp-content/uploads/mdocs/TT184-02.pdf

**Important correction to simplified implementations:** summing `(P_h/P_MNF)^N1` is only an approximation under a declared power-law model where the pressure-dependent flow component is represented by that relationship over all hours. Pressure observations alone do not establish pressure-dependent flow. A field-grade HDF record must preserve hourly pressure, hourly pressure-dependent-flow estimates, the method used to split pressure-dependent/independent flow, and the flow-verified MNF hour. If the split or hourly flow profile is unavailable, HDF is UNKNOWN. Do not silently substitute `24`.

## MNF and pressure normalization

For a qualified MNF window:

`Q_leak,MNF = max(Q_MNF - Q_legitimate-night-use, 0)`

A reference-pressure estimate may use:

`Q_leak,ref = Q_leak,MNF × (P_ref/P_MNF)^N1`

only where the declared local model, N1 calibration, pressure measurement, supply regime and legitimate-night-use estimate apply. Record N1's estimation method and uncertainty. A log-log OLS point fit is a diagnostic, not a complete errors-in-variables calibration or confidence interval.

For a matched treated/control contrast:

`DiD = (treated_pre - treated_post) - (control_pre - control_post)`

This arithmetic is descriptive until parallel pre-trends, treatment timing, spillovers, serial dependence, cluster structure and concurrent interventions are addressed. Prefer a stepped-wedge or randomized rollout only where already-planned works and safety obligations permit; never delay emergency repairs.

## Measurement and verification boundary

The primary outcome is independently verified real-loss change, not modelled MNF savings. Establish a stable district-metered area boundary and reconcile:

- inlet/outlet/bulk-meter identity, calibration, verification and uncertainty;
- authorized consumption and customer-meter completeness;
- imports, exports, tank/reservoir level changes, bypasses and boundary changes;
- pressure, supply hours, interruptions and demand regime;
- legitimate night use, industrial/night operations, tank filling and utility use;
- apparent losses separately from real losses;
- work orders, repair confirmation, repeat events and post-repair observations.

Keep shared systematic meter error separate from independent repeatability and from boundary/adjustment uncertainty. Common calibration error may partially cancel in a paired comparison only when the same meter and stable calibration state genuinely apply; do not assume cancellation across meter replacement, recalibration or changing configuration. Do not combine uncertainty components as independent unless independence is justified. If probability distributions/covariances are unavailable, publish interval bounds and named assumptions rather than a pseudo-precise standard uncertainty.

HDF-scaled daily pressure-dependent flow is supporting evidence, not an additional water-balance saving. Do not add it to monthly balance savings or annualize one representative day.

## Baseline ladder

- Current utility practice / current operational detection and repair process.
- MNF difference without pressure normalization.
- Pressure-normalized MNF using local N1 and legitimate-night-use estimate.
- WRC HDF method with pressure-dependent/independent split.
- Matched-control or stepped-wedge intervention estimator.
- EPANET/WNTR calibrated hydraulic reference for model-supported cases.
- Candidate ML/GNN/temporal methods under the same topology, sensors, labels, compute and information budget.
- Human-only investigation and equal-budget sensor-placement baselines.

Compare BattLeDIM/L-Town, LeakDB, Net1/Hanoi/Net3 and DiTEC-WDN only for the tasks and data they actually support. DiTEC-WDN topology/hydraulic scenarios are not leak-labelled ground truth unless a leak task is explicitly generated and documented. A shared topology is not a shared dataset.

## Minimum metrics

- Detection: event precision/recall, PR-AUC, false alarms per zone-day, detection delay and event-level confidence intervals.
- Localization: exact pipe/node, Top-3, median/p90 graph distance, physical distance, calibrated uncertainty and abstention coverage.
- Operations: confirmed-leak conversion, investigation burden, repair conversion, time from institutional awareness to isolation/repair, repeat leak rate.
- M&V: pressure-normalized MNF bias, HDF error, monthly balance residual, verified m³/day with uncertainty, cost per verified m³ and service-floor breaches.
- Robustness: worst topology, worst sensor-density stratum, incipient/small leaks, low pressure, missing data, sensor drift, demand shift and boundary error.

## Acceptance targets (proposed, not achieved)

1. Zero split leakage across topology, scenario identity, event, sensor and time groups in the declared holdout.
2. Every performance claim includes event denominator, uncertainty and subgroup/worst-stratum results.
3. HDF is not emitted unless pressure-dependent flow split and flow-verified MNF hour are present.
4. Zero credited savings from a pressure-only change, incomplete boundary, unqualified meter or unverified legitimate-night-use adjustment.
5. 100% of credited savings link to a reconciled monthly water balance and repair/intervention provenance.
6. For matched Net3-like tasks, first reproduce the published protocol; only then preregister a +5 percentage-point Top-1 target without worsening p90 graph distance, false dispatch or worst-stratum performance. If task/split/labels differ, report NOT_COMPARABLE.
7. No universal threshold for N1, HDF, minimum leak size or pressure floor; set from the qualified local system and operator requirements.

## Data admission

Start with one rights-cleared DMA and a minimum 12-month comparable period where possible. Request time-aligned 15-minute/hourly flow and pressure; meter certificates; network topology and critical nodes; PRV setpoints/uptime; supply hours; legitimate night use; complete leak/burst register; awareness/isolation/repair timestamps; work orders; customer-meter coverage; monthly water balances; transfers/tank changes; and maintenance costs.

Require privacy minimization, data-owner approval, purpose limitation, retention schedule and a sealed test-period custodian. Public project summaries are not substitutes for primary utility records.

## Claim ceiling

This protocol and its synthetic fixtures qualify a research design and arithmetic only. They do not establish current Johannesburg Water performance, field sensor accuracy, causal savings, regulatory compliance, hydraulic feasibility or superiority to SOTA.
