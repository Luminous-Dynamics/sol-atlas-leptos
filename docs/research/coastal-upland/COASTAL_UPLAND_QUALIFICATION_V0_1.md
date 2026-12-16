# Coastal Upland Qualification — Application Profile v0.1

**Status:** research profile / not a site approval  
**Parent:** CityMaker #549  
**Tracking:** COASTAL-UPLAND-PILOT-001 #1014  
**Candidate regions:** Parawa (SA), Central Coast hinterland (TAS), Maldonado (UY)

## 1. Purpose and claim boundary

This profile specifies how Sol-Atlas should apply its existing evidence-first site-selection, GIS, uncertainty, decision-assurance and value-of-information owners to coastal-upland refuge discovery.

It does not introduce a new GIS engine, water solver, Pareto implementation, hydrological model, geostatistical predictor or legal authority. It composes #129/#130/#131/#135, #206, #727, #761, #886, #990, #997, #1009 and #214.

The intended output is a set of evidence-qualified candidate polygons and explicit reasons for REJECT, ABSTAIN, INVESTIGATE, CONDITIONAL or RECOMMEND. A screen-positive polygon is not a parcel recommendation, planning approval, environmental clearance, engineering design or land/water right.

## 2. Research hypothesis

A multi-resolution, proof-carrying geographic workflow can reduce false-positive site recommendations and the cost of deciding what to investigate next, compared with ordinary weighted-overlay screening, while retaining auditable uncertainty and public-interest constraints.

The hypothesis is not that Sol-Atlas has already beaten GIS industry tools. The benchmark must be run against matched baselines and independently reviewed.

## 3. Discovery envelope

Initial exploration parameters (configurable; not standards):
- conservative elevation lower bound >200 m above a stated vertical datum;
- target open-ocean shoreline distance 2–10 km, with sensitivity bands 1–5 km and 5–15 km;
- at least 100 ha contiguous candidate area after exclusions, with 50 ha and 250 ha sensitivity cases;
- preferred construction terrain <=8 degrees; 8–12 degrees reported separately as conditional; steeper terrain not automatically impossible but requires separate engineering evidence;
- primary candidate surface must be a bare-earth DTM. DSMs and point-cloud products can support context but must not silently substitute for a DTM.

A mountain summit, regional land system, sample vineyard or administrative region cannot stand in for a contiguous, legally available, surveyed parcel. Distances are computed from declared geometry to a versioned shoreline representation in a suitable projected or geodesic operation with documented error.

## 4. Candidate profiles and present evidence

### 4.1 Parawa / Fleurieu Peninsula, South Australia

The Parawa Land System report describes a mapped land system of approximately 120.7 km² and plateau summit surfaces around 220–370 m. A Foggy Hill vineyard site is documented at roughly 300–350 m and approximately 8 km from the Southern Ocean. These are useful geographic screening facts; neither establishes that 100 contiguous hectares are available or developable.

The Fleurieu is within a regulated water-management context: the Western Mount Lofty Ranges (WMLR) prescribed area extends down to the Fleurieu Peninsula, with surface and groundwater managed under the WMLR Water Allocation Plan (WAP); McLaren Vale has a separate groundwater WAP. South Australia's 2026 Annual Water Security Update reports a declining 1986–2025 rainfall trend in the WMLR and declining streamflow trends at monitored sites in the Myponga and Yankalilla catchments. It reports that surface water is the predominant WMLR source (83% of regional water use in the period described), that water resources are overallocated in many areas, and that the WAP amendment process is expected to conclude in **2029**. It also identifies declining water-dependent ecosystems and the need to review low-flow/environmental-flow provisions. The broader region needed emergency rural drinking-water support in 2025. These are regional and monitoring-site indicators, not proof that a specific Parawa parcel lacks water, but they make lawful additional allocation, catchment-specific yield and month-by-month drought resilience P0 gates.

**Current disposition:** INVESTIGATE. Best documented geometry of this initial set; water rights, sustainable catchment yield, title, ecological condition and parcel-scale DTM coverage remain unqualified.

### 4.2 Central Coast hinterland, Tasmania

The agricultural hinterland south of Penguin/Ulverstone is a comparison region. Tasmania's LIST LiDAR index is queryable and can identify project coverage and metadata. An index entry or statewide coverage percentage does not prove that a target polygon has appropriate bare-earth terrain data.

**Current disposition:** INVESTIGATE. Need exact AOI, tile-footprint query, DTM classification, acquisition date, vertical datum, source rights, soil/water/hazard/tenure overlays.

### 4.3 Maldonado / Sierra de las Ánimas, Uruguay

Use as an external-jurisdiction and climatic-transfer comparator. Elevated ridges are not equivalent to large gentle-slope buildable platforms. Protected landscape, stream corridors, water-source protection, planning rules and local community/heritage processes must be resolved.

