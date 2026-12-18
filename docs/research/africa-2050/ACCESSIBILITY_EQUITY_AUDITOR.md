# Accessibility Equity Auditor 0.1

**Status:** experimental research tool; synthetic fixture only.  
**Purpose:** provide a reproducible, independent aggregation and equity audit over frozen origin–opportunity travel-time outputs from a declared routing engine. It is not a routing engine and does not validate source data or network truth.

## Why this increment exists

The existing OD evaluator tests whether a returned itinerary is valid and how much its generalized cost differs from a reference. That is necessary but insufficient for a public-investment decision. A corridor can improve average journey time while leaving low-income communities, people with disabilities, off-peak travellers or peripheral settlements worse off. The programme therefore needs to measure the distribution of access to opportunities.

This tool complements—not replaces—routing/accessibility engines. Conveyal R5 already supports regional cumulative-opportunity and decay-weighted analysis, travel-time percentiles, regional scenario comparisons and population-weighted aggregation. r5py provides a Python interface to R5 travel-time matrices/accessibility. R5's published methodology models departure-time variability, but its default assumptions include on-time vehicle operations, complete schedule information and boarding unconstrained by crowding or accessibility features. The proposed Sol Atlas contribution is an auditable cross-engine comparison layer with explicit treatment of equity groups, unknown data and lower-bound interpretation—not a claim to outperform R5's routing or regional computation.

South African evidence makes the distributional layer material. A peer-reviewed study published in June 2026 applies a Household Budget Survey analytical framework to the 2020 National Household Travel Survey and reports approximately 15 million people affected by transport poverty. This is a study estimate derived from the 2020 survey, not a fresh count of the 2026 population. A UNU-WIDER Cape Town study finds job accessibility differs geographically and by income group, with congestion more damaging to access for lower-income locations. These findings justify reporting full distributions and group coverage rather than regional means alone.

## Input contract

CSV uses one row per `origin_id × opportunity_id × mode × time_period`. Required fields:

- `origin_id`, `population`, `equity_group`
- `opportunity_id`, `opportunity_type`, `opportunity_weight`
- `mode`, `time_period`
- `candidate_status`, `candidate_p50_min`, `candidate_p90_min`
- `reference_status`, `reference_p50_min`, `reference_p90_min`

Statuses are `reachable`, `unreachable`, or `unknown`. Reachable requires p50 and p90 with `0 ≤ p50 ≤ p90`; unreachable and unknown require blank time fields. **Unknown is not unreachable.** For each mode/time/opportunity type, the input must contain the complete origin × opportunity grid; use `unknown` when a pair is not known. Population and opportunity weights must be sourced, dated, licensed and frozen upstream.

## Metrics

For each mode × time period × opportunity type, threshold, and p50/p90 travel-time percentile:

- population-weighted mean, p10, p50, p90 of cumulative opportunity weight;
- population-weighted Gini across origins;
- equity-group means, quantiles, Gini and coverage;
- minimum-to-maximum equity-group mean ratio and absolute gap;
- candidate/reference difference and percentage change;
- candidate, reference and common known population-opportunity mass coverage;
- full-known population share.

Opportunity categories remain separate. No composite index or implicit category weights are created. Comparisons use the same origin-opportunity rows on which both systems are known. Access values are lower bounds on common-known support. This avoids treating missing routing results as proof that a destination is unreachable.

## Run

```bash
python scripts/analyze_accessibility_equity.py \
  scripts/tests/fixtures/accessibility-equity.synthetic.csv \
  --candidate "candidate-router@version" \
  --reference "reference-router@version" \
  --thresholds 15,30,45,60 \
  --output accessibility-equity.json
```



The synthetic example manifest is deliberately marked `not_reviewed`; the command should produce an `awaiting_independent_review` decision status and exit code 5. This verifies that complete synthetic coverage alone does not authorize a planning decision.
Run unit tests:

```bash
python -m unittest discover -s scripts/tests -v
```

