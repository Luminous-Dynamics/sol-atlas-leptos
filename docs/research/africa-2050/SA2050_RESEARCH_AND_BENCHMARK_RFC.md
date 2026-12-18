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

Monitor resident satisfaction and local benefit alongside visitor numbers and spend. The current UN Tourism INSTO framework identifies 11 core issue areas: seasonality, employment, destination economic benefits, governance, local satisfaction, accessibility, energy, water, wastewater, solid waste and climate action.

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

OECD Tourism Trends and Policies 2026 emphasises destination-level management, resilience, sustainability, data and coordination across government and industry. UN Tourism's current INSTO framework supplies 11 core issue areas for destination monitoring.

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
| Destination stewardship | INSTO 11-core-area observatory | 100% of pilot destinations report all 11 areas or explain missing data quarterly | Continuous open destination observatory with resident feedback |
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
| E05 | Destination observatory | Cape Town + one Garden Route pilot scorecard | All 11 INSTO dimensions populated or missingness justified |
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


## 12. State-of-practice refresh (18 December 2026)

This section records current versions and standards checked for this RFC. Versions are time-sensitive and should be refreshed at each benchmark freeze.

| Capability | Current reference checked | Implication |
|---|---|---|
| Multimodal journey planning | OpenTripPlanner 2.10.0, released 9 September 2026 | Treat OTP as the reference routing engine; its release notes include graph-build and routing-performance improvements. Benchmark any local layer against a pinned OTP build rather than claiming generic routing superiority. |
| Strategic demand simulation | MATSim 2026.0, released April 2026 | Use a versioned MATSim model only when calibrated local OD/household data exists; never manufacture demand inputs to make a simulation run. |
| Static public transport data | GTFS Schedule best practices | Publish durable URLs and stable IDs; recommended feeds should cover at least 7 days ahead and ideally 30 days. Record feed version and source timestamp. |
| Realtime public transport data | GTFS-Realtime | Keep vehicle, trip-update and alert freshness separate from static timetable validity. |
| Flexible/rural service discovery | GTFS-Flex | Include demand-responsive and zone-based services in rural and visitor access tests where an operator publishes adequate service rules. |
| Geospatial feature access | OGC API - Features | Use queryable feature collections for corridors, stations, destinations, access points and constraints. |
| Field observations | OGC SensorThings API 2.0, published 30 November 2026 | Current interoperable option for contextualized water, weather, asset, ecological and traffic observations. |
| Earth observation catalogues | STAC 1.1.0 | Preserve asset metadata, acquisition time, processing lineage and licence; do not store only a rendered map layer. |
| Destination monitoring | UN Tourism INSTO current framework | The current framework lists **11 core issue areas**, not nine: seasonality, employment, destination economic benefits, governance, local satisfaction, accessibility, energy, water, wastewater, solid waste and climate action. All 11 require at least some monitoring, with locally selected indicators and a participatory process. |
| Uncertainty and project appraisal | UK Department for Transport TAG Uncertainty Toolkit, May 2026 | Use outside-view reference-class forecasting, sensitivity/scenario analysis and probabilistic ranges. Do not rely on a single bottom-up project estimate. |

Sources:
- OTP releases: https://github.com/opentripplanner/OpenTripPlanner/releases
- OTP docs: https://docs.opentripplanner.org/
- MATSim install/releases: https://www.matsim.org/install/
- GTFS best practices: https://gtfs.org/documentation/schedule/schedule-best-practices/
- GTFS Flex: https://gtfs.org/community/extensions/flex/
- OGC API - Features: https://www.ogc.org/standards/ogcapi-features/
- OGC SensorThings API 2.0 announcement: https://www.ogc.org/announcement/sensorthings-api-version-2-0-standard/
- STAC: https://www.ogc.org/standards/stac/
- UN Tourism INSTO Framework: https://www.untourism.int/sustainable-development/into-framework
- UN Tourism INSTO FAQ: https://www.untourism.int/sustainable-development/insto-faq
- DfT TAG Uncertainty Toolkit (May 2026): https://assets.publishing.service.gov.uk/media/6a7096412d9e185c82e5b448/tag-uncertainty-toolkit-May-2026.pdf

### South African operational baseline: do not use generic global averages