**Current disposition:** INVESTIGATE. No verified qualifying parcel geometry is currently established.

### 4.4 Oncol / Los Ríos, Chile

Keep as an ecological/geographic reference and negative-control region where protected native forest and biodiversity constraints should not be treated as development opportunity. Do not infer a right to build from nearby elevation or coastal distance.

**Current disposition:** REJECT any protected-area or prohibited footprint; elsewhere ABSTAIN until locally authoritative land, ecological, water and hazard evidence exists.

## 5. Evidence architecture

Every source record binds:
- exact publisher, dataset/product/layer identity, edition/revision and URI;
- publication, acquisition/observation, retrieval and effective/valid times;
- terms, license, access and redistribution status (unknown remains unknown);
- spatial coverage, scale/resolution, nodata/quality masks and completeness;
- horizontal CRS, axis order, units, vertical datum, coordinate epoch and transformation path;
- declared DTM/DSM/point-cloud/contour semantics;
- uncertainty or accuracy statement and its applicability;
- payload digest where bytes are legally and technically available;
- exact processing, transformation and derived-artifact digests;
- responsible reviewer and evidence status.

A source layer is not automatically evidence for every operation. A 30 m global surface may be fit for regional reconnaissance and unfit for slope-platform design. A regional wetland layer may support screening but cannot establish parcel-level ecological absence. A public feature endpoint does not imply permission to redistribute its output.

## 6. Gate ordering

1. Source rights, authority, identity, effective date, freshness and coverage.
2. Horizontal/vertical CRS, axis order, units, datum, epoch, transform, DTM semantics and uncertainty.
3. Cadastral identity, tenure, lawful access, encumbrances, zoning and planning constraints.
4. Biodiversity, protected land, wetlands, waterways, threatened species, cultural heritage and First Nations/community rights and stewardship.
5. Flood, coastal inundation, tsunami, erosion, landslide, seismic, volcanic, wildfire, wind, contamination, subsidence and deep-time pathways.
6. Monthly water budget: gross hydrologic yield, environmental reservation, existing obligations, legal additional allocation, water quality, storage and treatment losses, drought sequences, aquifer sustainability.
7. Soil, food/nutrition, energy, transport, health, emergency access, repair/manufacturing and industrial dependencies.
8. Pareto/sensitivity/portfolio/VOI only after hard-gate semantics are satisfied.

A failed hard gate is REJECT. An unknown critical hard gate is ABSTAIN or INVESTIGATE. A conditional limitation is explicitly stated. No average or weighted score can override a gate.

## 7. Water-security contract

At monthly resolution, preserve gross yield, quality/availability factor, environmental reserve, existing allocated/committed demand, legal additional allocation, treatment/recovery losses, storage opening/closing balance, evaporation/seepage, demand classes and unmet demand.

Do not conflate:
- rainfall with runoff yield;
- runoff with legally allocable water;
- reservoir capacity with firm yield;
- aquifer presence with sustainable abstraction;
- desalination technical feasibility with affordable, permitted, reliable supply.

For emergency desalination, explicitly include source intake impacts, pretreatment, brine management, pumping head, pipeline losses, energy, spares and independent power. It is a diversification option, not a presumed substitute for water rights or ecological limits.

Water service is a non-compensatory constraint: any unresolved legal right or environmental-flow breach blocks qualification.

## 8. Coastal and terrain semantics

Use a defined shoreline feature set with coastline type (open ocean, estuary, lagoon, tidal river, harbour, island/reef), effective date/epoch, tide reference where applicable and positional uncertainty. Distances should be measured to both:
- the nearest mapped shoreline feature for geographic context; and
- the declared open-ocean shoreline segment for the target coastal-distance criterion.

Report the difference. Do not use a static coastline as a guaranteed tsunami, storm-surge or future shoreline boundary. Combine shoreline change, sea-level scenarios, bathymetry/topography, tsunami modelling and local geomorphology through their qualified owners.

Elevation must bind a vertical datum. Check DTM coverage and no-data across the entire area of interest. Propagate vertical error and raster support uncertainty into the threshold mask. Report area above threshold as a range/probability where evidence supports it, not as an exact scalar from one raster.

Connected-area rules must be explicit. Use the canonical spatial engine's declared connectivity and boundary-touch semantics; test 4- vs 8-neighbour effects and report topology changes rather than silently choosing the more favourable result.

## 9. Multi-resolution qualification

- **Global/regional discovery:** coarse global elevation, climate, hazards and agricultural context. Outputs: regions only.
- **Local screening:** local DTM/DEM, cadastral, planning, ecological, hydrology, soils and hazard layers with exact coverage and suitability. Outputs: candidate polygons for investigation.
- **Field qualification:** geotechnical, hydrological, ecological, cultural, title/tenure, contamination and infrastructure surveys. Outputs: professional findings for authorized decisions.

