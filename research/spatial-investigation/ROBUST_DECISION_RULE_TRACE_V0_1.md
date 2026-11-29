# Robust Decision-Rule Trace v0.1

**Status:** synthetic output contract and reference fixture; not yet implemented in #987 source.  
**Parent issue:** [ROBUST-DECISION-RULE-TRACE-001 #1006](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1006).  
**Existing owner:** [Robust Spatial Decision EVSI #987](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/987).

## The missing output

The robust EVSI evaluator currently calculates the posterior and the maximum-posterior-expected-utility action for each possible joint observation pattern. Its current `score_scenario_portfolio` keeps only conditional expected utility and drops the action ID. Aggregate EVSI therefore does not expose which action the acquisition policy would choose after each observation.

The minimal change is to retain the output of the existing `best_action_value` call and export a deterministic decision-rule trace. This is not a second planner, not a new utility model, and not a change to portfolio selection.

## Trace contract

A trace is keyed by scenario and candidate portfolio. It records:
- scenario prior/weight and the registered action-utility table;
- exact selected survey IDs, sorted canonically;
- likelihood factorization used by the source model;
- for every possible joint outcome pattern: Boolean survey outcomes, per-hypothesis conditional outcome probability, unnormalized prior×likelihood mass, marginal outcome probability, posterior, selected action and conditional expected utility;
- explicit `ZERO_MASS` patterns with null posterior/action/utility;
- baseline action / expected utility;
- post-observation expected utility, acquisition cost, gross/net EVSI;
- expected policy utility and regret for every latent hypothesis, calculated from the stochastic policy induced by observation outcomes.

The current #987 source forms joint likelihoods as a product of each survey's per-hypothesis likelihood. The trace must therefore label this assumption `CONDITIONALLY_INDEPENDENT_PRODUCT`. It must not silently claim a joint/correlated observation model. A future joint-likelihood provider can use `JOINT_LIKELIHOOD_PROVIDER`, but only when the actual source owner supplies that distribution and provenance.

## Decision-rule semantics

For an outcome pattern y, the current rule is:

```text
posterior(h | y, s) ∝ prior(h) × P(y | h, selected surveys s)
action(y) = argmax_a Σ_h posterior(h | y, s) × utility(a, h)
```

The current implementation stores actions in a `BTreeMap` and visits the lexicographically sorted action IDs. It replaces the incumbent action only on a strict utility improvement. Therefore exact ties resolve to the lexicographically first action. This is made explicit as `LEXICOGRAPHIC_ASCENDING_FIRST`; do not change it silently while adding a trace.

The trace also emits `actionProbabilityByHypothesis[h][a]`, calculated by summing the conditional outcome probabilities for hypothesis h over every evaluated outcome row that selects action a. Its entries form a probability distribution when the policy has complete support. If a hypothesis has a `SUPPORT_GAP`, the distribution is null; no action distribution is inferred for the missing outcome.

The trace's per-hypothesis stochastic policy value is:

```text
policy_utility(h) = Σ_y P(y | h, s) × utility(action(y), h)
policy_regret(h) = max_a utility(a, h) - policy_utility(h)
```

This is a distinct diagnostic from gross/net EVSI. EVSI is the prior-weighted expected value of information before acquisition cost. Policy regret evaluates the outcome-conditioned action rule in each latent hypothesis. Do not subtract money from utility without an explicit conversion, and do not compare these numbers to EIV regret unless the action/loss table, world IDs, policy, support and evaluator identity are exactly aligned.

## Zero-mass handling

Every possible pattern is enumerated. If its marginal probability is at or below the implementation's declared numerical tolerance, preserve it as `ZERO_MASS` with null posterior, action and conditional utility. Do not drop it, normalize a zero vector, or fabricate an action. The threshold must be centralized, documented and tested against probability normalization.

A zero-mass pattern can expose a model-support gap when a hypothesis has prior zero but assigns positive conditional probability to that pattern. The action rule has no posterior-defined action there. Mark the affected hypothesis `SUPPORT_GAP`, list the unsupported outcome indices, and set its policy utility/regret to null. Do not silently treat the missing action as zero utility or claim a complete policy-regret estimate for that latent world. In ordinary full-support cases, zero marginal mass implies zero conditional probability for every hypothesis and per-hypothesis policy evaluation remains `COMPLETE`.

## Output stability and invariants

- The trace is explanatory output; selected survey portfolios and existing EVSI fields must not change.
- For each scenario/portfolio, enumerate all (2^n) patterns over the selected n binary surveys.
- Pattern bit ordering follows sorted selected survey IDs; every row names survey IDs explicitly.
- For each hypothesis, conditional outcome probabilities sum to 1 within declared tolerance.
- Marginal outcome probabilities sum to 1 within tolerance.
- Every evaluated posterior sums to 1 within tolerance.
- Expected post-observation utility equals (sum_y P(y) U(a(y)mid y)) and equals the prior-weighted expected policy utility over hypotheses.
- Policy regret is non-negative up to numerical tolerance.
- Every selected action exists in the scenario action table.
- Object/key/survey/hypothesis/scenario reordering does not change canonical trace output.
- Existing nominal, maximin, minimax-regret, TV-DRO and lower-tail-CVaR portfolio selection/results are unchanged.

## Important model limitation

The current #987 implementation factorizes joint survey likelihoods as a product conditional on each hypothesis. That may be inappropriate for dependent sensors or repeated sources. #985 already demonstrates a synthetic case where multiplying marginal sensor likelihoods overstates EVSI (23.2 versus 20.0, 16%). The trace must faithfully describe the implemented factorization; it must not make the model look more defensible by hiding dependence. For correlated sources, the joint likelihood owner must be explicit and independently qualified.

## EIV composition

EIV v0.1 intentionally accepts deterministic action outcomes. An acquisition policy is stochastic because the action depends on future observation patterns. Do not coerce that policy into one action per scenario or treat aggregate EVSI as action regret.

The EIV stochastic policy comparator in [policy-comparison v0.1](../../benchmarks/evidence-intervention-value/v0.1/policy-comparison/README.md) now accepts an action distribution per registered context/world and computes expected loss, regret and false-safe probability against evaluator-owned truth. To join #987 output to that comparator, a separate digest-bound mapping from latent hypothesis IDs to registered context/world IDs is mandatory. No implicit naming or semantic equivalence is allowed. A `SUPPORT_GAP` trace cannot be joined as a complete distribution.

The v0.1 deterministic repair adapter remains unchanged. The new trace is a prerequisite to a principled repair-versus-acquire tournament, not evidence that such a tournament is already wired.

## Benchmark gates

- 100% trace coverage across all possible outcomes for each selected portfolio.
- Marginal and conditional probability normalization error ≤ (10^{-12}) for the finite synthetic reference (or a tighter/appropriately scale-aware declared bound).
- Zero-mass rows explicit and null-valued.
- Independent argmax oracle agrees on every outcome, including exact ties.
- Exact equality for existing EVSI output fields and portfolio selections before/after adding trace.
- Exact canonical invariance under reordering.
- A conditionally dependent observation counterexample must not pass under an unjustified product factorization; use #985's dependency-qualified model for that comparison.
- Separate synthetic and held-out field-calibration gates.

## Fixture

`decision-rule-trace.json` is generated from the current synthetic #987 decision-case inputs for:
- no new acquisition;
- the nominal expected-net-EVSI multispectral scan;
- the maximin archive crosscheck;
- all three declared scenarios: ordinary conditions, sensor shift, and rarer original fabric.

It additionally includes a deterministic two-survey edge case with impossible joint patterns. Those patterns remain present as `ZERO_MASS` and have no action.

The fixture is an expected contract example, not proof that the #987 implementation currently emits this trace. The source change must add the trace and prove existing scores do not change.

## References / composition owners

- #987 robust spatial decision EVSI (existing choice owner).
- #985 correlated spatial observation EVSI (dependent-likelihood boundary).
- #1005 EIV scorer/comparability envelope (deterministic repair side).
- #1003 repair/acquire/abstain benchmark.
- #1001 action-equivalence reference and #999 decision functional.
