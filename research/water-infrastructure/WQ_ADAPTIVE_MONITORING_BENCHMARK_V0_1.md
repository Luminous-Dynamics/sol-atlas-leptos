# Water Quality Adaptive Monitoring and Decision-Value Benchmark v0.1

**Issue:** #1072  
**Claim ceiling:** SYNTHETIC_ADAPTIVE_DECISION_ONLY

## Purpose

This benchmark extends one-step EVSI into sequential acquisition. A policy can choose the next sample/sensor/lab panel after seeing earlier observations, or stop. The evaluator uses exact dynamic programming on small finite state spaces, making it a correctness oracle before approximate optimizers are introduced.

## Paradigm

Move from static network design and one-shot EVSI to **adaptive evidence acquisition under hard rights, measurement, modality and stakeholder constraints**. The benchmark evaluates what to acquire next, when to stop, and which feasible action to select after the evidence arrives.

## Model and exact oracle

The latent state is fixed over one short campaign. Signals from different acquisitions are conditionally independent given the latent state. A belief state is updated using Bayes' rule. At each history, the policy chooses STOP or one unused eligible acquisition. Acquisition and delay costs are charged immediately; each signal branch recurses on its posterior and remaining options.

Terminal actions are evaluated using stakeholder utility vectors. An action is feasible only if each stakeholder's expected utility under the current posterior meets its declared minimum. The objective weights stakeholder utilities only among actions that pass all hard floors. A high total score cannot compensate for a breached floor.

Acquisition is eligible only when evidence, rights, measurement, modality and missingness-model status all pass. Unknown or failed candidates are excluded from the policy; they are not silently used.

## Frozen synthetic cases

Four cases:
1. Adaptive screen first, then expensive lab panel only after an alert. Exact policy value 0.568; selecting the lab panel up front is not optimal.
2. Perfect sensor information with no effect on the chosen action; it is not purchased because EVSI is zero and cost is positive.
3. Rights-failed acquisition is excluded from the policy and contributes no information value.
4. High aggregate-utility action breaches a community floor and is infeasible; the balanced action remains selected.

All states, priors, signal likelihoods, stakeholder utilities, costs and action outcomes are synthetic.

## Baselines

- stop immediately / no acquisition;
- fixed acquisition order;
- one-shot greedy EVSI;
- sequential adaptive EVSI;
- unconstrained weighted utility (diagnostic only; must not be a permitted baseline policy where hard floors apply);
- stakeholder-floor constrained adaptive policy.

Compare every baseline using the same prior, signal likelihoods, utility vectors, costs and evidence eligibility. Keep acquisition decisions and terminal actions in a reproducible policy tree.

## Future benchmark dimensions

v0.2 should add prior-shift stress families, nonstationary state transitions, correlated signals, missing-not-at-random mechanisms, CVaR/worst-case regret, resource budgets shared across campaigns and a held-out distribution. Any approximate optimizer must report its gap to the exact finite oracle.

## Targets (targets, not measured results)

- 100% exact DP/oracle agreement on all finite reference cases.
- 0 use of rights/measurement/modality-ineligible acquisitions.
- 0 hard stakeholder-floor violations.
- 0 policy-value improvement caused solely by adding a decision-irrelevant signal.
- Report selected acquisition sequence, policy value, total cost, delay and each stakeholder's expected utility separately.
- At matched budget, stretch target ≥20% lower holdout regret than fixed or entropy-only acquisition without increasing worst-stakeholder regret.

## Limits

v0.1 is a synthetic sequential decision benchmark. It does not validate environmental priors, monitoring network design, utility functions, ecological limits, legal authority or real management policy.

## References

- Joint information selection and policy learning (2026): https://doi.org/10.1029/2025WR042745
- Low-cost sensor deployment under uncertainty (2026): https://doi.org/10.1016/j.envsoft.2026.107084
- Water-quality monitoring VoI (2024): https://doi.org/10.1016/j.ecolecon.2024.108128
- Monitoring network EVOI (2020): https://doi.org/10.1016/j.wre.2020.100156