## Benchmarking against mature tools

Use R5/Conveyal or r5py as a first routing/accessibility engine. Use OpenTripPlanner for itinerary/routing comparison and MATSim where behaviour/demand responses are needed. Freeze the same OSM, GTFS, destination opportunity, population, departure-window, fare and accessibility assumptions; pin exact versions and network snapshots. Do not compare two engines on different network or service inputs.

A credible experiment should publish:

1. A sealed sample of origin–opportunity pairs and independently adjudicated network/source truth.
2. Identical mode, time window, departure sampling, transfer, walking, fare, wheelchair and service assumptions.
3. p50 and p90 access, not a single mean-only result; compare distribution tails and time-of-day cohorts.
4. Population-weighted group distributions, not only the regional average.
5. Coverage, unknown mass, excluded origins and missingness by group.
6. Reproducible runtime/memory measurements and exact software/data digests.

## Proposed pilot gates (hypotheses, not measured performance)

- 100% reproducibility of aggregate metrics from the same frozen CSV and tool version.
- 100% of decision-critical input fields have source URI, retrieval timestamp, licence, snapshot hash and stated spatial/temporal coverage in the upstream evidence manifest.
- At least 95% population-weighted origin coverage for each reported pilot cohort; publish coverage gaps rather than imputing them. This is a pilot readiness gate, not an acceptable production completeness ceiling.
- Candidate/reference comparison only when common known population-opportunity mass is at least 95%; below this, label result `insufficient evidence` and block portfolio ranking.
- Report p10/p50/p90 and weighted Gini for every cohort; do not permit an aggregate improvement to hide material deterioration for a declared vulnerable group.
- No universal `jobs within 45 minutes` target: set opportunity-specific access floors only with local policy owners and empirical baselines.

## Limitations and next work

This tool does not model affordability, personal safety, disability-specific network feasibility, capacity/crowding, land-use competition, service headway uncertainty, willingness to travel, or realised access unless those are reflected upstream in the supplied matrix. GTFS accessibility fields distinguish stop and vehicle wheelchair accessibility; station pathway completeness and real-world step-free connections still require validation. Do not label a route wheelchair-accessible from a single stop flag. Add explicit fare burden, step-free access, safety, capacity and opportunity competition in future versions, using separate measurable dimensions rather than a hidden composite score.

No South African operator feed or national origin–destination dataset has been analysed by this tool. The included fixture is wholly synthetic and validates arithmetic/validation behaviour only.

## Research references

- Pisa, N. M. et al. (June 2026), “Transport poverty and social equity in South Africa: Evidence from the national household travel survey,” *Research in Transportation Economics*, 117, 101735. https://doi.org/10.1016/j.retrec.2026.101735
- van der Merwe, J. & de Jong, T. (2023), “Job accessibility and spatial equity: A City of Cape Town case study,” UNU-WIDER Working Paper 148/2023. https://doi.org/10.35188/UNU-WIDER/2023/456-4
- International Transport Forum/OECD (2019), “Improving Transport Planning and Investment Through the Use of Accessibility Indicators.” https://itf-oecd.org/transport-planning-investment-accessibility-indicators
- Conveyal, Regional Analysis documentation: https://docs.conveyal.com/analysis/regional
- Conveyal, Methodology and travel-time variability: https://docs.conveyal.com/analysis/methodology
- R5py documentation: https://r5py.readthedocs.io/latest/
- GTFS accessibility fields: https://gtfs.org/getting-started/features/accessibility/
- GTFS station pathways: https://gtfs.org/documentation/schedule/examples/pathways/


## 0.2: independent universe manifest and fail-closed decision gate

Version 0.2 adds an independently declared cohort universe. The prior tool could verify internal matrix consistency, but an entire origin or destination could be absent from both the inferred universe and matrix without detection. That is no longer sufficient for a decision-grade comparison.

