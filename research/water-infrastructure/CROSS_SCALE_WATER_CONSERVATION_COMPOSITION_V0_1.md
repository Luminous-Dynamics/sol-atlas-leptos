# Cross-scale Water Conservation Composition (XSWC) v0.1

**Programme:** South African Blue Renaissance / River-City Atlas  
**Canonical programme home:** Sol-Atlas  
**Status:** research profile + synthetic reference fixture; not an operational water ledger or certified engineering model

## Executive thesis

Catchment hydrology, reservoir operations, bulk supply, treatment works, district-metered areas, customers, sewers, wastewater treatment, reclaimed-water reuse and receiving ecosystems are often represented through separate accounts. Each may be locally correct while the whole system double-counts a transfer, loses a return flow, converts an unknown to zero, or promotes an unexplained residual into a leak or environmental benefit.

XSWC asks one narrow question:

> Can every water volume be represented as one time-bounded interface between explicitly bounded control volumes, such that internal transfers cancel at larger scales and only true external boundary flows determine the enclosing water balance?

This is a **composition and qualification profile**, not a new hydrology solver, hydraulic engine, utility ledger, legal-rights registry, sensor platform or water-quality authority.

## Paradigm shift: a nested conservation graph

Move from disconnected dashboards and ledgers to a graph connecting catchment/river, abstraction/conveyance, raw-water treatment, distribution zone, customer use, sewer, wastewater treatment, and receiving river/reuse/aquifer.

Each directed interface has one canonical identity, volume, unit, time interval, source, destination, evidence class, uncertainty and quality state. Adjacent control volumes reference that same interface. When control volumes are composed, internal transfers cancel. The enclosing boundary counts only external inputs and outputs.

Core invariants:

1. **One water, one interface identity.** A transfer cannot become new supply at every downstream stage.
2. **Nested accounting.** Parent opening/closing storage equals the sum of child storage over the same boundary and interval.
3. **Unknown is not zero.** Missing, stale or unqualified data blocks qualification; no null-to-zero coercion.
4. **Residuals remain residuals.** An unexplained gap is not automatically leakage, consumption, evaporation or environmental benefit.
5. **Rights are not physics.** Legal authority, physical availability, observed abstraction and environmental requirements remain distinct.
6. **Model output is not measurement.** Sensors, meters, satellite estimates, operator reports and simulation outputs retain separate evidence classes.
7. **No universal water score.** Conservation, household service, quality, ecology, affordability and energy remain separate decision dimensions.

## Existing owner map — compose, do not duplicate

| Concern | Existing canonical owner | XSWC role |
|---|---|---|
| Spatial/catchment evidence and River-City Atlas | Sol-Atlas PR #1043; Jukskei #847/#852 | Bind spatial scope and nested geography |
| Leakage localization and simulation-to-field | Sol-Atlas #174 / PR #1042 | Consume qualified DMA evidence; no second leak detector |
| Physical SI-unit water budget | Symtropy PR #8260 | Compose its canonical balance outputs; no parallel ledger |
| Hydraulic reference | EPA EPANET; Sol-Atlas #139; Symthaea #14592/#14601 | Bind exact model, solver, units and output artifacts |
| Pump/power coupling | Sol-Atlas #144 | Preserve aligned time and boundary evidence |
| Rights and environmental flows | Mycelix PR #7084 | Consume competent-authority evidence; no statutory authority creation |
| Metrology and provenance | Mycelix #6927 and related metrology owners | Require calibration, uncertainty and source references |
| Service and intervention outcomes | Mycelix #6790/#7018/#7095/#7096 | Preserve household/utility outcome dimensions |
| Treatment and water quality | Symtropy #8239/#8241; Mycelix #6100 | Consume intended-use-bound quality assessment |
| Water-food-energy decisions | Sol-Atlas #326 | Supply a conserved resource boundary |

## Synthetic reference fixture

The checked-in reference uses eight control volumes and eighteen interfaces: source river, raw conveyance, water treatment works, district-metered area, customer use, sewer, wastewater treatment works and shallow aquifer.

The fixture is deliberately synthetic. It carries 20,000 m³ through abstraction, conveyance and treatment; 19,000 m³ enters the distribution zone; 14,000 m³ is delivered to customer use; 9,000 m³ returns to sewers; treated wastewater returns 5,000 m³ to the source river; 3,000 m³ is exported as reuse; and declared real-loss/sewer-seepage flows enter the aquifer. These numbers are constructed arithmetic test data—not measurements or South African water allocations.

The distribution fixture is:

19,000 = 13,000 billed authorized + 500 unbilled authorized + 500 apparent losses + 5,000 real losses

Apparent losses are an accounting category, not a physical sink. Residuals remain unclassified; they cannot be silently promoted to real losses.

## Balance contract

For a control volume c:

S_end_expected(c) = S_start(c) + sum(inflows(c)) - sum(outflows(c))

