# Mars district candidate-region triage v0.1

**Status: regional triage only. No candidate polygon is selected, no site is ranked, and no resource reserve is claimed.**

## Why this is a region comparison, not a landing-site choice

Valles Marineris is an extensive canyon system. Hebes Chasma is a distinct deep, enclosed basin within that system. Noctis Labyrinthus is a fractured canyon/labyrinth region to the west. Comparing the region labels alone is not enough to choose a construction site. The next decision must operate on exact polygons with a declared coordinate reference, source coverage and observation epoch.

## Preliminary evidence

### Valles Marineris

Peer-reviewed mapping reports widespread long-runout landslides, some exceeding 50 km, and hydrated-silicate detections in some deposits and trough-floor areas. A later chronology paper maps 102 Martian landslides and discusses burial of older deposits by younger ones. This is a reason to model slope/runout and sediment coverage explicitly, not a quantified future failure probability.

Sources:
- https://doi.org/10.1016/j.icarus.2020.113836
- https://doi.org/10.1016/j.icarus.2025.116653

**Working hypothesis:** screen plateau edges and stable benches separately from canyon floors and walls. Do not treat the canyon floor as the default district footprint.

### Hebes Chasma

A detailed geological study describes an approximately 126 × 314 km isolated basin about 8 km deep, with interior layered deposits and a hydrated-sulfate-dominated spectral interpretation. Some boundaries are obscured by dust and inferred. This is strong science evidence for past water-altered geology, not accessible ice, recoverable feedstock or a foundation-bearing-capacity test.

Source: https://doi.org/10.1029/2018JE005658

**Working hypothesis:** prioritize external benches and rim/plateau polygons for initial construction screening; treat the basin interior as a remote science target unless local terrain and geotechnical evidence supports access.

### Noctis Labyrinthus

Orbiter sources show hydrated minerals in specific layered exposures and a tectonically complex landscape with steep valleys and landslides. A 2026 study reports local paleodune settings with underlying slopes reaching about 32–34°. That is a local geomorphic observation, not a region-wide slope map or safety limit.

Sources:
- https://hirise.lpl.arizona.edu/PSP_009474_1705
- https://www.dlr.de/en/latest/news/2024/dlr-s-mars-camera-20-years-of-operations
- https://doi.org/10.1016/j.geomorph.2025.110075

**Working hypothesis:** prioritize remote survey and stable plateau/bench candidates; keep pits and steep walls out of the default construction envelope.

## Crucial resource distinction

Do not collapse these into one “water available” layer:

1. Hydrated minerals / past aqueous alteration.
2. Radar-inferred subsurface ice.
3. Exposed ice or ground-truthed ice.
4. Recoverable feedstock under a specified excavation, overburden, processing and energy envelope.
5. Qualified water product at the required purity and delivery point.

The current region sources chiefly support ancient aqueous history and mineralogical interpretation. They do not establish an accessible resource reserve.

## Data ladder

Use the USGS planetary data inventory to find actual product coverage:
- https://fdp.astrogeology.usgs.gov/fdp/mars/

Use the USGS global geologic map for broad context:
- https://pubs.usgs.gov/sim/3292/

Then proceed from coarse regional DEMs to CTX and HiRISE targeted terrain products where available. Never interpolate a coarse DEM into apparent local precision. Every derived raster and polygon must carry source snapshot, CRS, scale, accuracy, no-data mask and transformation digest.

## Candidate comparison protocol

For at least three exact polygons per region, extract the same vector of evidence: entry/landing elevation and terrain; slope/roughness/rock distribution; regolith and substrate; landslide/dune/void hazards; ice depth/concentration/overburden; mineralogical confidence; thermal and radiation data; power and communications feasibility; access and cargo corridors; planetary-preserve constraints; and data coverage/uncertainty.

No weighted scalar score. Hard landing, geotechnical, contamination and preserve constraints cannot be compensated by science value or resource abundance. Missing coverage becomes “needs survey,” not zero hazard.

## Machine-readable source record

The accompanying JSON fixture is deliberately region-level and has no latitude/longitude, candidate polygon or numerical resource estimate. Its schema ensures that each source has a stated scope and a “does not support” boundary.

## Claim ceiling

This triage can prioritize data acquisition and identify visible regional hazards. It cannot establish a safe landing site, accessible ice, a recoverable resource, geological stability, habitability, or construction authorization.
