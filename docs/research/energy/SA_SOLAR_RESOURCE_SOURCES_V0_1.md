# Research source register — SA Solar v0.1

Checked 2026-12-16.

| Source | What it supports | Evidence and limitation |
|---|---|---|
| PVGIS API Release Notes | 15 Dec canonical path changes; 13 Nov TMY offset; 19 Oct time coverage | Official API change log; active API can change again. https://photovoltaic-geographic-information-system.ec.europa.eu/api/release-notes |
| PVGIS v6 OpenAPI | TMY JSON shape, \`time_offset\`, source hour semantics and source-specific values | Official machine-readable schema, current v6. https://photovoltaic-geographic-information-system.ec.europa.eu/api/v6/openapi.json |
| PVGIS 6 about page | Portal version 6.0.3 and dataset framing | Official page says dataset 2013–2024; differs from API coverage description 2014–2025. https://photovoltaic-geographic-information-system.ec.europa.eu/en/about-pvgis-6 |
| JRC PVGIS data methods | Irradiance/irradiation variable distinction, ground sensor quality and satellite/reanalysis limitations | Official method description; older method text may reference earlier PVGIS release versions. https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/general-information/data-sources-calculation-methods_en |
| Mabasa et al. 2021 | South African hourly GHI comparison of SOLCAST/CAMS/SARAH/ERA5/MERRA2 vs 13 SAWS stations, 2013–2019 | Published historic validation cohort, not PVGIS v6 or current independent holdout. https://www.mdpi.com/2673-7418/1/4/25 |
| Gracia-Amillo et al. 2018 | 13 stations / six climatic regions / hourly GHI and beam normal validation | Historical satellite method comparison. https://journals.assaf.org.za/index.php/jesa/en/article/view/3376 |
| SAWS network quality control | BSRN QC for South African solar radiometric network | 2013–2017 data QC results; no assumption of current raw-data access. https://www.scielo.org.za/scielo.php?pid=S1021-447X2019000400005&script=sci_arttext |
| Global Solar Atlas accuracy | Annual expected GHI/DNI uncertainty guidance for South Africa | Provider guidance, not a site-specific error bar. https://www.globalsolaratlas.info/support/accuracy |
| NREL SAM release notes | Pin SAM 2026.7.3 / SSC 308 comparator | Official release version reference. https://sam.nrel.gov/ |

## Important source discrepancy

PVGIS public materials observed on 2026-12-16 are not perfectly aligned on time coverage: the API OpenAPI describes 2014–2025 and the 19 Oct release note says API time series extend through 2025; the PVGIS 6 general page describes the underlying dataset as 2013–2024. This package does not resolve the discrepancy by choosing one statement. Each actual endpoint query and response metadata must be pinned, and any requested range must be checked against actual returned coverage.

## Data acquisition state

- PVGIS OpenAPI inspected via live web research, but not archived as raw file bytes in this package.
- No PVGIS API query executed successfully from the local runtime; container DNS could not resolve the PVGIS host.
- Official OpenAPI example copied only as a trimmed structural fixture.
- No SAWS/CSIR station time series acquired.
- No Global Solar Atlas raster acquired.


## CSV wire-format confirmation (2026-12-16)

The live OpenAPI `GET /api/v6/meteorological/typical-meteorological-year` examples include both JSON and CSV successful responses. The official CSV header begins `Datetime,Time Offset,Global Horizontal Irradiance,...`; the `Time Offset` column is reported separately and the timestamps are source-hour labels. This confirms the v6 CSV parser's expected field names and that the older PVGIS 5 manual is not being used as the v6 wire-format authority. OpenAPI: https://photovoltaic-geographic-information-system.ec.europa.eu/api/v6/openapi.json. The exact two-row sample is frozen locally and in the branch as a trimmed documentation fixture only.


## Fixed v6 TMY series

PVGIS OpenAPI defines nine fixed hourly TMY series for `verbose=0/1`: GHI, direct horizontal irradiance, diffuse horizontal irradiance, direct normal irradiance, dry-bulb temperature, wind velocity, wind direction, surface pressure and surface thermal radiation downwards. The TMY endpoint exposes a `timezone` query parameter and strongly recommends UTC. The auditor's full-series completeness and physical-range gates are pinned to this schema profile, while the response timezone remains explicit in the capture manifest. Source: https://photovoltaic-geographic-information-system.ec.europa.eu/api/v6/openapi.json.