Transnet Rail Infrastructure Manager's 2026 performance publication gives a useful freight-rail operational baseline for the financial year ended 31 March 2026. It is not a passenger-rail baseline, and its definitions must be preserved exactly.

| Corridor | Train plan vs ran | OTD incl. “80s” | OTD excl. “80s” | “Asset availability: on-time arrivals (OTA)” |
|---|---:|---:|---:|---:|
| Central | 40% | 88% | 56% | 50% |
| Container | 24% | 96% | 18% | 56% |
| North | 69% | 92% | 6% | 23% |
| North-East | 71% | 82% | 36% | 52% |
| Ore | 91% | 93% | 1% | 35% |
| Cape | 75% | 97% | 70% | 36% |

The same table reports 167.72 million tonnes of freight rail. The report's on-time departure labels explicitly distinguish “including 80s” and “excluding 80s”; the meaning and exclusion rules must be clarified with the operator before comparisons. The report separately labels on-time arrivals as “asset availability”; do not silently reinterpret this as rolling-stock availability or passenger on-time arrival.

This reveals a major benchmark design requirement: report **planned-vs-operated service, punctuality with and without exception categories, arrival performance, throughput, and transit time separately**. Headline punctuality can conceal suppressed or excluded disruption.

Source: Transnet Rail Infrastructure Manager, 2026 performance publication, operational performance review, pp. 8-10: https://www.transnet.net/getFile.ashx?id=27812

Stats SA's 2025 Domestic Tourism Survey reports 29.1 million day trips, 24.5 million overnight trips and approximately R63.2 billion in domestic trip expenditure. It also reports that trip volumes declined versus 2024, despite higher expenditure, and that financial constraints were the most common reason for not travelling. This means transport/tourism proposals must test affordability and actual trip demand rather than assume infrastructure creates demand.

Source: https://www.statssa.gov.za/?PPN=P0352.1&SCH=74605&page_id=1856

Cape Town Tourism's 2025 city figures reported R24.5 billion direct visitor spend and more than 106,000 tourism-supported jobs. The city reported 11.1 million two-way airport passengers in 2025. These are destination context indicators, not evidence that a particular rail corridor will capture additional spend.

Sources:
- https://www.capetown.travel/cape-towns-visitor-economy-holds-its-ground-in-2025-growing-international-strength-and-a-clear-plan-for-what-comes-next/
- https://www.capetown.gov.za/media-and-news/growing-tourism-more-jobs-and-a-bumper-summer-season-top-the-agenda-for-the-new-term/

## 13. Benchmark protocol v0.2: prove improvement, not just activity

### 13.1 Freeze the benchmark before changing the system

Every benchmark run must record:
- benchmark ID and version;
- metric definition and calculation code hash;
- data source IDs, retrieval timestamps and immutable snapshot hashes;
- timetable/feed versions and validity intervals;
- model/tool version, configuration, machine profile and random seeds;
- train/test split and exclusion log;
- ground-truth adjudication procedure and reviewer;
- results with denominator, missingness, confidence interval and subgroup breakdown.

The test set must be frozen before tuning. Maintain a development set, a sealed holdout set and a small regression suite. If the holdout is used for tuning, retire it and create a new holdout.

### 13.2 OD test suite: expand beyond “does a route render?”

The earlier 200-case OD fixture remains a **pilot smoke-test set**, not a statistically persuasive accuracy claim. Use an 8-stratum pilot design:

| Stratum | Initial pilot cases |
|---|---:|
| Peak commute | 40 |
| Off-peak weekday | 30 |
| Weekend/leisure | 30 |
| Tourist attraction access | 30 |
| Multi-operator / transfer | 20 |
| Step-free or mobility-assistance need | 20 |
| Early/late service window | 20 |
| Disruption / replacement service | 10 |
| **Total** | **200** |

The 200 cases identify data and integration failures. For a public claim of less than 1% false-valid itineraries, use at least 300 independent, representative holdout cases with zero false-valid results as a minimum statistical screening rule; the approximate “rule of three” gives a one-sided 95% upper bound near 1% under independence. For clustered routes or repeated time windows, use cluster-aware confidence intervals and a larger sample. Do not infer subgroup performance from a small total sample.