Added:
- `scripts/accessibility_manifest.py`
- `scripts/tests/test_accessibility_manifest.py`
- `docs/research/africa-2050/accessibility-cohort-manifest-0.1.schema.json`
- `docs/research/africa-2050/examples/accessibility-equity.synthetic.manifest.json`

The manifest declares:
- every expected origin, population weight and declared equity group;
- every opportunity ID, type, weight and unit (e.g. jobs, facility count, school places);
- every applicable mode/time cohort and the opportunity IDs expected in it;
- the exact SHA-256 of the frozen input matrix;
- population and opportunity source URI, publication/retrieval dates, licence, geographic scope, base year and source snapshot hashes;
- candidate/reference system names, versions and configuration SHA-256 digests;
- a minimum common-known population-opportunity mass coverage, defaulting to 95%;
- an independent-review status and retained review-evidence URI.

It now detects an omitted entire origin, omitted opportunity, missing OD row, extra OD row, changed population, changed group, changed opportunity weight/type, stale/mismatched input hash, and incomplete cohort declaration. Coverage is measured both overall and separately for each declared equity group. A strong aggregate cannot hide a group below the coverage floor.

### Decision status and command

```bash
python scripts/analyze_accessibility_equity.py \
  path/to/frozen-accessibility-matrix.csv \
  --candidate "R5@pinned-version" \
  --reference "OTP@pinned-version" \
  --thresholds 15,30,45,60 \
  --manifest path/to/independently-reviewed-cohort-manifest.json \
  --output accessibility-equity.json
```

Exit codes:
- `0`: all coverage gates pass and the manifest records an independent review;
- `2`: malformed input, invalid matrix, digest mismatch or invalid manifest;
- `3`: common-known population-opportunity mass is below the floor overall or in any equity group;
- `4`: no manifest supplied; output is exploratory only and must not be used for portfolio ranking;
- `5`: coverage passes but independent review is not yet recorded;
- `6`: independent review rejected the manifest.

The fixture manifest is deliberately marked `not_reviewed`, uses `example.invalid` source URIs and synthetic hashes, and is not real South African data. It demonstrates contract shape and expected fail-closed behaviour only. A `reviewed` value is an explicit attestation with reviewer, date and evidence URI; code cannot prove that the review was genuinely independent. Store the external review and source-owner reconciliation receipts.

**Important boundary:** a manifest can detect deviations from a declared universe; it cannot prove that the declared universe itself is complete. Population frames and opportunity inventories still require reconciliation to source-owner publications, administrative registers, licensing and field checks.

## South African data and behavioural evidence: implications for the next pilot

- Statistics South Africa's 2022 ward-level Small Area Population Estimates combine Census 2011 and 2022 information and use iterative proportional fitting/raking. The release provides ward-level spreadsheets, technical documentation and ward shapefiles. This is a workable first pilot population frame, but its published boundary vintage is 2020 ward boundaries and it is not a substitute for a current small-area household register. https://www.statssa.gov.za/?p=18967
- Stats SA describes the Small Area Layer as 56,255 polygons, but notes that the lower-than-sub-place product is provided on CD and that the link to Census variables is a special request. Do not assume that this fine-grained geography is freely downloadable. https://www.statssa.gov.za/?page_id=4086
- A June 2026 South African transport-poverty paper estimates approximately 15 million affected people using the 2020 National Household Travel Survey. This is study evidence based on a historical survey, not a 2026 headcount or a population-weighting file. https://doi.org/10.1016/j.retrec.2026.101735
- An April 2026 Soweto stated-preference study reports that safety valuations dominated time savings in a sample of 201 interviews; its authors state they did not have permission to share the data. This is a strong reason to measure perceived/actual safety as a distinct dimension and investigate local heterogeneity—not to copy a national willingness-to-pay coefficient or present the study sample as representative. https://doi.org/10.1016/j.jtrangeo.2026.104607

### Effective accessibility: do not collapse lived constraints into a single score

