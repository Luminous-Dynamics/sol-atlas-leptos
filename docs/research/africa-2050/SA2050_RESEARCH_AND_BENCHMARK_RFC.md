# South Africa 2050 Mobility, Destinations & Spatial Infrastructure
## Research RFC: Evidence-first planning, benchmark programme and Sol Atlas integration

**Status:** Draft for discussion  
**Date:** 2026-12-18  
**Repository:** `Luminous-Dynamics/sol-atlas-leptos`  
**Branch:** `research/africa-2050-evidence-rfc`  
**Scope:** South African pilot with an Africa-scale data model  
**Non-goal:** This RFC does not approve, design, cost, or endorse construction of any railway, maglev, dam, port, tourism development, or settlement.

---

## 1. Executive proposal

Turn the South Africa 2050 masterplan from a static catalogue of candidate projects into an **evidence-governed spatial decision system**.

The system should compare complete mobility and destination services rather than isolated assets; integrate transport, tourism, energy, water, land use, ecology and local economic value; and preserve the distinction between observed facts, published government plans, proposals, and speculative scenarios.

The first implementation is documentation and data-contract work. Do not modify runtime rendering or silently reinterpret existing records in this RFC.

### Decisions requested

1. Adopt a claim-level evidence contract for every corridor, station, destination and infrastructure feature.
2. Preserve the current Maglev layer as a scenario layer until every individual record has independent source evidence. Existing `MaglevCorridor` records contain route and cost-like fields but do not carry per-record source, publication date, evidence status, alignment confidence, demand provenance or cost basis.
3. Use open transport and geospatial standards and integrate mature simulation/planning tools rather than rebuilding them.
4. Establish reproducible benchmark fixtures before presenting portfolio rankings.
5. Treat hard legal, safety, rights, water and ecological conditions as gates; do not let a weighted score compensate for a failed gate.

## 2. Why the current approach needs a paradigm shift

### 2.1 From projects to services

A rail asset is not the outcome. A useful service is a complete origin-to-destination journey with a published timetable, acceptable fares, safe and accessible stations, reliable transfers, working ticketing, and clear disruption information.

For freight, measure door-to-door logistics cost, transit-time variability, terminal dwell, reliability, damage/loss, and the ability to connect mines, factories, ports and customers.

For tourism, measure whether a resident or visitor can actually reach an attraction affordably and safely without a private car—not just whether a destination pin exists.

### 2.2 From static masterplans to adaptive portfolios

Every candidate should have:
- a dated baseline;
- demand and land-use scenarios;
- low/base/high cost and benefit cases;
- climate, water and ecological constraints;
- dependencies and responsible institutions;
- decision gates and explicit stop conditions;
- update triggers when source data, costs, demand or environmental conditions change.

Re-plan the portfolio on a regular cadence, while keeping past assumptions and decisions immutable for audit.

### 2.3 From cheapest capex to whole-life public value

Compare capital expenditure, operating expenditure, renewals, energy, land acquisition, financing, carbon, water, safety, resilience, decommissioning, distributional effects and residual value over a common analysis period.

Use reference-class forecasting from completed comparable projects to challenge optimistic schedules and budgets. A project estimate should state price base year, exchange-rate assumptions, risk treatment, confidence level and scope boundary.

### 2.4 From attraction marketing to destination stewardship

A destination is a network of residents, workers, visitors, transport links, accommodation, public space, water, energy, ecosystems, heritage and local businesses.

Monitor resident satisfaction and local benefit alongside visitor numbers and spend. The UN Tourism INSTO framework identifies nine monitoring areas: local satisfaction, destination economic benefits, employment, seasonality, energy, water, wastewater, solid waste and governance.

### 2.5 From resource extraction to regenerative regional economies

Waterfront and industrial development must be constrained by basin water budgets, environmental flows, water quality, biodiversity, cumulative impact and community rights. A lake or river is not vacant development land. A tourism or industrial project should not proceed by transferring unpriced costs to residents or ecosystems.

### 2.6 From one-number rankings to decision quality

A weighted score is a decision aid, not truth. First apply non-compensable gates. Then compare alternatives using a transparent multi-criteria assessment, sensitivity analysis, Pareto frontiers and distributional outcomes. Do not compare unlike categories (e.g. commuter rail with a long-distance HSR corridor) in a single league table.

