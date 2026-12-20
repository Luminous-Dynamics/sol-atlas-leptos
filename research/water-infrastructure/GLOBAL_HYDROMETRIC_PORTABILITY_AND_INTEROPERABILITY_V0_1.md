# Global Hydrometric Portability and Interoperability Programme v0.1

**Status:** design and synthetic coverage profile. This defines a global method and recruitment standard for a future empirical benchmark. It does not claim a globally representative station dataset has already been assembled.

## Executive decision

Make the Jukskei/AquaFabric work the first regional deployment of a global hydrometric evidence core. Do not globalize it by copying the Jukskei registry or forcing one station schema, rating curve, or threshold onto every basin.

The architecture has four layers:

1. Universal evidence core: station identity, observation semantics, units, time, datums/CRS, methods, rating/gauging history, uncertainty, source rights, quality flags and complete lineage.
2. Provider adapters: WHOS/WIS 2.0, WaterML 2.0, SensorThings, national APIs, files and community/field observations. Preserve source payloads; every mapping is explicit and reversible where possible.
3. Regime profiles: local controls and tests for arid ephemeral, monsoonal flashy, tropical perennial, snow/ice, glacial braided, tidal/backwater, urban regulated, low-gradient floodplain and groundwater-dominated systems.
4. Decision contracts: separate qualification requirements for flood warning, drought/baseflow, abstraction accounting, pollutant load, ecosystem assessment and research.

A value can be well-formed and still be wrong. A standard can be interoperable and still carry bad measurements. A rating can be accurate on average and fail at the flood peak. The benchmark must test all three separately.

## 1. Global landscape

### WMO WHOS and WIS 2.0

WHOS is a multi-scale interoperability and brokering framework connecting heterogeneous national/regional providers and users through standardized web services. It supports discovery, access and real-time exchange through WIS 2.0. It is not a guarantee that every national station, rating history or raw gauging is openly downloadable. Build adapters that complement WHOS rather than a competing global broker.

### OGC WaterML 2.0 Part 2

WaterML 2.0 Part 2 is the relevant international information model for rating conversions, gauging observations and cross-sections. It supports a vertical datum for stage conversions and time periods for rating applicability. Its rationale is directly aligned with this programme: ratings change, validity is time-limited, uncertainty depends on gauging fit and range representation, and sharing rating/gauging history enables independent uncertainty assessment. Its published rating exchange model is point-table oriented; it does not fully prescribe every operational processing workflow.

### Caravan and Caravan-Qual

Caravan was designed to harmonize large-sample hydrology datasets; its 2023 description covered streamflow, meteorological forcing and catchment attributes for 6,830 catchments. Caravan-Qual, published 2 May 2026, advances water-quality research by combining approximately 96 million observations for 100 constituents, over 150,000 water-quality monitoring sites and linked streamflow observations from more than 26,000 gauges, plus meteorology and catchment/river attributes.

Caravan-Qual is a strong candidate for global water-quality model evaluation and for discovering co-located concentration/flow candidates. It is not a complete global collection of stage-discharge rating conversions, gauging measurements, vertical-datum histories, rating shifts or discharge-measurement uncertainty. Its paper also warns that Sub-Saharan Africa and MENA remain underrepresented, and that spatial/temporal sampling biases may skew global conclusions. Large record counts do not prove global representativeness.

### GRDC and GSIM

Use global flow archives and streamflow indices for station discovery and coverage diagnostics, subject to actual data access and redistribution terms. Do not assume every station provides open daily records, rating tables, gaugings or compatible station metadata. Dataset availability is not equivalent to reusable evidence.

### WMO First-mile Data Exchange

As of 20 December 2026, the WMO First-mile Data Exchange text is a draft dated 22 October 2026. WMO Members agreed in November 2026 to a six-month consultation; compatible equipment was expected to reach the market in 2027. Track and participate in the process, but do not make this draft a mandatory dependency or describe it as an approved standard.

## 2. Universal evidence contract

Every adapter should map source data into these concepts while retaining the original record and provider vocabulary:

