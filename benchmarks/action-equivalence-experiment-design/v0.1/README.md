# Action Equivalence and Experiment Design v0.1

**Status:** finite synthetic Rust reference; CI qualification pending.  
**Input contract:** Draft 2020-12 schema at `schemas/challenge.schema.json`.  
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


## Decision-boundary margins

Contexts are grouped into assumption families. Each family declares exactly one nominal context, numeric assumption vectors, and strictly positive coordinate weights. For each qualified hypothesis, the reference compares the nominal acceptable action set with the action sets in the other enumerated contexts of that same family.

The reported finite sensitivity margin is:

`margin = min_c Σ_j w_j |θ_j(c) - θ_j(nominal)|`

over enumerated contexts whose action set differs from the nominal action set. The output includes the nearest boundary witness, changed action set and coordinate-wise assumption delta. A `NO_SWITCH_IN_ENUMERATED_ENVELOPE` result reports the maximum tested perturbation distance but leaves the margin null; it is not a global robustness certificate. Missing action support yields `UNRESOLVED_CONTEXT_ACTIONS`; unqualified hypothesis support yields `UNRESOLVED_SUPPORT`.

The metric is a finite weighted-L1 sensitivity measure, not a probability, confidence level, continuous-space minimum, or claim that the registered assumptions exhaust all plausible conditions. Weight units and scaling are part of the benchmark input and must be justified by domain owners before any real-world interpretation. If any candidate context in a family has missing action support, the nearest-margin claim is unresolved; a known farther switch may be reported only as an upper bound, never as the exact margin.

The frozen fixture includes a 0.25 weighted-distance action switch for the utility-crossing hypothesis, a 0.50 farther known switch, no switch for the clear-corridor hypotheses within the declared envelope, and an unresolved deep-support hypothesis. Negative controls verify that a missing nearer candidate blocks an exact margin and that unregistered context keys are rejected. Input/context permutation must leave the full report identical.


## Upstream admission gate

Each candidate observation carries an `admissionDisposition` supplied by the upstream evidence/decision-assurance boundary (#983 / #998):
- `PERMITTED`: eligible for discrimination-per-cost scoring.
- `REJECT`: retained in the report as `REJECTED_BY_UPSTREAM_ADMISSION`, with no cost or discrimination score or measurement payload.
- `ABSTAIN`: retained as `ABSTAINED_BY_UPSTREAM_ADMISSION`, with no score or measurement payload until admission is resolved.

The reference does not re-evaluate rights, legal authority, safety or provenance. It refuses to optimize over a candidate that the upstream owner has rejected or not yet qualified. This ensures that a highly discriminative but impermissible survey cannot win the acquisition ranking. Non-permitted entries are forbidden from carrying cost or outcome fields, preventing restricted measurements from entering the optimizer input just to be ignored. The frozen fixture contains both a denied high-signal candidate and an unresolved-permission candidate as negative controls.


## Decision-reliance composition boundary

This reference is a spatial-domain evidence provider, not a generic engineering decision-reliance receipt or authority engine. Compose its output with:
- **#513 / #501 / #509:** proof-carrying, purpose/jurisdiction/scope- and time-qualified decision reliance. A separately qualified spatial decision report can be referenced through the existing `engineering_domain_validity` proof class, with exact subject, digest, evaluator build and claim limitations.
- **#475 / #484:** lifecycle invalidation, sparse impact deltas and independent impact-frontier correctness. A changed upstream spatial receipt must trigger the appropriate revalidation obligation through the existing dependency graph.
- **#347:** trust roots, signatures, transparency, revocation and canonicalization.
- **#338:** pre-registered benchmark-run manifest and sealed comparison inputs.

Do not create another `DecisionRelianceReceipt`, proof taxonomy, trust verifier, temporal event fold or dependency graph in this benchmark. A #1001 synthetic pass can establish finite action-equivalence semantics only; it does not establish source authenticity, current reliance, rights, professional approval or action authority. The composed reliance receipt remains non-authorizing (`action_authority = none`).
