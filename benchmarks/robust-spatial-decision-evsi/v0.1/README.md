# Sol-Atlas robust spatial decision-EVSI benchmark v0.1

**Status:** synthetic reference oracle; no field performance or SOTA advantage claim.

## Research question

A point-estimate EVSI planner can be mathematically correct and still be brittle when prior probabilities, sensor likelihoods, acquisition costs or conservation utilities are uncertain. A planning system should expose which assumptions drive its chosen observation and whether the choice survives plausible scenario shifts.

This benchmark compares three different decision criteria over the same frozen scenario set:

- **Nominal expected net EVSI:** maximize the scenario-weighted average.
- **Maximin net EVSI:** maximize the worst-case net EVSI across scenarios.
- **Minimax regret:** minimize the largest gap to the best feasible portfolio in any scenario.
- **Total-variation DRO:** maximize worst-case expected net EVSI over all reweightings of the nominal scenario probabilities within a declared total-variation radius. Radius 0 recovers nominal expected EVSI; radius 1 spans the full probability simplex and recovers maximin.

The benchmark always includes the no-observation option. Survey effort must fit the same hard budget in every scenario; survey costs and information quality may vary by scenario.

## Synthetic counterexample

There are two hypotheses, two actions, two candidate surveys and three scenarios with weights 0.7 / 0.1 / 0.2.

| Policy | Selected survey | Weighted mean net EVSI | Worst-case net EVSI | Maximum regret |
|---|---|---:|---:|---:|
| Nominal expected value | Multispectral material scan | 19.6 | -1.0 | 29.0 |
| Maximin | Archive cross-check | 9.0 | 3.0 | 15.0 |
| Minimax regret | Archive cross-check | 9.0 | 3.0 | 15.0 |

The multispectral survey is much more valuable under ordinary conditions, but its likelihood deteriorates sharply in the sensor-shift scenario. The archive survey has lower nominal value but remains useful in every scenario. Nominal optimization and robust criteria therefore choose different observations.


### Total-variation robustness curve

| TV radius | Selected policy | Worst-case expected net EVSI |
|---:|---|---:|
| 0.0 | Multispectral material scan | 19.6 |
| 0.1 | Multispectral material scan | 17.2 |
| 0.3 | Multispectral material scan | 12.4 |
| 0.5 | Multispectral material scan | 7.6 |
| 0.7 | Archive cross-check | 3.5 |
| 1.0 | Archive cross-check | 3.0 |

The policy changes near a TV radius of 0.6632 for this fixture. This is a sensitivity result for the declared three-scenario problem, not a universal robustness threshold.

### Lower-tail CVaR risk frontier

| Tail mass τ | Selected survey | Lower-tail CVaR net EVSI |
|---:|---|---:|
| 0.1 | Archive cross-check | 3.0 |
| 0.2 | Multispectral material scan | 8.5 |
| 0.5 | Multispectral material scan | 16.2 |
| 1.0 | Multispectral material scan | 19.6 |

The policy changes between tail mass τ=0.1 and τ=0.2 in this fixture. The tail mass is a risk preference, not a learned physical parameter; it should be pre-registered with decision-makers.


This is intentionally constructed. It is not an empirical claim about multispectral scanning or archival research.

## Protocol

1. Define scenarios before evaluating the planner. Record why each prior, likelihood, cost and utility range is plausible.
2. Include prior shift, sensor drift, material/occlusion changes, acquisition-cost changes and stakeholder utility sensitivity.
3. Include a no-observation action and hard budget/permission/safety constraints.
4. Compare nominal expected value, maximin net EVSI, minimax regret and human expert plans.
5. Publish scenario-specific net EVSI and decision changes rather than only a scalar robust score.
6. Use independent data to estimate plausible likelihood ranges; do not invent uncertainty sets after seeing the preferred policy.
7. Report sensitivity to scenario weights and include a worst-case scenario analysis. Robustness is only as credible as the scenario set.

## Finite-support DRO extension

The reference implementation uses a finite set of named scenarios and a total-variation ball around their nominal weights. For each candidate portfolio, it moves probability mass from the scenarios with the highest net EVSI to the lowest-scoring scenario, bounded by the declared TV radius. This exactly solves the finite-support weight-ambiguity subproblem; it does **not** construct a Wasserstein ball over raw sensor measurements, continuous covariates or unknown likelihood functions. Its guarantees apply only to the declared scenario support and radius.

