# Hydrometric Rating Qualification Benchmark (HRQB) v0.1

**Status:** deterministic synthetic benchmark for rating-curve qualification and safe prediction. It is not a DWS rating, field calibration, gauge audit, or operational discharge estimate.

## 1. Why this is the next frontier

A stage sensor does not directly measure discharge. A rating curve maps stage to discharge under a particular hydraulic control, datum and period. That mapping can change after scour, deposition, vegetation, debris, control modification, downstream backwater or other hydraulic effects. Some rivers exhibit hysteresis: the same stage maps to different discharge on rising and falling limbs.

The key question is therefore not just "can we fit Q(h)?" It is "when is Q(h) valid, what uncertainty applies, and when must the system abstain?"

HRQB makes qualification, change detection and abstention part of the benchmark. It is designed to complement—not replace—hydrographer judgment and field discharge measurements.

## 2. Industry baseline and state of the art

- **USGS rating and data revision practice:** USGS records rating/shift revisions and requires reanalysis when a revision changes rated discharge by more than twice the maximum uncertainty of the applicable discharge measurements. Its guidance identifies example measurement quality bands of excellent <2%, good <5%, fair <8%, and poor 10%. These are measurement-quality categories, not a universal rating-model accuracy guarantee: https://water.usgs.gov/osw/RevisionsGuidance.html
- **USGS index-velocity policy:** measurements must be synchronized with stage and velocity, compared with rated discharge, and shift decisions considered against rating 95% prediction intervals. A documented physical rationale is required for a shift: https://water.usgs.gov/water-resources/memos/memo.php?id=458
- **OGC WaterML 2 Part 2:** formal exchange model for ratings, gaugings and cross-sections. HRQB's canonical contract is intended to preserve the associated lineage, not claim conformance by itself: https://www.ogc.org/standards/waterml/
- **Global river model benchmarking (2025):** proposes evaluation with discharge, water-surface elevation (WSE) and water-surface area (WSA), and variable-specific metrics. It highlights that peak-flow and low-flow skill matter differently for flood and drought decisions: https://doi.org/10.1029/2024MS004379
- **SWOT/model empirical evaluation (2026):** examines 68,347 reaches representing about 38% of global discharge and finds heterogeneous errors, with difficulty in heavily developed, multi-channel and arid settings. This is especially relevant to anthropogenically altered urban catchments: https://doi.org/10.1029/2026GL124323
- **Mass-conserving SWOT discharge (2026):** applies basin-scale conservation to time-averaged reach discharge and regionalized runoff; reported study-specific median absolute normalized errors improved from 30% to 15% in the Willamette and from 31% to 12% in the upper Ohio. These basin results do not transfer directly to a small urban river: https://doi.org/10.1029/2025WR042313

The differentiator we should pursue is **evidence-grade hydrometry**: preserve raw stage, datum, rating-curve revisions, discharge gaugings, uncertainty, hydraulic regime and abstention reasons as first-class data, then couple local measurements to reach-network conservation and remote sensing where resolution permits.

## 3. v0.1 method

A deliberately transparent single-valued reference model is fitted by uncertainty-weighted log-linear regression:

\[
Q = a(h-h_0)^b, \qquad
\log Q = \log a + b\log(h-h_0).
\]

- (h_0) is supplied as the synthetic gauge-zero offset; v0.1 does not claim to estimate it.
- Calibration weights are inverse squares of stated relative discharge-measurement uncertainty.
- A nominal 95% prediction interval includes measurement uncertainty and weighted parameter uncertainty.
- Prediction is permitted only inside the calibration stage range and on the calibration vertical datum. Extrapolation and datum mismatch block by default.
- Residuals are checked for persistent time-ordered shift and rising/falling limb separation. A detected shift or hysteresis invalidates an unqualified scalar rating.

The model is intentionally simple. More complex rating curves, index-velocity models, hydraulic models and machine-learned residual corrections are future comparators; they must face the same holdout and evidence constraints.

