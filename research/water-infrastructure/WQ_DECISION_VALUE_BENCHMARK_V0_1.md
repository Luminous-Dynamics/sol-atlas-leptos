# Water Quality Decision-Value and Adaptive Monitoring Benchmark v0.1

**Issue:** #1071  
**Claim ceiling:** SYNTHETIC_DECISION_THEORY_ONLY

## Purpose and research basis

Water-quality decision support has established VoI/EVOI methods, and recent research frames information selection as a core policy-design choice. This benchmark operationalizes that insight for evidence-constrained monitoring decisions.

Luhede et al. (2024) use Monte Carlo VoI to assess nitrogen monitoring and show sensitivity to management cost and prior probability. A 2026 Water Resources Research review describes information representation as an underexplored policy input, especially under extremes, nonstationarity and multiple objectives. A 2026 low-cost sensor deployment paper combines VoI, uncertainty and network refinement.

## Paradigm shift

Optimize **decision value per unit acquisition cost and delay**, not information entropy or predictive accuracy alone. Information matters when it changes a feasible decision. High-entropy or high-resolution data can have zero decision value; a low-cost measurement can have high value if it resolves a consequential action choice.

Rights, measurement, modality and stakeholder/service-floor constraints are hard gates. They cannot be offset by high expected utility or information value.

## Exact finite oracle

v0.1 uses small finite state/action/signal spaces so the reference oracle can compute baseline expected utility, expected utility after observing a signal, EVSI and net EVSI exactly. The base action set excludes any action failing a hard constraint. The observation model supplies P(signal | state); Bayes updates are computed exactly under the declared prior.

For state s, action a, prior p(s), signal y and likelihood L(y|s):

- Baseline utility = max over feasible a of sum_s p(s) U(s,a).
- P(y) = sum_s p(s) L(y|s).
- Posterior p(s|y) = p(s)L(y|s)/P(y).
- With-information utility = sum_y P(y) max over feasible a of sum_s p(s|y) U(s,a).
- EVSI = with-information utility minus baseline utility.
- Net EVSI = EVSI minus acquisition cost minus decision-delay cost.

v0.1 does not model risk aversion, correlated measurements, continuous states or real environmental utility calibration. Those belong in later benchmark versions.

## Frozen synthetic corpus

Six cases:
1. Qualified signal has positive net decision value.
2. Perfect information is decision-irrelevant and has zero EVSI.
3. Rights-ineligible data cannot be used for a decision.
4. Acquisition cost and delay exceed information value.
5. A high aggregate utility action is excluded by a hard stakeholder floor.
6. Unmodelled missingness remains INVESTIGATE.

All probabilities, utilities, costs and signals are synthetic. No real-site management recommendation is produced.

## Baselines and comparative evaluation

- no-information baseline / current monitoring network;
- uniform fixed-grid or fixed-cadence acquisition;
- entropy / mutual-information maximization;
- predictive-score-only acquisition;
- greedy cost-per-sample acquisition;
- conventional EVSI/EVOI optimizer under the same utility and likelihood model;
- evidence-constrained robust decision-value policy.

Use identical latent states, priors, utility functions, costs, feasible actions and budget. For small cases, compare against exact enumeration. For larger cases, report approximation gap and runtime separately.

## Metrics

- EVPI and EVSI;
- net EVSI after collection, lab, processing, operating and delay cost;
- expected, CVaR and worst-case regret;
- stakeholder-specific service-floor and ecological/authority constraints;
- value per dollar, value per sample and value per unit latency;
- calibration and proper scoring rules, reported separately from decision utility;
- information coverage and missingness by stakeholder, place, period and modality;
- robustness to prior shift, nonstationarity, measurement bias and missing-not-at-random observations.

## Targets (targets, not measured results)

- 100% exact oracle agreement on the frozen finite cases.
- 0 use of blocked or rights-ineligible evidence in a permitted decision.
- 0 violation of hard stakeholder/environmental/service constraints.
- 0 false promotion of modelled/remote/synthetic inputs into qualified direct observation.
- At matched acquisition budget, target ≥20% lower held-out decision regret than uniform, entropy-only and predictive-score-only baselines in the synthetic challenge set.
- At matched regret, target ≥20% lower acquisition cost than fixed-grid baseline.
- Report calibration error, regret, EVSI, costs and coverage separately; no single aggregate score.

## Claim ceiling

v0.1 is a synthetic decision-theory contract. It does not validate environmental priors, utility functions, thresholds, real monitoring networks, intervention effectiveness, regulatory compliance or water allocation policy.

## References

- Luhede et al. (2024), *The value of information in water quality monitoring and management*: https://doi.org/10.1016/j.ecolecon.2024.108128
- *Toward Joint Information Selection and Policy Learning in Water Resources Management* (2026-07-06): https://doi.org/10.1029/2025WR042745
- Cai et al. (2026), hierarchical low-cost sensor deployment under uncertainty: https://doi.org/10.1016/j.envsoft.2026.107084
- Destandau & Zaiter (2020), spatio-temporal network design and EVOI: https://doi.org/10.1016/j.wre.2020.100156
- Althoff & Rodrigues (2021), hydrological goodness-of-fit and benchmark practice: https://doi.org/10.1016/j.jhydrol.2021.126674