residual(c) = S_end_observed(c) - S_end_expected(c)

The enclosing system balance counts only interfaces crossing its outer boundary:

S_end_system = S_start_system + external_inflows - external_outflows

Every internal interface appears once at the source outflow and once at the receiving inflow with the same ID, time window, unit and value. It must not appear in root external-flow lists.

The validator blocks mismatched periods, units, duplicate IDs, unknown endpoints, missing edge references, null measurements, non-closure, parent/child storage mismatch, root-level double counting, distribution residual promotion, unknown authority status, synthetic abstraction-limit breaches and synthetic environmental-release shortfalls.

## Observation and spatial interoperability

Prefer established standards over proprietary telemetry formats:

- **OGC SensorThings API 2.0** for interoperable observation exchange where provider support is verified.
- **OGC WaterML 2.0** for hydrological time-series exchange.
- **OGC Observations, Measurements and Samples / ISO 19156** semantics for phenomenon time, observed property, procedure, feature of interest, result and unit.
- **GeoPackage / GeoParquet / STAC** for relevant spatial assets and raster/source catalogues.
- **OGC API Features / Tiles / EDR** where suitable for read-only spatial access.

HydroServer is a candidate platform to reuse, not a platform to reimplement. Its current API documentation describes SensorThings v1.1; do not assume v2.0 support without testing. Standards conformance does not prove sensor accuracy or redistribution rights.

Observation metadata should preserve station/source identity, observed property, units, procedure/sensor identity, phenomenon time, result time, ingest time, timezone, QC flags, calibration and maintenance state, spatial reference/datum, uncertainty, rights/license and supersession lineage.

## Industry and SOTA comparison

| Reference | Established strength | XSWC opportunity |
|---|---|---|
| EPA EPANET | Mature pressurized-network hydraulics and water quality: pipes, nodes, pumps, valves, tanks, pressure-dependent demand, energy and source tracing | Compose its validated network outputs with catchment, sewer, aquifer and household accounts |
| WNTR | EPANET-integrated resilience/scenario workflows | Connect network interventions to catchment and service outcomes |
| WaterBenchmarkHub Net3 / C-Town / E-Town | Shared distribution-network reference models | Add cross-domain boundary accounting and field-transfer claim ceilings |
| IWA water balance | Standardized utility distribution input/consumption/loss decomposition | Prevent local NRW metrics becoming catchment water savings |
| WHO/UNICEF JMP and global service assurance | Household service comparability and independent service dimensions | Join physical flow accounting to lived household service without collapsing them |
| OGC SensorThings / WaterML | Standardized observations and time-series exchange | Test unit/time/provenance preservation across real systems |
| CAMELS/Caravan and large-sample hydrology | Multi-catchment hydrological benchmarking | South African catchment-specific performance envelopes, especially semi-arid and regulated basins |

Do not claim to beat EPANET at hydraulics, HydroServer at sensor ingestion, IWA at utility accounting or CAMELS at runoff prediction. The contribution is the verifiable composition contract between specialized systems.

## XSWC-Bench: separate benchmark lanes

### L0 — Structural and dimensional correctness
- 100% of interfaces resolve to declared control volumes or one explicit external boundary.
- Every internal edge appears once at both local endpoints with matching identity, period, unit and value.
- Zero internal transfers counted at the system boundary.
- Unknowns block; no null-to-zero coercion.

### L1 — Conservation and residual integrity
- Every admitted positive fixture closes within pre-registered, measurement-derived tolerance.
- Zero false passes in at least 10,000 deterministic adversarial mutations.
- Include paired tolerance-boundary controls: perturbations inside declared uncertainty tolerance remain admissible; perturbations just outside must block.
- Synthetic v0.1 tolerance is frozen and caller cannot widen it. Field tolerances must be derived from independently qualified meter/sensor uncertainty and covariance, not self-declared by the model being evaluated.
- Residuals preserve their category; no automatic promotion to leakage or consumption.
- Deterministic replay for pinned inputs and code.

### L2 — Cross-owner model composition
- Differentially compare adapter outputs against pinned EPANET runs with identical INP, solver, controls, demands and units.
- Every checked-in reference fixture must meet variable-specific tolerances.
- Separate solver error, adapter error, measurement error, model discrepancy and boundary incompleteness.

### L3 — Observation interoperability
- Round-trip rights-cleared observations through SensorThings 2.0 and WaterML 2.0.
- Zero silent unit, time-zone, phenomenon-time, datum, feature-of-interest, procedure or qualifier changes.
- Stretch target: ≥99.9% metadata preservation; enumerate every unsupported field.