The ground-truth set must include:
- valid itinerary cases;
- no-service / no-feasible-route cases;
- timetable boundary and calendar exceptions;
- transfer feasibility and minimum-transfer times;
- fares and fare caps where published;
- step-free path and lift status;
- walking distance and unsafe/unlit connector exclusions where evidence exists;
- operating-day, holiday and special-event schedules;
- cancelled, delayed and replacement service cases.

### 13.3 Metrics that are harder to game

1. **False-valid rate:** share of returned itineraries that are not actually operable under the frozen timetable, transfer and access constraints. A false-valid route is more serious than a route omitted by conservative filtering.
2. **Feasibility recall:** share of known feasible ground-truth options returned. Report alongside false-valid rate to expose over-conservative routing.
3. **Generalized-cost regret:** difference between the selected itinerary's generalized cost and the best feasible reference itinerary, with fare, time, reliability, transfers, walking, accessibility and user-specific constraints declared.
4. **Arrival reliability:** probability of completing the whole journey within declared time buffers, including transfer failure. Do not substitute single-train punctuality.
5. **Accessibility opportunity:** population-weighted jobs, schools, clinics and visitor assets reachable within 30/45/60 minutes, disaggregated by income, age, disability and settlement type.
6. **Equity gap:** distribution of access and generalized cost between population groups; report absolute and relative gaps.
7. **Feed quality:** static feed validity horizon, update interval, realtime age, missing entities and source outage. GTFS best practice recommends at least 7 days and ideally 30 days of upcoming service in static feeds.
8. **System performance:** graph build time, query p50/p95 latency, memory, throughput and cold-start behaviour on a published machine profile.
9. **Resilience:** itinerary degradation under service disruption, lift outage, route closure, flood/fire and timetable replacement scenarios.
10. **Calibration:** out-of-sample passenger/freight demand error, prediction-interval coverage and post-opening benefit realisation.
11. **Destination outcomes:** all 11 INSTO core areas, including resident satisfaction and accessibility, not merely arrivals and spend.
12. **Environmental limits:** lifecycle energy/emissions, basin water balance, environmental flows, wastewater, biodiversity and cumulative impacts.

### 13.4 Proposed thresholds (hypotheses to test, not existing performance)

| Metric | Pilot acceptance | Mature-system ambition |
|---|---|---|
| Claim/status integrity | Zero scenario records rendered as operating/approved | 100% decision-critical claims source-linked, time-stamped and reviewable |
| False-valid itineraries | Zero in the first 200 manually reviewed cases; any failure triggers root-cause analysis | <1% on independent representative holdout with confidence bounds |
| Feasibility recall | Report baseline; investigate all false negatives | >=98% for supported modes/data, without relaxing false-valid constraint |
| Generalized-cost regret | Establish baseline against independent reference routes | Median <=5%; p95 <=15% for supported, fully evidenced cases |
| Query latency | Record p50/p95 on published hardware | p95 <=2 s on the declared pilot graph and hardware; scale tests separately |
| Static feed horizon | Report per operator; flag <7 days as warning | 7 days minimum, 30 days preferred where operator can publish it |
| Data/provenance coverage | 100% of P0 decision-critical feature fields have explicit values or explicit “unknown” | 100% with immutable source and revision history |
| Destination observatory | Baseline all 11 INSTO issue areas or publish named gaps | Regular, participatory monitoring with locally relevant measures |
| Cost/schedule calibration | Publish P50/P80 only when reference class and scope are defensible | P80 exceedance rate approaches 20% across sufficiently large comparable outturn samples |
| Accessibility/equity | Baseline all pilot cohorts; no aggregate-only reporting | Demonstrable improvement in worst-served cohorts without worsening protected groups |
| Environmental gate | No unresolved critical water, biodiversity, heritage or rights issue progresses | Independent monitoring continues after commissioning |

The generalized-cost regret and 2-second p95 figures are proposed engineering targets. They are not claims that OTP or any current vendor performs at these exact values. A comparison must run the same inputs, network snapshot, hardware and request mix.

### 13.5 Statistical and governance rules

- Report sample size and 95% confidence intervals; publish denominators and missingness.
- Use paired comparisons on identical inputs and data snapshots.
- Use ablations to establish which added layer caused an improvement.
- Include adverse and negative-control scenarios.
- Separate model accuracy from user satisfaction and real-world service outcomes.
- Maintain an independent adjudication process for disputed ground truth.
- Never tune thresholds after observing sealed holdout results without retiring that holdout.
- Do not turn a failed safety, legal, water, biodiversity or rights gate into a positive weighted score.

