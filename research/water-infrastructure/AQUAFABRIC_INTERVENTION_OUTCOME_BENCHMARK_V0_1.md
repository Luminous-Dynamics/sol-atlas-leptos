# AquaFabric Intervention Outcome Benchmark (AIOB) v0.1

**Status:** research protocol + synthetic contract. No measured South African intervention outcome, causal impact, water saving, ecological improvement, or investment return is claimed.

## 1. Why this benchmark exists

Existing water benchmarks commonly evaluate a component or model: hydraulic solver agreement, leakage detection, flood extent, streamflow prediction, or sensor interoperability. Those are necessary but insufficient to decide whether an intervention improved a real water system.

AIOB evaluates the *intervention claim* across a declared boundary and period. It composes, but does not replace:
- Sol-Atlas XSWC (#1048): nested physical water conservation and interface identity.
- River-City leakage M&V (#1042): DMA leakage estimands and WRC HDF/MNF methods.
- River-City Atlas (#1043): spatial programme and conduit-energy evidence.
- Symtropy #8260: SI-unit physical water-budget primitives.
- Symthaea #14601: simulation proposal preflight; not an execution or authority layer.
- Mycelix #7084: legal-rights, environmental-flow and evidence authority semantics.

No new hydraulic solver, hydrological model, GIS, rights registry, sensor platform, work-order ledger, or universal water score is introduced.

## 2. Paradigm shift: from project outputs to counterfactual outcomes

Do not equate installed assets, treated volume, modelled yield, detected leaks, or jobs reported with verified benefits.

The evaluation chain is:

`claim → estimand → system boundary → baseline → counterfactual → intervention exposure → observed outcome → uncertainty → independent adjudication`

Every claim must identify:
1. **Estimand:** the exact quantity being claimed (e.g. net freshwater abstraction avoided, treated effluent reused, flood depth-duration reduction, ecological-flow compliance days).
2. **Boundary:** spatial polygon/network/control volumes, upstream/downstream interfaces, and included/excluded transfers.
3. **Time:** baseline and follow-up windows, seasonality, drought/rainfall regime, and time zone.
4. **Counterfactual:** what would likely have happened without the intervention.
5. **Confounders:** demand, weather, tariff, pressure, population, land-use, operational changes, outages and concurrent works.
6. **Measurement:** instrument, calibration, uncertainty, missingness and data custody.
7. **Guardrails:** service, water quality, environmental flows, rights, affordability and distributional impacts.
8. **Adjudication:** independent reviewer, protocol version, evidence digest and unresolved dissent.

## 3. Evidence tiers

| Tier | Evidence | Permitted claim |
|---|---|---|
| E0 | Concept / desk hypothesis | Candidate intervention only |
| E1 | Synthetic fixture or analytical calculation | Software and method behaviour only |
| E2 | Calibrated model with independent observations | Model-conditional scenario result |
| E3 | Instrumented pilot with pre-registered protocol | Pilot-period observed association / effect estimate |
| E4 | Controlled or credible quasi-experimental field evaluation, independent audit | Bounded causal claim for the studied population and period |
| E5 | Replicated independent sites/seasons with transportability analysis | Replicated evidence within stated applicability domain |

Evidence tier is claim-specific. A project can have E4 evidence for energy use and only E1 for ecological outcomes.

## 4. Counterfactual designs

Select the strongest feasible design before observing outcomes:
- Randomised phased rollout where ethical and operationally feasible.
- Matched control catchments, DMAs, treatment works or subcatchments.
- Difference-in-differences with pre-trend diagnostics and event-study plots.
- Synthetic control for a single treated basin/site, with donor-pool and placebo sensitivity.
- Interrupted time series with seasonality, autocorrelation and concurrent-intervention controls.
- Before/after only as descriptive evidence; never label it causal by itself.

Pre-register primary outcomes, exclusion rules, analysis window, covariates, missing-data policy, stopping rules, minimum detectable effect and multiplicity handling. Preserve negative and null findings.

## 5. Outcome lanes — never collapse to one score

### A. Physical water
- Gross and net abstraction (m³ / period).
- Consumptive use and return flow, with quality and location.
- Storage change and closure residual.
- Reclaimed-water substitution, distinguishing gross delivery from freshwater displaced.
- Leakage reduction only after pressure-normalised, boundary-reconciled M&V.

### B. Service
- Hours of supply, pressure compliance, interruptions, queue/travel time where relevant.
- Quality compliance by parameter and sample validity.
- Affordability and household burden.
- Reliability under drought, power outage and peak demand.

### C. Ecosystem
- Environmental-flow compliance by season and reach.
- Water-quality loads as well as concentrations.
- Wetland/riparian extent and condition.
- Habitat/connectivity and biological indicators.
- Floodplain function and sediment/erosion response.

### D. Energy and emissions
- kWh per m³ delivered/treated and total energy.
- Pumping and treatment energy, peak demand and recovery.
- Net emissions using declared grid factors and boundaries.
- Energy recovery must not incentivise unnecessary water movement or reduce service/ecological flows.

### E. Social and economic
- Distribution of benefits/costs by affected group and geography.
- Local employment: paid FTE-months, wage quality, duration and local procurement.
- Lifecycle cost, renewal liabilities and operating capacity.
- Land access, displacement, customary/community rights and remedy status.

## 6. Hard gates before benefit aggregation

AIOB does not use weighted compensation for hard constraints. The following block a positive overall intervention claim when material and unresolved:
- No verified authority / applicable water-use permission.
- Environmental-flow or ecological Reserve breach.
- Drinking-water or receiving-water quality failure attributable to intervention.
- Material unresolved rights-holder impact or inaccessible remedy.
- Service-floor deterioration beyond pre-registered tolerance.
- Unreconciled system boundary, material missing measurement, or unbounded uncertainty.
- Double-counted internal transfer or reused volume credited as new water.
- Unfunded lifecycle operation/maintenance obligation.

A failed gate is reported explicitly. A high economic score cannot offset it.

## 7. Comparison against industry and SOTA

AIOB is not a replacement for established tools. It is an outcome-evaluation layer above them.

| Comparator | Native strength | AIOB adds |
|---|---|---|
| EPANET / WNTR | Distribution hydraulics and operational scenarios | Observed intervention effect and system-level accounting |
| SWAT+ / HEC-HMS | Catchment process and runoff scenarios | Utility/land/ecology outcome boundary and counterfactual |
| HEC-RAS / LISFLOOD-FP | Flood hydraulics/inundation | Exposure, service interruption and ecological outcome attribution |
| MODFLOW | Groundwater flow | Surface-groundwater coupling, abstraction rights and observed recharge uncertainty |
| Utility NRW M&V | Water-loss accounting | Cross-boundary impacts, independent counterfactual and equity/service guardrails |
| OGC SensorThings / WaterML | Observation interoperability | Measurement fitness, causal estimand and evidence adjudication |

Fair comparisons require the same data, period, boundary, sensor budget, compute budget, operator intervention and uncertainty treatment. Compare like-for-like estimands; do not compare streamflow NSE with water savings or hydraulic RMSE with ecological condition.

## 8. Benchmark gates and target discipline

Targets below are *qualification design goals*, not universal claims or expected field performance.

- **Contract integrity:** 100% required provenance/units/boundary/time fields; zero unknown-to-zero coercions.
- **Conservation:** zero false passes in frozen adversarial tests; report false-reject rate on valid controls.
- **Causal integrity:** zero causal labels for before/after-only evidence; all pre-registered placebo and pre-trend tests reported.
- **Uncertainty:** calibrated interval coverage assessed by outcome and site; report sharpness as well as coverage.
- **Interoperability:** 100% preservation of identifiers, units, phenomenon/result times, CRS, method, quality flags and source lineage in round trips; any lossy field explicitly surfaced.
- **Hard gates:** zero positive claims when any mandatory gate is unresolved or failed.
- **Reproducibility:** exact input, code, model, environment and output digests; deterministic replay where the underlying method permits it.
- **Field transfer:** leave-one-site/season-out evaluation; no national generalisation from one pilot.

Use confidence intervals, proper scoring rules, reliability diagrams, event-based metrics and hydrological signatures as appropriate. Do not choose thresholds after seeing test results.

## 9. First South African application: Jukskei

Jukskei is a *candidate* E0/E1 application until the underlying SUNCASA polygons, station data, calibration records, sewer/stormwater observations and authority evidence are acquired.

Proposed primary estimands should be selected only after a data audit:
- change in dry-weather sewage-derived pollutant load at fixed reaches;
- change in event-based flood depth-duration at exposed receptors;
- change in dry-season flow / environmental-flow compliance;
- change in verified riparian/wetland condition;
- change in service interruptions or exposure for affected communities;
- paid local employment and lifecycle maintenance performance.

Do not infer river water quality from restoration hectares or tree counts. Do not infer flood reduction from channel appearance. Do not infer water savings from treatment capacity.

## 10. Reproduction

The accompanying JSON Schema and synthetic fixture define the minimum intervention-claim record. The fixture is synthetic and intentionally has no positive causal effect claim. The validator checks contract shape and blocks incomplete/unsafe claims; it is not a statistical causal-inference engine.

## 11. Graduation criteria

AIOB may graduate from proposal to pilot only when:
1. Data custodian and permitted use are documented.
2. Boundary and primary estimand are independently reviewed.
3. Measurement uncertainty and missingness are quantified.
4. Counterfactual design and analysis are pre-registered.
5. Legal, ecological, service and rights gates are assigned to competent reviewers.
6. Field safety, consent and community remedy pathways exist.
7. A third party can reproduce the analysis from immutable evidence snapshots.
