# Earth Observability: dependence-aware coverage audit v0.1

**Status:** diagnostic reference implementation and synthetic campaign; no real sensor validation.  
**Parent:** #771 — EARTH-OBSERVABILITY-QUAL-002.  
**Composes with:** joint-network hypotheses, the evidence-dependency graph, sensor-observability envelopes, block-level calibration, and the existing EVSI kernel in PR #133 / issue #134.  
**Ownership:** Sol-Atlas owns this receipt and diagnostic interface; Symtropy owns physical measurement models and sensor calibration; Symthaea may consume the diagnostic for planning; Mycelix remains the authority, source-rights and custody owner.  
**Claim ceiling:** this work does not establish statistical independence, stationarity, exchangeability, calibrated coverage, physical truth or safety integrity.

## 1. The missing axis

The existing evidence-dependency graph captures declared common ancestry: source evidence, transforms, calibration, observations, events, asset hypotheses, decisions and exports. That is necessary for common-cause reasoning, but it cannot by itself measure residual temporal dependence in a sequence of coverage outcomes.

Conversely, an empirical autocorrelation estimate or effective-sample-size diagnostic cannot establish that two instruments have independent provenance, organizational control, clocks, correction streams or calibration histories.

Keep two dimensions separate:

1. Declared lineage: which known sources, transformations, calibration artefacts, clocks, correction products and infrastructure are shared?
2. Observed ordered dependence: how do block-level coverage outcomes co-vary over the sequence, and are visible changes present?

Neither proves the other. Complete declared lineage is not stochastic independence; low estimated autocorrelation is not causal independence or exchangeability.

The input unit is one predeclared mission, survey, acquisition session or other domain-reviewed block. A block outcome is 1 only when the frozen scoring protocol says the whole block satisfied its coverage event; otherwise it is 0. Pixels, radar traces and individual timestamps must not be promoted to independent blocks to inflate sample size.

## 2. Implemented diagnostic

The reference implementation is under tools/earth_observability/dependence_aware_coverage/. It uses only the Python standard library.

A receipt records:
- ordered block count, success count and empirical block coverage;
- an IID Wilson interval, explicitly a reference only;
- Bartlett/Newey-West HAC interval where variance is estimable and diagnostic effective sample size clears a predeclared policy floor;
- sample autocorrelations, marked descriptive only;
- circular moving-block-bootstrap percentile intervals across predeclared block lengths;
- a two-segment split scan, explicitly not a p-value or multiplicity-adjusted change-point test;
- declared lineage status and optional lineage receipt digest;
- sequence, ordered block-ID, policy and receipt digests;
- explicit false values for statistical independence, stationarity and exchangeability being established.

The receipt verifier checks digest and input binding only. Its hashes are unkeyed: they do not authenticate the producer. A successful check is INTEGRITY_AND_INPUT_BINDING_VERIFIED_ONLY, never a statistical validity pass.

### Fail-closed behavior

- Constant all-success or all-failure sequences have no empirical variance from which this HAC estimator can estimate sampling uncertainty. The HAC interval is withheld rather than replaced with a zero-width certainty interval.
- An estimated effective sample size below the predeclared floor withholds the HAC interval from the combined disposition.
- Incomplete or unknown lineage remains LINEAGE_INDETERMINATE.
- Materially different conclusions across tested bootstrap block lengths yield BLOCK_LENGTH_SENSITIVE.
- The split scan is screening only; it does not claim a calibrated false-alarm probability.

### Statistical limitations

HAC/Newey-West: the interval is asymptotic and requires suitable weak-dependence/stationarity conditions and bandwidth choices. The fixed bandwidth here is an input, not a universal setting. The derived effective sample size is diagnostic, not a finite-sample guarantee.

Moving-block bootstrap: the circular moving-block bootstrap is approximate and relies on stationarity or sufficiently stable local structure and suitable block-length scaling. Circular wrapping can be inappropriate across actual regime boundaries. Sensitivity analysis does not prove which block length is correct.

