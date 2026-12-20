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

## 10. Censoring-aware load estimation: a required SOTA comparison

Caravan-Qual's public preprocessing implementation preserves a limit_flag/flag field, detection limits and an imputation_method, and can fill below-detection values using ROS or an LOD/2 substitution/fallback. These are useful harmonization outputs, but a processed point value is not an uncensored measurement. A global ingestion pipeline must retain the raw observation, processed value, censoring flag, detection limit, imputation method, original unit and source payload separately.

This distinction is not merely bookkeeping. The Australian and New Zealand water-quality monitoring guidance warns that replacing a substantial number of below-detection observations by constants can underestimate variance and bias ordinary analyses; surrogate replacement is limited to exploratory use, not inferential confidence intervals or hypothesis tests. It says censored flags must be retained and tracked: https://www.waterquality.gov.au/anz-guidelines/monitoring/data-analysis/data-preparation

### Comparator stack

For censored concentration distributions and water-quality summaries, compare:
- ROS / robust ROS with multiple detection limits and diagnostics;
- parametric maximum-likelihood models under declared distributional assumptions;
- nonparametric Kaplan-Meier where its censoring assumptions and endpoint are appropriate;
- sensitivity bounds from lower/upper censoring limits and simple substitution baselines.

For river contaminant loads, include the more directly relevant comparator:
- Cohn adjusted maximum likelihood estimator (AMLE) for Type I censored water-quality data. The published method specifically targets contaminant loads in rivers, applies adjusted maximum likelihood to censoring, and develops a framework to track uncertainty components: https://doi.org/10.1029/2004WR003833

Do not treat ROS summary-statistic estimation, ROS point imputation, censored regression and AMLE load estimation as interchangeable algorithms. They estimate different quantities under different assumptions. Each baseline must receive the same sample schedule, flow information, detection-limit metadata and calibration information.

### Censoring challenge matrix

The next empirical/synthetic extension should vary:
- censoring fractions from 0% through 10%, 25%, 50%, 70% and 80%;
- one fixed versus multiple time-varying laboratory detection limits;
- left-censoring with flagged outliers, nondetect clusters and seasonal changes in analytical method;
- concentration-discharge dependence and changing flow regimes;
- missed high-flow events and short concentration pulses;
- raw detected observations versus ROS-imputed and LOD/2-substituted point values.

Score bias in mean concentration and transported load separately; prediction-interval coverage and width; sensitivity to the censoring fraction and detection-limit changes; method failure rate; and whether the method correctly propagates imputation or model uncertainty. Do not award a statistical method an artificial advantage by allowing it to see future samples or more laboratory results than other methods.

### WRTDS development frontier

A 2026 review of fifteen years of WRTDS development identifies incorporation of censored observations, antecedent discharge, hysteresis, nonstationary flow normalization, multiconstituent modelling and more complete uncertainty quantification as continuing methodological issues. These become explicit RPFB extension axes rather than optional future notes: https://doi.org/10.1021/acs.est.5c12895

The improvement target is not to discard LOADEST, WRTDS or AMLE. It is to build an auditable comparison harness and then improve specific weaknesses—censoring, event pulses, changing rating controls, antecedent hydrology and spatial transfer—under matched information budgets.

## 11. Executable censored-load benchmark subtask

The new CPFB subtask adds five synthetic censoring regimes—uncensored control, low fixed limit, moderate multiple limits, high censoring and no detected results—and five comparisons: zero substitution, LOD/2, LOD, ROS-style imputation with the upstream fallback condition, and a censored-lognormal likelihood fit using an EM algorithm. It evaluates the methods on the same sample and flow budget (25 scenario-method comparisons). It also reports deterministic censoring-identification bounds: the lower mass bound assigns zero to left-censored values, and the upper bound assigns each censored value its detection limit. These are bounds implied by censoring, not 95% confidence or prediction intervals.

The likelihood comparator estimates a marginal lognormal concentration distribution and uses conditional expectations below each detection limit. It does **not** yet model temporal dependence, concentration-discharge relationships, seasonal covariates or rating uncertainty, and it is not Cohn's river-load AMLE. Cohn AMLE remains a required specialized load-estimation comparator in the research plan. The ROS implementation is a transparent ROS-style comparator with the Caravan-Qual minimum-detect and detect-fraction fallback; it is not claimed to be a byte-for-byte reproduction of the entire upstream data-processing pipeline.

A key fail-closed condition is implemented: when every sample is censored and there are fewer than two detected values, the likelihood method abstains instead of manufacturing a distribution. The substitution baselines still return point values but are accompanied by deterministic lower/upper censoring bounds. These tests validate method behaviour on known synthetic truth only; they do not establish best performance or empirical field validity.

## 12. Provider-specific data contracts for flux work

The global provider adapter work defines how source observations should enter the flux benchmark without losing observation support or censoring semantics:

- **EPA WQP/WQX result records** are sample/activity-level results. Keep ActivityIdentifier and ResultIdentifier; preserve ResultMeasureValue with its result unit; preserve ResultDetectionConditionText; and retain every linked detection/quantitation limit type, value, unit and comment through ResultIdentifier. A blank numeric result plus a detection condition is censored evidence, not zero. Do not flatten multiple limits to one scalar without a preregistered rule. Provider/API profile version matters.
- **EEA Waterbase WISE SoE DisaggregatedData** is sample-level and can support time-stamped concentration analyses where sampling and flow temporal support are sufficiently aligned. Below-LOQ samples use a distinct Boolean flag and LOQ; retain the observation value as empty when censored, and do not substitute at ingestion.
- **EEA annual AggregatedData and AggregatedDataByWaterBody** are annual statistics, not individual samples. Their mean/median/minimum/maximum and each endpoint's below-LOQ flag must remain separate; the annual mean can incorporate half-LOQ replacement under the EEA aggregation methodology. Annual site/water-body means cannot be distributed across hours or days to fabricate a time series and must not be fed to the event-load integration benchmark as if they were sample measurements.
- **Caravan-Qual sample CSV versus daily Zarr** are also distinct representations. The sample-level CSV retains raw and processed values, per-sample flags, detection limits and imputation method. The Zarr daily product is a lossy aggregation and cannot recover per-sample raw_obs or censor states. Prefer sample-level data for censored inferential comparisons where permissioned and available.

Before a record enters RPFB, the adapter must emit its evidence class, temporal support, aggregation state, source profile/version, original unit, detection-limit semantics, censoring state and full provenance. Then the benchmark checks whether the data are admissible for sample-level, daily, seasonal or annual flux endpoints. A syntactically valid record can still be inadmissible for event-load inference.

Relevant source specifications: WQP user guide https://www.waterqualitydata.us/portal_userguide/ ; EEA DisaggregatedData https://dd.eionet.europa.eu/datasets/latest/WISE-SoE_WaterQualityICM/tables/DisaggregatedData ; EEA annual site aggregates https://dd.eionet.europa.eu/datasets/latest/WISE-SoE_WaterQualityICM/tables/AggregatedData ; EEA annual water-body aggregates https://dd.eionet.europa.eu/datasets/latest/WISE-SoE_WaterQualityICM/tables/AggregatedDataByWaterBody .