Every claim declares scale of use. Passing a lower-resolution stage cannot be promoted to a higher-resolution claim without new evidence.

## 10. Benchmark design

Use >=40 frozen synthetic cases and an independent known-answer oracle. Include DTM/DSM confusion, datum mismatch, axis swaps, incomplete coverage, no-data holes, boundary slivers, invalid geometries, diagonal connectivity, open-ocean vs estuary confusion, coastline epoch and positional error, source/license unknown, stale/conflicting records, protected area and wetland boundary touches, cultural-rights missingness, water-right unknown, environmental flow breach, seasonal storage depletion, drought sequence, uncertainty/correlation aggregation, split leakage, duplicate-evidence inflation and input-order variation.

Spatial validation must be tiered:
- T0 random/interpolation only;
- T1 matched-size control;
- T2 buffered geographic holdout;
- T3 graph-community holdout;
- T4 administrative holdout;
- T5 external-region/campaign holdout.

Do not advertise T0 as geographic transfer.

### Required measures

**Hard-gate integrity:** false CLEAR, false RECOMMEND, unhandled unknowns, provenance/rights failures, invalid transform acceptance. Target zero for seeded hard-negative cases.

**Geometric quality:** intersection-over-union, boundary displacement, eligible-area error, coverage completeness, topology agreement and sensitivity to raster resolution/shoreline uncertainty.

**Decision quality:** false-reject, abstention rate, unnecessary investigation, worst-case regret, decision stability, VOI per cost, and rank reversal under uncertainty.

**Operations:** data acquisition and processing cost, review hours, runtime, memory, reproducibility and provenance completeness.

Keep all measures disaggregated; no single scalar leaderboard.

## 11. Matched industry comparisons

Compare the same frozen AOIs, source versions, legal/eco gates and resource budget using:
- expert QGIS/ArcGIS Pro workflows;
- GRASS GIS and WhiteboxTools terrain/hydrology workflows;
- conventional weighted-overlay/AHP screening;
- owner-native Sol-Atlas #129/#130/#131 stack.

The comparison must not imply that commercial GIS products provide statutory or professional judgment. Record exact versions, extensions, settings, processing environment, analyst time, manual decisions, data gaps, false-positive/negative outcomes and exclusions. Unavailable features are unassessed, not failures.

The proposed differentiator is not a proprietary map or a more attractive score. It is proof-carrying spatial decisions, non-compensatory hard gates, uncertainty-aware spatial functionals, explicit abstention, sequential investigation value and reproducible independent review. Superiority remains a hypothesis until matched experiments show it.

## 12. Proposed research targets

These are internal targets, not standards:
- 100% of candidate geometry has declared CRS, datum, epoch and topology policy.
- 100% of hard-gate decisions trace to exact source/coverage and policy versions.
- 0 false CLEAR / false RECOMMEND among frozen critical negative controls.
- 0 unknown-to-safe coercions.
- 100% of unresolved legal/ecological/water constraints visibly block unconditional recommendation.
- >=40 frozen synthetic cases, all retained with denominators and independent known answers.
- Repeatable byte-level replay from pinned data and policy.
- External region holdout before any transfer claim.
- Field validation before any real-parcel qualification claim.

## 13. Sources to revalidate on acquisition

- Parawa Land System report: https://data.environment.sa.gov.au/Content/Land-System-reports/PAR.pdf
- Foggy Hill Vineyard: https://tapanappa.com.au/distinguished-sites/foggy-hill-vineyard/
- SA Annual Water Security Update 2026: https://cdn.environment.sa.gov.au/environment/docs/Annual-Water-Security-Update-2026-DEW-D0034562.pdf
- Hills & Fleurieu water allocation plan update: https://hf.landscape.sa.gov.au/current-projects/updating-the-water-allocation-plans
- ELVIS elevation catalogue: https://elevation.fsdf.org.au/
- DEA Coastlines: https://www.ga.gov.au/scientific-topics/dea/dea-data-and-products/dea-coastlines
- Tasmania LiDAR index: https://services.thelist.tas.gov.au/arcgis/rest/services/Public/Indexes/MapServer/98
- Tasmania elevation data: https://nre.tas.gov.au/land-tasmania/aerial-photography/elevation-data
- Maldonado GIS: https://www.maldonado.gub.uy/sistema-informacion-geografica
- OGC API Features: https://www.ogc.org/standards/ogcapi-features/

At retrieval, record exact URLs, query parameters, layer IDs, timestamps, CRS, rights, source bytes/digest and metadata. The above are discovery links, not a claim that every layer has been retrieved or cleared.

## 14. Claim ceiling

This profile supports discovery and investigation planning only. It does not certify safety, suitability, title, water allocation, environmental acceptability, consent, construction feasibility or civilization-scale autonomy.