## 4. Synthetic adversarial cases

The frozen fixture tests five conditions:
1. Stable single-valued rating inside the measured calibration range.
2. Persistent +18% synthetic control shift.
3. Rising/falling hysteresis at the same stage.
4. Stage values beyond the calibration envelope.
5. A vertical-datum mismatch between calibration and validation.

All values are generated for contract tests; no Jukskei observations or DWS data are included.

## 5. Metrics and qualification gates

Report:
- median and p95 absolute relative discharge error;
- signed bias;
- nominal 95% prediction-interval coverage and width (coverage must be reported with sharpness);
- persistent-shift detection delay and false alarms;
- rising/falling phase residual separation;
- prediction, datum-block and extrapolation-block counts.

**Initial research targets—not v0.1 claims:**
- Stable in-domain: median absolute relative error ≤5%; p95 ≤10%.
- Uncertainty: 90–98% empirical coverage for nominal 95% intervals on sufficiently large, held-out datasets, while reporting interval width / interval score to prevent vacuous over-wide intervals.
- Control changes: detect a persistent shift within two complete validation windows; ≤5% false alarm rate per stable held-out series.
- Hysteresis: flag a stage-only rating when the rising/falling discharge separation exceeds 8% at matched stages, after accounting for gauging uncertainty.
- Extrapolation and datum mismatch: 100% blocked unless an explicit hydraulic extension and datum transformation are independently qualified.
- Do not split randomly by individual observations when adjacent points belong to the same flood hydrograph; split by event, time period and station.

These targets must be revised for the intended use, gauge class, flow regime and consequence. USGS measurement-quality bands are context, not pass thresholds for this model.

## 6. How to beat the baseline responsibly

1. **Segmented ratings with change-point evidence:** compare static rating, versioned piecewise ratings and documented shift curves. Measure detection delay, false shifts and affected-period traceability.
2. **Hysteresis-aware models:** compare stage-only rating against loop ratings and index-velocity methods using rising/falling event holdouts.
3. **Hydraulic extensions:** compare extrapolations against independent high-flow gaugings and hydraulic geometry; do not reward unvalidated high-stage predictions.
4. **Uncertainty calibration:** compare weighted regression, bootstrap intervals, Bayesian rating curves and heteroscedastic residual models on empirical coverage and interval score, not point accuracy alone.
5. **Network conservation:** couple qualified reach discharges with tributaries, abstractions, return flows and storage changes. Conservation residuals must include uncertainty, not force false closure.
6. **Satellite fusion:** use SWOT/WSE/WSA as complementary constraints where rivers are wide enough and quality filters support use; never treat satellite WSE as a local discharge measurement without a qualified hydraulic model.
7. **Active field gaugings:** choose the next discharge measurement by expected reduction in uncertainty or value of information, prioritizing under-sampled high/low flows and rating segments with wide prediction intervals.

## 7. Industry comparison protocol

Compare against hydrographer-approved stage-discharge ratings and shifts, index-velocity ratings where instruments exist, standard segmented rating practice, and hydraulic model estimates. For each station, preserve the rating version, period of validity, datum, gaugings used, gauging uncertainty, shifts, backwater/loop status and revision history.

Use event-blocked or chronological holdouts, station-held-out evaluation where possible, identical calibration data, common evaluation stages, and explicit high/low-flow strata. Report site and worst-stratum results; never pool away an urban, ephemeral or multi-channel failure.

## 8. Claim ceiling and next step

HRQB v0.1 tests a synthetic weighted rating fit, uncertainty interval, shift/hysteresis diagnostics, datum guards and abstention. It does not validate a physical gauge, provide a DWS rating, prove river discharge, or establish Jukskei conditions. The next empirical step is a permissioned DWS gauge package containing raw stage, discharge gaugings, datum history, rating versions, shifts, uncertainty and maintenance events.
