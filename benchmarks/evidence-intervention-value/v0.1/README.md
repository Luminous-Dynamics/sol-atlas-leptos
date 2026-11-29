# Evidence Intervention Value v0.1

**Status:** finite synthetic Rust reference; no empirical or field qualification.  
**Programme:** [#1003](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1003).  
**Research specification:** [EVIDENCE_INTERVENTION_VALUE_V0_1.md](../../../research/spatial-investigation/EVIDENCE_INTERVENTION_VALUE_V0_1.md).

## Purpose

EIV tests a narrow proposition: **a component-level metric gain is not necessarily a decision gain**. It evaluates paired baseline/intervention outcomes under the same declared context and evaluator-world loss table, while retaining each stakeholder context separately.

This is the repair-side adapter in the larger repair / acquire / defer / abstain comparison. New-observation acquisition remains owned by #984/#985/#987. Decision equivalence and boundary semantics reuse #999/#1001. This reference does not add a new EVSI planner, rights engine, dependency graph, receipt format, transform engine, uncertainty model or physical model.

## Included

- `fixtures/challenge.json`: eight deterministic synthetic cases.
- `schemas/challenge.schema.json`: strict Draft 2020-12 input schema.
- `reference/`: Rust finite reference evaluator with negative controls.
- `.github/workflows/evidence-intervention-value.yml`: schema, format, test, Clippy and executable fixture gates.

The fixture includes:
1. a component error reduction with unchanged selected action and zero regret improvement;
2. a small repair crossing an action boundary and improving regret in the declared world;
3. two stakeholder contexts whose outcomes move in opposite directions, without averaging them;
4. an evaluator-only oracle substitution, explicitly not an operational repair;
5. an unidentifiable component axis that receives no score;
6. an upstream rejection that receives no repair credit;
7. an upstream abstention that receives no repair credit;
8. a permitted but operationally unavailable repair that receives no score.

## Reference semantics

For each registered context and evaluator world, regret is the selected action's loss minus the minimum loss among the allowed actions in that world. The reference reports before/after regret and the per-world improvement:

`regretImprovement = baselineRegret - interventionRegret`

It reports worst-case regret and the min/max per-world regret improvement for each context. It does **not** probability-weight the worlds, average different stakeholder contexts, subtract money from utility, or produce a single net-benefit score.

Repair costs remain a vector: currency minor units, operator seconds, elapsed seconds, compute milliseconds and disruption seconds. Each dimension must fit within the corresponding declared budget. No exchange rate between money, time, disruption and regret is assumed.

## Admission and evidence boundaries

- `NOT_IDENTIFIABLE` returns no score.
- Upstream `REJECT` and `ABSTAIN` never enter scoring.
- An operational repair must be upstream `PERMITTED`, available, and have a bounded repair-cost vector.
- An `ORACLE_SUBSTITUTION` must be evaluator-only, unavailable operationally, and carry no operational repair cost. Its result is `ORACLE_UPPER_BOUND_ONLY`.
- The fixture's fixed scope is represented once per case, not repeated across baseline and intervention arms. Component digests are frozen synthetic fixture identifiers; this v0.1 program validates their presence and difference but does not re-hash upstream source payloads. Production source/receipt digest verification belongs to the existing provenance boundary.
- The loss tables and intervention outputs are evaluator-side synthetic ground truth. They must never be mounted as candidate-visible inputs in a model tournament.

## Synthetic fixture result

The frozen oracle is constructed to show:
- Metric-only case: MAE changes from 1.0 m to 0.2 m; selected action does not change; per-world regret improvement is 0.0.
- Boundary case: the selected action changes; regret falls from 12.0 to 0.0 in the declared synthetic world.
- Stakeholder case: the resident context improves by 8.0 loss units while the steward context worsens by 7.0. Both remain separately reported.
- Oracle-only case: evaluator upper bound is reported without operational availability or cost.
- Unidentifiable and rejected cases: no decision score is emitted.

These numbers are fixture assertions, not measured model performance, field repair effects, legal permission, sensor accuracy or safety evidence.

## Run

From the repository root:

```sh
cargo fmt --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml -- --check
cargo test --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml
cargo clippy --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --all-targets -- -D warnings
cargo run --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml -- benchmarks/evidence-intervention-value/v0.1/fixtures/challenge.json
```

## Claim ceiling

A passing reference validates only finite synthetic pair-scoring semantics, disposition gates, cost-vector budget checks and deterministic replay. It does not demonstrate an operational repair process, independent field identification, calibrated sensor performance, a causal field effect, cost-effectiveness, safety, legal authority, deployed model capability or SOTA superiority.

The current #1002 P-only transect remains a separate report-at-observed-support task. It is not used as an EIV decision fixture because it has no downstream action/loss functional. F/A/M remain unscored until their source boundaries become identifiable.
