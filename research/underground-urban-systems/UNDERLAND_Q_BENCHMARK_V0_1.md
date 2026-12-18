# UNDERLAND-Q v0.1 — Civic district alternatives benchmark

## 1. Purpose

UNDERLAND-Q compares complete, equivalent urban-service alternatives. It must not reward excavation volume, floor area or rendered complexity as ends in themselves.

The benchmark has two independent layers:
1. non-compensatory eligibility gates;
2. a multi-dimensional performance frontier for options that have enough comparable evidence.

An option with an unresolved mandatory gate is not ranked as eligible. A weighted score cannot compensate for an ecological, rights, geological or life-safety failure.

## 2. Functional units

Use a declared set of compatible functional units. Examples:

- qualified accessible public-service area-hours per year;
- service coverage and access time for declared population cohorts;
- lifecycle cost per equivalent delivered service;
- lifecycle carbon per equivalent delivered service;
- incremental excavation volume per incremental qualified service;
- energy, water and ventilation demand per occupied service-hour;
- maintenance access, downtime, repair and renewal burden;
- habitat disturbance and restoration establishment;
- affordability, trader retention, accessibility and displacement outcomes.

No single ratio, including public-service-hours per cubic metre excavated, can replace the performance vector or hard gates. Every ratio must include numerator, denominator, boundary, time horizon, uncertainty and missingness.

## 3. Metric families

### Public service and human experience
- service types, hours, capacity and accepted quality;
- accessible destinations by cohort and route;
- travel time and route legibility;
- daylight/sky access and glare for occupied spaces;
- indoor-air, radon, thermal, humidity and acoustic envelopes;
- user-reported comfort, orientation, belonging and perceived safety;
- public/non-commercial space, trader access and affordability.

### Geology, ecology and water
- evidence coverage by depth, spatial resolution and target type;
- source freshness, CRS, vertical datum and uncertainty;
- competing geological interpretations and model sensitivity;
- observed/estimated groundwater state and water compartment;
- habitat, CBA/ESA, wetland, river and floodline intersections;
- intact habitat disturbance and verified restoration establishment;
- water-source rights, water balance, leakage and discharge controls.

### Construction and lifecycle
- excavation and spoil quantities with measurement/model class;
- construction disruption and surface access impacts;
- structural/support requirements as specialist outputs;
- maintainability, inspection and replacement access;
- lifecycle cost and embodied/operational carbon;
- renewal, decommissioning and future-option impacts.

### Distribution and governance
- who benefits and who bears cost/risk;
- affordability and service access by cohort;
- tenure, displacement and trader continuity;
- community participation and grievance disposition;
- operator/maintenance owner and committed funding;
- source authority, evidence custody, approvals and revocation.

## 4. Comparators

For each matched study, include:
- O0 adaptive reuse / surface-first / no new underground development;
- O1 shallow earth-sheltered;
- O2 hybrid garden-threshold;
- O3 limited underground connection;
- O4 deep underground;
- current practice and manual expert planning where an actual, documented baseline exists;
- incumbent GIS/BIM/digital-twin workflows where their task boundary matches;
- owner-native portfolio, Pareto and EVSI methods rather than an independently reimplemented substitute.

Do not claim superiority to GIS/BIM or a commercial digital twin based on a synthetic fixture or a feature-count table.

## 5. Investigation tournament

Compose the equal-budget action tournament from Sol-Atlas EARTH-OBSERVABILITY-QUAL-002 (#771). Comparators can include:
- expert-selected investigations;
- fixed-grid survey;
- random eligible action selection;
- cost-only selection;
- entropy-greedy selection;
- owner-native EVSI/ENBS strategy;
- oracle upper bound for small synthetic cases.

Score realized decision regret, hard-gate resolution, spatial observability, cost, time and abstention. High information gain is not automatically high decision value.

Sensor detection probability must be conditional on target, size, depth, host geology, fill, environment, instrument configuration, calibration and processing. A scalar noise proxy must not be described as ERT/GPR/seismic physics.

## 6. Uncertainty and comparison protocol

- Use site-held-out and time-held-out validation.
- Keep adjacent spatial supports from leaking between train and test.
- Preserve evidence lineage and correlated-source relationships.
- Use interval-aware robust Pareto semantics; overlapping intervals remain incomparable.
- Report ranking sensitivity, unresolved criteria and model-dependent rankings.
- Do not average non-commensurable geological models into false consensus.
- Keep probabilities separate from scenario counts unless scenario probabilities are justified.
- Compare full boundaries: construction, operation, maintenance, renewal, decommissioning and displaced services.

## 7. Software acceptance targets (proposed)

- 100% deterministic agreement with a hand-calculated/exhaustive oracle on a frozen tiny synthetic corpus.
- Zero false eligible/ready outputs on critical missing, stale, conflicted, rights-ineligible, ecology-exclusion, groundwater-unknown and life-safety-negative cases.
- No unknown-to-absent coercion.
- No silent averaging of conflicting geological interpretations.
- No hidden weights or single composite sustainability score.
- Input-row permutation invariance for order-independent records.
- Every output pins option ID/revision, functional programme, source snapshot, CRS/vertical datum, time, model/profile version, gate dispositions and claim ceiling.
- No partial frontier reported as complete.
- No synthetic or literature-only result represented as physical, site-specific or professional qualification.

## 8. Field superiority targets

Do not set a numerical field superiority threshold before the following are available:
- an independently observed baseline;
- matched programme and system boundaries;
- measurement uncertainty and missingness;
- adequate independent sample size and power;
- site- and time-held-out evaluation;
- a responsible independent reviewer.

After that, a 10% relative improvement on a pre-registered primary metric may be proposed as a research threshold, provided the confidence interval excludes no improvement and no critical safety, equity, ecology or service dimension materially regresses. This is a hypothesis for later preregistration, not a current claim.

## 9. Evidence maturity

- E0: conceptual alternative / unverified assumptions.
- E1: schema, synthetic fixture and independent software oracle.
- E2: validated simulation within a declared domain and specialist solver context of use.
- E3: instrumented laboratory evidence with calibrated equipment and independent reference.
- E4: site-specific supervised pilot with qualified professional review.
- E5: sustained operational evidence and independent replication.

A maturity level is claim-specific. An E1 schema does not make a site E1-safe or E2-buildable.
