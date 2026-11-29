# Sol-Atlas spatial uncertainty and calibration benchmark v0.1

**Status:** synthetic scoring oracle; no field or SOTA performance claim.

## Why this benchmark exists

A low average geometric error does not establish that uncertainty estimates are trustworthy. Likewise, a high classification accuracy can hide severe overconfidence in a particular sensor group or site. Sol-Atlas needs to report calibration and failure strata separately from average accuracy.

This benchmark provides an executable reference for:

- Brier score and log loss (proper scoring rules for probabilistic predictions), with an exact forecast-category Murphy decomposition into reliability, resolution and outcome uncertainty;
- equal-width expected calibration error (ECE) with the reliability-bin counts and gaps retained. ECE is diagnostic only because it is binning- and sample-size-sensitive;
- selective risk versus coverage when low-confidence predictions are withheld;
- empirical coverage and width of nominal 95% spatial measurement intervals;
- mean absolute metrology error;
- worst sensor-group and worst-site interval coverage;
- traceability receipts binding each measurement to instrument/modality, calibration status, CRS/units, environment, uncertainty budget, reference method and processing lineage. The synthetic receipts explicitly state that no physical calibration or reference evidence was supplied;
- train/evaluation separation at whole-site granularity;
- deterministic site-cluster bootstrap percentile confidence intervals for Brier, log loss and spatial interval coverage.

## Tiered spatial validation: match the split to the deployment claim