## 3. Industry state of practice: integrate, do not reinvent

| Need | Mature reference | Recommended use |
|---|---|---|
| Large-scale transport demand and behavioural response | MATSim | Agent-based demand, mode choice and network scenarios; calibrate against observed trips |
| Microscopic multi-modal operations | Eclipse SUMO | Junction, station access, bus, pedestrian, road and selected rail/urban transit operations |
| Multi-modal journey planning | OpenTripPlanner | Use GTFS/GTFS-Realtime plus OpenStreetMap and real-time service alerts for routing |
| Transit data interchange | GTFS and GTFS-Realtime | Schedules, stops, routes, trips, transfers, alerts and vehicle positions |
| Geospatial feature services | OGC API - Features | Queryable infrastructure, stations, destinations, constraints and assets |
| Sensor observations | OGC SensorThings API 2.0 | Time-stamped water, energy, weather, traffic and environmental observations |
| Earth observation/catalogue | STAC | Discover satellite, aerial, elevation and other spatiotemporal assets |
| Large 3D geospatial rendering | OGC 3D Tiles | Stream large terrain/city/infrastructure scenes only where visual use is justified |
| Cost and schedule risk | Reference-class forecasting | Use actual outcomes from comparable completed projects; report P50/P80 and calibration |

The advantage should not be “we have our own simulator.” It should be a well-governed pipeline that connects authoritative South African evidence, interoperable data, calibrated models and explainable decisions.

### Practical integration architecture

1. **Evidence plane:** source registry, licences, snapshots, publication dates, provenance, claim state, uncertainty and correction history.
2. **Spatial/network plane:** versioned road, rail, foot, cycle, waterway, ferry, port, station, destination, catchment, protected-area and settlement features.
3. **Model plane:** OpenTripPlanner for passenger itineraries; MATSim for demand/behaviour; SUMO for operational microsimulation; separate engineering/hydrology models as appropriate.
4. **Decision plane:** alternatives, hard gates, lifecycle economics, equity, environment, resilience and sensitivity.
5. **Public accountability plane:** plain-language project sheets, assumptions, decision log, consultation, performance dashboards and appeal/correction pathway.

Sol Atlas should be the spatial evidence and decision interface—not a replacement for all upstream specialist tools.

## 4. Industry benchmarks and how to compare fairly

External performance figures are useful only when the metric definition, operating conditions and denominator are recorded.

### Passenger rail punctuality

- Japan's Ministry of Land, Infrastructure, Transport and Tourism reports Shinkansen average delay per trip within one minute, including weather-related delays, across approximately 362,000 annual runs. This is an average delay metric, not the same as a percentage arriving within a tolerance.
- SBB reported 94.1% train punctuality and 98.6% connection punctuality in 2025. Its passenger punctuality definition uses an arrival tolerance of less than three minutes; cancellations count against performance.
- Other operators may publish extremely high punctuality/service-delivery values under different delay thresholds, exclusions and denominators. Do not rank operators without harmonizing these definitions.

### Tourism

OECD Tourism Trends and Policies 2026 emphasises destination-level management, resilience, sustainability, data and coordination across government and industry. UN Tourism's INSTO framework supplies a useful minimum monitoring set of nine destination dimensions.

### Project delivery

Reference-class forecasting uses observed cost and schedule outcomes from a relevant class of completed projects to estimate realistic risk distributions. It is a stronger discipline than relying only on the delivery team's deterministic estimate, but it requires a credible comparator set and transparent adjustments.

## 5. Proposed benchmark suite

These are **proposed programme targets**, not statements of current South African performance. Establish a measured baseline before judging success; adjust targets after a pilot and public review.