## 14. Revised destination observatory: 11 INSTO core issue areas

The current UN Tourism INSTO framework identifies 11 core issue areas and requires observatories to monitor all at least to some extent. The current issue list is:
1. Tourism seasonality.
2. Employment.
3. Destination economic benefits.
4. Governance.
5. Local satisfaction.
6. Accessibility.
7. Energy management.
8. Water management.
9. Wastewater management.
10. Solid waste management.
11. Climate action.

UN Tourism's FAQ also makes clear that indicators should be context-specific and participatory. The programme must therefore avoid imposing one globally fixed number for every destination.

## 15. Further work packages

- **E11 - Rail service reliability baseline:** import Transnet/PRASA published metrics with definitions and exclusions preserved; do not merge passenger and freight metrics.
- **E12 - GTFS feed audit:** identify authoritative feed availability, service calendars, validity horizon, persistent IDs and real-time status for each pilot operator.
- **E13 - Accessibility routing audit:** test wheelchair, reduced-mobility, child, luggage and late-night journeys; verify real station-path and lift data rather than assuming OSM completeness.
- **E14 - Destination observatory alignment:** revise all destination sheets from nine to 11 INSTO issue areas and create resident-feedback and data-gap reporting.
- **E15 - Model calibration ledger:** record training/calibration/holdout partitions, random seeds, error metrics and prediction-interval coverage for every MATSim/SUMO or economic model.
- **E16 - Project outturn library:** create a normalized dataset of completed South African rail, port, station, road and water projects; record original and final scope, price base, schedule and cost outcomes.
- **E17 - Offline OD benchmark evaluator:** dependency-free Python tool that calculates false-valid rate, feasibility recall, route precision, generalized-cost regret, p50/p95 latency, per-stratum results and Wilson intervals. Requires frozen, independently adjudicated CSV inputs; its synthetic fixture is test-only and is not South African performance evidence.
- **E18 - GTFS Schedule source intake:** a local offline feed auditor that checks core tables, identifiers, referential integrity, service calendars, GTFS time formats, stop-time chronology, date horizon and SHA-256 snapshot identity. It has 13 synthetic-fixture tests; no South African feed has yet been qualified.
- **E19 - South African source-quality reconciliation:** preserve unresolved Transnet KPI inconsistencies and request operator clarification; don't silently correct likely source errors.
- **E20 - Mobility Data Environment alignment:** align Sol Atlas with Gauteng's proposed neutral multi-operator Mobility Data Environment, avoid duplicating the government's statutory role, and focus on open standards, provenance, quality gates and model calibration.

---

**Updated review principle:** The project should compete on measured end-to-end public outcomes and transparent evidence, not on novelty of algorithms or presentation. Adopt mature standards and tools, build South African data capability, publish benchmark fixtures, and let independent results determine whether an enhancement is better.


## 16. Offline OD evaluator implementation

The draft branch now contains `scripts/analyze_od_benchmark.py`, a standard-library-only evaluator and `scripts/tests/test_analyze_od_benchmark.py`. It computes:
- false-valid rate over returned routes;
- feasibility recall over ground-truth feasible cases;
- route precision over returned routes;
- generalized-cost regret only where candidate and reference costs are both supplied;
- p50/p95 latency and stratum-level breakdowns;
- two-sided 95% Wilson intervals for binomial rates.

The test fixture in `scripts/tests/fixtures/od-benchmark.synthetic.csv` is deliberately synthetic. Eleven local tests passed against the evaluator and fixture. This verifies arithmetic and input-validation behaviour, not real-world routing quality. Do not use the tool to claim South African operator performance until cases have source-backed origin/destination/time constraints, frozen timetables/fares, independent route adjudication and dataset snapshot hashes. Store any real run with `benchmark-run-0.1.schema.json`.


## 17. South African mobility source-readiness audit

The source-readiness inventory is stored at `docs/research/africa-2050/data/sa-mobility-source-readiness-2026-12.json`. It distinguishes operator-published timetables, official aggregate reporting, draft government plans, annual reports and community data.

