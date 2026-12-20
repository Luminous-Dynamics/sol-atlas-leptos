# Global River Pollutant Flux Benchmark Extension v0.1

**Status:** global evaluation design. This extension defines how RPFB can be evaluated across basins and source systems. It is not a global empirical benchmark and does not add field measurements.

## 1. Why a global extension is necessary

The pollutant mass equation is universal, but the observation process is not. Concentration sampling, discharge measurement, laboratory methods, censoring, storm dynamics, river morphology, station networks and data rights vary widely. A single pooled load-error score would hide the places and events where the estimator fails.

The benchmark should therefore have a common mathematical core and regime-specific observation and decision profiles.

## 2. Global empirical resources

### Caravan-Qual (2026)

Caravan-Qual is an important starting point for cross-region water-quality research. Its 2026 data descriptor reports approximately 96 million observations covering 100 constituents, over 150,000 water-quality monitoring sites, and linked streamflow records from more than 26,000 gauges, with meteorological forcing and catchment/river attributes. The full paper reports source datasets from global, regional and national programmes and provides a reproducible open-source extension pipeline.

It is not a globally complete pollutant-flux truth dataset. Its authors identify severe underrepresentation in Sub-Saharan Africa and MENA, spatial and temporal sampling bias, dependence on source-agency methods, and uncertainties from reporting, censoring and source products. The dataset is suitable for large-sample model development, cross-region discovery and candidate evaluation; its source and linkage limitations must travel with every derived result.

Data descriptor: https://doi.org/10.1038/s41597-026-07352-7
Dataset landing page: https://doi.org/10.24416/UU01-39ZXC4
Lite dataset: https://doi.org/10.5281/zenodo.17787065
Code: https://github.com/SustainableWaterSystems/Caravan-Qual

### Caravan, GRDC and GSIM

Caravan supplies a standardized large-sample hydrology foundation across multiple regional CAMELS datasets. GRDC and GSIM can help discover candidate gauge records and evaluate coverage. None should be treated as a complete open global archive of rating conversions, discharge gaugings, water-quality observations and rating uncertainty. Check station-level access, license, temporal resolution and source provenance before inclusion.

Caravan description: https://doi.org/10.1038/s41597-023-01975-w
GRDC: https://www.bafg.de/GRDC

### WMO WHOS and OGC WaterML

WHOS/WIS 2.0 provides a multi-scale interoperability framework to discover and exchange heterogeneous hydrological data. OGC WaterML 2.0 Part 2 provides an exchange model for rating conversions, gaugings and cross-sections. These are enabling infrastructure, not empirical validation datasets or proof that provider records are accurate.

WHOS: https://wmo.int/activities/wmo-hydrological-observing-system-whos
WaterML 2 Part 2: https://docs.ogc.org/is/15-018r2/15-018r2.html

## 3. Global pollutant-flux evidence chain

Each site/analyte/period record should contain:

1. **Identity and spatial linkage:** provider/site IDs, linked gauge ID, river network/reach ID, catchment, coordinates, horizontal CRS, match method, distance along network where known, and linkage confidence.
2. **Temporal support:** sample phenomenon time, laboratory result time, sample duration, discharge interval, timezone/offset, and temporal alignment method.
3. **Constituent semantics:** canonical analyte code, source analyte label, fraction (dissolved/total/particulate), method, matrix, raw unit, normalized unit, detection limit, censoring flag and QA/QC.
4. **Flow evidence:** observed or derived discharge, rating version and validity period where applicable, vertical datum, method, uncertainty, missingness and flow quality flags.
5. **Mass calculation:** integration rule, interpolation model, event boundaries, data gap handling, unit conversions and uncertainty propagation.
6. **Provenance and rights:** source license/access class, raw payload checksum, source version, retrieval time and full transformation lineage.
7. **Evidence class:** direct observation, rating-derived flow, modelled estimate, synthetic fixture or unknown. These classes must not be collapsed.

A concentration station linked to a gauge by nearest coordinates is not automatically co-located hydraulically. The linkage must record whether it is at the same station, same reach, upstream/downstream reach connection or only a spatial candidate. Never present a candidate link as a verified mass-flux boundary.

## 4. Regime and observation strata

The empirical benchmark must include, where data and permissions permit:

- humid perennial and tropical rivers;
- monsoonal and flashy storm systems;
- arid and ephemeral channels with long zero-flow periods;
- snowmelt and ice-affected rivers;
- glacial and braided multi-thread rivers;
- urban regulated and wastewater-influenced rivers;
- low-gradient floodplain and backwater systems;
- tidal/estuarine reaches with flow reversals;
- groundwater-dominated and spring-fed systems.

Stratify further by constituent behaviour (conservative, reactive, sediment-associated, microbial), sampling method, laboratory method, detection-limit frequency, sampling cadence, discharge measurement family, event type, season, land use and station density.

## 5. Global benchmark design

Use a multi-level holdout protocol:

- chronological holdout within each station;
- whole storm/event holdout;
- leave-one-station-out;
- leave-one-basin-out;
- leave-one-region-out;
- where feasible, leave-one-provider or measurement-family-out.

Avoid random point splits that leak adjacent hydrograph samples or repeated samples from the same event. Freeze station linkages and dataset versions. Keep training, calibration and evaluation periods separate.

Publish:
- per-constituent and per-site load bias;
- median, p95 and worst-event absolute relative load error;
- event-load and annual-load error separately;
- signed bias and mass-balance closure residual with uncertainty;
- 95% interval coverage plus interval width or proper score;
- event peak load magnitude and timing error;
- sample-budget and laboratory-cost efficiency;
- missingness, censoring, detection-limit frequency and station coverage;
- macro-average and worst-group performance by region, regime and constituent.

The same-information-budget rule is mandatory. Compare methods with the same available flow record, concentration samples, event windows and prior information. A continuous sensor or dense laboratory dataset cannot be compared to a sparse schedule without recording and pricing the information advantage.

## 6. SOTA comparator stack

Compare against the strongest methods that are valid for the available data and assumptions:

- USGS LOADEST regression-based load estimation with diagnostics and uncertainty.
- EGRET/WRTDS and WRTDS-Kalman for time/discharge/season concentration and flux modelling.
- Flow-weighted and time-weighted interpolation baselines.
- Event-triggered, flow-stratified and fixed-interval sampling strategies.
- Optimized sparse-sensing methods using comparable sample and location budgets.
- Mechanistic transport or catchment models where their parameters and boundary conditions are independently supported.

A method should not be penalized for abstaining outside its validated domain. Conversely, a method that returns values everywhere must not be rewarded for unsupported extrapolation.

## 7. Research targets

Targets must be preregistered by constituent, application and consequence. Initial research objectives:

- stable conditions: median absolute relative load error <=10% and p95 <=25% on independent reference periods;
- event loads: separate event class and flow regime; no event class hidden in annual averages;
- uncertainty: nominal 95% interval coverage between 90% and 98%, reported with interval sharpness/proper score;
- sampling efficiency: reduce laboratory and telemetry budget by at least 20% at matched load uncertainty, or improve p95 load error by at least 10% at equal cost;
- regional transfer: demonstrate leave-one-basin/region-out skill; report the worst group and allow abstention where no transferable model is qualified;
- no silent conversion of censored values, missing concentrations or missing discharge to zero.

These are proposed research targets, not regulatory tolerances or current performance claims. They must be adjusted to each constituent's analytical uncertainty and the decision being supported.

## 8. Paradigm shifts

1. **Flux-first monitoring:** allocate sampling effort to uncertainty in transported mass, not concentration alone.
2. **Event-aware active sensing:** use hydrology to identify likely transport windows, but retain randomized sentinels because source pulses may be invisible to flow.
3. **Uncertainty-aware network accounting:** combine upstream/downstream loads, tributaries, abstractions, returns and storage only with uncertainty-aware closure residuals.
4. **Federated evaluation:** permit restricted agency data to remain local while publishing signed benchmark manifests and approved aggregate metrics.
5. **Regime-specific abstention:** prefer transparent limitations over confident cross-region predictions that hide different chemistry, hydrology or sampling practices.
6. **Source-attribution separation:** observed load is not source attribution; attribution requires independent source, transport and counterfactual evidence.
7. **Equity-aware measurement design:** rank new stations and samples by decision value, uncertainty reduction, safety, cost and underrepresented-region coverage—not only convenience or existing data density.

## 9. Claim boundary

This document is a global research protocol. Caravan-Qual and other archives are candidate inputs with their own limitations and access conditions. No global empirical load benchmark, global source attribution, field validation, health-risk conclusion or superiority over LOADEST/WRTDS is claimed.