### L4 — Hydrological generalization
- Use catchment-grouped and time-forward holdouts, not random time-step splits alone.
- Compare climatology, persistence, seasonal-naive, conceptual models, process models and suitable ML models.
- Report NSE/KGE, volumetric bias, high-/low-flow bias, peak timing, uncertainty coverage/sharpness and data availability separately.
- Publish catchment-specific lower/upper benchmark envelopes, with semi-arid and regulated South African systems held out explicitly.

### L5 — Utility and service outcomes
- Keep detection, localization, investigation, confirmed repair, service restoration and verified savings as separate denominators.
- 100% of credited savings must link to stable-boundary monthly balances, calibrated meters, repair evidence and uncertainty.
- Proposed assurance target: zero false critical-green outcomes in 3,000 frozen hard negatives.

### L6 — Decision value and resource efficiency
- Equal-budget comparisons for sensors, telemetry, compute, operator time, maintenance and intervention cost.
- Compare utility practice, rule-based controls, EPANET/MPC and model-free controllers where the data/task permit.
- Report p50/p95/worst latency, memory, bytes, sensor count, operator burden, false dispatch, abstention and service-floor violations.
- Preserve Pareto alternatives across service, water, energy, cost, equity and ecology.

### L7 — Field and causal qualification
- Preregister boundary, intervention, estimand, baseline, control/matched comparison, missingness, subgroups and stopping rules.
- Use BACI, matched reaches or stepped-wedge designs only where assumptions permit.
- Never delay emergency repairs for randomization.
- Where credible baseline/control evidence is absent, publish descriptive association—not causal attribution.

## Initial competitive targets and observed synthetic result

Prospective targets:
- Zero false passes across 10,000 adversarial composition mutations.
- 100% identity/period/unit preservation in supported adapters.
- 100% of admitted balances close or explicitly block.
- ≥99.9% metadata preservation in standards round-trips, with exceptions enumerated.
- On compatible leak-localization tasks, reproduce exact public protocol before targeting +5 percentage points Top-1 without worsening p90 graph distance, false dispatch, calibration or worst-stratum result.
- On compatible hydraulic-control tasks, reproduce baseline EPANET/published comparators before claiming any service/recovery improvement.
- No field savings credit without reconciled monthly balance, stable boundary, calibrated meters and intervention provenance.

**Observed local reference run:** 18/18 unit tests passed; one positive synthetic fixture passed; 10,000/10,000 deterministic single-fault mutations of that same fixture were rejected (seed 20261218). This is a narrow contract test, not a field robustness or SOTA result.

A result is NOT_COMPARABLE when boundaries, intervals, units, evidence classes, solver/model settings, observation support, topology, labels, data splits or denominators differ materially.

## Threat model

Test duplicated transfers; missing return flows; null-to-zero coercion; unit mismatch; timezone drift; overlapping windows; boundary changes; uncalibrated meters; common-cause sensors; source/derived-data double counting; stale/revoked licence; seasonal Reserve omitted by monthly aggregation; residual relabelled as real loss; apparent loss represented as a physical sink; reuse counted both as return and new source; missing outfall; tank storage omitted; and modelled volumes promoted to observed volumes.

## Non-claims

- The synthetic fixture is not measured South African water data.
- A monthly synthetic environmental release is not a statutory Reserve or hydrograph-compliance test.
- The validator does not calculate rainfall-runoff, hydraulic head, pump curves, groundwater recharge, sediment transport, water quality or potable safety.
- A balanced ledger does not prove water is accessible, affordable, safe, legally allocated or ecologically sustainable.
- A Mycelix/DHT record does not create a statutory licence; model output is not physical observation.
- No municipal partnership, field pilot, SOTA superiority, construction approval or water savings are claimed.

## External references

- [EPA EPANET](https://www.epa.gov/water-research/epanet)
- [WaterBenchmarkHub Net3](https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-Net3.html)
- [WaterBenchmarkHub C-Town](https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-CTown.html)
- [WaterBenchmarkHub E-Town](https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-ETown.html)
- [OGC SensorThings API 2.0](https://docs.ogc.org/is/23-019/23-019.html)
- [OGC WaterML 2.0](https://www.ogc.org/standards/waterml/)
- [HydroServer paper, Environmental Modelling & Software (2025)](https://doi.org/10.1016/j.envsoft.2025.106637)
- [Mangukiya et al., Water Resources Research (2026)](https://doi.org/10.1029/2026WR044753)

## Next integration sequence

1. Review against Sol-Atlas #1043 and #139/#144/#174/#326/#675.
2. Integrate composition receipts with Symtropy #8260; keep its SI-unit water ledger canonical.
3. Consume Mycelix #7084 rights/Reserve evidence and #6790/#7018 service semantics.
4. Bind exact EPANET artifacts through Symthaea #14592/#14601.
5. Obtain rights-cleared City of Johannesburg/DWS Jukskei observations and intervention geometries.
6. Replace the synthetic case with an observed-but-not-yet-qualified case; have an independent reviewer reconcile raw readings before operational or causal claims.