| Concept | Minimum required information | Failure prevented |
|---|---|---|
| Station identity | Provider namespace + stable local ID; optional WIGOS ID; station/reach identity distinct | Duplicate stations; broken identity across agencies |
| Space | Coordinates, geometry, horizontal CRS, location method/uncertainty | False spatial joins and catchment misassignment |
| Vertical reference | Explicit vertical datum, gauge-zero/reference, transformation and version | Datum errors masquerading as hydrology |
| Time | Phenomenon time, result time, timezone/offset, sample/averaging interval | Misaligned stage, discharge, chemistry and events |
| Quantity | Original property, raw unit, normalized unit, conversion and uncertainty | Silent unit or analyte substitution |
| Observation method | Instrument, method, operator/agency, QA/QC and calibration metadata | Treating incomparable methods as identical |
| Gauging | Simultaneous input/output measurement, measurement section, method, uncertainty | Unverifiable rating calibration |
| Rating | Immutable version, equation/table, validity interval, control, stage range, datum, uncertainty, supersession | Applying a stale rating to current stage |
| Operations | Gate/pump/reservoir/abstraction/return flow and known channel-control state | Misdiagnosing operations as rating drift |
| Quality | Provider flags, validation flags, censored/detection-limit state, missingness reason | Unknown-to-zero or censored-to-zero conversions |
| Provenance | Source URI, license/access class, retrieval time, payload hash, parser/transform version | Irreproducible downstream claims |
| Evidence class | Observed, derived, modelled, synthetic or unknown; never collapsed | Model output or synthetic data passing as field observation |

Preserve source values and normalized values with conversion metadata. Do not force a common datum where no defensible transformation exists. Missing datum or unknown rating interval blocks derivation.

## 3. Global regime coverage profile

The synthetic matrix in the new fixture defines ten challenge profiles spanning climate, morphology, anthropogenic control and measurement mode. It is a coverage design, not a claim that all ten regimes are represented in a field dataset.

- Ephemeral/arid: distinguish observed zero flow from no observation; test transmission loss and flash-flood event capture.
- Monsoonal/flashy: evaluate whole events, peak magnitude/timing and post-flood rating shifts.
- Snow/ice: block open-water ratings during ice-affected conditions absent separate qualification.
- Glacial/braided: assess multiple active threads and cross-section migration; one transect may not represent total flow.
- Tidal/backwater: test flow reversal, boundary conditions and hysteresis; stage-only ratings may be structurally inadequate.
- Urban/regulated: preserve gate, pump, abstraction, return-flow and storm-drain state.
- Low-gradient floodplain: account for storage and downstream backwater.
- Karst/spring-fed: distinguish groundwater exchange and abstraction from rainfall-driven runoff.
- Tropical perennial: test seasonally shifting controls, vegetation and sediment.
- Braided monsoonal: ensure reach aggregation includes all active threads.

## 4. Benchmark design: score tails and gaps

A global average is not a global guarantee. Publish per-station, per-basin, per-regime, per-climate and per-instrument results; macro-average and worst-group performance; geographical/temporal coverage, missingness and access restrictions; high-flow, low-flow, event, stable-flow and transition-period results; uncertainty coverage and interval width/proper score; shift-detection delay and false alarms; datum/unit/extrapolation abstention; conservation residual with propagated uncertainty; concentration, load and event-load bias separately.

Leakage controls are mandatory: chronological holdouts, whole-event holdouts, leave-one-station-out, leave-one-basin-out and leave-one-region-out. Never split adjacent samples from the same hydrograph randomly across train and test. Freeze station identities, rating versions, datum histories and source dataset versions. Do not use future/downstream observations to score historical forecasts.

## 5. Qualification gates and proposed targets

These are research targets, not regulatory thresholds or universal hydrometric standards. Limits depend on station class, use-case risk and reference-measurement uncertainty.

| Gate | Initial target | Interpretation |
|---|---:|---|
| Identity, unit, datum and timestamp conformance | 100% hard validation | Invalid provenance cannot enter derivation |
| Unsupported datum, out-of-domain or unsupported regime | 100% abstention absent qualified correction/model | No silent extrapolation |
| Stable in-domain discharge | Median absolute relative error ≤5%; p95 ≤10% | Research target on independent gaugings, not a guarantee |
| 95% prediction intervals | 90–98% empirical coverage plus width/CRPS/WIS | Avoid overconfident and vacuously wide intervals |
| Persistent control shift | Detect within two full validation windows; ≤5% false alarms per stable series | Tune windows to sampling cadence and decision risk |
| Event peak | Report magnitude and timing separately | Flood performance depends on peak fidelity |
| Regime transfer | Leave-one-region-out and worst-group score reported | Unsupported transfer must abstain |
| Water-quality load | Bias and interval coverage by constituent/event | Separate flow and concentration uncertainty |
| Global representativeness | At least five continents, six continent recruitment targets, five climate families, eight hydrologic regimes and three measurement families | Until met, call it a multi-region pilot, not a global benchmark |

