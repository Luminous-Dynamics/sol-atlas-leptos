# Gauteng accessibility pilot: source-readiness and acquisition plan

**Status:** research inventory; no source files have yet been ingested or qualified.  
**Compiled:** 18 December 2026.  
**Scope:** Gauteng City-Region pilot; not a national dataset claim.

## Decision

A Gauteng City-Region pilot is now more practical than waiting for a fully open national transport dataset. The best source path is a controlled combination of Stats SA ward population estimates, DBE education registers, GCRO/OSM infrastructure data, and operator-supplied public-transport data. These sources differ in authority, vintage, completeness and licensing. They must remain separate in provenance until reconciled.

The structured inventory is at docs/research/africa-2050/data/gauteng-accessibility-pilot-source-readiness-2026-12.json.

## Source findings

| Data layer | Candidate source | What was verified | Main limitation |
|---|---|---|---|
| Population origins | Stats SA Ward-level Small Area Population Estimates 2022 | Spreadsheets, technical note and ward shapefiles are listed; estimates use Census 2011/2022 and raking/IPF | 2020 ward geography; modelled ward estimates; no current household microdata |
| ECD opportunities | DBE EMIS Downloads, Q3 2025 | Gauteng ECD master-list entry is listed | ECD only; facility coordinates, capacity and operational status uninspected |
| Other school opportunities | GCRO school-location point shapefiles | Portal points to various DBE school master lists | Source vintages and master-list reconciliation not yet inspected |
| Health facilities | GCRO portal → HOT/OSM health facilities | A downloadable secondary source is linked | Community-mapped; absence is not evidence of no service; validate against official registers |
| Roads and rail | GCRO national roads/railway layers from OSM | Spatial layers are listed | Not operational service data; extract date, topology and licence still require checks |
| Resident/socioeconomic context | GCRO Quality of Life portal | Portal describes 7+ survey waves and spatial/survey datasets | Sampling, geography, weights and licence must be inspected; 15m+ is regional coverage, not surveyed respondent count |
| Municipal network context | City of Johannesburg GIS | Shapefile/KML/DXF downloads are described | Portal page says JRA roads layer was last updated August 2019; not safe as a current routing network |
| Public transport | Operator/authority GTFS, fares, AVL and cancellations | No stable public PRASA/Gautrain GTFS feed was verified in the prior pass | Direct data-owner engagement is required |
| Safety and affordability | Operator records, official aggregates and local survey | 2026 Soweto preference study is relevant evidence | 201 interviews; research data not shareable; stated preference is not observed safety exposure |
| Jobs | Approved establishment/employment data | No complete current spatial jobs inventory verified | POI counts are not jobs or vacancies |

## Important source-quality distinctions

### Stats SA ward estimates

Stats SA's ward-level Small Area Population Estimates use Census 2011 and Census 2022 information, with estimates aligned to 2020 electoral ward boundaries. The technical note explains the use of raking/iterative proportional fitting after evaluating instability in small-area census data. It is a reasonable pilot population frame, but the boundary vintage must be preserved and explicitly crosswalked. Do not imply that this is household-level data or a current national fine-grid. Stats SA says this is its last product at the lowest geography.

Source: https://www.statssa.gov.za/?p=18967  
Technical note: https://www.statssa.gov.za/wp-content/uploads/2025/11/Ward-statistical-product-technical-note.pdf

### DBE education register

The DBE EMIS downloads page lists the ECD Masterlist Data for Quarter 3 of 2025, including Gauteng. This is a useful, recent ECD source, but it is not a complete education opportunity inventory. Ordinary schools, special-needs schools, TVET, universities and adult education should be distinct datasets with their own coverage and vintages.

Source: https://www.education.gov.za/EMIS/EMISDownloads/tabid/466/Default.aspx

### GCRO spatial data and Quality of Life surveys

The GCRO data portal exposes multiple spatial and survey collections. Its public-infrastructure page points to OSM-derived national roads, rail lines and health-facility points, plus school-location points based on various DBE master lists. These are practical discovery sources, but underlying vintages, licenses and source lineage still need file-level inspection.

The portal describes 7+ waves of Quality of Life survey data, covering more than a decade of Gauteng household trends. It also says its data covers a region of 15+ million lives; that is not a statement that 15 million people were interviewed. Sample design, weights, survey geography, disclosure controls and data-use terms must be established before using survey data in an equity model.

Sources:
- https://www.gcro.ac.za/outputs/dataportal/
- https://www.gcro.ac.za/outputs/dataportal/detail/?tab=public-infrastructure-data

### Local GIS can be stale

The City of Johannesburg online maps page says its roads data, obtained from Johannesburg Roads Agency, was last updated in August 2019 at the time of the page check. It gives an aerial photography date of May 2023 and notes that other data have been captured over time. This is a concrete reason to store freshness per layer, not per portal. Older layers can still help compare versions, but they must not silently become today's pedestrian or road network.

Source: https://eservices.joburg.org.za/Pages/OnlineMaps.aspx

## Pilot order

