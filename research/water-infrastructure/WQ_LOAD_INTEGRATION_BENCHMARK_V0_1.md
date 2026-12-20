# Water Quality Concentration–Discharge Load Integration Benchmark v0.1

**Issue:** #1074  
**Claim ceiling:** SYNTHETIC_LOAD_ACCOUNTING_ONLY

## Purpose and research basis

A pollutant load is not a concentration. Instantaneous mass flux depends on the time-aligned product of concentration and discharge; cumulative load integrates this product over time. Sparse chemistry samples combined with higher-frequency discharge can introduce large bias, especially where storm events mobilize or dilute constituents.

Wang et al. (2024) used high-frequency chemistry records in three watersheds and found opposing biases for event-mobilized versus storm-diluted solutes when sampling was coarsened. Fresne et al. (2026) found load estimator and sampling-frequency performance varied with catchment size/population; their 4–7 hour cadence findings are study-specific, not a universal prescription.

## Paradigm

From deterministic concentration × flow multiplication to **time-aligned, support-aware probabilistic mass-flux reconstruction with auditable uncertainty decomposition**.

The v0.1 exact finite oracle uses linearly varying concentration and discharge over each interval. For interval duration Δt, endpoint values C0,C1,Q0,Q1, ΔC=C1−C0 and ΔQ=Q1−Q0, the exact integral is:

`Δt × (C0 Q0 + (C0 ΔQ + Q0 ΔC)/2 + ΔC ΔQ/3)`.

With concentration in mg/L and discharge in m³/s, multiply by 0.001 to convert integrated grams to kilograms. This exact analytic oracle is the correctness floor; approximate trapezoidal or regression estimators can be compared against it.

## Required evidence

- Chemistry sample/property/matrix/fraction/method/qualifier/LOD/LOQ and sample support;
- discharge observations or rating-curve/model receipt, unit and temporal support;
- location/control-volume identity and time alignment rule;
- event regime and storm context;
- conversion and integration method;
- uncertainty in concentration, discharge/rating curve, interpolation, missingness and temporal integration;
- source/right eligibility for both chemistry and flow inputs.

## Frozen synthetic corpus

Six cases: synchronous high-frequency control; sparse sampling misses an event-mobilized nutrient; sparse sampling misses an event-diluted constituent; asynchronous chemistry/flow without an alignment receipt; concentration without discharge; and left-censored non-detect without a censoring model. A seventh case enforces unit-conversion receipts.

All C(t), Q(t), timestamps and loads are synthetic.

## Non-compensatory rules

- Concentration and discharge must refer to the same location and compatible time support.
- A concentration sample cannot become a load without discharge/flow and a declared dimensional conversion.
- Time support mismatch without an alignment rule is BLOCKED.
- Left-censored values cannot be converted to zero; absent a censoring model they remain INVESTIGATE.
- Unit conversion without a receipt is BLOCKED.
- Storm/event sampling bias is reported separately by event type; no universal cadence is prescribed.

## Targets (targets, not results)

- 100% exact unit and dimensional checks.
- 0 load estimates without compatible flow and conversion receipt.
- 0 asynchronous pairings without a declared alignment method and uncertainty receipt.
- 0 non-detect-to-zero coercions.
- 100% provenance for chemistry, discharge/rating curve, alignment, conversion and integration.
- Report bias, MAE/RMSE, relative error, interval coverage and event-specific bias separately.
- Target <5% absolute relative error on well-observed synthetic reference cases.
- Report sparse-event failure modes, missing event proportions and uncertainty coverage rather than enforcing a universal sampling frequency.

## Baselines

Compare naive concentration × daily mean flow (negative control under mismatched time supports), linear C interpolation × high-frequency Q, flow-weighted mean concentration, regression C-Q estimators, event-stratified estimators, and probabilistic joint C/Q reconstructions.

## Limits

v0.1 is a synthetic physical-accounting and estimator benchmark. It does not establish real watershed loads, TMDL compliance, treatment effectiveness, ecological condition, source attribution or regulatory findings.

## References

- Wang et al. (2024), storm effects on river solute mass flux: https://doi.org/10.1016/j.scitotenv.2023.167379
- Fresne et al. (2026), total phosphorus sampling and load method optimization: https://doi.org/10.1016/j.jhydrol.2026.136270
- EPA, Monitoring and Evaluating Nonpoint Source Watershed Projects (pollutant load estimation): https://www.epa.gov/sites/default/files/2016-06/documents/nps_monitoring_guide_may_2016-combined_plain.pdf
- Luhede et al. (2024), water-quality monitoring VoI: https://doi.org/10.1016/j.ecolecon.2024.108128