The important discovery is the Gauteng Integrated Implementation Plan 2026-2030, which proposes a Provincial Mobility Data Environment as a neutral integration layer for route/timetable data, live operations, demand/utilisation, fares/revenue and service quality/safety. It describes integration with existing operator systems and acknowledges institutional fragmentation and variable data quality. This is a proposed policy project; it is not evidence that a production platform is already operating.

**Strategic response:** Sol Atlas should not propose a competing provincial platform. It can contribute an open, vendor-neutral evidence model, source-quality tooling, reproducible benchmark methods and interoperability adapters that complement the public-sector data environment if government/operator owners choose to adopt them.

### Initial source readiness

| Source | What is actually available | What remains unverified |
|---|---|---|
| PRASA | Official schedule webpage and official schedule-update announcements | Stable public GTFS/GTFS-RT export, all-network feed coverage, live operations, fare and accessibility completeness |
| Gautrain | Official annual report with FY2025/26 matched rail trips, headway statements and feeder-service information | Official GTFS/GTFS-RT feed, machine-readable fare/pathway data and trip-level operational records |
| Operation Vulindlela / National Treasury | National PRASA passenger journey and punctuality aggregate | Metric definition, line-level denominator, tolerance and cancellation treatment |
| Transnet RIM | Official corridor-level freight KPI table and narrative | Reconciled aggregate targets/volumes and full metric dictionary |
| Gauteng IIP | Proposed Mobility Data Environment architecture and governance considerations | Implementation status, selected standards, procurement, data-sharing permissions and actual feeds |
| Community `za_transit` repository | Community-reported South African GTFS/KML work | Exact feed snapshot, commit, licence, route coverage, freshness, canonical validator output and operator confirmation |
| Stats SA | Official domestic day/overnight trips and expenditure | OD/mode cross-tabs suitable for corridor demand modelling |
| City of Cape Town | Draft transport plan and rail status snapshot | Current operator timetable, per-trip execution, cancellation, realtime and accessibility records |

A current official PRASA timetable page is available, but a stable public machine-readable GTFS/GTFS-Realtime feed was **not verified in this research pass**. This is not a claim that no feed exists. The community repository is not operator-authoritative and must be assessed feed by feed.

### Gauteng's EASI mobility paradigm

The Gauteng IIP's EASI hierarchy is important: **Enable, Avoid, Shift, Improve**. The planning order should be:
1. Enable access to opportunities and services.
2. Avoid unnecessary travel through land-use integration, proximity, digital access and service co-location.
3. Shift journeys to efficient public transport, walking and cycling.
4. Improve the efficiency, safety, accessibility and emissions performance of the remaining motorized travel.

This reverses an infrastructure-first default. A successful project may sometimes be a land-use, service-location, digital-access or timetable intervention—not a new railway.

Source: Gauteng Provincial Government, Integrated Implementation Plan 2026-2030, final October 2026: https://gautengonthemove.co.za/wp-content/uploads/2026/11/IIP-Full-IIP_ReportFB_30102026_v6_Clean.pdf

## 18. Transnet source-quality anomaly register

The separate machine-readable anomaly register is `docs/research/africa-2050/data/transnet-2026-quality-findings.json`. It records six items that should be reconciled with the publisher before these KPIs are used as investment rankings or a performance league table.

1. **Target discrepancy:** the KPI table shows a freight rail target of 168 Mt, while the narrative says 167.72 Mt was 7.2% below 180.64 Mt. The actual volume is repeated, but target bases differ. The arithmetic is approximately 0.17% below 168 Mt versus 7.15% below 180.64 Mt.
2. **Ore volume magnitude:** the narrative states 586.0 Mt for Ore Corridor while network total is 167.72 Mt. This is internally impossible as a subset of the total. A decimal/units error is possible, but no correction (e.g. 58.60) is assumed.
3. **OTD categories:** “including 80s” and “excluding 80s” diverge substantially. The report extract does not define “80s”, exclusions or denominator.
4. **OTA label:** the report calls the measure “Asset availability: On time arrivals (OTA)”. Preserve this exact label until Transnet defines it; do not reinterpret as fleet availability or passenger punctuality.
5. **Third-party train operator target:** a 56.01 Mt target has no actual value shown while the narrative says TFR was the sole TOC during the year. Its scope needs explanation.
6. **Maintenance sign convention:** a maintenance line appears negative in the operating-cost table while capitalized maintenance is also discussed. Accounting treatment and scope need clarification.

