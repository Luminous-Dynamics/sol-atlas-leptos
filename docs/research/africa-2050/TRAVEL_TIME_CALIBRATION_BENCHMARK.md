# Observed journey-time quantile calibration benchmark 0.1

**Status:** experimental evaluation utility; synthetic fixture only.  
**Purpose:** compare predicted p50/p90 journey times against actual observed completed journeys from the same origin/destination/time cases.

## Why this matters

R5/Conveyal computes a distribution of journey times over departure times and lets analysts select percentiles. Its published methodology is transparent about assumptions (e.g. scheduled operations are perfectly reliable and boarding is unconstrained by crowding or accessibility). That is useful for accessibility planning, but it is not the same as demonstrating that p50/p90 predictions match operated service.

A city may have a formally excellent schedule while actual vehicle movements, cancellations, missed transfers, queueing or crowding make the observed distribution much worse. A benchmark should therefore measure calibration against independent observations, not just compare two routing engines against each other.

## Input contract

One row per observed trip/case. Both systems must forecast the same observed case.

Required columns:
- `case_id`: unique paired observation;
- `stratum`: declared cohort such as route, mode, peak/off-peak, day type or geography;
- `observed_min`: observed completed journey time in minutes;
- `candidate_p50_min`, `candidate_p90_min`;
- `reference_p50_min`, `reference_p90_min`.

The input file is hashed and that SHA-256 is included in the output. Do not mix cancelled trips with completed-trip time without an explicit censoring/failed-service model. Keep cancellation probability and missed-board probability as separate service reliability outcomes.

## Metrics

For each system and each stratum:
- p50 coverage: share of observed journeys at or below forecast p50 (nominal 50%);
- p90 coverage: share at or below forecast p90 (nominal 90%);
- p90 exceedance: share above p90 (nominal 10%);
- p50 median absolute error and signed bias, in minutes;
- pinball loss at quantiles 0.50 and 0.90 (lower is better);
- paired candidate/reference pinball skill and median absolute error delta;
- Wilson intervals for quantile coverage, with the caveat that repeated trips may be clustered.

Pinball loss is a proper quantile scoring rule: under- and over-predictions receive asymmetric penalties appropriate to the target quantile. A p90 that misses many observed journeys is penalized much more than a p90 that is mildly conservative.

## Run

```bash
python scripts/analyze_travel_time_calibration.py \
  path/to/paired-observed-trips.csv \
  --candidate "R5@pinned-version" \
  --reference "OTP@pinned-version" \
  --min-cases 200 \
  --calibration-tolerance 0.05 \
  --output travel-time-calibration.json
```

## Proposed calibration targets

These are experiment gates, not SOTA claims:
- at least 200 paired observations per pilot stratum for diagnostic calibration;
- predicted p50 empirical coverage within ±5 percentage points of 50%;
- predicted p90 empirical coverage within ±5 percentage points of 90%;
- publish p50 absolute error, signed bias, p90 exceedance, pinball loss and uncertainty by stratum;
- before production claims, target at least 1,000 observations in major strata and use cluster-aware bootstrap or hierarchical intervals by operator/route/day/OD pair.

Do not declare a model calibrated solely because aggregate coverage is close to nominal. Require subgroup coverage and report the full interval/score distribution. No fixed p50 MAE target is specified before observing the local service baseline.

## Industry comparison protocol

1. Freeze identical road/transit network, GTFS, fare/accessibility and routing input snapshots.
2. Pin candidate/reference engine versions and full configuration digests.
3. Build a paired sample of actual journeys with consent/legal basis and privacy controls.
4. Match observations by origin, destination, date, departure time, mode and relevant constraints. Record sample-selection and trip-completion bias.
5. Reserve a sealed holdout by route/day/vehicle or geographic region; avoid random row splits that leak repeated trips across train/test.
6. Compare p50/p90 calibration, pinball loss and operational outcomes; run group/time-of-day breakdowns.
7. Use block/cluster bootstrap or hierarchical models for uncertainty because trips are not independent when clustered by operator, day, route, vehicle or OD pair.

## Limitations

- The tool evaluates supplied predictions; it does not retrieve AVL, reconstruct journeys or validate GPS observations.
- Completed-trip observations omit cancellations and abandoned journeys unless a separate service-delivery model accounts for them.
- Observed journey time may exclude access/egress or waiting components; definition and measurement boundary must be fixed.
- Wilson intervals assume independent cases and are not final inference for clustered transit observations.
- Calibration is not fairness: also report group-level forecast error, cancellation/missed-board exposure, accessibility, affordability and safety.
- A better score on the supplied sample is not proof of better routing or SOTA performance.

## References

- Conveyal, R5 methodology and time percentile: https://docs.conveyal.com/analysis/methodology
- OpenTripPlanner route-request parameters: https://docs.opentripplanner.org/en/latest/RouteRequest/
- OpenTripPlanner accessibility documentation and unknown-data caveat: https://docs.opentripplanner.org/en/latest/Accessibility/
- Gneiting, T. & Raftery, A.E. (2007), Strictly Proper Scoring Rules, Prediction, and Estimation. Journal of the American Statistical Association 102(477), 359–378. https://doi.org/10.1198/016214506000001437


## Synthetic fixture arithmetic check

The small fixture is intentionally constructed to make expected behaviour inspectable:
- candidate observed p50 coverage: 0.50;
- candidate observed p90 coverage: 0.90;
- reference observed p50/p90 coverage: 1.00 / 1.00 (over-conservative);
- candidate mean pinball loss: 1.11 minutes;
- reference mean pinball loss: 3.50 minutes;
- candidate pinball skill versus this synthetic reference: 68.3%.

These values verify scoring and output semantics only. They are not South African service measurements and do not show that any production router is 68.3% better.