1. Select one metro or corridor and freeze the geographic boundary vintage.
2. Obtain Stats SA population estimates and matching ward geometry; verify field definitions, file hashes and licence.
3. Obtain the DBE Gauteng ECD master list, then separately acquire and reconcile ordinary-school/special-needs datasets.
4. Obtain GCRO/OSM health, road and rail data; retain community provenance, run geometry checks and validate a stratified sample with official facility owners.
5. Obtain operator timetables, fare tables, accessibility/pathway data, vehicle location/trip records and cancellation/service delivery data. If these remain unavailable, mark the public-transport accessibility matrix unknown rather than fabricating an average service.
6. Only after the expected origin and opportunity universes are reconciled, create the independent cohort manifest and bind its exact source snapshots.
7. Run R5/r5py and then OTP on identical frozen inputs. Publish the same opportunity sets, mode/time cohorts, coverage and subgroup breakdowns for both.

## Benchmarks and stop conditions

- 100% of matrix rows must match the declared origin × opportunity × mode/time universe.
- The exact matrix bytes, population source, opportunity sources, and routing configurations must be SHA-256 bound.
- Common-known population-opportunity mass must meet the proposed 95% overall floor and 95% in every equity group before a comparative result can proceed to independent decision review.
- Every opportunity class must identify its unit: jobs, school places, facility count, annual patient capacity or another explicit quantity. Do not mix unlike units.
- Every cohort must publish p10/p50/p90 access, weighted inequality and missingness.
- No passenger-facing or investment-ranking output until source-owner reconciliation, independent review and relevant service validation are documented.

The 95% is an initial pilot decision gate, not an industry-wide SOTA claim. It should be tightened or relaxed only through a documented sensitivity analysis and governance approval.

## Research implication: evaluate effective access, not just shortest time

A 2026 Soweto study based on 201 interviews found that safety considerations dominated the specific travel-time changes tested; authors state the data cannot be shared. A separate June 2026 transport-poverty paper estimates approximately 15 million affected people using the 2020 National Household Travel Survey. These findings justify distinct measures for time, fare burden, safety, first/last-mile effort, accessibility and access to motorised transport. They do not justify importing one local willingness-to-pay coefficient or a historical survey estimate as a current national population count.

Source references:
- https://doi.org/10.1016/j.jtrangeo.2026.104607
- https://doi.org/10.1016/j.retrec.2026.101735

## Claims we are not making

This inventory does not establish a complete Gauteng jobs register, health-facility universe, current pedestrian network, reliable public-transport timetable, route-level fare database or passenger-safety surface. The next objective is to qualify one region's source set, not to publish a national accessibility number from incomplete inputs.


## Material upgrade: GCRO Quality of Life Round 7 is a verified data asset

The GCRO portal's 2023/24 link resolves to a DataFirst dataset record:

- Dataset: **Quality of Life Survey 2023-2024, Round 7**
- Reference ID: `zaf-gcro-qols-2023-2024-v1`
- DOI: https://doi.org/10.25828/v2ky-v879
- Fieldwork: 28 September 2023 to 19 April 2024
- Last metadata update: 3 December 2024
- Producer: Gauteng City-Region Observatory
- Unit: households and individuals; sample survey
- Coverage: Gauteng; lowest aggregation level stated is ward
- Licence: CC-BY attribution-only
- Access: public-use microdata, but a free DataFirst account login/registration is required to obtain the files.

The survey includes questions on transport, health including disability, education, employment sector, community amenities, household income/debt/social grants, safety/crime and personal well-being. This gives a useful survey-derived, locally relevant equity context that should complement the spatial access model.

It must not be misused as:
- a census or population denominator;
- observed OD journeys or operator trip logs;
- actual travel times, timetables, fares or route availability;
- a current facility capacity dataset.

Before analysis, inspect the questionnaire, DDI, variable dictionary, sampling weights, strata, PSU/cluster identifiers, nonresponse, spatial disclosure controls and all derived-variable definitions. Use survey design weights and clustered inference; do not treat records as independent or simply aggregate unweighted percentages. Restrict extraction to necessary approved variables and retain disclosure/privacy controls.

Dataset record: https://www.datafirst.uct.ac.za/dataportal/index.php/catalog/995

## A concrete 2020 ward-geometry file was identified

GCRO links the Municipal Demarcation Board's 2020 ward geography to a direct ZIP:
https://gcro.ac.za/documents/2749/Gauteng_Wards_2020.zip

It is the matching candidate geometry for Stats SA's 2022 ward estimates (which are aligned to 2020 ward boundaries). The ZIP has not been successfully downloaded or inspected in this environment. Once acquired, record SHA-256, CRS, component files, field dictionary and reuse terms. Do not replace it with a newer ward geography without an explicit versioned crosswalk.

## Acquisition status this turn

The DataFirst catalogue metadata and direct 2020 ward ZIP URL have been verified. The actual DataFirst microdata bytes require a free account login, and the direct ward ZIP could not be retrieved by this execution environment. Neither dataset is marked acquired or hash-qualified. The rest of the pilot's acquisition gates remain unchanged.
