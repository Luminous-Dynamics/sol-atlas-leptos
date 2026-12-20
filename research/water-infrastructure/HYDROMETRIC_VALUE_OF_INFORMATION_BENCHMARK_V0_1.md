# Hydrometric Value-of-Information and Active Gauging Design Benchmark v0.1

**Status:** synthetic decision-design benchmark. It does not produce real-world field instructions, assess site safety, or validate a DWS station.

## Why this is a frontier

A rating curve's uncertainty is only partly a modelling problem. It also depends on which discharge gaugings have been collected. With finite crews, time, access, weather windows and measurement budgets, the next measurement is a resource-allocation decision.

The question changes from how to fit this curve to which permitted, safe, affordable field gauging is expected to reduce decision-relevant uncertainty the most. An efficient method should not simply choose the easiest stage or keep sampling already dense portions of the range.

This direction has prior art. Pool and Seibert (2021) studied active learning for timing point discharge observations with continuous water-level data and found selected observations could be hydrologically meaningful: https://doi.org/10.1016/j.jhydrol.2021.126448. Le Coz et al. (2014) developed a Bayesian rating-curve framework combining hydraulic knowledge and uncertain gaugings: https://doi.org/10.1016/j.jhydrol.2013.11.016. The 2024 Ratingcurve package automated segmented power-law fitting but notes the non-convexity and practical performance variability of existing rating fitting: https://doi.org/10.3390/hydrology11020014. Recent work on gauging-based shift detection explicitly accounts for gauging and rating uncertainty: https://doi.org/10.1029/2020WR028607 (first published 23 March 2021; correction posted 14 September 2026).

The proposed contribution is not inventing active learning. It is an auditable, safety-constrained, cost-aware decision benchmark whose output is linked to later measurements, calibration quality and global coverage gaps.

## v0.1 synthetic method

For a simple reference rating:

\(Q = a(h-h_0)^b,\quad y=\log Q=\alpha+b x,\quad x=\log(h-h_0).\)

Each gauging contributes a weighted information matrix:

\[I = I_0 + \sum_i \frac{1}{\sigma_i^2} \begin{bmatrix}1\\x_i\end{bmatrix}\begin{bmatrix}1&x_i\end{bmatrix}\]

where sigma_i is the declared relative discharge-measurement uncertainty and I_0 is a small numerical ridge. Parameter covariance is approximated by I inverse.

The benchmark compares five strategies under the same cost and gauging-count budget:

1. **Uniform stage:** spread gaugings across the candidate stage range.
2. **Random seeded:** deterministic random baseline.
3. **Maximum local uncertainty:** choose the candidate stage with the greatest current predictive parameter variance per field-cost unit.
4. **D-optimal:** greedily maximize log-determinant information gain per cost.
5. **I-optimal value:** greedily maximize reduction in risk-weighted integrated prediction variance per cost, where weights encode decision importance and flow-regime coverage priority.

The candidate selector can read only current gaugings, candidate stage, measurement uncertainty, field cost, safety approval, access authorization and risk-grid weights. Synthetic true discharge is hidden from the selector and used only after candidate selection to simulate the new measurement and score the updated rating.

## Hard constraints

- Unsafe or unauthorized candidates are ineligible before scoring. No expected information gain can override safety or permission.
- Candidate stages at or below the gauge-zero offset are rejected.
- Existing and newly simulated gaugings must share a declared vertical datum.
- No candidate discharge truth is available to the design policy.
- All policies share the same candidate pool, field-cost budget and maximum number of gaugings.
- Results distinguish expected information gain from realized synthetic holdout error.
- In real deployment, weather, river conditions, team capability, access rights, wildlife/land access and operational procedures must be assessed by responsible field teams. A numeric optimizer is not a safety authority.

## SOTA / industry comparison

Compare with manual hydrographer judgement and agency gauging schedules; uniform/equal-stage and equal-flow stratification; random or fixed-calendar sampling; Bayesian posterior-uncertainty and active-learning policies; D-optimal design (parameter identifiability) and I-optimal design (prediction precision over a target domain); BaRatin or equivalent hydraulic-prior rating inference; segmented power-law fitting such as Ratingcurve; and gauging-informed shift detection and dynamic rating assessment.

A method that maximizes parameter information can be poor for a specific operational objective. D-optimality and I-optimality are not interchangeable: D-optimality concentrates on overall parameter-volume reduction, while I-optimality targets prediction variance over the weighted stage/flow distribution. The benchmark reports both and scores realized holdout performance.

## Research targets (not results)

After empirical replication:

- At equal field cost and number of gaugings, reduce risk-weighted integrated prediction variance by at least 20% versus uniform-stage sampling in at least three of four pre-registered regimes.
- Maintain or improve median and p95 holdout discharge error; no more than a 1 percentage-point p95 degradation in any sufficiently sampled risk stratum.
- Include at least one safe, permitted measurement opportunity for each underrepresented flow stratum before calling a stage range qualified.
- Report expected gain, realized gain, field cost, abstention due to safety/access and worst-stratum uncertainty.
- Show repeatability across random seeds and station/region holdouts.

These are research objectives. The synthetic fixture cannot demonstrate field effectiveness or superiority over an agency's gauging programme.

## Global applicability

The same decision contract can be used across arid ephemeral, monsoonal flashy, ice-affected, braided, tidal/backwater, urban-regulated, floodplain and spring-fed stations. The risk grid is provider- and decision-specific: a flood-warning site may weight upper stages, while drought/environmental-flow work may weight low stages. Global benchmark aggregation must report every regime and worst group instead of optimizing for one pooled distribution.

## Claim ceiling

This benchmark tests mathematical design policies on synthetic power-law ratings. It does not choose safe field locations, issue field instructions, prove universal performance, replace hydrographer judgement, or claim superiority over BaRatin, Ratingcurve, USGS methods or existing agency practice.
### Statistical scope of the current design score

The v0.1 I-optimal score is a local linearized information-matrix reduction proxy, not a full Bayesian expected value of sample information (EVSI), expected utility calculation or calibrated prediction interval. It assumes reported relative discharge uncertainty can be approximated as a known log-space observation standard deviation and uses a single-segment power-law reference model. The small ridge is numerical regularization, not a substantive hydraulic prior. The synthetic test therefore isolates candidate-selection mechanics; it does not validate uncertainty calibration or nonlinear/segmented rating inference.

Before field use, compare the proxy against posterior simulation from BaRatin/Ratingcurve-like models, realistic heteroscedastic and correlated gauging errors, segmented ratings, hysteresis and shift uncertainty, as well as actual field cost and access constraints. The decision objective should eventually include the loss of the downstream decision (for example flood threshold exceedance or low-flow compliance), not only integrated parameter variance.