The benchmark includes TV radii 0, 0.1, 0.3, 0.5, 0.7 and 1.0, plus lower-tail probability masses τ=0.1, 0.2, 0.5 and 1.0. The two boundary cases are tested: radius 0 equals nominal expected weighting; radius 1 equals maximin over the finite scenario set. The optimum worst-case value is tested as non-increasing with larger radii.

## Interpreting lower-tail CVaR

For a fixed portfolio, the lower-tail reward statistic sorts scenario net EVSI from lowest to highest and averages the worst τ probability mass, splitting a scenario's probability mass at the tail boundary when needed. In conventional loss-CVaR notation this is equivalent to `-CVaR_{1-τ}(-R)`, where `R` is net EVSI. The policy maximizes this lower-tail reward. This produces a risk-preference frontier between the worst case and the full nominal expectation. The tail-mass parameter τ must be chosen and pre-registered with decision-makers; it is not a property discovered by the sensor model.

## Limits

- Two binary hypotheses and a finite action set.
- Independent binary survey outcomes within each scenario.
- Exhaustive portfolio enumeration for at most eight surveys.
- Scenario probabilities are discrete weights; the TV ambiguity set only reweights the supplied finite scenario support and does not prove robustness to omitted scenarios or continuous distribution shift.
- No spatially explicit acquisition route, travel cost surface, correlated sensor model or adaptive sequential policy here; those are qualified in separate benchmarks.
- Synthetic utilities and likelihoods are not operational estimates.

## Run

```sh
cargo test --manifest-path reference/Cargo.toml
cargo run --manifest-path reference/Cargo.toml -- fixtures/robust-decision-case.json
```


## Spatial uncertainty baselines update (2026-11)

The spatial calibration comparison should include **Localized Spatial Conformal Prediction (LSCP)**, presented at ICML 2026, alongside ordinary split conformal, GeoCP, GeoSIMCP, bootstrap and provider-native predictive samples. LSCP combines local quantile regression with conformal calibration; its stated guarantees depend on spatial exchangeability and, for asymptotic conditional coverage, stationarity and spatial mixing. Do not transfer those guarantees to arbitrary spatial shifts.

A 2026 GeoSIMCP study explicitly combines geographic distance and feature-space similarity to address nearby but process-dissimilar locations. This reinforces a key challenge case for robust EVSI: geographic proximity alone must not imply likelihood transportability.

Benchmark policy comparison must keep three axes separate:
- probability-model calibration and applicability;
- ambiguity-set robustness and policy regret;
- observation value under the decision utility.

A robust policy score cannot repair a misspecified likelihood or an unsupported ambiguity set. Record the provenance and empirical basis for each uncertainty radius, likelihood shift and acquisition-cost range.

