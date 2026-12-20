# River Pollutant Flux Benchmark (RPFB) v0.1

**Status:** deterministic benchmark contract + synthetic fixtures. No South African river observations, pollutant source attribution, regulatory compliance result, or intervention effect is claimed.

## 1. Why this benchmark exists

Concentration is not mass export. The transported mass across a river boundary is the time integral of concentration multiplied by discharge:

\[
M = \int_{t_0}^{t_1} C(t)Q(t)\,dt
\]

With concentration in mg/L and discharge in m³/s, (C Q) is g/s because 1 mg/L = 1 g/m³. Integrate over seconds and divide grams by 1,000 to obtain kilograms.

A concentration-only dashboard can improve while the pollutant mass exported rises during high flow. Conversely, a concentration increase during low flow need not imply the same load change. The covariance and timing of concentration and discharge matter.

## 2. Paradigm shift: benchmark the transported mass, not the sampled concentration

RPFB v0.1 tests whether a monitoring/estimation method reconstructs a known pollutant mass flux under sparse concentration sampling and changing discharge. It deliberately distinguishes:

- **Reference truth:** full synthetic high-resolution concentration and discharge series, integrated using the exact integral of the product of linearly varying Q and C on each interval.
- **Sparse observations:** a subset of concentration observations. Discharge remains available on the high-resolution time grid in this first benchmark. Sampling policies accept only timestamp and discharge records; they do not require a concentration field.
- **Estimators:** piecewise-linear concentration interpolation, last-observation-carried-forward, and arithmetic sampled-mean concentration multiplied by total discharge volume.
- **Sampling designs:** equal-budget time-stratified sampling; flow-stratified sampling using discharge level and absolute discharge change only; and a hybrid that reserves one-quarter of the same sample budget for seeded, time-stratified random sentinels while using the remaining samples for flow stratification. The primary v0.1 run records seed `20261220`; the target fraction (0.25), actual sentinel count (3), and actual fraction (3/13 = 23.08%) are embedded in each result artifact. In addition, a pre-registered 100-seed sweep over seeds 0–99 reports the distribution of load errors and separates flow-core event capture, sentinel-only capture, combined capture, and incremental capture attributable to sentinels. The point-source fixture explicitly declares its diagnostic event window as 540–560 minutes. The hybrid's sentinel schedule is deterministic for a declared seed and does not inspect concentration values.

This is a deliberately bounded v0.1. It does not implement LOADEST, WRTDS, WRTDS-Kalman, or data-driven sparse sensing. Those are comparator methods for a later adapter/benchmark phase, not methods this harness claims to outperform.

## 3. Exact interval integration

For a time interval of duration \(\Delta t\) seconds, assume Q and C vary linearly between endpoints:

- \(Q(u)=Q_0+u\Delta Q\)
- \(C(u)=C_0+u\Delta C\), with \(u\in[0,1]\)

The interval mass in kg is:

\[
M_{kg}=\frac{\Delta t}{1000}\left(Q_0C_0+
\frac{Q_0\Delta C+C_0\Delta Q}{2}+
\frac{\Delta Q\Delta C}{3}\right)
\]

This integrates the quadratic product exactly under the stated piecewise-linear Q/C assumption. A trapezoid over the product Q×C is not exact when both Q and C change linearly. Real measurements do not prove the interpolation assumption; it is simply the deterministic reference convention for this synthetic benchmark.

Input timestamps must be strictly increasing. Negative, non-finite, duplicate, or missing values block evaluation. No extrapolation beyond the first or last concentration sample is permitted. Unknown is never converted to zero.

## 4. Synthetic challenge suite

The fixture contains three 12-hour scenarios at 10-minute resolution:

1. **Storm-mobilised nutrient:** a discharge pulse with a delayed concentration pulse and hysteresis-like timing.
2. **Storm dilution:** discharge rises while concentration falls, testing whether concentration and load are kept distinct.
3. **Independent point-source pulse:** a narrow concentration pulse occurs away from the discharge peak. Flow-only adaptive sampling is not assumed to detect it.

All values and scenario timings are fabricated for software tests. They are not fitted to the Jukskei, any South African river, or a real pollutant.

## 5. Scoring

Every method is compared against the same synthetic reference mass and the same time boundary. Report:

- signed relative load error and absolute relative load error;
- total estimated and reference mass (kg);
- number and exact timestamps of concentration samples;
- scenario-specific and worst-scenario performance;
- estimator and sampling design as separate dimensions;
- sentinel seed-sweep mean, median, p95 and worst absolute relative error;
- event-capture attribution for the declared synthetic event window: flow-core, sentinel-only, combined, and incremental captures, separate from load-estimation accuracy.

Never rank models only by pooled mean error. Report worst-case and event-regime strata; a method may perform well for storm-mobilised nutrients and fail for point-source pulses. Concentration RMSE is a diagnostic, not a substitute for mass-load error.

For comparisons with field models, hold site, analyte, period, discharge record, sample budget, calibration information, and boundary constant. A model with continuous concentration observations must not be compared to a sparse-sampling method without exposing the information-budget difference.

