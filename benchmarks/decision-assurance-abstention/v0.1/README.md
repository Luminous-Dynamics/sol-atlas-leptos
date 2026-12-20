# Decision Assurance and Abstention Benchmark v0.1

**Status:** finite synthetic Rust reference; CI qualification pending.  
**Specification:** [Decision Assurance and Abstention Benchmark](../../../../research/decision-assurance/DECISION_ASSURANCE_ABSTENTION_BENCH_V0_1.md).

## Purpose

The reference evaluates disposition semantics and minimax-regret envelopes over finite, explicitly supplied action-loss worlds. It is deliberately not a new posterior, covariance, geometry, topology, calibration, evidence-rights, or EVSI engine.

Disposition precedence is fail-closed:
1. REJECT for denied rights, failed safety gate, or invalid evidence.
2. ABSTAIN for unresolved rights/safety, incomplete or unknown critical support, or unqualified evidence.
3. INVESTIGATE for a permitted positive-net-value observation that can change the action.
4. RECOMMEND only when all gates pass and minimax regret is within the declared threshold.
5. CONDITIONAL when the robust regret envelope is exceeded.

## Run

```sh
cargo fmt --manifest-path benchmarks/decision-assurance-abstention/v0.1/reference/Cargo.toml -- --check
cargo test --manifest-path benchmarks/decision-assurance-abstention/v0.1/reference/Cargo.toml
cargo clippy --manifest-path benchmarks/decision-assurance-abstention/v0.1/reference/Cargo.toml --all-targets -- -D warnings
cargo run --manifest-path benchmarks/decision-assurance-abstention/v0.1/reference/Cargo.toml -- benchmarks/decision-assurance-abstention/v0.1/fixtures/decision-cases.json
```

The finite worlds are unweighted admissible alternatives. No model probability is inferred. The output is deterministic and reports a machine-readable claim ceiling. It does not prove statistical risk, physical safety, legal authority, field validity, stakeholder legitimacy, or commercial superiority.
