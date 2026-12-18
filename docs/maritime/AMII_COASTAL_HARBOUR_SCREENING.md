# AMII coastal and harbour candidate screening

**Status:** research prototype / draft  
**Owner:** Sol Atlas core  
**Branch:** `research/amii-evidence-gated-site-screening-v0-1`  
**Decision scope:** advance a candidate to detailed feasibility only

## 1. Purpose and non-goals

This document defines an evidence-gated screening contract for the Luminous Adaptive Maritime Infrastructure (AMII) programme.

The code in `sol-atlas-core::port_screening` is a deterministic decision helper. It is not a GIS engine, environmental impact assessment, hydrographic certification system, safety case, permit authority, investment model, or construction approval.

Its strongest outcome is `ReadyForDetailedFeasibility`. That outcome means only that the required screening evidence has been supplied in the expected form. Qualified specialists and competent authorities must still perform and approve all subsequent studies and authorisations.

The module intentionally has no weighted candidate score. A strong cargo forecast must not compensate for irreplaceable habitat, unlawful land access, unsafe navigation, inadequate water or unresolved material rights impacts.

## 2. Required hard gates

Every candidate requires an assessment for each gate:

1. **Marine ecology** — protected and irreplaceable receptors, seasonal baselines, cumulative effects, fisheries and coastal processes.
2. **Legal land rights** — tenure, servitudes, communal rights, access, planning and a lawful authorisation pathway.
3. **Hydrographic adequacy** — survey quality, coverage, horizontal and vertical reference, uncertainty, approaches, berth pocket and seabed.
4. **Metocean and coastal processes** — waves, currents, tide, storm surge, shoreline change, sediment, scour and overtopping.
5. **Geotechnical and structural** — stratigraphy, foundation capacity, settlement, liquefaction, scour and constructability.
6. **Navigation and operability** — vessel envelope, approach, turning, manoeuvring, under-keel clearance, pilotage, tug availability and weather limits.
7. **Cargo demand** — commodity-specific origins/destinations, vessel calls, seasonality, committed versus speculative volume and customer evidence.
8. **Rail and logistics** — actual path capacity, cycle time, axle load, terminals, freight cost, access rights and competing ports.
9. **Utilities, water and energy** — lawful drought-resilient water, wastewater, power, storage, fuels and outage resilience.
10. **Community and heritage** — fishing access, livelihoods, cultural heritage, participation, grievance, remedy and rights-holder evidence.

A failed hard gate excludes the candidate from the current footprint/design. Unknown evidence remains incomplete. Conflicting evidence must be reconciled. A gate cannot pass without one or more decision-grade evidence receipts.

## 3. Evidence receipt contract

Each receipt requires:

- stable identifier;
- HTTPS source URI;
- source/data version;
- SHA-256 string (64 hexadecimal characters);
- acquisition timestamp;
- optional validity expiry;
- spatial scope;
- horizontal CRS;
- vertical datum;
- uncertainty statement;
- named custodian;
- independent reviewer distinct from custodian;
- explicit status.

The current Rust helper validates metadata completeness, digest syntax, timestamps, expiry and reviewer separation. It does **not** calculate the digest from source bytes, validate a signature, retrieve the source, or verify custody. Production integration must perform those functions in the evidence store and pass verified metadata to this helper.

For non-spatial documents, use explicit values such as `spatial_scope = "not spatial"`, `horizontal_crs = "not applicable"` and `vertical_datum = "not applicable"`. Never leave those fields blank.

## 4. Decision semantics

| Decision | Meaning |
|---|---|
| `Exclude` | At least one required hard gate failed. |
| `Conflicted` | Duplicate or contradictory gate/evidence state requires reconciliation. |
| `Incomplete` | A gate, receipt, current validity, provenance field or independent review is missing or insufficient. |
| `ReadyForDetailedFeasibility` | All mandatory gates pass with decision-grade receipts; proceed to the next study stage only. |

Failure takes precedence over unknown or conflict because a known hard exclusion cannot be rescued by additional positive evidence. Duplicate assessment/receipt identifiers are returned as conflict before ordinary gate evaluation.

An expired receipt is not silently refreshed. The data owner must publish a new version and preserve the supersession lineage.

## 5. Candidate register — study areas, not selected footprints

The regional comparison should preserve these distinct alternatives:

