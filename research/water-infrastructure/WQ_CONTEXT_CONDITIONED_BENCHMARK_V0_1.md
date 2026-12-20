# Water Quality Context-Conditioned Benchmark Envelopes v0.1

**Issue:** #1073  
**Claim ceiling:** SYNTHETIC_MODEL_BENCHMARK_METHOD_ONLY

## Purpose and research basis

Seibert, Vis and Pool (2026) show for large-sample streamflow modelling that model performance depends on catchment and observation context; fixed universal NSE/KGE thresholds are misleading. They recommend local lower/uninformed and upper/calibrated benchmark anchors. Their 1,000-member random-parameter result is specific to the tested bucket-model/runoff setting and is not transferred blindly to chemistry.

v0.1 adapts the envelope *method* to water-quality evaluation, where analyte identity, matrix, fraction, analytical method, unit, censoring, spatial/temporal support and observation density materially affect score comparability.

## Paradigm

Replace a universal score threshold or global leaderboard with **a context-conditioned lower/upper performance envelope under matched evidence and holdout conditions**.

Each candidate is compared against anchors evaluated on the same holdout data and compatible stratum. A score from one analyte/matrix/method/censoring regime cannot establish skill in another.

## Stratum identity

Each envelope declares catchment regime/site, observed-property URI, matrix, fraction, method, unit, support, censoring model, season and observation-density class. The complete stratum has a digest. Each benchmark anchor must bind the exact stratum digest and partition/split digest; a mismatch blocks comparison.

## Lower and upper anchors

- Lower-skill anchor: naïve climatology, persistence, seasonal baseline or an ensemble of uncalibrated/random parameter configurations. Its ensemble size and provenance are declared.
- Upper-skill anchor: locally calibrated model evaluated on a separate holdout. It is an empirical attainable benchmark, not a perfect-model ceiling. It may be NOT_ESTIMABLE for sparse data.
- Candidate: same observations, support, transform, metric, direction, censoring likelihood and holdout split.

## Leakage controls

Training, calibration and assimilation identifiers must be disjoint from holdout identifiers. Duplicate or near-duplicate sample windows require a separate source-level receipt; v0.1 checks exact partition-ID overlap. Any holdout leakage blocks comparison.

## Metric semantics

Metrics carry direction. CRPS, log score, Brier, MAE and RMSE are typically lower-is-better; KGE/NSE may be higher-is-better when appropriate. Do not assume all scores share scale or interpretation.

Non-detects remain censored and require compatible censoring models. Concentration and load are different target variables. The score is not comparable if property, matrix, fraction, method, units, support, censoring or split differ.

## Targets (not results)

- 100% stratum/split/metric comparability for every reported envelope.
- 0 partition leakage.
- 0 non-detect-to-zero coercions.
- 0 concentration-to-load comparisons without explicit flow/conversion receipts.
- Report lower, upper and candidate distributions, uncertainty and per-stratum coverage separately.
- Use 1,000+ lower-anchor ensembles only where model dimensionality/compute justify it; measure convergence curves and resource cost. It is not a global requirement.
- Report upper-anchor initialization/parameter uncertainty; if unavailable, say NOT_ESTIMABLE.

## Limits

v0.1 is a synthetic methodology contract. It does not benchmark real chemistry models, calibrate a catchment, prove an upper bound or establish management value. The streamflow study does not constitute a water-quality result.

## References

- Seibert, Vis & Pool (2026), HESS 30, 5857–5871: https://doi.org/10.5194/hess-30-5857-2026
- Benchmark data archive: https://doi.org/10.5281/zenodo.20039003
- Luhede et al. (2024), water-quality VoI: https://doi.org/10.1016/j.ecolecon.2024.108128
- OGC Water Quality IE report 25-016: https://docs.ogc.org/per/25-016/25-016.html