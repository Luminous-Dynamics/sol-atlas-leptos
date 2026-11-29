# EIV Stochastic Policy Comparison v0.1

**Status:** finite synthetic Rust reference; no empirical, field or calibrated-policy qualification.  
**Parent evaluator:** EIV #1003 / executable PR #1005.  
**Decision-rule trace producer:** #1006 / PR #1007.  
**Research direction:** stochastic-policy comparison for repair / acquire / defer / abstain.

## Why a separate binary

A repair workflow can be deterministic: for a fixed evidence bundle and decision context it produces one action. An acquisition plan is different. It induces a *stochastic policy*: the terminal action depends on future observation patterns, whose probabilities depend on the latent world.

A deterministic action row is therefore not an honest representation of an acquisition policy. This binary accepts a distribution over terminal actions for every registered context/world pair and evaluates that distribution against an evaluator-owned loss table.

It does not re-run an acquisition planner, infer priors, manufacture a common utility, or rank strategies.

## Formulae

For context c and evaluator world w, a candidate supplies an action distribution \(\pi(a\mid c,w)\):

```text
expected_loss(c,w) = Σ_a π(a|c,w) × loss(a,c,w)
best_loss(c,w)     = min_a loss(a,c,w)
expected_regret    = expected_loss - best_loss
false_safe_prob    = Σ_{a ∈ false_safe_actions(c,w)} π(a|c,w)
```

The evaluator checks that all action probabilities are finite, non-negative and sum to one within the declared numerical tolerance.

The false-safe probability is compared against a separately registered context-specific limit. A candidate that exceeds a hard limit is marked `SAFETY_GATE_FAILED`, regardless of its expected regret. No cross-context average can erase that status.

## Comparability and governance

Each alternative binds ten digest fields: evidence bundle, spatial support, temporal cutoff, context family, world set, policy, evaluator build, rights purpose, action set and action/loss table.

- Any identity mismatch yields `NOT_COMPARABLE`.
- Upstream `REJECT` and `ABSTAIN` remain blocked.
- Evaluator-only oracle policies remain `ORACLE_UPPER_BOUND_ONLY`.
- Unknown resource dimensions remain `UNKNOWN`; incompatible currency affects only the money dimension.
- Each context/world result is reported separately.
- The program emits `rankingPerformed: false`.

The evaluator-owned loss table and false-safe action sets are benchmark truth. They must not be exposed as candidate-visible model inputs.

## Relationship to the #1007 observation trace

#1007 now exports `actionProbabilityByHypothesis` for every trace with complete model support. Those distributions are derived by summing `P(outcome | hypothesis)` across the trace rows that select each action.

The `map_trace_to_policy_rows` binary now provides that explicit translation boundary. It consumes a trace envelope plus a separate `world-map.json` crosswalk. The crosswalk binds the exact trace digest, run ID, trace/scenario/portfolio selector, target strategy identity and each hypothesis-to-context/world mapping with an evidence reference. The output preserves those mapping references beside the normalized alternative.

The comparator consumes distributions keyed by **registered evaluator context/world IDs**. Mapping a latent hypothesis ID from #987 to an engineering world ID must be explicit, purpose-qualified, digest-bound and independently approved. The adapter must not infer that `original_fabric` is interchangeable with `original_fabric_world`, or silently equate an acquisition scenario with a decision context.

The included synthetic mapping covers the two conservation worlds but not the public-safety worlds. When fed to the comparator, it must return `INCOMPLETE_POLICY_SUPPORT` and list both missing public-safety world rows; it cannot receive a complete decision score. A `SUPPORT_GAP` source hypothesis is rejected by the mapper rather than coerced into a distribution.

For a `SUPPORT_GAP` in #1007, no action distribution is emitted and the corresponding policy comparison cannot be scored. This avoids converting zero-prior model holes into arbitrary zero regret.

## Synthetic fixture

The fixture has two contexts and four worlds:
- asset-owner / original-fabric;
- asset-owner / later-repair;
- public-safety / hazard-absent;
- public-safety / hazard-present.

It compares an incumbent, a deterministic repair, a stochastic acquisition policy, an evaluator-only oracle, rejection, abstention, and a candidate with a changed policy digest.

The acquisition example has:
- asset-owner / original-fabric: expected loss 2.0, regret 2.0, false-safe probability 0.2;
- public-safety / hazard-present: expected loss 2.4, regret 2.4, false-safe probability 0.1 against a 0.05 limit.

The included #987 trace-mapping example covers only the two asset-owner worlds. The comparison adapter returns `INCOMPLETE_POLICY_SUPPORT` and names the two uncovered public-safety worlds. The output is therefore useful for audit but not eligible for a full decision score.

It therefore fails the registered safety gates, notwithstanding its non-zero decision value. The deterministic repair is a point-mass distribution and passes the declared safety gates. These are fixture assertions, not real-world safety thresholds or measured outcomes.

## Run

```sh
cargo fmt --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml -- --check
cargo test --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin compare_policies
cargo test --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin map_trace_to_policy_rows
cargo clippy --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin compare_policies --bin map_trace_to_policy_rows -- -D warnings
cargo run --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin compare_policies -- benchmarks/evidence-intervention-value/v0.1/policy-comparison/fixture.json
cargo run --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin map_trace_to_policy_rows -- benchmarks/evidence-intervention-value/v0.1/policy-comparison/trace-envelope.json benchmarks/evidence-intervention-value/v0.1/policy-comparison/world-map.json
cargo run --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin map_trace_to_policy_rows -- benchmarks/evidence-intervention-value/v0.1/policy-comparison/trace-envelope.json benchmarks/evidence-intervention-value/v0.1/policy-comparison/world-map.json
```

## Claim ceiling

The two binaries declare 12 policy-scoring tests and 7 trace-mapping tests (19 source tests total); they are not represented as executed until exact-head CI finishes.

A passing synthetic reference validates only action-probability normalization, finite-world loss/regret calculation, explicit false-safe probability, identity gates, digest-matched explicit crosswalk conversion, partial-support rejection and deterministic output. It does not establish calibrated likelihoods, operational sensor performance, physical safety, field repair efficacy, cost-effectiveness, or SOTA superiority.