| Domain | Benchmark | Pilot target / requirement | Mature ambition |
|---|---|---|---|
| Evidence integrity | Records with source, dates, licence, claim state, owner and uncertainty | 100% of decision-critical features complete; unknowns remain explicitly unknown | 100% traceable, versioned decision-critical records |
| Status accuracy | Operational vs planned vs proposed vs scenario | Zero unlabelled scenario features; independent spot-check of every P0 corridor | Automated stale-status alerts and public correction history |
| Passenger routing | Valid itineraries over manually checked OD/time cases | >=95% valid in a 200-case pilot test set, including weekends and transfers | >=99% for supported network/conditions |
| Timetable freshness | Feed age and timetable change detection | Publish source timestamp; all supported pilot schedules checked at every official change | GTFS or documented equivalent for all participating scheduled services; realtime feeds where operators can sustain them |
| Feed latency | Realtime arrival/vehicle feed freshness | Measure p50/p95; proposed p95 <=90 seconds where a live feed exists | Contract-specific service-level target, transparently reported |
| Service delivery | Operated trips / scheduled trips | Establish verified baseline; separately publish cancellations and short formations | >=98% operated service on mature contracted corridors, subject to baseline and affordability |
| Punctuality | Arrivals by 1/3/5/10-minute bands | Publish all bands and exclusions; first target agreed from baseline | Progressively move toward >=95% within 5 minutes on mature corridors; report connections separately |
| Journey reliability | Arrive within planned journey plus a declared buffer | Define and baseline for each OD cohort | >=95% for tested standard itineraries; disclose disruptions |
| Affordability | Full recurring mobility cost / disposable household income, by income quintile | Baseline bottom-quintile burden and fares; publish concession coverage | Work toward the World Bank SDG 11.2.1 guidance that transport costs should not exceed 5% of net income for the poorest quintile; do not treat as a current South African result |
| Accessibility | Door-to-door access to work, education, health and tourism | Report access by income, disability, gender, age and settlement type | Measurable improvement for the lowest-access groups; no aggregate-only reporting |
| Destination stewardship | INSTO nine-dimension observatory | 100% of pilot destinations report all nine areas or explain missing data quarterly | Continuous open destination observatory with resident feedback |
| Local economic retention | Share of visitor/procurement spend retained locally | Establish a transparent baseline and leakage method | Improve local retention without displacing residents or small businesses |
| Water/ecology | Basin water balance, environmental flows, water quality, biodiversity and cumulative impacts | 100% of water-intensive or waterfront proposals have independent basin and ecology review before investment approval | No approval with unresolved critical water/ecological red flags |
| Project cost | Outturn vs P50/P80 estimate, scope-adjusted | Publish P50/P80 and reference class for every major project; disclose exclusions | P80 portfolio calibration: no more than 20% of comparable outturns exceed P80, once sample size supports calibration |
| Delivery time | Actual vs P50/P80 schedule | Baseline by project class; report scope and date changes | Same P80 calibration principle, with independent audit |
| Safety | Fatalities and serious injuries per passenger-km / exposure | Publish consistent exposure-based baseline and definitions | Continuous reduction; zero tolerance for concealed incidents |
| Climate/energy | Lifecycle tCO2e, kWh/passenger-km, kWh/tonne-km | Publish system boundary and energy source | Lower lifecycle impact than the best feasible alternative, not merely lower tailpipe emissions |
| Governance | Public project charter, alternatives, budget range, owner, risks, consultations | 100% of P0 projects pass transparency and independent review gates | Public lifecycle audit trail and post-completion benefits review |

### Important benchmark guardrails

- A 200-case route test set is a proposed pilot fixture, not a universal industry standard.
- The 90-second feed target applies only where a live feed exists and is not evidence that South African operators currently provide one.
- P80 is a probabilistic estimate. It is not a guaranteed maximum.
- A 5% income threshold is guidance in SDG 11.2.1 metadata, not a statutory South African fare rule.
- Safety, water and biodiversity gates must not be averaged away in a weighted score.

## 6. Corridor and destination decision model

### Stage A: hard gates

A project is not ranked for investment if any critical condition is unresolved:
- legal authority, land tenure, procurement or operating responsibility;
- credible demand or a defensible public-service rationale;
- funded operations, maintenance and renewal plan;
- water availability and legally/ ecologically required flows;
- critical biodiversity, heritage or community-rights conflicts;
- safety case and emergency response;
- credible route geometry and cost scope;
- disclosed public liabilities and financing plan.

A project may remain on a research register while a gate is unresolved; that is not a green light.

### Stage B: comparative assessment

After gates, score alternatives within the same project class. Initial weights for testing only:

| Dimension | Initial weight |
|---|---:|
| Accessibility and user benefit | 20% |
| Demand and service value | 15% |
| Whole-life affordability and value | 15% |
| Equity and distributional impact | 15% |
| Deliverability and institutional readiness | 10% |
| Network/intermodal synergy | 10% |
| Climate, water and ecological performance | 10% |
| Resilience and adaptability | 5% |