Do not claim superiority based on synthetic data. A defensible claim requires same-station/same-period baselines, equivalent reference gaugings, frozen splits, independent review and no material degradation in the worst regime. A proposed go/no-go rule is a ≥10% reduction in p95 error or uncertainty score versus a strong local baseline, with calibrated intervals and no more than a pre-registered 5 percentage-point degradation in any adequately sampled risk stratum. Publish subgroup results, not only the aggregate.

## 6. Paradigm shifts worth pursuing

1. Evidence-centric benchmark, not a model leaderboard: score whether a derived flow/load claim can be reconstructed from raw observations, rating period, datum, uncertainty, provider rights and transformations.
2. Federated-by-default evaluation: let agencies/local researchers keep restricted raw data in-jurisdiction. Share signed manifests, schemas, model containers, benchmark splits and permitted aggregate metrics.
3. Uncertainty as a first-class output: a prediction without calibrated uncertainty and applicability is not a qualified hydrometric estimate.
4. Regime-conditioned models with abstention: prefer a model that recognizes it is outside its hydraulic regime over a universal learner that confidently extrapolates.
5. Active measurement design: rank the next field gauging by expected information gain/value of information, instrument access, cost, safety and underrepresented flow strata.
6. Network conservation with uncertainty: reconcile tributaries, abstractions, returns and storage only within propagated uncertainty.
7. Joint quantity-quality event evidence: couple flow and chemistry at defensible spatial/temporal support, preserve detection limits and censoring, and target event sampling where load uncertainty is greatest.

## 7. Work programme

- P0 Contract: source-preserving schema, units/datum/time semantics and adapter conformance tests.
- P1 Multi-regime synthetic: challenge event, control, tide/ice and multi-channel failure modes.
- P2 Empirical pilot: permissioned rating/gauging packages from at least three distinct hydroclimatic regions and three instrument families; include one underrepresented region in the first empirical round.
- P3 Cross-region benchmark: frozen leave-one-basin/region-out evaluation against agency-approved ratings, index-velocity methods and hydraulic models where applicable.
- P4 Federated benchmark: local execution and signed metric receipts where raw station data cannot leave the provider.
- P5 Global programme: only after coverage gates and independent review; publish data cards, limitations, benchmark manifests and versioned receipts.

## 8. Claim boundary

This contribution supplies a synthetic method benchmark and a synthetic global regime design matrix. It does not contain a globally representative station sample, field-validated discharge, OGC/WHOS certification, operational forecast service or independently verified SOTA superiority.

## 9. Global adapter conformance (machine-checkable)

The adapter manifest at schemas/examples/hydrometric-adapter-manifest-synthetic-v0.1.json turns the universal contract into testable adapter obligations. It includes illustrative mappings for WaterML 2 Part 2, SensorThings, WHOS/WIS 2.0 discovery, Caravan-Qual, and a generic national-service file template. These are design examples, not connected or certified integrations.

Every adapter must preserve immutable raw payloads and unknown fields; retain source URI/dataset, provider, source version, retrieval time, SHA-256, access/license class and adapter version; preserve original and normalized units; explicitly represent datum or block derivation; and retain uncertainty, rating validity, quality flags and censoring. Lossy transformations require an explicit reason; station identity, rating version and vertical datum may never be silently lossy. Missing observations remain missing; no zero imputation is accepted by this contract.

## 10. Composition with the wider water programme

The global evidence core is intended to connect distinct benchmark families without collapsing their claims:

- [AquaFabric Africa source and evidence programme, PR #1049](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1049): regional source registry, water-observation profile and One Health evidence contract.
- [Cross-scale conservation benchmark, PR #1048](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1048): conservation and composition checks across spatial scales.
- [Intervention outcome and counterfactual benchmark, PR #1050](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1050): outcome attribution, counterfactual design and non-compensable guardrails.
- [River pollutant flux benchmark, PR #1051](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1051): sparse concentration sampling, flow-aware scheduling, sentinel sampling and load estimation. Its [global extension protocol](https://github.com/Luminous-Dynamics/sol-atlas-leptos/blob/research/river-pollutant-flux-benchmark-v0-1/research/water-infrastructure/GLOBAL_POLLUTANT_FLUX_BENCHMARK_EXTENSION_V0_1.md) defines global data and holdout requirements.
- This HRQB/global portability branch: rating qualification, source-adapter invariants and global regime coverage.

The composition rule is strict: source discovery does not establish measurement validity; water observation validation does not establish discharge; discharge qualification does not establish pollutant load; load does not establish source attribution; and an intervention outcome does not establish causality without a defensible counterfactual. Each edge requires its own evidence and uncertainty.

## 11. Caravan-Qual censoring and preprocessing semantics

Inspection of the public Caravan-Qual CSV preprocessing implementation shows that source censoring flags and processed values must not be collapsed. The code reads `raw_obs`, `detection_limit` and `limit_flag`; the working `obs` field is processed; and the flag is renamed to `flag`. Left-censored records are represented by `<`, while outlier-flagged records use `*`. Where censoring is processed, the implementation attempts regression on order statistics (ROS) if there are at least five detected values and the detected fraction is at least 0.5; otherwise it uses detection-limit/2 substitution, and it can fall back to LOD/2 when ROS fails. The resulting `imputation_method` distinguishes `ROS` from `LOD/2`.

Therefore, a harmonised `obs` value must not be silently re-labelled as an original detected laboratory result. Keep `raw_obs`, processed `obs`, source/processed flags, detection limit, original unit and imputation method as separate fields. For censored records with no raw detected value, keep raw observation null; for outliers, preserve the flag and source value rather than silently deleting the row. The synthetic contract fixture has four explicit states: detected, left-censored/ROS, left-censored/LOD/2 and outlier-flagged. These are software examples, not actual Caravan-Qual records.

Implementation reference: https://github.com/SustainableWaterSystems/Caravan-Qual/blob/main/code/Caravan-Qual/create_Caravan-Qual_csvs.py
Variable dictionary: https://github.com/SustainableWaterSystems/Caravan-Qual/blob/main/Caravan-Qual_zarr_variables.csv

This is a general principle for every global water-quality adapter: carry censoring and transformation provenance through the load estimator. The final mass estimate must identify whether it consumed raw detected results, censored likelihoods, imputed point values or a different qualified estimator; those are not equivalent evidence classes.

## 12. Caravan-Qual sample-level CSV and daily Zarr are distinct adapters

The public Caravan-Qual Zarr builder is not a lossless re-encoding of the sample-level CSV representation. The current builder creates daily values by averaging all non-missing obs values within a WQMS/date group; it aggregates flags using priority `*` then `<` then blank; selects the first non-empty imputation method; and averages non-missing detection limits. It then maps the flag and method to an integer status: 0 observed, 1 LOD/2, 2 ROS, 3 outlier, 255 missing. The Zarr product stores the daily constituent value, combined status and detection limit; it does not store raw_obs or individual lab sample rows.

A consequential detail: the daily obs mean is computed from all non-missing obs values before the flag priority is applied. Thus, a daily record can carry the outlier flag while its numeric daily mean still includes the outlier-flagged value. Similarly, a daily flag and first-non-empty method are summaries of a group, not a complete statement of each sample contributing to the mean.

Therefore:
- Treat the CSV and Zarr products as separate adapter/representation types.
- Prefer the sample-level representation for censoring-aware inference when legally and technically available.
- If only the daily Zarr representation is available, label it as a lossy daily aggregate; preserve its combined status code and detection-limit aggregate; do not infer per-sample flags, raw values or exact individual imputation methods.
- Do not use the Zarr aggregate as a raw laboratory evidence archive or perform unverified original-unit conversion where original source units are not represented.
- Record the aggregation rule, source code version, dataset release and checksum.

The adapter manifest now makes these properties machine-checkable. It explicitly asserts daily averaging, flag priority, first-non-empty method selection, mean detection-limit aggregation, absence of raw sample rows, and inclusion of outlier-flagged values in the daily mean. Mutation tests fail if the representation is relabelled as lossless or if these limitations are removed.

Implementation reference: https://github.com/SustainableWaterSystems/Caravan-Qual/blob/main/code/Caravan-Qual/create_Caravan-Qual_zarr.py
CSV preprocessing reference: https://github.com/SustainableWaterSystems/Caravan-Qual/blob/main/code/Caravan-Qual/create_Caravan-Qual_csvs.py

## 13. USGS, EPA WQX and EEA Waterbase: provider-specific adapters

The global adapter catalogue now includes concrete North American and European source products in addition to the international exchange standards. These are mapping contracts and source reviews, not live integrations or certifications.

### United States Geological Survey (USGS) Water Data API v1

USGS is migrating from the legacy Water Services/NWIS web-service family to the modern Water Data APIs. The v1 OGC API uses endpoints under `https://api.waterdata.usgs.gov/ogcapi/v1/`. The legacy Water Services endpoints are scheduled to be taken offline on **22 February 2027**. New integrations must use the modern versioned API, preserve exact request URLs/response metadata, and must not silently fall back to legacy services.

The manifest has two separate adapters:

- **Continuous**: automated sensor observations with sub-hourly/high-frequency time-series support. Preserve `monitoring_location_id`, `time_series_id`, `parameter_code`, `statistic_id`, `time`, `value`, `unit_of_measure`, `approval_status` and `qualifier`. Link `time_series_id` to time-series metadata and `statistic_id` to the statistic-code vocabulary. The documented API limits continuous collection requests to three years; partition/paginate long periods and retain every page/request receipt.
- **Daily**: statistic-coded daily values are a different temporal product. Preserve `statistic_id` as a separate dimension from `parameter_code`. Daily values cannot reconstruct within-day peaks, variation or concentration-flow covariance; the adapter marks the daily representation as lossy and does not treat it as a continuous observation.

References: USGS Water Data API v1 documentation: https://api.waterdata.usgs.gov/ogcapi/v1/ ; USGS transition/migration guidance: https://waterdata.usgs.gov/blog/modernizing-water-data/ ; Water Data API collections: https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous and https://api.waterdata.usgs.gov/ogcapi/v1/collections/daily .

### EPA Water Quality Portal / Water Quality Exchange (WQP/WQX)

The Water Quality Portal exposes result records from WQX and partner systems. A result's detection condition and detection/quantitation limit are part of the individual result evidence, not station-level metadata. The adapter retains:
- `ResultIdentifier` and `ActivityIdentifier` to preserve result and sampling-activity identity;
- `ResultMeasureValue` and its unit;
- `ResultDetectionConditionText`;
- `DetectionQuantitationLimitTypeName`;
- detection/quantitation limit value and unit;
- analytical method, sample fraction, result-value type, qualifier and result status.

A blank numeric result paired with a valid detection condition remains censored/qualified evidence; it is never imputed to zero by the provider adapter. Detection/quantitation limits can be one-to-many for a result, so the manifest now has a separate linked DQ-limit adapter using `ResultIdentifier`. Do not flatten multiple limit types to one scalar without a pre-registered selection policy. Preserve the specific WQX profile/version: legacy WQX 2.2 and beta WQX 3.0 do not have identical USGS/NWIS coverage.

References: Water Quality Portal: https://www.waterqualitydata.us/ ; WQP user guide: https://www.waterqualitydata.us/portal_userguide/ ; EPA WQX documentation: https://www.epa.gov/waterdata/water-quality-data-wqx .

### European Environment Agency (EEA) Waterbase — WISE SoE Water Quality ICM

The 2026 Waterbase release separates individual sample records from annual site and annual water-body aggregates. Those are different evidence types and must remain different adapters.

**DisaggregatedData (sample level)** retains composite monitoring-site ID and scheme, water-body category, determinand code, matrix, result unit, sampling date, sample ID, observed result, below-LOQ flag, procedure LOQ, sample depth and sediment/biota-specific fields where applicable. If a result is below LOQ, the source representation uses an empty observed value with `resultQualityObservedValueBelowLOQ=true` and the relevant LOQ. The ingestion layer does not replace it with LOQ/2.

**AggregatedData (annual site level)** retains separate annual minimum, mean, maximum and median, separate below-LOQ flags for each statistic, sample count, below-LOQ sample count, LOQ, analytical method and sample standard deviation. The annual mean calculation applies EEA's specified half-LOQ replacement for below-LOQ sample values; the aggregate mean has its own below-LOQ flag. The sample standard deviation is a dispersion statistic, not uncertainty of an individual measurement.

**AggregatedDataByWaterBody (annual water-body level)** is not a monitoring-site record. It uses the composite water-body ID and scheme, distinct from the water-body category code. EEA's mean and median follow a two-stage procedure: annual site means/medians are computed first, then site-level summaries are combined so sites with more samples do not dominate by sample count. Minimum/maximum are calculated across sample values over sites. The water-body table also reports site counts in quality classes. The accepted reporting scope is narrower than general surface-water sample data; check determinand and groundwater-body reporting restrictions before use.

The source schema's separate statistics and flags must not be collapsed: one annual mean below LOQ does not imply the annual minimum, maximum or median are below LOQ. Annual aggregates cannot reconstruct the underlying individual sample distribution and are marked lossy.

References: EEA Waterbase WISE-SoE Water Quality ICM — DisaggregatedData: https://dd.eionet.europa.eu/datasets/latest/WISE-SoE_WaterQualityICM/tables/DisaggregatedData ; AggregatedData: https://dd.eionet.europa.eu/datasets/latest/WISE-SoE_WaterQualityICM/tables/AggregatedData ; AggregatedDataByWaterBody: https://dd.eionet.europa.eu/datasets/latest/WISE-SoE_WaterQualityICM/tables/AggregatedDataByWaterBody .

### Conformance rules added

The provider-adapter validator now enforces:
- modern USGS API v1 endpoint and distinct continuous/daily temporal semantics;
- USGS time-series identity, statistic vocabulary, approval and qualifier lineage;
- WQP row-level censoring metadata and a separate one-to-many DQ-limit record model;
- EEA sample-level below-LOQ preservation without ingestion-time substitution;
- separate EEA annual mean/median/minimum/maximum values and separate flags;
- explicit distinction among water-body identity, water-body category and monitoring-site identity;
- annual site and water-body aggregations marked lossy; sample SD cannot be relabelled as measurement uncertainty.

No live endpoint retrieval, authentication, service conformance, legal reuse review or empirical measurement-quality certification is claimed by these adapter examples.

## 14. Global identity taxonomy: provider, station, time series, activity, result, reach and water body

Interoperability failures often begin by coercing identifiers from different domains into a generic `station_id`. The canonical evidence model now treats these as distinct types:

- **provider identity** — agency, data custodian, broker or source catalogue namespace;
- **station identity** — physical monitoring site, including the provider's identifier scheme;
- **time-series identity** — a specific parameter/statistic series at a site (for example USGS `time_series_id`), not the site itself;
- **activity identity** — a sampling event or field/lab activity (for example WQX `ActivityIdentifier`);
- **result identity** — one analytical/observational result (for example WQX `ResultIdentifier`);
- **detection-limit entry** — a linked limit record/value with its own type, unit and comment, one-to-many under a result;
- **reach identity** — a routed river-network reach or hydrographic segment;
- **water-body identity** — a reporting water body with its own identifier and identifier scheme;
- **water-body category** — a classification code (such as river, lake or groundwater), not the water-body identity itself.

The WHOS adapter now maps broker/catalogue IDs to `provider_identity`, never `station_identity`. The USGS adapters keep `time_series_id` distinct from `monitoring_location_id`; WQX keeps activities, results and detection limits linked by their actual identifiers; EEA keeps the water-body category distinct from the composite water-body identity. The manifest validator has explicit checks for these non-equivalences.

Do not join records on a name or a reused numeric code alone. Every identifier must retain its issuing namespace/scheme, temporal validity where applicable, and source record lineage. A station may host multiple time series; one activity can generate multiple results; a result can have multiple limit entries; a river reach can intersect more than one monitoring site; and a water body can contain many sites. The data model must represent these cardinalities instead of flattening them.

#### WQX detection-limit cardinality and identifier boundary

The WQX adapter does not invent a separate `DetectionQuantitationLimitIdentifier`. A result can have multiple linked detection/quantitation-limit entries; those entries are retained as a one-to-many collection associated through the actual `ResultIdentifier`, with limit type, measure value, measure unit and comment preserved per entry. A consumer may select a limit for a particular statistical method only through an explicit, preregistered policy. This avoids silently choosing one of several limits or fabricating source identity.

