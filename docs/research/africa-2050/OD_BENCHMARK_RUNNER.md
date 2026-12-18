# Offline OD benchmark evaluator

The evaluator summarizes a frozen, independently adjudicated origin-destination (OD) test set. It uses only the Python standard library.

## Run

From the repository root:

```bash
python scripts/analyze_od_benchmark.py path/to/adjudicated_od_results.csv \
  --candidate "OpenTripPlanner 2.10.0" \
  --output benchmark-results.json
```

Required CSV columns:

| Column | Meaning |
|---|---|
| `case_id` | Unique case identifier; duplicates are rejected. |
| `stratum` | Peak, off-peak, weekend, tourist access, transfer, accessibility, early/late, disruption, or another declared cohort. |
| `ground_truth_feasible` | Whether independent ground truth says a feasible journey exists. |
| `candidate_returned_route` | Whether the tested engine returned a journey. |
| `candidate_route_valid` | Whether the returned route was independently adjudicated as operable. Blank only when no route was returned. |
| `candidate_generalized_cost` | Candidate generalized cost for a valid route, when fully evidenced. |
| `best_reference_cost` | Best feasible reference generalized cost under the same user constraints and service snapshot. |
| `query_latency_ms` | Measured wall-clock query latency in milliseconds. |

## Interpretation

- False-valid rate = invalid returned routes / all returned routes.
- Feasibility recall = valid returned routes for feasible ground-truth cases / all feasible ground-truth cases.
- Route precision = valid returned routes / all returned routes.
- Generalized-cost regret = candidate generalized cost / best reference cost - 1. It is reported only where both costs exist.
- Latency p50 uses the median; p95 uses nearest-rank percentile.
- Binomial rates include a two-sided 95% Wilson interval.

The tool reports overall and per-stratum results. It does not claim the sample is representative, prove source completeness, or replace independent adjudication. Wilson intervals assume independent Bernoulli observations; clustered routes, dates or operators require cluster-aware inference. The 200-case South African pilot is diagnostic, not proof of <1% false-valid rate. The synthetic fixture under `scripts/tests/fixtures/` exists only to test arithmetic and input validation; it is not South African performance data.

## Test

```bash
python -m unittest discover -s scripts/tests -v
```

No CI result is claimed by this document.