Run weight sensitivity of at least +/-20%, publish Pareto alternatives, and report which conclusions change. The weights require consultation and calibration; never present the weighted sum as an objective truth.

### Stage C: compare alternatives

For each corridor, compare at minimum:
1. Do minimum / maintain current system.
2. Operations and maintenance optimisation.
3. Targeted rehabilitation/upgrade.
4. New conventional infrastructure.
5. HSR where demand and geography justify it.
6. Maglev only as a challenger alternative where a credible business case exists.
7. Bus, coach, air, ferry, active mobility or freight alternatives where relevant.

Do not assume new-build is better than fixing existing networks. A technically impressive maglev concept remains a scenario until alignment, demand, geotechnical surveys, environmental approvals, power, cost and financing are independently evidenced.

## 7. Priority experiments (runner-independent)

The following can proceed as data, documentation and offline research work without waiting for CI:

| ID | Experiment | Deliverable | Falsifiable success criterion |
|---|---|---|---|
| E01 | South African evidence registry | Source-indexed feature set for pilot corridors | Every critical record has provenance and explicit claim state |
| E02 | Cape Town Southern Line visitor mobility | GTFS/service model, attraction access matrix, 200 OD tests | Valid route results and measured access gaps; no assumed service where timetable is absent |
| E03 | Johannesburg-Durban alternatives | Comparable do-minimum, rehab, conventional HSR and maglev scenarios | Same demand, time horizon, scope, power and cost basis across options |
| E04 | Gauteng metropolitan access | Work/education/health access by mode and income cohort | Reproducible baseline with documented population and timetable vintages |
| E05 | Destination observatory | Cape Town + one Garden Route pilot scorecard | All nine INSTO dimensions populated or missingness justified |
| E06 | Water-sensitive destination screen | Knysna, Wilderness and St Lucia basin/ecology constraint records | No proposed growth scenario without water, wastewater and ecology checks |
| E07 | Freight/service integration | Port, rail, terminal and industrial demand graph | Identify total logistics cost and dwell-time gaps, not just line speed |
| E08 | Reference-class cost library | Comparable SA/regional project cost/schedule dataset | P50/P80 methods documented; no invented base rates |
| E09 | Maglev challenger protocol | Maglev vs conventional HSR vs targeted upgrades comparator | No route promoted without audited demand, alignment, geotech, energy and capex ranges |
| E10 | Sol Atlas claim-level provenance | JSON Schema and ingestion contract | Scenario, proposed, authority-published and observed claims render distinctly |

## 8. Proposed 90-day execution plan

### Days 0–15: freeze definitions and seed the evidence base
- Confirm P0 pilot geographies: Cape Town Southern Line visitor network; Johannesburg-Durban comparison; one Garden Route destination cluster.
- Inventory authoritative timetables, route geometry, stop/station locations, fares, service alerts, access, land use, census, tourism, water and environmental datasets.
- Register every source with publication date, access date, licence, coverage, limitations and a stable snapshot/hash where possible.
- Submit evidence-led input to the draft National Rail Bill consultation before **28 February 2027**. Seek interoperable open data, transparent network access, service-performance publication, independent safety oversight and lifecycle maintenance accountability.

### Days 16–30: minimum viable planning stack
- Build the claim-level feature schema.
- Ingest road/rail/station/destination layers into a reproducible dataset.
- Prototype GTFS ingestion and OpenTripPlanner for one pilot area.
- Build a manual 200-case origin-destination validation fixture.
- Separate operational feeds from proposals and planning scenarios.

### Days 31–60: calibrated scenarios
- MATSim demand scenario for a pilot where household travel/OD evidence is sufficient.
- SUMO microsimulation for a bounded station/access/interchange problem.
- Cape Town visitor access and resident mobility baseline.
- Destination observatory and water/ecological constraints for the Garden Route candidate.
- Corridor alternatives and sensitivity analysis; no one-number rank before data quality gates pass.

### Days 61–90: evidence review and decision package
- Independent review of source quality, model assumptions and route-test results.
- Publish baseline dashboards and a register of missing evidence.
- Produce P50/P80 cost/schedule comparisons only where a defensible reference class exists.
- Recommend proceed / redesign / defer / stop for each pilot.
- Record dissenting views and unresolved trade-offs.