- North of Port Nolloth — preliminary greenfield search area identified in CSIR material; not georeferenced or cleared.
- Kleinsee / broader coastal alternatives — independent challenger search area; land and renewable-energy allocations need verification.
- Hondeklipbaai — community/small-harbour and possible regional alternative, requiring its own suitability analysis.
- Port Nolloth brownfield — existing harbour/community infrastructure comparator.
- Saldanha Bay and the Sishen–Saldanha corridor — mandatory heavy-bulk brownfield control.
- Ngqura–Coega — mandatory deepwater and industrial brownfield control.
- Richards Bay and Durban — South African cargo-routing/network comparators.
- Walvis Bay and Lüderitz — international routing comparators, not South African build sites.
- Do-nothing / existing-system optimisation — mandatory investment alternative.
- Boegoebaai Point — ecological negative-control case. The CSIR specialist assessment has identified the Point as highly sensitive / likely irreplaceable; do not use a weighted score to offset that exclusion. Wider regional alignments must be assessed separately and must not be described as cleared.

No coordinate, parcel or construction footprint is asserted by this register. The regional markers must be georeferenced from source maps with scale, CRS and positional uncertainty before overlay analysis.

## 6. Common survey and model contract

Screening datasets are not design datasets. Each candidate must use the same scope, datum, confidence and acceptance specification.

### Hydrography

As of 18 December 2026, the IHO catalogue lists S-44 Edition 6.2.0 (October 2024) as the current published edition. Edition 6.3.0 is listed among draft publications awaiting Member State approval; IHO Circular Letter 66/2026 (9 November 2026) called for approval. Use the edition in force for the contracted survey, record the edition and order explicitly, and monitor formal adoption rather than treating a draft as binding. The hydrographic authority and survey lead may require more stringent national / site-specific specifications. Record horizontal CRS, chart/vertical datum, tide correction, sounding density, coverage, uncertainty, equipment, calibration, environmental conditions, processing and independent check results. Produce S-102-compatible bathymetric products where applicable. Regional GEBCO grids, chart screenshots and the 20 m isobath are screening context only; none establishes a safe approach or berth.

### Metocean and coastal processes

Specify local wave, wind, tide, water-level, current and storm-surge observations. Combine measured data with calibrated hindcasts and climate ensembles. Record sea-state directional skill, data completeness, sensor calibration, datum, uncertainty, storm coverage and out-of-sample validation. Include longshore sediment transport, seasonal shoreline movement, scour, channel siltation, dredge disposal and updrift/down-drift effects.

### Geotechnical and structural

Use marine geophysics, boreholes, CPTu and laboratory testing suitable for the foundation and dredging concepts. Record stratigraphy, sample recovery, soil/rock strength, groundwater, settlement, liquefaction, scour and uncertainty. Screening-level unit rates are not bankable construction estimates.

### Ecological and social baseline

Complete seasonal marine and terrestrial studies by independent specialists. Map protected areas, benthos, fish nurseries, seals, birds, intertidal habitats, dunes, wetlands, fisheries, access routes, cultural heritage and cumulative effects. Record survey effort, season, detection probability, taxonomy, sensitivity and spatial uncertainty. Consultation counts are not consent; record rights, dissent, material effects and remedies.

### Cargo and corridor

Separate ore, energy derivatives and multipurpose cargo cases. Distinguish contracted, probable and speculative throughput. Include vessel class, draft, LOA, berth occupancy, weather downtime, shipper offtake, commodity origin/destination, train paths, axle load, cycle time, freight rates, storage and competing port alternatives. No speculative hydrogen volume belongs in the bankable base case. Status caveat: TNPA published the Boegoebaai port-and-rail market-research RFP on 29 May 2025; the tender record now shows it as awarded. The Northern Cape Premier's 26 February 2026 address subsequently said a market-demand study had been completed. These statements are chronologically compatible, but the final study itself has not been reviewed in this programme. Obtain the deliverable, scope, assumptions, demand scenarios, customer validation and any binding offtake / rail arrangements; a completed study is not a signed cargo commitment.

### Water and energy

The Northern Cape is water-constrained. A technically capturable water source is not necessarily legally, socially or ecologically available. Record licensed allocation, drought yield, existing users, environmental flows, water quality, desalination energy, brine dispersion, wastewater recovery, storage and N-1 reliability. Do not assume an Orange River diversion or artificial freshwater river.

## 7. Elevation requirement for the highland city

The user's fixed planning constraint is that the core city must be above 200 m AMSL. This is independent of coastal-port design levels.

For site screening, use a DEM and local vertical datum only as preliminary evidence. Before land selection, verify parcel and critical-facility elevations with survey-grade topography tied to a stated vertical datum and transformation to AMSL. Report uncertainty and ensure the threshold is met after uncertainty allowance, not only by a coarse grid-cell mean.

The 200 m rule does not eliminate pluvial flooding, river floods, slope instability, wildfire, heat, drought or access disruption. Those need separate hazard assessments.