The next data model should retain separate measures for:
1. door-to-door time distributions (including p50/p90 and observed operational reliability);
2. fare and total transport expenditure relative to household resources;
3. actual and perceived personal safety, by segment, time, mode and group where ethically collected;
4. first/last-mile effort and step-free continuity;
5. capacity/crowding and probability of boarding;
6. opportunity capacity/competition, not just facility location;
7. service availability outside the peak and during disruptions.

These dimensions should first be reported separately with missingness and uncertainty. Any generalized-cost or transport-poverty index must state local empirical preference weights, sensitivity ranges and distributional effects; do not hard-code the Soweto sample's valuations into every city or population.

### R5 comparison: what we can and cannot claim

Conveyal documents a regular grid designed to reduce spatial aggregation bias and a regional computation capability of up to five million cells. Its R5 accessibility method computes departure-time travel-time distributions and permits percentile selection. The same documentation explicitly states that the default routing assumes perfectly reliable operations, complete schedule information, and boarding without crowding or accessibility constraints. This is a methodological assumption, not a defect: it makes the engine useful for scenario planning, while indicating which real-world dimensions a complementary operational evidence layer must supply.

References:
- https://docs.conveyal.com/analysis/methodology
- https://docs.conveyal.com/analysis/regional

The research aim is not to out-compute R5. It is to demonstrate better *decision completeness*: independent universe reconciliation, group-level missingness gates, evidence provenance, separate affordability/safety/accessibility dimensions, and validation against observed outcomes. No performance superiority is claimed until a same-input, same-version, independently adjudicated benchmark is run.


## 0.3: route-input provenance and exact graph identity

Manifest schema is now 0.2.0 at `accessibility-cohort-manifest-0.2.schema.json`. The earlier draft 0.1 schema was removed because the additions are a breaking contract change.

The 0.2 contract additionally requires:
- a SHA-256 for each candidate/reference router's built graph snapshot, alongside its full configuration digest;
- a list of upstream routing inputs, each with an input ID, role, source URI, publication/retrieval date, snapshot SHA-256, licence, spatial scope and base year;
- roles for street network, transit schedule, realtime, fare, accessibility, service observations, boundary and other inputs;
- explicit declaration that each routing input is used by both candidate and reference, so the benchmark is a same-input comparison;
- a street-network source for all routing cohorts and at least one transit-schedule source for transit, bus, rail, train, ferry and public-transport modes.

This binds population and opportunity evidence, routing input evidence, built graph identity, router version/configuration and final matrix bytes. It does not prove that a declared source is complete or that a graph was genuinely built from those sources; retain build receipts and independent source-owner checks.

The 0.2 example uses `example.invalid` URIs and synthetic hashes. It is not a live dataset. A source with unknown publication date may record null; the exact retrieved timestamp and file hash remain mandatory.

## 0.4: observed journey-time calibration

Added:
- `scripts/analyze_travel_time_calibration.py`
- `scripts/tests/test_analyze_travel_time_calibration.py`
- `scripts/tests/fixtures/travel-time-calibration.synthetic.csv`
- `docs/research/africa-2050/TRAVEL_TIME_CALIBRATION_BENCHMARK.md`

The evaluator compares p50/p90 forecasts against observed completed trips on paired cases. It reports empirical quantile coverage, p90 exceedance, p50 MAE and bias, pinball loss, paired skill versus a reference, Wilson intervals and per-stratum results. Quantile calibration targets are 50% of observations at or below p50 and 90% at or below p90, within a proposed ±5 percentage-point tolerance after at least 200 observations per diagnostic stratum. Larger production samples and cluster-aware inference are required.

This addresses a key distinction: R5 percentiles describe a modelled departure-time distribution under stated assumptions; observed trip calibration measures whether real service behaves similarly. Do not mix completed-trip time with cancelled or abandoned journeys without explicit censored-outcome and service-failure modelling. Do not report a global "calibrated" status if important subgroups or peak/off-peak strata are uncalibrated.

The fixture is synthetic. No real AVL or operator trip log has been ingested, and no candidate outperformance is claimed.