A random fold estimates performance when evaluation points are exchangeable with the sampled geographic mixture. It does not, by itself, estimate transfer to a new region. Recent 2026 work provides a useful tiered protocol: random folds, a training-size-matched random control, coordinate clusters, spectral communities of a nearest-neighbour graph, administrative-area holdouts, and an external regional stress test. In its Baltimore case study, random-fold performance exceeded cluster/graph splits, while administrative and external-region holdouts were harder. The authors also show why matched-size controls and sensitivity to block scale matter. This is a baseline protocol, not a universal claim that every spatial block split is superior ([Jiang et al., 2026](https://doi.org/10.1016/j.mex.2026.104072)).

Sol-Atlas should label the intended deployment regime before selecting its headline metric:

| Tier | Split / challenge | Claim supported |
|---|---|---|
| T0 | Random folds, repeated seeds | Within-mixture interpolation diagnostic only |
| T1 | Size-matched random control | Separates geographic structure from reduced training-set size |
| T2 | Coordinate blocks/clusters and buffered holdouts | Spatial separation within the sampled region |
| T3 | Nearest-neighbour graph spectral communities | Transfer across graph-defined spatial communities |
| T4 | Administrative-area / leave-one-region-out | Transfer to a distinct jurisdiction or operational area |
| T5 | External region, sensor, campaign or season | External geographic / acquisition-regime stress test |

For each tier, publish fold/site counts, training-size distribution, repeated-seed variability, spatial residual autocorrelation, block-scale sensitivity, nearest-training-support distance, and all primary metrics. Where the outcome is probabilistic, retain Brier/log loss and proper distributional scores alongside coverage and width. Report worst-site, worst-sensor and worst-community performance; never allow a pooled score to hide a failing region.

Two controls are important. First, use matched-size random partitions so that a drop in performance is not misattributed to geography when fewer training observations explain it. Second, do not turn spatial blocking into a universal acceptance gate: a block split can be pessimistic for a deployment task that is genuinely local interpolation. The qualification receipt must name the deployment regime and state which tiers were run, omitted, or not applicable.

**Headline rule:** an interpolation result is not a geographic-transfer result. Only external-region or equivalent independent campaign evidence may support a claim of transfer to a new region. Calibration must also be fit without using the final sealed evaluation region.

## Synthetic oracle

The fixture intentionally includes one highly confident but wrong probability prediction and a photogrammetry group with weaker interval coverage than TLS. The reference tests assert:

| Metric | Synthetic value |
|---|---:|
| Brier score | 0.2150167 |
| Log loss | 0.9844226 |
| 5-bin ECE | 0.2483333 |
| Nominal 95% interval empirical coverage | 66.67% |
| Mean interval width | 0.566667 |
| Mean absolute error | 0.316667 |
| Worst sensor-group coverage | 33.33% |
| Worst site coverage | 50.00% |

These results are designed to demonstrate that aggregate metrics and worst-stratum performance can tell different stories. They are not estimates of Sol-Atlas or any real sensor system.

## Metrology receipt and physical-evidence boundary

Every scored metrology observation now names a receipt identifying its instrument modality and site. The receipt provides fields for calibration certificate status, coordinate reference system, acquisition setup, environment, GUM-style Type A/Type B uncertainty contributions and covariance terms, reference survey and processing lineage. All six receipts are **synthetic fixtures**: they explicitly contain no real calibration certificate, no physical reference survey and no artifact digests. They validate linkage and schema behavior only. A field dataset cannot be qualified until actual instrument certificates, reference-control observations, data digests, environmental logs and independently reviewed uncertainty budgets replace these placeholders.

## Interpreting the Brier score

Brier score is an overall proper forecast score, not a calibration-only measure: it combines reliability, resolution and outcome uncertainty. The reference scorer therefore also emits the exact finite-sample forecast-category Murphy decomposition `BS = reliability - resolution + uncertainty`, grouping identical forecast probabilities. Sparse forecast categories can make the components noisy, so retain category counts and do not substitute the decomposition for reliability diagrams or independent-site evaluation.

## Protocol recommendations

1. Split by whole site, survey campaign and acquisition session; do not let scans from one physical site leak across train and evaluation.
2. Keep a sealed evaluation set and independent reference metrology (TLS/total station/GNSS or another qualified measurement process).
3. Report Brier and log loss alongside reliability diagrams; ECE depends on binning and sample size and must never be the sole calibration metric. Add adaptive-bin / debiased ECE and confidence intervals for real evaluation.
4. Report interval coverage with interval width and uncertainty units/method. A nominal 95% interval with 95% coverage but unusably wide bounds is not sufficient.
5. Break out sensor, material, scale, occlusion, operator, environment and site strata; publish worst-group coverage and selective risk. Include spatially weighted conformal baselines where local dependence or nonstationarity is material.
6. Compare human / survey-metrology baseline, uncalibrated model, post-hoc calibrated model, ensemble or conformal method, and abstention policies on the same frozen holdouts.
7. Pre-register target coverage and statistical confidence bounds before the evaluation. Small samples such as this fixture are only for implementation checks.
8. Estimate uncertainty in the benchmark metrics by resampling whole sites/campaigns, not individual points. The small synthetic three-site bootstrap here only validates the implementation; three clusters are far too few for a strong empirical interval.

## Agent-workflow benchmarks are an orthogonal outer layer

The model/calibration benchmark above should remain separate from geospatial agent task completion. A model can complete GIS workflows while producing overconfident spatial intervals; a calibrated estimator can still be embedded in a poor agent workflow.

Two current workflow comparators are useful:
- **Axis Spatial Spatial Agent Index v2** evaluates agent task completion on Earth-Bench V2, GeoBenchX and GS-QA2, with one scored attempt per task. Its 25 November 2026 snapshot reports a leader at 86/100 and GPT-6.1 Sol xhigh/Codex at 82. The broader Spatial Intelligence Index adds guided workflows, vision and geospatial knowledge; do not mix its 89/100 text-only leader with the Agent Index score.
- **GeoNatureAgent Benchmark (2026)** evaluates 93 tasks across 18 categories using 16 tools over a self-hostable environmental API. It runs three temperature-1 seeds and reports task-level cost as an orthogonal axis. The paper highlights close-value comparison tasks as a failure area.

Use these as *outer agent-workflow baselines* around the same frozen spatial prediction/calibration components. When the agent returns results, score the produced distributions with this benchmark's calibration, interval-coverage, selective-risk and worst-site metrics. A high agent pass rate does not waive a calibration failure; a calibrated prediction does not automatically pass the end-to-end agent task.

Primary references: [Axis Spatial Agent Index v2](https://www.axisspatial.com/arena/agent-index), [Spatial Intelligence Index v2 methodology](https://www.axisspatial.com/arena/methodology/intelligence-index), [GeoNatureAgent Benchmark](https://arxiv.org/abs/2606.12821).

## Initial qualification targets (proposed, not measured)

- Empirical coverage statistically compatible with nominal coverage on independent sites, with confidence intervals and width reported.
- No sensor group silently omitted from aggregate reports.
- Calibration reporting contains Brier, log loss, reliability bins, ECE, selective risk/coverage, interval coverage/width, and worst-site/sensor breakdown.
- Zero train/evaluation site overlap.
- Every score traceable to frozen prediction rows, reference observations, configuration and dataset digests.

## Run

```sh
cargo test --manifest-path reference/Cargo.toml
cargo run --manifest-path reference/Cargo.toml -- fixtures/calibration-case.json
```


## Direct spatial uncertainty comparators (2026-11-28)

The calibration tournament must include **GeoBCP** in addition to GeoCP, GeoSIMCP, LSCP and spatial block bootstrap. The public `pengtum/geoconformal` project (README observed at blob SHA `e26fd8b9924239042af0d625fb949eb91f1a5bc8`; package README identifies version 0.3.0) documents:
- GeoCP geographic weighting and GeoSIMCP joint geographic + feature-similarity weighting;
- GeoBCP, a Bayesian posterior over each local conformal interval threshold, with posterior standard deviation, local effective sample size and probability the interval is infinite/uninformative;
- optional `include_test_atom=True` finite-sample correction: where local calibration support is insufficient, the interval becomes (+\infty), an explicit conservative abstention instead of silently narrow coverage.

Benchmark GeoBCP against the same frozen base predictors, train/calibration/test partitions, support, confidence levels and candidate locations. Report nominal and empirical coverage, interval width including infinite-interval frequency, local effective sample size, posterior calibration of reliability diagnostics, abstention rate, worst-sensor/site performance and downstream decision regret. Do not equate GeoBCP's interval reliability posterior with legal/rights admission, source authenticity or action-level decision qualification.

Also include **Localized Spatial Conformal Prediction (LSCP)** (ICML 2026/PMLR 306). Its stated marginal-coverage guarantee depends on spatial exchangeability; its asymptotic conditional-coverage result additionally depends on stationarity and spatial mixing. Benchmark inside those assumptions, then stress-test abrupt regime change, feature/acquisition-process shift and MAUP without asserting those guarantees persist outside their assumptions. Research repository: https://github.com/scotthanyang/Spatial-CP.

**Utility-Directed Conformal Prediction (ICLR 2025)** is a separate utility-aware prediction-set comparator. Its contribution is to incorporate downstream decision loss and user-specified utility while retaining its stated conformal coverage guarantees. This is prior art against generic claims of decision-aware uncertainty; keep its prediction-set/coverage metrics separate from the spatial functional and action-equivalence metrics. https://proceedings.iclr.cc/paper_files/paper/2025/hash/0c6b452f1bbfb6905f6bac957d73b321-Abstract-Conference.html

### Comparison axes must remain separate

1. Pointwise predictive calibration and coverage.
2. Local interval reliability / effective support.
3. Functional or area-level coverage.
4. Decision-set or action-level consequences.
5. Rights/authority and semantic evidence admission.

No single weighted score may allow good calibration to compensate for unsupported rights, missing critical support, or an invalid physical reference. GeoBCP, LSCP or UDCP may outperform Sol-Atlas on their specific predictive/UQ objectives; the Sol-Atlas research question is whether it composes those outputs with cross-provider evidence and action qualification more reliably.