## 8. Industry benchmark compatibility

Do not invent a replacement for established benchmarks:

- World Bank / S&P CPPI: port-level container ship time in port. Reproduce its definitions before comparing with rankings.
- UNCTAD TrainForTrade Port Performance Scorecard: broader finance, human resources, vessel/cargo, gender and environmental indicators.
- IMO Maritime Single Window and Port Call Optimization Guide: interoperable port-call information exchange.
- IHO S-100 products: hydrographic and maritime data interoperability.
- PIANC climate-adaptation guidance: staged vulnerability, risk and adaptation planning.

AMII should extend these with openly defined measures for service continuity, recovery, rail/corridor delivery, ecological constraints, evidence provenance and whole-life cost. Keep each dimension visible; no composite score should hide a hard failure.

## 9. Required negative controls and tests

The Rust unit tests cover:

- all mandatory gates passing advances only to detailed feasibility;
- ecological failure is non-compensatory;
- missing/unknown gates remain incomplete;
- conflicting and duplicated gate assessments are conflicts;
- missing, provisional, expired or future-dated receipts cannot close a gate;
- custodian cannot independently review its own receipt;
- malformed digest syntax cannot close a gate;
- duplicate receipt IDs are conflicts;
- Boegoebaai Point negative-control case remains excluded;
- empty candidate ID is incomplete.

These are unit-test fixtures, not proof of environmental, legal, navigational or engineering validity. Additional integration, property-based, fuzz, geospatial-boundary and independent domain-expert tests are required.

## 10. Next research milestones

1. Georeference CSIR alternative markers and record positional error.
2. Obtain authoritative GIS layers and land/communal rights information.
3. Run consistent regional environmental and coastal-process screens.
4. Commission common-scope hydrographic, metocean and geotechnical survey specifications.
5. Extract and reconcile Transnet port/rail operations data for Saldanha and Ngqura controls.
6. Develop three cargo-specific whole-life models: heavy bulk, energy export and multipurpose.
7. Implement evidence-byte hashing, signature verification, revocation and supersession in the Mycelix evidence layer.
8. Add a read-only S-100 data adapter; do not connect to live port OT or issue navigation/berth clearances.
9. Validate harbour physics against physical-model and field data before claiming predictive performance.

## References

- IHO Standards in Force: https://iho.int/en/s-100-standards-in-force-0
- IHO S-44 current published catalogue: https://iho.int/en/standards-and-specifications
- IHO Draft Publications (S-44 Ed.6.3.0 pending approval): https://iho.int/en/draft-publications
- IHO Circular Letter 66/2026, S-44 Ed.6.3.0 approval request: https://iho.int/uploads/user/circular_letters/eng_2026/CL66_2026_EN_v1.pdf
- IHO Standards and Specifications: https://iho.int/en/standards-and-specifications
- World Bank CPPI and methodology: https://www.worldbank.org/en/topic/transport/publication/cppi
- UNCTAD Review of Maritime Transport 2026: https://unctad.org/publication/review-maritime-transport-2026
- IMO Maritime Single Window: https://www.imo.org/en/ourwork/facilitation/pages/maritimesinglewindow-default.aspx
- IMO/IAPH/IHMA Port Call Optimization Guide: https://greenvoyage2050.imo.org/port-call-optimization-guide-launched-at-imo/
- PIANC ongoing working groups: https://www.pianc.org/ongoing-working-groups/
- South Africa National Coastal Management Programme 2026–2031: https://www.gov.za/sites/default/files/gcis_document/202610/55542gon8009.pdf
- CSIR Boegoebaai Strategic Environmental Assessment: https://www.csir.co.za/work-with-us/services-and-testing/environmental-management-services/strategic-environmental-assessment/boegoebaai-port
- Transnet annual results: https://www.transnet.net/AnnualResults


### Market-demand source trail update (18 December 2026)

TNPA's e-tender record lists RFP TNPA/2025/03/0002/92645/RFP, published 29 May 2025 for Boegoebaai port-and-rail market research, as Awarded. The Northern Cape Premier's 26 February 2026 address states that a market-demand study was completed. The procurement chronology is consistent with the completion statement. The final study's contents, model assumptions, cargo commitments and independent validation remain to be obtained and reviewed before demand can close an investment gate.

- TNPA tender record: https://transnetetenders.azurewebsites.net/Home/TenderDetails?Id=92645
- Northern Cape Premier, 26 February 2026: https://www.gov.za/news/speeches/premier-zamani-saul-northern-cape-state-province-address-2026-26-feb-2026