Change-point scan: scanning many split points inflates false-alarm probability. v0.1 emits a maximum standardized gap but no nominal p-value. A formal detector needs a multiplicity-adjusted test, declared change-point model or online sequential guarantee.

None of these methods validates target-label sampling, transport to a new region/season/instrument, or the physical measurement model.

## 3. Current research baselines

| Baseline | Published capability | v0.1 status |
|---|---|---|
| Zheng & Proutiere, ICML 2024, Conformal Predictions under Markovian Data | Bounds split-conformal coverage gaps using Markov mixing properties; proposes K-split thinning. | Not implemented; first formal Markovian conformal comparator. |
| Barber & Pananjady, ALT 2026, Predictive inference for time series | Switch-coefficient characterization of split-conformal coverage loss for stationary beta-mixing processes, including predictors with memory. | Not implemented; add theory-matched simulations. |
| Retzlaff et al., COPA 2025 | VaR-style marginal/conditional coverage backtesting and Diebold-Mariano interval-score comparison for non-stationary time series. | Not implemented; stronger formal backtesting comparator than our split screen. |
| Sun & Yu, NeurIPS 2025, CPTC | State prediction plus online conformal prediction for time series with change points. | Not implemented; compare adaptation delay, coverage and interval width. |
| RAIM/ARAIM, solution separation and jackknife ARAIM | Fault-hypothesis integrity monitoring, fault exclusion, integrity-risk allocation and protection levels. | Adjacent GNSS integrity baseline; generic HAC intervals are not HPL/VPL or integrity-risk allocation. |

References:
- Zheng & Proutiere (2024), https://proceedings.mlr.press/v235/zheng24j.html, ICML / PMLR 235.
- Barber & Pananjady (2026), https://proceedings.mlr.press/v313/barber26a.html, ALT / PMLR 313.
- Retzlaff et al. (2025), https://proceedings.mlr.press/v266/retzlaff25a.html, COPA / PMLR 266.
- Sun & Yu (2025), https://proceedings.neurips.cc/paper_files/paper/2025/hash/12271b64c483ad8f6192eb6aaa102044-Abstract-Conference.html, NeurIPS 2025.
- Wang et al. (2026), https://doi.org/10.1016/j.asr.2026.09.026, Advances in Space Research 78(11). Its abstract limits validation to GNSS position-solution faults and leaves inertial/combined faults for future work.
- Yan et al. (2026), https://doi.org/10.1007/s42401-026-00457-2, Aerospace Systems.

## 4. Synthetic campaign

The committed campaign uses 80 seeded trials per process, 500 ordered blocks per trial, 199 bootstrap replicates and predeclared block lengths 1, 10, 30, 60 and 100.

| Process | True mean | IID Wilson interval coverage | HAC coverage when available | MBB coverage at L=30 | Split-screen trigger rate |
|---|---:|---:|---:|---:|---:|
| IID Bernoulli | 0.90 | 95.0% | 91.3% | 92.5% | 1.3% |
| Stationary Markov, rho=0.60 | 0.90 | 68.8% | 80.0% | 82.5% | 42.5% |
| Stationary Markov, rho=0.85 | 0.90 | 48.8% | 82.6% | 86.3% | 90.0% |
| Two-regime IID shift, 0.98 to 0.78 | 0.88 | 97.5% | 100.0% | 100.0% | 100.0% |

Coverage-rate intervals in the JSON report use Wilson intervals across the 80 simulation trials; point estimates are noisy. At rho=0.85, HAC was available in only 69/80 trials after the diagnostic ESS floor. Even when available, observed interval coverage was below 95%. MBB with L=30 also undercovered in 11/80 trials. Those are failures of the tested finite-sample settings and are intentionally retained.

The regime-shift row is scored only against the full-window mean. It does not validate within-regime or post-change coverage. The split-screen response is a stress diagnostic, not a calibrated detection probability.

Conclusion: a generic HAC+MBB wrapper is not a dependence correction for safety claims. v0.1 can expose implausible IID assumptions and demonstrate where its own approximations fail. The next correct move is to implement formal, assumption-specific comparators and abstain outside their domains.

Exact report: tools/earth_observability/dependence_aware_coverage/reports/dependence-coverage-campaign.json.

