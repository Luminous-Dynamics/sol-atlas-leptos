# Robust Decision-Rule Trace v0.1

**Status:** synthetic trace contract and mathematical fixture; not yet emitted by #987 production reference code.  
**Parent:** [Issue #1006](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1006).  
**Specification:** [ROBUST_DECISION_RULE_TRACE_V0_1.md](../../../../research/spatial-investigation/ROBUST_DECISION_RULE_TRACE_V0_1.md).

## Files

- `schemas/decision-rule-trace.schema.json`: strict Draft 2020-12 schema.
- `fixtures/decision-rule-trace.json`: nine traces derived from the existing synthetic robust-EVSI input, plus one four-pattern zero-mass control.
- `.github/workflows/decision-rule-trace-contract.yml`: schema and deterministic mathematical fixture assertions.

## Trace contents

For each scenario and candidate portfolio the trace records prior, action-utility table, selected surveys, observation likelihood factorization, every possible outcome pattern, per-hypothesis conditional outcome probabilities, joint hypothesis masses, marginal pattern probability, posterior, chosen action and conditional utility.

It also records expected policy utility and regret for each latent hypothesis. This evaluates the stochastic action rule induced by future observation outcomes; it does not collapse the plan to a single pre-observation action.

## Current source assumption

The current #987 source multiplies per-survey likelihoods conditional on each hypothesis. The trace therefore labels its factorization `CONDITIONALLY_INDEPENDENT_PRODUCT`. This is an assumption of that implementation, not a general sensor-fusion guarantee. Correlated observations must use a qualified joint-likelihood owner such as the #985 workstream.

## Claim ceiling

The fixture is synthetic and is an expected output contract, not proof that #987 emits these traces. CI validates the schema and internal arithmetic of the fixture only. The eventual #987 source change must retain actions during its existing posterior update loop and prove that EVSI values and selected portfolios are unchanged.

No calibrated likelihoods, field sensor quality, decision safety, or SOTA superiority are claimed.