**Policy:** preserve source value, source label, page/table, snapshot and derived calculations separately. No guessed corrections. A source-quality anomaly should block comparative ranking when it affects the denominator, scope or unit.

Source: Transnet Rail Infrastructure Manager, 2026 Operational Performance Review: https://www.transnet.net/getFile.ashx?id=27812

## 19. GTFS Schedule intake auditor

The branch now includes:
- `scripts/audit_gtfs_schedule.py`
- `scripts/tests/test_audit_gtfs_schedule.py`
- `docs/research/africa-2050/GTFS_FEED_AUDIT.md`

The tool is dependency-free and offline. It captures the SHA-256 of the exact feed ZIP, audits core GTFS Schedule tables/columns, identifiers and foreign keys, calendar references/date horizon, coordinates, stop-sequence uniqueness, GTFS times (including post-midnight times such as 25:00:00) and chronology by stop_sequence. It warns when estimated schedule coverage is below 7 days and when 7-30 days is available, reflecting GTFS best-practice guidance.

**13 local synthetic tests passed.** They test the code and fixtures only; they do not qualify any real South African feed. The tool explicitly does not validate every optional table, fares, pathways, transfers, accessibility semantics, realtime, operational truth or feed licensing. Use MobilityData's canonical GTFS Validator as the full conformance validator: https://github.com/MobilityData/gtfs-validator

### Realtime target definitions

Where an operator publishes GTFS-Realtime, measure:
- feed refresh interval separately from entity age;
- Trip Updates and Vehicle Positions age;
- Service Alerts age;
- entity completeness, invalid references and feed outage duration.

Current GTFS-Realtime best-practice guidance recommends frequent refreshes (commonly 30 seconds or less), Trip Updates/Vehicle Positions no older than 90 seconds and Service Alerts no older than 10 minutes. These are **targets for a feed that exists**, not claims that any South African operator currently publishes such a feed.

Sources:
- GTFS Schedule best practices: https://gtfs.org/documentation/schedule/schedule-best-practices/
- GTFS-Realtime best practices: https://gtfs.org/documentation/realtime/realtime-best-practices/
- MobilityData GTFS Validator: https://github.com/MobilityData/gtfs-validator

## 20. Revised benchmark programme priorities

The key bottleneck is now source integrity and coverage rather than algorithm novelty. The next benchmark sequence should be:

1. Obtain one real, legally reusable, date-stamped GTFS feed (official first; community-derived only with a distinct trust label).
2. Run the focused local intake auditor and MobilityData's canonical validator; archive the exact ZIP, SHA-256, validator version/report and licence.
3. Reconcile every route/trip with the operator's currently published schedule and service-day exceptions.
4. Create a manually adjudicated pilot OD set with exact departure dates/times, fares, transfer rules and accessibility requirements.
5. Compare OpenTripPlanner on the same frozen network, feed snapshot and hardware. Only add local code if a reproducible baseline gap is demonstrated.
6. Publish missingness, feed freshness and confidence bounds; refuse passenger-facing “valid” results when essential timetable/access data is unknown.

This sequence can run locally. It does not require waiting for the full application CI runners.



## 21. Local verification snapshot (18 December 2026)

A local, runner-independent verification pass was executed against the working copies of the three offline tools and their synthetic fixtures:

| Tool | Tests passed | What was verified |
|---|---:|---|
| Corridor evidence validator | 10 | Valid example, scenario/operational contradictions, gate progression, cost ordering, source ID resolution, surveyed geometry and malformed-record handling |
| OD benchmark evaluator | 11 | Denominators, false-valid/recall/precision, generalized-cost regret, percentiles, strata, Wilson interval and invalid input controls |
| GTFS Schedule intake auditor | 13 | Required files, IDs/foreign keys, timetable horizon, time syntax, post-midnight times, chronology, stale/future coverage and SHA-256 |
| **Total** | **34** | **Local synthetic-fixture tests only** |

Commands used:
```bash
python -m unittest discover -s scripts/tests -v
```

The tests were executed from local working copies in the current research environment. No CI/GitHub Actions result is implied by this table. Synthetic fixtures deliberately do not contain real South African schedules or route ground truth. The next evidence milestone remains acquisition and legal qualification of a real operator/community feed, followed by the canonical MobilityData validator and manual operator reconciliation.


