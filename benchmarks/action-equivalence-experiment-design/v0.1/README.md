# Action Equivalence and Experiment Design v0.1

**Status:** finite synthetic Rust reference; CI qualification pending.  
**Research specification:** PR #1000; research programme: issue #999.

## Purpose

Partition qualified physical hypotheses by their action sets across every registered context. Physical hypotheses remain intact: equivalence is a decision-indexed view, never deletion or merging of physical evidence.

Hypotheses with unresolved support are excluded from equivalence claims and reported as unresolved. Candidate observations are scored by the fraction of known cross-class hypothesis pairs they distinguish, divided by their declared total investigation cost.

Total cost includes acquisition, access, processing, delay, calibration, field safety, human review and operational disruption. Dependence-group labels are preserved in the output; this v0.1 reference does not combine observations or claim statistical independence.

## Run

```sh
cargo fmt --manifest-path benchmarks/action-equivalence-experiment-design/v0.1/reference/Cargo.toml -- --check
cargo test --manifest-path benchmarks/action-equivalence-experiment-design/v0.1/reference/Cargo.toml
cargo clippy --manifest-path benchmarks/action-equivalence-experiment-design/v0.1/reference/Cargo.toml --all-targets -- -D warnings
cargo run --manifest-path benchmarks/action-equivalence-experiment-design/v0.1/reference/Cargo.toml -- benchmarks/action-equivalence-experiment-design/v0.1/fixtures/challenge.json
```

## Claim ceiling

The fixture is synthetic. A passing reference test establishes only deterministic behavior over this finite contract. It does not establish field performance, calibrated probabilities, physical safety, statistical coverage, legal authority, or superiority to GeoCP, GeoSIMCP, LSCP, ArcGIS, Leapfrog, Bentley or FME.

## Deliberate limitations

- No posterior probabilities are inferred.
- No candidate observations are treated as independent merely because they have different IDs.
- No unresolved hypothesis is merged into a qualified class.
- No spatial geometry or topology engine is duplicated.
- No field survey or action authorization is issued.
