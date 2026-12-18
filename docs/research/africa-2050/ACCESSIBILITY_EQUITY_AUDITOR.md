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
