# Hydrological Source Applicability and Claim-Ceiling Benchmark (HSACB) v0.1

**Status:** research reference and synthetic metadata benchmark  
**Benchmark ID:** AQUAFABRIC-SOURCE-APPLICABILITY-001  
**Claim ceiling:** `SYNTHETIC_METADATA_APPLICABILITY_ONLY`  
**Programme:** AquaFabric Africa  
**Owner:** Sol-Atlas — spatial and temporal applicability qualification

## 1. Problem

A source catalogue answers which datasets and publishers exist. An interoperability standard answers how observations and metadata can be exchanged. Neither answer establishes that a particular dataset is fit to support a particular claim at a particular geographic scale, time interval and level of evidence.

HSACB fills this narrow gap between the AquaFabric source registry (#1049) and downstream conservation and intervention evaluation (#1048 and #1050). It evaluates a relation:

\[
  \mathrm{fitness} =
  f(\mathrm{source\ profile},\mathrm{task},\mathrm{claim\ scope},\mathrm{region},
    \mathrm{spatial\ support},\mathrm{temporal\ support},\mathrm{evidence\ state})
\]

There is no universal score for a source. A source can be useful for one screening task and categorically unsuitable for another.

## 2. Paradigm shift

### 2.1 From dataset ranking to claim-relative admissibility

The benchmark does not rank datasets, publishers, models or regions. It asks whether a source has the declared capabilities needed for the exact task, and what claim ceiling remains after the available metadata is considered.

A high-resolution image does not become discharge data because its pixels are small. A global dataset does not become local evidence because it intersects a site. A standards-compliant observation does not become calibrated, current, representative or legally usable merely because it can be exchanged.

### 2.2 Separate dimensions instead of a composite quality score

The contract keeps these dimensions independent:

- observed variable and modality;
- spatial support class, target scale and nominal resolution;
- temporal support kind and interval, separate from the actual observation-period extent;
- target-region coverage;
- exact product/version pinning;
- evidence state (metadata, sample, ingestion or independent validation);
- intended and prohibited claim scopes;
- licence state and attribution acknowledgement where payload access is requested.

No strength in one dimension compensates for a categorical mismatch in another. Unknown values remain unknown. A missing spatial resolution is not zero metres; absent temporal cadence is not instantaneous; a missing product release is not the latest release by assumption.

### 2.3 Interoperability is not applicability

OGC SensorThings API 2.0 (approved 14 September and published 4 November 2026) and WaterML 2.0 are important exchange foundations. SensorThings provides an interoperable model for sensors, observations and geospatial data; WaterML 2.0 represents hydrological observations and time series. These standards improve structured exchange. They do not decide whether monthly rainfall can support a sub-hourly flood warning, whether a surface-water classification represents discharge, or whether a regional gravity anomaly establishes borehole yield.

HydroShare's resource and metadata/versioning model is useful for preserving reproducible hydrology resources. HydroBASINS is useful for nested catchment topology and connectivity. Neither is a substitute for task-specific measurement, calibration or scientific validation.

## 3. Dispositions and claim ceilings

For every source/task pair the evaluator emits:

| Disposition | Meaning |
|---|---|
| `SCREENING_CANDIDATE` | The declared metadata does not contradict the bounded screening task. This is not a source-quality pass or a field qualification. |
| `INVESTIGATE` | A required property is unknown, incomplete, unpinned, below the requested evidence state, or requires licence/attribution follow-up. |
| `REJECT` | A known categorical mismatch or prohibited claim scope makes the source unsuitable for the requested task. |

Known hard incompatibilities take precedence over investigable omissions. For example, an unpinned GRACE product requested for a local borehole-yield claim is rejected because the claim is explicitly prohibited; the missing pin is still retained as a reason code. By contrast, where a source has not declared support for a proposed local monitoring claim but has not explicitly prohibited it, the result is INVESTIGATE.

Every result has claim ceiling `SOURCE_METADATA_SCREENING_ONLY`. The benchmark cannot emit a numerical water availability estimate, rainfall total, streamflow, recharge, sustainable yield, water quality result, service compliance result, causal effect, legal entitlement, design approval or operational permission.

## 4. Canonical source identity

Each source profile contains a `catalog_source_id` that must be one of the IDs in the AquaFabric registry (#1049). The schema's allowlist is deliberately pinned to the registry snapshot used for v0.1. A future source-registry version must update the benchmark mapping and snapshot together; the evaluator must not guess identifiers from publisher names or product labels.

A profile is not the source payload. This PR does not download, ingest, reproject, inspect, calibrate, or independently validate any dataset. The profile is a frozen statement of declared metadata and known limitations.

## 5. Frozen source profiles and examples

The v0.1 fixture defines eight profiles drawn from the #1049 catalogue:

| Product profile | Permitted screening scope | Important non-equivalence |
|---|---|---|
| CHIRPS v3 final monthly precipitation | Basin/catchment precipitation context | Not a local gauge, streamflow, recharge, sustainable yield or sub-daily flood-warning feed |
| JRC Global Surface Water v1.5 | Historical surface-water extent | Not discharge, water depth, quality or legal availability |
| GRACE / GRACE-FO terrestrial-water-storage anomaly | Coarse regional total-water-storage context | Not local groundwater level, recharge, borehole yield or sustainable groundwater yield |
| BGS Africa Groundwater Atlas | Regional hydrogeology context | Not site aquifer testing or borehole-yield certification |
| HydroBASINS v1 | Nested catchment topology | Not measured flow, abstraction, availability or yield |
| FAO AQUASTAT country statistics | National water-statistics context | Not local availability, statutory authority or household service compliance |
| Upper Jukskei headwaters monitoring station | Station-metadata discovery only | Public description does not pin coordinates/CRS, instrument identity, cadence, data continuity, latest valid observation or sample chain of custody |
| DWS RQIS surface-water quality | National monitoring-network discovery | Network presence does not establish a Jukskei station/parameter match, extract version, sampling cadence, currentness or redistribution permission |

These are metadata-level profiles. The nominal 5.5 km CHIRPS resolution is an approximation of a 0.05-degree grid, not an invariant physical cell width; exact footprint and area must be calculated from the product CRS, latitude and pixel geometry during a future payload assessment. Similar care is required for all raster, regional-map and gridded products.

The source contract also distinguishes **temporal cadence** from **temporal extent**. A monthly product may have monthly cadence while its last available observation is several years old. The task may request an explicit start/end period. A known bounded extent outside the requested period is rejected; an ongoing or unknown end date is investigable, never assumed current. Static reference layers are not silently treated as observations for a requested period.

The frozen cases include:
- admissible screening examples for precipitation, surface-water extent, regional storage context, regional hydrogeology, catchment topology and country statistics;
- category-error negatives for rainfall-to-flood-warning, surface-extent-to-discharge, GRACE-to-local-groundwater-yield, regional-atlas-to-borehole-yield and static-topology-to-discharge;
- investigation cases for unresolved version, minimum source state, product-specific licence review and an unverified end date for an ongoing series;
- hard negatives for inadequate spatial resolution, geographic non-coverage and a requested period beyond a product's known observation extent;
- South African investigation cases where a Jukskei station description or national RQIS network listing is insufficient to qualify site/reach water-quality time series.

## 6. Reference decision procedure

The reference evaluator uses deterministic reason codes and three ordered outcomes:

1. **REJECT:** explicitly prohibited claim scope; known region not covered; incompatible target scale; spatial or temporal support known to be too coarse/incompatible. An unlisted claim scope is not presumed impossible; it is investigable unless another hard incompatibility applies.
2. **INVESTIGATE:** unknown or partial coverage; unknown support/resolution/cadence/observation extent; incomplete requested period; an unlisted claim scope; source state below the task minimum; missing required version pin; unresolved licence or attribution.
3. **SCREENING_CANDIDATE:** all declared screening conditions satisfied and no reason code present.

A partial-coverage declaration is always investigable in v0.1. Without geometry or sub-region masks, the benchmark cannot claim complete coverage of an arbitrary target region from a partially covered source. The next release may refine this with exact footprint intersection, but it must preserve missing-geometry abstention.

The evaluator does not perform interpolation, resampling, spatial joins, reprojection, time aggregation, unit conversion, statistical calibration or model inference. A temporal-extent check is a metadata boundary check, not proof that every date in the declared window contains valid observations; payload-level gap and freshness checks remain a later stage. Those operations require their own provenance, uncertainty and validation contracts.

## 7. Baselines and fair comparison

The benchmark compares policy rules, not hydrological model performance:

| Baseline | Admission rule | Expected blind spot |
|---|---|---|
| Registry-presence | Source exists in the catalogue | Treats catalogue membership as task fitness |
| Source-type-only | Broad variable/type matches task category | Misses scale, cadence, product version and exact claim scope |
| Nearest-resolution-only | Choose the product with the smallest nominal pixel/grid | Confuses pixel size with variable, temporal support, representativeness and inference scope |
| HSACB | Require explicit compatibility across all declared task dimensions | Conservative by design; metadata-only results remain screening-only |

For v0.1, report exact false admissions and dispositions against the frozen oracle. Do not publish a numerical superiority claim from the small synthetic fixture. A policy may appear conservative by rejecting or abstaining; report coverage (candidate rate), hard-negative false-admission rate, investigation rate and reason-code fidelity together. The benchmark must not reward trivial rejection of everything.

Future versions should add measured false-positive/false-negative trade-offs on a larger, independently authored case corpus, including counterexamples where high spatial resolution is insufficient, coarse products are appropriate for regional questions, and the same source becomes admissible when the claim is narrowed.

## 8. Qualification targets

These are v0.1 engineering gates, not claims about real-world datasets:

- **Zero false screening admissions** on the frozen known-incompatible challenge cases.
- **100% exact disposition and reason-code agreement** with the frozen synthetic oracle.
- **100% explicit claim ceiling** on every evaluator result.
- **Zero metadata-only promotion** to quantitative, causal, legal, service, water-safety, engineering or operational claims.
- **Zero unknown-to-zero coercions** or implicit substitutions between variables.
- **Monotonicity:** reducing evidence state, removing a required version pin, weakening coverage knowledge or coarsening spatial/temporal support cannot improve the result.
- **Deterministic replay:** the same versioned schema, fixture and evaluator produce byte-stable machine-readable dispositions and reason codes.

When the source profile is partial or unknown, investigation is mandatory; when a known hard incompatibility exists, rejection is mandatory. The benchmark reports candidate rate alongside false admissions so that “reject everything” cannot be presented as success.

## 9. Industry and SOTA positioning

HSACB does not replace specialist hydrological or geospatial systems:

- **OGC SensorThings API 2.0** and **WaterML 2.0** provide observation and hydrology exchange models. HSACB adds a separate task-relative admissibility layer above exchange.
- **HydroShare** supports managed hydrologic research resources, metadata and versioning. HSACB adds explicit claim-scope and spatial/temporal fit checks.
- **HydroBASINS / HydroSHEDS** provide catchment topology and hierarchical basin context. HSACB prevents topology from being misrepresented as observed hydrology.
- **EPANET/WNTR, SWAT+, HEC-HMS, HEC-RAS/LISFLOOD-FP and MODFLOW** remain specialist simulation/engineering comparators. HSACB neither reimplements nor competes with their physical solvers.
- Large-sample hydrology benchmarking research published in 2026 argues for catchment- and data-context-conditioned performance bounds rather than one universal NSE/KGE threshold. HSACB follows the same discipline: source suitability and later model quality must be evaluated against the task, regime, region, and data support.

The competitive opportunity is a reliable seam across existing tools: preserving what a source actually measures, where and when it measures it, which claims it can support, which limitations persist, and where an evidence gap blocks downstream use.

## 10. Graduation path

HSACB v0.1 is intentionally metadata-only. Graduation to stronger evidence requires distinct milestones:

1. **Catalogue binding:** consume an immutable registry snapshot and verify every profile's catalogue ID, product, publisher and licence fields. The Jukskei and DWS cases must graduate only after custodians provide station coordinates/datum, parameter/station identity, instrument/method, sampling and observation dates, calibration/quality flags, data digest and applicable terms.
2. **Payload acquisition:** record exact URL, retrieval time, byte digest, licence, product edition, tile/layer, CRS, datum, dimensions, timestamps, missingness and transformation history.
3. **Spatial/temporal validation:** verify actual footprint intersection, pixel support, representativeness, exact observation start/end, within-period gaps, release latency and time-zone semantics.
4. **Measurement fitness:** evaluate calibration, instrument identity, uncertainty, quality flags, station representativeness, parameter-specific sampling and data custody.
5. **Independent validation:** compare against independent gauges, wells, discharge measurements or laboratory samples, using site/time holdouts and uncertainty-aware metrics.
6. **Downstream composition:** only then pass qualified, claim-scoped observations to XSWC (#1048), AIOB (#1050), and the relevant Symtropy physical model or Mycelix evidence/authority workflow.

A later measured-source evaluator should add unit/datum/CRS/time-zone integrity, missingness and latency, calibration traceability, spatial/temporal representativeness, cross-source dependence, error covariance and independent reference agreement. It must not retroactively reinterpret this metadata-only v0.1 as validation.

## 11. Ownership boundaries

- **Sol-Atlas #1049:** canonical AquaFabric hydrological source registry and spatial programme.
- **Sol-Atlas #983:** standards exchange and evidence-preserving round-trip qualification.
- **Sol-Atlas #1048:** nested physical conservation and boundary composition.
- **Sol-Atlas #1050:** intervention estimands, counterfactual outcomes and independent adjudication.
- **HSACB #1052:** task-specific source applicability and claim-ceiling qualification only.
- **Symtropy:** physical accounting, model/solver qualification and engineering constraints.
- **Mycelix:** canonical metrology, provenance, permission, statutory authority and rights governance.
- **Symthaea:** bounded investigation/decision support after the evidence contract is satisfied; no statutory or actuation authority.

## 12. References

- OGC SensorThings API: https://docs.ogc.org/is/23-019/23-019.html
- OGC WaterML 2.0: https://www.ogc.org/standards/waterml/
- HydroShare resource and metadata guidance: https://help.hydroshare.org/hydroshare-resources/
- HydroBASINS: https://www.hydrosheds.org/products/hydrobasins
- Seibert, J., Vis, M. J. P., and Pool, S. (2026), “Setting the bar: benchmarks for model performances in large-sample hydrology,” Hydrology and Earth System Sciences 30, 5857–5871: https://doi.org/10.5194/hess-30-5857-2026

## 13. Explicit non-claims

This PR does not establish that any source is scientifically accurate, current, representative, calibrated, complete, legally reusable or operationally adequate. No South African source payload was acquired or validated. No water quantity, yield, recharge, flow, quality, ecological outcome, legal entitlement, service improvement, project feasibility, investment return, field qualification or superiority over SOTA is claimed.