## 5. Next benchmark programme

Synthetic process panel:
1. IID coverage at 90%, 95% and 99%.
2. Two-state Markov chains over stationary rates and mixing times.
3. AR(1), beta-mixing and long-memory processes with known or deliberately violated assumptions.
4. Abrupt/gradual change points, recurrent regimes and seasonality.
5. Common latent environmental states shared by distinct acquisition systems.
6. Burst outages, missing/duplicate/stale blocks and irregular sampling.
7. Heavy-tailed/non-Gaussian residuals and simultaneous sensor faults.
8. Predictor-memory effects where forecast residuals inherit dependence from rolling model state.

Matched statistical baselines:
- IID split conformal / Wilson reference.
- Markovian K-split conformal where mixing assumptions are declared.
- Switch-coefficient / beta-mixing theory where the model class applies.
- CPTC or another online change-point conformal method.
- VaR-style binary/geometric backtesting and interval-score comparisons.
- HAC with preregistered bandwidth sensitivity.
- Moving/stationary block bootstrap with preregistered block-length sensitivity.

Do not let a baseline select its bandwidth, block length, change point or model after inspecting blind truth. Include tuning cost or a separate tuning split.

Spatial/sensor panel: after T0/T1, use rights-cleared GNSS/IMU, GPR, ERT, borehole or remote-sensing data with campaign/site splits. A block is a whole acquisition session or mission, not a point. Include leave-site/season/instrument/operator-out splits, urban GNSS multipath, clock/correction outages, sensor common-mode drift, calibration changes and coordinate-registration drift. Report detection delay, false alerts, protection levels where applicable, target-label budgets, subgroup coverage, selective risk, abstention and site-clustered intervals.

The Earth Observability T0 to T4 validation ladder remains authoritative: structural contract, analytic synthetic, physics synthetic, retrospective physical and prospective blind physical. Symtropy owns physical forward models and sensor likelihoods. Sol-Atlas records scope and evidence receipts. Mycelix controls rights/custody. An independent domain reviewer owns ground-truth adjudication.

## 6. Proposed promotion targets (not achieved)

- False NO_UNDERCOVERAGE_SIGNAL on supported synthetic regimes: <=1% at the declared test level, with multiplicity handled.
- Power >=80% for a preregistered 5-percentage-point coverage loss at a stated dependence/mixing range and sample size.
- Change-point detection delay: median/p95 and false alerts per 1,000 blocks, with application-specific limits.
- Report marginal and subgroup/regime coverage plus interval width, CRPS or interval score where appropriate.
- Every declared dependence/fault scenario either satisfies the prespecified gate or returns INDETERMINATE / OUT_OF_DOMAIN.
- 100% deterministic receipt/input/policy digest agreement and independent implementation parity on frozen cases.
- Spatial runtime is benchmarked separately against PostGIS/Sedona; this work does not replace geospatial execution engines.

No aggregate score may compensate a false integrity pass with lower latency or higher average recall.

## 7. Integration contract

Symtropy-qualified physical observation/residual → frozen mission or survey block score → Mycelix lineage and authority context → Sol-Atlas dependence/coverage diagnostic receipt → existing Symthaea/EVSI workflow.

This work consumes block-level outcomes after the physical pipeline defines them. It does not generate sensor likelihoods or decide whether a feature is a physical asset. The existing EVSI implementation remains the sole owner of EVSI arithmetic. The receipt is an input diagnostic; it cannot authorize an investigation or change a protected decision. Missing or disputed target truth remains unknown.

## 8. Explicit non-claims

- No proof of independence from low ACF, ESS or complete lineage.
- No proof of stationarity from a split scan that did not trigger.
- No finite-sample coverage guarantee from Newey-West or moving-block bootstrap.
- No physical sensor, coordinate or ground-truth correctness claim.
- No promotion of statistical coverage into a deterministic hard bound.
- No safety, excavation, construction, navigation or actuation authorization.
- No better-than-SOTA claim. Formal K-split, switch-coefficient, CPTC and VaR-backtesting comparators remain future work.