### E21-E24: accessibility integrity and lived-service benchmarks (18 December 2026)

- **E21 - Independent accessibility universe manifest:** declare complete origin/opportunity universes, mode/time cohort membership, source snapshots, licences, route-engine versions and configuration digests. Bind the exact matrix bytes by SHA-256; detect omitted/extra origins and pairs; enforce common-known coverage both overall and per equity group; require documented independent review before decision use. The manifest test suite now contains 26 synthetic adversarial cases. Seventeen were reported passing in an earlier isolated local run; nine additional tests (including routing-source parity and schema validation) were added afterwards and have not yet been executed against the exact latest branch head.
- **E22 - Multidimensional transport poverty:** report time, affordability, safety, first/last-mile effort, step-free continuity, service availability and crowding separately before considering any locally calibrated composite. Do not use preference weights from a small local sample as national constants.
- **E23 - South African population frame:** use Stats SA's Ward-level Small Area Population Estimates 2022 as a candidate first pilot population frame, explicitly retaining its 2020 ward boundary vintage and its methodological limitations. Evaluate access to the Small Area Layer separately; do not imply it is a freely downloadable national fine-grid dataset.
- **E24 - Observed reliability calibration:** keep R5's departure-time travel-time percentiles distinct from real-world on-time performance. Where operator AVL, cancellations and observed trip data can legally be obtained, calibrate predicted journey-time distributions and publish empirical coverage by time period, mode, geography and equity group.

Research updates:
- The June 2026 South African transport-poverty paper applies its framework to the 2020 National Household Travel Survey and estimates approximately 15 million people affected. Treat this as study evidence tied to the 2020 survey—not a 2026 population count or an input population layer.
- An April 2026 Soweto stated-preference study used 201 interviews and found safety valuations dominated the tested travel-time changes; its authors state the survey data cannot be shared. This supports separate safety measurement and local preference elicitation, not direct nationwide transfer of willingness-to-pay coefficients.
- Conveyal's published methodology uses regular grids to address aggregation problems, supports regional analysis up to five million cells, and documents assumptions of perfect service reliability, complete schedule information and boarding without crowding/accessibility constraints. Sol Atlas should integrate R5 as a baseline and complement it with observed reliability, fares, safety, capacity and step-free evidence—not claim to replace its routing engine.


- **E25 - Gauteng pilot source acquisition:** build and maintain a source-readiness inventory for Stats SA ward estimates, DBE ECD/school registers, GCRO/OSM health and transport layers, GCRO Quality of Life waves, municipal GIS, operator timetable/fare/AVL data, safety observations and spatial jobs. All sources remain in discovery or secondary-candidate status until file hashes, licences, vintages, scope and data fields are checked. The accompanying plan documents specific stale/partial sources and pilot stop conditions.


### E26-E27: provenance-complete routing comparison and observed calibration

- **E26 - Accessibility manifest 0.2:** bind built graph snapshot hashes and router configuration hashes, plus exact street-network, schedule, realtime, fare, accessibility and operational-observation source snapshots. Require the same declared routing inputs for both candidate and reference. The draft 0.1 schema was replaced with version 0.2 because this is a breaking contract update.
- **E27 - Observed travel-time quantile calibration:** add a paired evaluator for p50/p90 predictions versus actual completed journeys. Measure quantile coverage, p90 exceedance, p50 error/bias, pinball loss, candidate/reference skill and per-stratum calibration. The new fixture and tests are synthetic; no real operator AVL or journey log has been ingested.


- **E28 - Survey-grounded local equity context:** qualify the GCRO Quality of Life Survey 2023-2024 Round 7 (DOI 10.25828/v2ky-v879; CC-BY; ward-level lowest aggregation; DataFirst login required for microdata). Use its transport, safety, disability, education, employment and income modules with survey weights, strata and clusters. Treat it as sample survey context—not population census, observed OD journeys or operator service data.
- **E29 - Versioned ward geometry:** qualify GCRO's direct Municipal Demarcation Board Gauteng 2020 ward-boundary ZIP as the matching geometry candidate for Stats SA's 2022 ward estimates. Record hashes, CRS and explicit future-boundary crosswalks before joining. File bytes have not yet been acquired in this environment.