## 9. Sol Atlas implementation boundary

The current repository already has a Maglev layer and a `MaglevCorridor` struct. The current layer provenance in `sol-atlas-core/src/types.rs` describes Maglev as a Sol Atlas planning scenario (fictional). This should remain explicit.

The current corridor struct includes endpoints, distance, travel time, submarine flag, seismic risk, a cost field, capacity and geothermal-powered flag; it does not carry per-record source evidence, status, publication date, cost base year, uncertainty, demand basis, alignment confidence, licence or review history.

This RFC therefore proposes:
- Add a future claim-level schema as a separate data contract.
- Preserve current data as scenario-labeled until verified record by record.
- Do not wire the schema into rendering in this RFC.
- Add tests later for schema validation, provenance completeness, non-finite values, coordinate bounds, stale sources and claim/status consistency.
- Ensure visual styling never makes scenario routes look like approved or existing infrastructure.

The accompanying `corridor-feature.schema.json` is a proposal for review, not yet an application contract.

## 10. Open questions requiring expert or public input

1. What data can PRASA, municipalities, operators and provinces publish under clear open licences?
2. What is the appropriate punctuality definition for urban, regional and long-distance passenger services?
3. Which household travel data can be shared safely, aggregated and privacy-preserving?
4. What are the correct cost reference classes for South African rail rehabilitation, new conventional rail, HSR, stations and fleet?
5. How should local economic retention, land value uplift and displacement be measured?
6. Which water and ecological data are authoritative at catchment scale?
7. What governance structure can coordinate transport, tourism, water, energy and land use without removing statutory authority or community consent?

## 11. Sources and reference standards

### South African policy and evidence
- Department of Transport, Passenger Rail RFI outcomes, 15 November 2026: https://www.transport.gov.za/wp-content/uploads/2023/02/Passenger_Rail_RFIStatement15_Nov2026.pdf
- SAnews, Draft National Rail Bill consultation, 5 December 2026; submissions due 28 February 2027: https://www.sanews.gov.za/south-africa/have-your-say-draft-national-rail-bill
- Stats SA, Domestic Tourism Survey 2025: https://www.statssa.gov.za/?PPN=P0352.1&SCH=74605&page_id=1856
- City of Cape Town, Draft Comprehensive Integrated Transport Plan 2026 Annual Update: https://www.capetown.gov.za/media/avhl4fkn/draft-citp-2026-annual-update.pdf

### Transport planning and operations
- MATSim: https://www.matsim.org/
- Eclipse SUMO, overview: https://sumo.dlr.de/docs/SUMO_at_a_Glance.html
- OpenTripPlanner: https://www.opentripplanner.org/
- GTFS: https://gtfs.org/
- Japan MLIT, Shinkansen performance: https://www.mlit.go.jp/en/tetudo/tetudo_fr2_000000.html
- SBB 2025 punctuality statistics: https://reporting.sbb.ch/en/punctuality

### Geospatial and sensor standards
- OGC API - Features: https://www.ogc.org/standards/ogcapi-features/
- OGC SensorThings API 2.0: https://docs.ogc.org/is/23-019/23-019.html
- STAC: https://www.ogc.org/standards/stac/
- OGC 3D Tiles: https://www.ogc.org/standards/3dtiles/

### Tourism and project appraisal
- OECD Tourism Trends and Policies 2026: https://www.oecd.org/en/publications/oecd-tourism-trends-and-policies-2026_3fd3cd75-en.html
- UN Tourism INSTO: https://www.untourism.int/sustainable-development/about-insto
- World Bank SDG indicator 11.2.1 metadata: https://worldbank.github.io/sdg-metadata/metadata/en/11-2-1/
- UK Homes England, reference-class forecasting / optimism bias and contingency: https://www.gov.uk/government/publications/optimism-bias-and-contingency-at-homes-england/optimism-bias-and-contingency-at-homes-england-accessible-version

---

**Review principle:** This is a research and decision-support proposal. It is not a feasibility study, environmental authorization, public mandate, engineering design or investment recommendation. Any claim of superiority over current practice must be demonstrated on a preregistered, reproducible benchmark with comparable baselines and independently checked evidence.