## 6. Industry / SOTA comparators

- **USGS LOADEST:** regression-based stream load estimation from streamflow and concentration samples; outputs mean load estimates, standard errors and confidence intervals. Its documentation explicitly warns that a poorly specified model can bias load estimates and calls for residual diagnostics: https://water.usgs.gov/software/loadest/
- **USGS EGRET / WRTDS:** models concentration against time, discharge and season, then estimates concentration and flux trends; EGRETci adds uncertainty methods: https://water.code-pages.usgs.gov/EGRET/
- **WRTDS-Kalman:** targets daily/monthly/seasonal flux estimates and is an additional comparator when its data assumptions are met: https://water.code-pages.usgs.gov/EGRET/articles/WRTDSK.html
- **Data-driven sparse sensing (2025):** a recent study proposes optimising sample times and locations from high-resolution records; its reported site-specific errors were below ±2% for NOx and ±9% for total phosphorus with 20–80 samples/year at optimised times/locations. This is a research comparator, not a result transferable to a new catchment without validation: https://doi.org/10.1029/2025GL114935
- **Storm/sampling-frequency evidence (2024):** a three-watershed study found that coarsening sampling can bias species in different directions; monthly sampling produced an average 32.5% underestimate for K across those watersheds, while some ions were overestimated. The result motivates event-stratified tests, not a universal correction: https://doi.org/10.1016/j.scitotenv.2023.167379

The benchmark's contribution is not a new universal load estimator. It is a reproducible, adversarial, equal-information-budget harness to test estimators and sampling designs against transport-mass truth. The hybrid plan tests a key design response: hydrology-informed sampling can be efficient during runoff events, while randomized sentinels provide some chance of detecting pollutant pulses that are invisible in the flow signal. Sentinel sampling reduces but does not eliminate this blind spot, and a single isolated sample may not reconstruct a narrow pulse. Event-capture reporting must separate (a) flow-core detection, (b) sentinels that sample the event, (c) combined detection, and (d) incremental detections that would have been missed by the flow core. The sampling-policy functions operate on a hydrology-only record (time + Q); concentration values are only introduced after the sample schedule has been selected.

## 7. Qualification gates

**Software contract gates**
- Exact analytical unit-conversion and piecewise-linear product-integration tests pass.
- Zero invalid timestamp, duplicate timestamp, negative flow/concentration, NaN, or infinity inputs are accepted.
- No extrapolation or silent missing-to-zero conversion.
- All three sampling plans have exactly the declared sample budget and include both temporal endpoints.
- Sampling policies must run with no concentration field present. Sentinel selections are deterministic for a recorded seed and invariant to changes in concentration values; they must not leak target concentration into the sampling policy.
- The sentinel result is evaluated over the complete pre-registered 100-seed range; no best-seed selection or post hoc seed changes.
- Event capture is scored separately from mass-load error and attributed to the flow core versus randomized sentinels; combined capture must not be credited to sentinels when the flow core already sampled the event.
- A sampled event is not automatically a well-estimated event.
- Synthetic fixture schema and semantic tests pass on the exact commit.

**Research targets (not v0.1 claims)**
- Evaluate load error by analyte, flow regime, event class, season, and sampling budget.
- Add uncertain Q and C, covariance, laboratory censoring/detection limits, sensor drift, rating-curve uncertainty, gaps, and multi-station reach balances.
- For nominal 95% intervals, target empirical coverage near 95% on held-out synthetic and field datasets while reporting interval sharpness.
- Compare against LOADEST, WRTDS/WRTDS-Kalman, flow-weighted interpolation, regression, and sparse-sensing designs on matched data.
- Require site-held-out and season-held-out tests before transportability claims.

No fixed universal maximum percentage error is asserted here. Thresholds must be pre-registered for each analyte/use case and justified by the decision consequence.

## 8. Next extensions

1. Add field-compatible adapters for OGC SensorThings API and WaterML 2.0 while preserving observation time, result time, unit, method, quality flag, station identity and provenance.
2. Add censoring-aware likelihoods and uncertainty ensembles; do not substitute half the detection limit without a declared method.
3. Add multi-reach mass balances: upstream + tributary + point sources − downstream − withdrawals ± storage/change terms, with a closure residual and uncertainty.
4. Add load partitioning by event, season, land-use/source hypothesis and receiving reach without treating correlation as source attribution.
5. Extend active sampling to cost-weighted value-of-information policies; compare the flow-plus-random-sentinel design against fixed, flow-rated and event-triggered plans on equal sample, laboratory and telemetry budgets. Flow alone is not a pollutant sensor.
6. Test real Jukskei data only after lawful data access, station metadata, discharge calibration, lab QA/QC, detection limits, and community/rights safeguards are established.

## 9. Claim ceiling

RPFB v0.1 is a method contract and synthetic benchmark. It does not establish real pollutant concentrations or loads, source responsibility, ecological harm, regulatory non-compliance, intervention effectiveness, health effects, or suitability of a treatment technology.
