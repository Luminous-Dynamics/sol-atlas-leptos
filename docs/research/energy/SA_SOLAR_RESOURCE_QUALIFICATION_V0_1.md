# SA-SOLAR-RESOURCE-QUAL-001 — PVGIS v6 temporal and South African validation contract

**As of:** 2026-12-16  
**Status:** research specification plus standard-library reference auditor; documentation fixture only; no South African API sample or meter data acquired in this package.

## Why this is additive

Sol-Atlas already has a South African multi-resource source envelope (#662), producer-side connection evidence (#519), generation-to-service portfolio modelling (#293), wind-specific source qualification (#668), and cross-solver/network/dispatch work (#332, #467, #919). This slice does not add another solar atlas, PV solver, connection authority, or portfolio optimizer. It qualifies the **time axis and evidence boundaries** of PVGIS v6 solar inputs before they enter those systems.

## Current PVGIS v6 facts observed 2026-12-16

- The JRC page lists PVGIS 6.0.3 and describes a dataset covering 2013–2024. The current API OpenAPI document states its spatial/temporal coverage as global land plus 25 km offshore and 2014–2025. The API release notes from 2026-10-19 say time series extend through 2025. These statements are not identical; the implementation must bind the exact endpoint, selected data source, requested period and returned coverage rather than assume a universal date range.
- 2026-12-15 introduced canonical \`/power/series\` and \`/energy/summary\` paths. The previous \`/power/broadband\` and \`/performance/broadband\` names remain as deprecated aliases. Battery endpoints and tracking modes were added.
- 2026-11-13 changed TMY output: \`time\` / CSV \`Datetime\` are the source hour; \`time_offset\` / \`Time Offset\` carries the irradiation shift as \`MM:SS.z\`. The documented SARAH-3 example is \`10:37.6\`; ERA5 is \`-30:00.0\`; clear sky (\`CLEAR-SKY [Hofierka et al. (2002)]\`) is \`00:00.0\`. SARAH-3's offset is location-dependent and within ±1 hour.
- PVGIS says UTC is strongly recommended. The offset is preserved separately. This auditor never applies it automatically and never silently turns a source-hour label into local wall time or UTC.
- The JRC site currently announces a planned PVGIS service interruption from 24 December 2026 through 3 January 2027 inclusive. If an API acquisition campaign is intended before year-end, capture exact responses and source manifests before the interruption; do not assume access during that period.

Primary technical references:

1. PVGIS API release notes: https://photovoltaic-geographic-information-system.ec.europa.eu/api/release-notes
2. PVGIS v6 OpenAPI: https://photovoltaic-geographic-information-system.ec.europa.eu/api/v6/openapi.json
3. PVGIS 6 about page: https://photovoltaic-geographic-information-system.ec.europa.eu/en/about-pvgis-6
4. JRC PVGIS data sources and calculation methods: https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/general-information/data-sources-calculation-methods_en

## South African validation evidence

There is a credible prior measurement foundation, but not a ready-made blind test set:

- Mabasa, Lysko and Moloi (2021) compared SOLCAST, CAMS, CMSAF SARAH, ERA5 and MERRA2 hourly GHI against 13 SAWS radiometric stations across six South African macro-climatic regions during 2013–2019. They quality-controlled station data using BSRN procedures and reported rMBE, rRMSE, rMAE and R². Satellite products had R² above 0.95; ERA5 was 0.931 and MERRA2 0.888. SOLCAST had the best overall reported rRMSE/rMAE; among the free sources CAMS slightly outperformed CMSAF in the reported cohort. These are historical comparator results, not PVGIS 6 validation and not a license to reuse the same stations for a blind holdout without overlap review.
- Gracia-Amillo et al. (2018) compared satellite-derived solar radiation at 13 stations across six climatic regions, with more than one year of hourly GHI and beam-normal data per location. Their best method reported overall relative mean bias of 1.41% for GHI and 2.85% for beam-normal irradiation.
- SAWS solar radiometric network quality-control work reports BSRN-style QC performance and notes the operational nature of station quality issues. Raw data access, calibration histories and exact overlaps must be resolved before a station becomes a qualification holdout.

A new benchmark should:

1. Obtain written data rights and exact station/time coverage.
2. Resolve whether each station or turbine was used in a dataset's calibration or model tuning.
3. Freeze a spatially held-out site set and contiguous-year holdout before opening predictions.
4. Match measurement variable, sensor plane, time integration, timestamp convention and quality flags.
5. Report sample counts, coverage, bias, MAE, RMSE, P50/P90 absolute error and interval coverage by season and climatic regime.
6. Evaluate both resource estimation and the subsequent PV conversion model; do not conflate their errors.

References:

- https://www.mdpi.com/2673-7418/1/4/25
- https://journals.assaf.org.za/index.php/jesa/en/article/view/3376
- https://www.scielo.org.za/scielo.php?pid=S1021-447X2019000400005&script=sci_arttext

## Paradigm shifts

1. **Time is a physical input, not metadata.** A 10–30 minute shift can change alignment with facility load, peak prices, outages, storage and curtailment. Preserve raw source hours and offsets; explicit transform policies must be separate and versioned.
2. **Separate resource error from conversion error.** Validate GHI/DNI/DHI separately from POA transposition, module temperature, DC power, inverter clipping, AC losses, degradation, availability and metered plant energy.
3. **Move from random splits to blind geography and time.** Whole stations, sites and contiguous years—not random hourly rows—must be held out to prevent spatial/temporal leakage.
4. **Treat unknown measurement rights as a first-class result.** No invented station records, no silent substitute, no model-vs-model correlation promoted to truth.
5. **Connect energy yield to deliverability last.** A well-qualified PV model still does not provide a project POC, allocated export, firm delivery, curtailment entitlement or grid approval; #519 owns those distinctions.

## Tool behavior

The tool \`tools/pvgis-v6-audit/pvgis_tmy_audit.py\` is a standard-library-only reference auditor for PVGIS v6 TMY JSON and CSV. It checks:

- explicit capture manifest and request timezone;
- canonical v6 TMY endpoint and API version;
- source identity consistency;
- source-specific offset constraints;
- \`MM:SS.z\` syntax and signed seconds conversion;
- timestamp parsing, monotonicity and exact hourly continuity;
- matching timestamp axes and value counts across JSON series;
- finite numeric values and non-negative GHI/DHI/DNI/wind speed/pressure values;
- CSV \`Datetime\` and constant \`Time Offset\` columns.

It reports the offset but **does not apply it**. This avoids assuming sign/direction or turning a documentation response into field truth. It also reports a SHA-256 digest of the exact bytes passed to it. A digest identifies bytes; it does not authenticate the source or calibrate a meter.

The fixture is a trimmed official OpenAPI TMY example, not an acquired API response and not South African data. The capture manifest sets \`raw_snapshot_ingested=false\` and digest null on purpose.

## Industry comparison

| Comparator | Role in matched evaluation | Not comparable to |
|---|---|---|
| PVGIS 6 | Solar resource plus its PV conversion model / TMY generation | Ground truth or project meter |
| Global Solar Atlas | Long-term spatial resource layers and PVOUT maps | Hourly dispatch trace without another source |
| CAMS / SARAH / ERA5 | Irradiance source/reanalysis comparisons | Same physical data variable unless aligned |
| SAM 2026.7.3 / SSC 308 | Detailed PV performance model and input/loss sensitivity | PVGIS without matched system and weather boundaries |
| pvlib | Transparent PV conversion components and model variants | A complete validated site pipeline by itself |
| REopt | Distributed energy sizing/dispatch and resilience | Resource-atlas comparison |
| PyPSA / GenX | Chronological system/portfolio optimization | Module-level PV conversion model |

A comparison must pin data source, time range, timestamps/offset, timezone, coordinate, module, tilt/azimuth/tracking, bifaciality, albedo, horizon/shading, temperature model, inverter, clipping, losses, degradation, availability, storage boundaries, objective and solver/version. If those cannot be matched, label \`NotComparable\` and explain why.

## Proposed qualification targets (not achieved)

- 100% of admitted captures bind exact response bytes, request manifest, endpoint, API/OpenAPI version and retrieval time.
- Zero unrecorded source/timezone/offset transforms.
- Zero gaps, duplicate or irregular timestamps silently accepted as a complete hourly series.
- Zero PVGIS v5.x/v6 mixing without explicit source-version separation.
- Zero documentation fixtures described as API acquisitions or SA measurements.
- Zero resource or PV model results promoted into grid connection or firm-export claims.
- 100% rejection on the frozen finite temporal/provenance negative-control panel.
- Blind GHI/DNI/DHI evaluation reports bias, MAE, RMSE, sample coverage and calibrated uncertainty by region/season.
- Blind AC plant-yield evaluation reports normalized MAE/RMSE, energy bias, availability, clipping, soiling and thermal effects on holdout plants.
- Any forecast advantage target (e.g. ≥10% relative rRMSE reduction) is preregistered and measured on a genuinely independent site/time holdout; it is a stretch objective, not an achieved result.

## Acquisition plan

1. Pin and archive the PVGIS v6 OpenAPI bytes and portal release note; record separate digests and retrieval times.
2. Acquire a short, explicit TMY/series sample for Upington, De Aar, Johannesburg and Durban only after verifying current endpoint schema and usage terms. A short sample validates integration, not climate representativeness.
3. Capture both SARAH-3 and ERA5 only where the endpoint says each is available; preserve separate time offsets and source identities.
4. Acquire Global Solar Atlas world GIS layer subsets separately from the older South Africa national package; never combine different vintage layers as one source.
5. Identify SAWS/CSIR radiometric data custodians, data licences and calibration histories. If access cannot be obtained, issue \`BLOCKED_BY_DATA_ACCESS\` rather than fabricating a blind validation result.
6. Compare PVGIS output to SAM and pvlib with matched boundaries; then compare to measured plants only where meter metadata and inverter/plant configuration are admissible.
7. Hand producer-side POC/export constraints to #519; hand the source-to-service energy model to #293; hand network adequacy/OPF to #332/#919.

## Non-goals and claim ceiling

No South African API dataset has been downloaded or validated in this package. No location is certified as suitable, bankable, permitted or connected. No PV yield or forecast superiority claim is made. No metering data are assumed available. No API timestamp transform is automatically applied. The package qualifies only schema structure and time-axis semantics on a public documentation fixture.

## v0.1 implementation hardening (2026-12-16)

The local auditor now compares an acquired response manifest's declared lowercase SHA-256 against the exact raw bytes supplied to the CLI, requires an explicit UTC offset on `retrieved_at_utc`, refuses a documentation fixture that attempts to claim acquisition, and validates CSV numeric columns as well as source-hour continuity. CSV checks reject non-finite values, invalid negative irradiance/wind/surface-radiation, non-positive pressure and wind directions outside [0, 360]. These are structural/data-contract checks, not instrument calibration or irradiance-accuracy claims.


## Official CSV example confirmation (2026-12-16)

The live PVGIS v6 OpenAPI TMY response examples include CSV headers exactly as `Datetime,Time Offset,Global Horizontal Irradiance,Direct Horizontal Irradiance,Diffuse Horizontal Irradiance,Direct Normal Irradiance,Dry Bulb Temperature,Wind Velocity,Wind Direction,Surface Pressure,Surface Thermal Radiation Downwards`. A two-row trimmed example is now frozen at `tools/pvgis-v6-audit/fixtures/official_openapi_tmy_example_trimmed.csv`, and a dedicated regression test exercises it. This confirms the required GHI header against the live OpenAPI, rather than relying on the older PVGIS 5 TMY manual. The fixture is still only official documentation content, not a fetched South African API response or measurement. Source: https://photovoltaic-geographic-information-system.ec.europa.eu/api/v6/openapi.json (TMY CSV 200 examples; inspected 2026-12-16).


## Fixed-series completeness gate (2026-12-16)

The live PVGIS v6 TMY OpenAPI specifies the fixed hourly set returned at `verbose=0/1`: global horizontal irradiance, direct horizontal irradiance, diffuse horizontal irradiance, direct normal irradiance, dry-bulb temperature, wind velocity, wind direction, surface pressure and surface thermal radiation downwards. The auditor now requires all nine JSON series and their matching fixed CSV columns; a response containing GHI alone is not admitted as a complete TMY. It also checks wind direction within [0, 360], pressure > 0 and non-negative downward thermal radiation. This is contract validation, not physical calibration. The TMY endpoint has an explicit IANA `timezone` query parameter; PVGIS strongly recommends UTC. The capture manifest records the selected timezone so any subsequent local-time transform must be declared separately. OpenAPI: https://photovoltaic-geographic-information-system.ec.europa.eu/api/v6/openapi.json.