References:
- Jiang & Xie (2026), [Spatial Conformal Inference through Localized Quantile Regression](https://proceedings.mlr.press/v306/jiang26at.html), ICML/PMLR 306.
- Luo (2026), [Quantifying Uncertainty in Spatial Prediction for Nonstationary Spatial Processes](https://doi.org/10.1080/24694452.2026.2639721), GeoSIMCP.
- [OGC JSON-FG 1.0.0](https://www.ogc.org/standards/json-fg/), released 2026-05-21.

## Decision-aligned spatial acquisition research (2026-11)

A September 2026 *Environmental Modelling & Software* study recasts groundwater monitoring-network expansion as geostatistical active learning. It compares neighbourhood-aware, decision-task-aligned acquisition criteria—including a focal-logit utility that prioritizes neighbourhoods near a regulatory exceedance threshold—with dispersion and standard-error heuristics. In its groundwater nitrate case study, the focal-logit criterion delivered up to 58% greater gains in exceedance-mapping accuracy than the compared heuristics; focal-logit and SE criteria outperformed pointwise counterparts by roughly 45% on average. The look-ahead reduction in prediction standard error was competitive but substantially more computationally expensive. These are study-specific results and must not be generalized to other targets or claimed for Sol-Atlas ([Henkel et al., 2026](https://doi.org/10.1016/j.envsoft.2026.107091)).

This reinforces a critical distinction: **uncertainty reduction is not decision improvement**. A high-variance region may be irrelevant when every plausible state supports the same action. A lower-variance neighbourhood near a consequential decision threshold may be a better acquisition target. The next Sol-Atlas comparison should include:

- random sampling;
- maximum pointwise variance / standard error;
- maximum predictive entropy;
- spatial diversity / distance-based coverage;
- focal-logit or threshold-proximity acquisition;
- neighbourhood-weighted thresholded-area acquisition;
- decision-regret reduction / expected value of sample information;
- robust, correlation-aware sequential EVSI.

Every strategy must receive the same frozen candidate sites, data, acquisition budget, operational constraints and independent evaluation support. Report net decision regret, thresholded-area error, exceedance-map calibration, worst-neighbourhood error, improvement per acquisition cost, and total compute/time. A method cannot win by purchasing more samples or using more permissive support.

### Compose the existing Sol-Atlas work instead of building another predictor

1. #986 and #996 qualify calibration, support and the geographic deployment regime.
2. #991 computes the relevant spatial functional (e.g., weighted exceedance area, corridor exposure, or network reach), preserving unknown support.
3. #993 identifies where admissible hypotheses imply different actions and quantifies regret.
4. #985 computes dependent joint-observation and sequential value rather than assuming repeated or nearby samples are independent.
5. #987 compares nominal, maximin, minimax-regret, finite-support TV-DRO and lower-tail policies.

The unbuilt extension is a spatial acquisition adapter that uses provider-native predictive distributions and covariance, but optimizes the *change in qualified decision functional* under acquisition cost, rights, and robust likelihood uncertainty. Do not interpret the focal-logit paper as permission to replace EVSI with a threshold heuristic: benchmark both. The useful synthesis is a cheap task-aligned screening score followed by full correlation-aware decision EVSI for a short-list.



## Goal-driven BOED comparator (2026-11)

A direct adjacent method must be included in future matched experiments: **GoBOED**, a May 2026 preprint on goal-driven Bayesian optimal experimental design under model uncertainty. It combines an amortized variational posterior surrogate with a differentiable convex decision layer and optimizes a specified downstream decision objective rather than generic parameter information gain. Its reported tasks include source localization, epidemic management and pharmacokinetic control. This means “decision-focused experimental design” by itself is not a sufficient Sol-Atlas novelty claim.

Required comparison:
- GoBOED / decision-focused BOED where its posterior, likelihood and differentiable-decision assumptions can be instantiated faithfully;
- nominal Bayesian/expected information gain BOED;
- robust EVSI / finite-support TV-DRO and minimax-regret policies in this benchmark;
- spatial focal-logit / neighbourhood-aware active-learning baselines from Henkel et al. (2026);
- variance, entropy, spatial diversity and expert investigation plans.

The tournament must declare non-comparable cases when GoBOED's differentiable convex decision model, amortized posterior, or data requirements cannot be matched to the finite unweighted-world setting. Do not retrofit a surrogate or probability model and then attribute its assumptions to the reference oracle. Compare decision regret, selected observations, acquisition cost, policy stability under model/likelihood shift, and compute cost on matched tasks.

Reference: Go, Qian & Yoon (2026), [Goal-driven Bayesian Optimal Experimental Design for Robust Decision-Making Under Model Uncertainty](https://arxiv.org/abs/2605.26093), arXiv:2605.26093, submitted 25 May 2026. This is a preprint, not an independently established industry standard or a result reproduced by Sol-Atlas.


## Additional robust design comparators (2026-11-28)

### GoBOED: downstream decision objectives

Go, Qian & Yoon, *Goal-driven Bayesian Optimal Experimental Design for Robust Decision-Making Under Model Uncertainty*, arXiv:2605.26093 (25 May 2026), proposes GoBOED. It couples an amortized variational posterior surrogate to a differentiable convex decision layer and optimizes a downstream decision objective rather than generic parameter information gain. It reports source-localization, epidemic-management and pharmacokinetic-control experiments.

This is a direct comparator for decision-focused BOED, but the surfaced public record is an arXiv preprint / ICLR 2026 submission, not an accepted peer-reviewed publication. Do not describe it as an established industry standard or accepted ICLR paper. Compare only when the differentiable convex decision, likelihood, posterior and information assumptions can be represented faithfully; otherwise declare the task non-comparable. Do not force the unweighted finite-world oracle into a Bayesian surrogate merely to produce a ranking.

Reference: https://arxiv.org/abs/2605.26093

### GBOED: robustness to likelihood misspecification

Barlas, Sloman & Kaski, *Robust Experimental Design via Generalised Bayesian Inference*, arXiv:2511.07671v2 (revised 16 October 2026), develops Generalised Bayesian Optimal Experimental Design using Gibbs expected information gain. Its motivation is robustness to outliers and misspecified observation-noise models by replacing the ordinary likelihood update with a loss-based generalized Bayesian update.

Add it as a separate comparator from GoBOED:
- GoBOED is goal-/decision-objective-directed BOED.
- GBOED is loss-based generalized Bayesian design for model/noise robustness.
- Nominal EVSI, robust EVSI, minimax regret and finite-support TV-DRO are the explicit decision/risk baselines already represented here.
- The Sol-Atlas finite-unweighted-world lane remains probability-free; do not convert a GBOED or GoBOED score into a comparable metric unless the probability/loss and decision contracts match.

Reference: https://arxiv.org/abs/2511.07671

### Spatial uncertainty comparators and applicability

- LSCP is a peer-reviewed ICML 2026/PMLR 306 paper. Its stated finite-sample marginal coverage requires spatial exchangeability; its asymptotic conditional coverage result further assumes stationarity and spatial mixing. Those conditions must be tested, not generalized to arbitrary spatial distribution shift. Reference: https://proceedings.mlr.press/v306/jiang26at.html
- GeoSIMCP combines geographic proximity and feature-space similarity. Its own reported results show that the contribution of each component can vary by process and scale; for example, the optimized mixing can revert toward GeoCP where geographic distance dominates, while feature-space similarity can dominate for another process. The tournament must include geography-dominant, feature-dominant, mixed and abrupt regime-boundary challenges, plus sealed MAUP/scale experiments. Reference: https://doi.org/10.1080/24694452.2026.2639721

### Benchmark interpretation

Keep four dimensions separate:
1. predictive calibration and coverage;
2. decision-functional correctness and action-set agreement;
3. acquisition policy performance under matched cost and evidence budgets;
4. robustness to misspecified likelihoods, omitted scenarios and rights/support gaps.

A method can win one dimension and lose another. Publish Pareto fronts and per-case results; do not collapse these dimensions into one leaderboard score.


## GeoBCP competitor correction (2026-11-28)

The public `pengtum/geoconformal` project documents **GeoBCP** alongside GeoCP and GeoSIMCP. Its README (observed at blob SHA `e26fd8b9924239042af0d625fb949eb91f1a5bc8`) describes a Bayesian posterior over each local prediction interval, with posterior spread, local effective sample size and probability that an interval is uninformative. The README identifies this as “uncertainty about the uncertainty.” It also documents an optional `include_test_atom=True` finite-sample mode: where sparse local calibration data cannot certify the requested level, the interval becomes (+\infty), providing an explicit conservative abstention.

This is a relevant direct comparator for any Sol-Atlas claims about interval reliability, local evidence sufficiency or abstention under sparse spatial calibration. Therefore:
- Include GeoBCP posterior interval reliability, effective sample size, informativeness probability and infinite-interval abstention in the #986 uncertainty tournament.
- Compare on the same frozen spatial calibration cases, with identical base predictors, calibration/evaluation splits, locality features, confidence levels and access to evidence.
- Report marginal and worst-site coverage, interval width including the frequency of (+\infty), reliability posterior calibration, effective sample size, abstention rate and downstream decision regret.
- Distinguish predictive-interval uncertainty from evidence/rights admission and decision justification. GeoBCP's interval posterior does not by itself establish authority to use a source, semantic integrity across vendors, complete functional support or an action-level decision receipt.
- Treat the package README's finite-sample guarantee according to its documented assumptions and implementation; reproduce it from the exact package revision before making comparative claims.

This changes the novelty boundary: **uncertainty-of-uncertainty and conservative infinite-interval abstention are not unique Sol-Atlas ideas.** A defensible differentiation hypothesis remains the composition of spatial-functional and action-level qualification, upstream rights/evidence admission, multi-context action-equivalence, and exact dependency-bound decision receipts. This is a hypothesis to test, not a superiority result.

Primary implementation reference: https://github.com/pengtum/geoconformal (README blob SHA above; README identifies GeoConformal package 0.3.0).


## Risk-aware goal-oriented BOED comparator (2026-11-28)

Jakeman, White, van Bloemen Waanders, Kouri and Alexanderian, **Risk-Aware Goal-Oriented Bayesian Optimal Experimental Design** (arXiv:2609.08023, September 2026), is a particularly relevant new baseline for high-consequence spatial investigation.

The paper composes risk at three distinct levels:
1. A deviation measure of posterior predictive uncertainty for each quantity of interest.
2. A risk measure across the prediction domain, interpolating average / I-optimal and worst-case / G-optimal aggregation.
3. A risk measure over possible datasets, making the design robust to rare or anomalous observations rather than only optimizing average expected performance.

It derives these preferences from a regret function in a risk quadrangle, relaxes sensor allocations to continuous weights on a simplex, and uses a differentiable nested-quadrature estimator. It presents exact references in a linear-Gaussian lognormal model and a nonlinear extension, then demonstrates sensor placement in an advection-diffusion surface-water quality inverse problem. The paper reports that its risk-aware designs outperform expected-information-gain baselines in its demonstrated setting; do not transfer this result to Sol-Atlas or other spatial tasks.

This is a direct comparator for **tail-sensitive spatial functional acquisition**. It means “risk-aware, neighbourhood-aware, or consequence-weighted acquisition” alone is not a sufficiently narrow novelty claim.

### Required tournament lanes

| Lane | Methods | What must be matched |
|---|---|---|
| Predictive spatial uncertainty | GeoCP, GeoSIMCP, LSCP, GeoBCP, spatial block bootstrap, kriging / provider-native joint samples | Base predictor, training/calibration/test splits, coordinate/feature support, nominal coverage, tuning budget |
| Utility-directed uncertainty | Utility-Directed Conformal Prediction (ICLR 2025), decision-focused prediction sets | Decision loss, action mapping, coverage target, utility profile, data and calibration support |
| Goal-/risk-oriented experiment design | Classical EIG, covariance/variance gOED, risk-aware gOED, GoBOED, GBOED, nominal EVSI, robust EVSI / DRO | QoI / decision objective, likelihood and posterior assumptions, candidate design space, risk functional, acquisition budget |
| Spatial acquisition heuristics | Random, pointwise variance, entropy, spatial diversity, focal-logit / threshold-neighbourhood acquisition, expert plan | Same candidate sites, number/cost of observations, field access and safety, operational constraints |
| Incumbent workflows | ArcGIS Pro, Leapfrog Geo/Works, Bentley iTwin, FME | Exact version/license/module, native input/output support, operator effort, hardware, settings, and all unsupported/not-run functions |

Relevant paper links:
- Risk-aware goal-oriented BOED (2026): https://arxiv.org/abs/2609.08023
- Utility-Directed Conformal Prediction (ICLR 2025): https://proceedings.iclr.cc/paper_files/paper/2025/hash/0c6b452f1bbfb6905f6bac957d73b321-Abstract-Conference.html
- GoBOED (2026 preprint): https://arxiv.org/abs/2605.26093
- Generalised Bayesian OED / GBOED (2026 preprint): https://arxiv.org/abs/2511.07671

### What Sol-Atlas should test that these baselines do not directly settle

The proposed narrow contribution is **robust action-set equivalence over registered stakeholder, support and assumption contexts, under explicit evidence-admission and spatial-functional constraints**:
- preserve each physical hypothesis rather than compressing it into a posterior-only representation;
- partition only hypotheses with equal acceptable action sets across every registered context;
- keep unknown, rights-denied and incomplete support outside equivalence claims;
- expose finite action-switch witnesses and the exact assumption envelope, rather than converting a sensitivity distance into a probability;
- connect an observation to the specific action classes it can distinguish, after upstream admission and the full investigation cost;
- bind the result to the upstream functional, disagreement, admission and dependency receipts.

The comparison must still include risk-aware gOED and Utility-Directed CP. These methods may be stronger in their own Bayesian/risk/coverage regimes. Sol-Atlas should only claim an advantage where the task requires the additional cross-provider evidence semantics, unweighted admissible-world reasoning, multi-context action-set guarantees, unknown-support handling and portable dependency-bound receipts, and where those are measured independently.
