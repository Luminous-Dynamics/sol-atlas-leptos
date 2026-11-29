# Evidence Intervention Value v0.1

**Status:** finite synthetic Rust reference; no empirical or field qualification.  
**Programme:** [#1003](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1003).  
**Research specification:** [EVIDENCE_INTERVENTION_VALUE_V0_1.md](../../../research/spatial-investigation/EVIDENCE_INTERVENTION_VALUE_V0_1.md).

## Purpose

EIV tests a narrow proposition: **a component-level metric gain is not necessarily a decision gain**. It evaluates paired baseline/intervention outcomes under the same declared context and evaluator-world loss table, while retaining each stakeholder context separately.

This is the repair-side adapter in the larger repair / acquire / defer / abstain comparison. New-observation acquisition remains owned by #984/#985/#987. Decision equivalence and boundary semantics reuse #999/#1001. This reference does not add a new EVSI planner, rights engine, dependency graph, receipt format, transform engine, uncertainty model or physical model.

Evidence-lifecycle composition is intentionally delegated: semantic transformation preservation to #518; immutable dependency/impact frontiers to #475/#484; trust roots and signatures to #347; preregistered benchmark-run identity to #338; temporal decision reliance to #513; sequential investigation to #727; and staged pilot/scale/defer portfolio choices to #214. EIV consumes their qualified outputs and does not create parallel versions of these systems.

## Included

- `fixtures/challenge.json`: eight deterministic synthetic cases.
- `schemas/challenge.schema.json`: strict Draft 2020-12 input schema.
- `reference/`: Rust finite reference evaluator and decision-alternative comparability adapter.
- `comparison/fixture.json`: synthetic decision-alternative envelope with repair, acquire, defer, reject, abstain, oracle-only and shifted-world candidates.
- `comparison/schema.json`: strict Draft 2020-12 adapter schema.
- `.github/workflows/evidence-intervention-value.yml`: schema, format, test, Clippy and executable fixture gates.
- Reference test inventory: 15 scorer tests and 10 comparison-adapter tests (25 total); these are declared source tests until the exact-head workflow completes.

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
- False-safe action sets are registered by the evaluator per context/world; the scorer never infers safety labels from regret magnitude. The flags are synthetic annotations in this fixture, not a physical safety standard or site-specific hazard model.

## Stochastic action-policy evaluation

The deterministic scorer above is retained for single-action repair outcomes. Acquisition policies are stochastic because the selected action depends on future observation results. The separate [stochastic policy comparison reference](policy-comparison/README.md) accepts `P(action | evaluator context, world)` and computes expected loss, expected regret and false-safe probability against an evaluator-owned world loss table.

It never averages different stakeholders or lets regret offset a safety-gate failure. The comparator emits no leaderboard ranking; it only establishes comparability and per-world outcomes.

### Explicit bridge from robust EVSI

The [#1007 decision-rule trace](../../../robust-spatial-decision-evsi/v0.1/README.md) exports action probabilities per latent hypothesis. The `map_trace_to_policy_rows` binary converts those into evaluator-world rows only through a separate digest- and run-bound hypothesis/world crosswalk. Mapping evidence is retained. A support gap in the source trace blocks conversion; a partial set of mapped worlds is reported as `INCOMPLETE_POLICY_SUPPORT`, not a complete score.

The included fixture intentionally maps #987's two conservation hypotheses to two conservation worlds while leaving two public-safety worlds uncovered. This is a positive negative-control: the mapped acquisition policy must not be ranked or scored as complete until the missing context evidence is supplied.

## Cross-workstream decision-alternative envelope

The separate `compare_alternatives` binary validates whether outputs from existing strategy owners can be compared under exactly the same benchmark contract. It is a **normalizer/comparability gate, not a planner, regret engine or leaderboard**.

The required identity binds:
- evidence bundle and source cohort;
- spatial support and temporal cutoff;
- decision-context family and a context-specific world-set mapping (contexts need not share identical world IDs);
- decision policy and evaluator build;
- rights purpose;
- action set and action-loss table.

Each strategy carries its own run ID, source artifact digest, strategy class, admission state, operational eligibility, resource vector and per-context/per-world selected-action outcomes. A candidate with a changed world-set digest is explicitly `NOT_COMPARABLE`; a candidate with an outcome in a world not registered for that specific context, or an incomplete per-context outcome grid, is invalid.

Hard statuses remain distinct:
- `BLOCKED_REJECT`: upstream hard rejection.
- `BLOCKED_ABSTAIN`: unresolved authority/support/evidence.
- `NOT_OPERATIONALLY_AVAILABLE`: no feasible operational intervention.
- `ORACLE_UPPER_BOUND_ONLY`: evaluator-only reference, never operationally ranked.
- `NOT_COMPARABLE`: one or more required identity digests differ.
- `COMPARABLE`: outcome grid matches the registered contexts and worlds.

Resource knowledge is separate from decision comparability. Unknown cost fields remain `UNKNOWN`, not zero; incompatible currencies make only the money dimension `CURRENCY_MISMATCH`, without invalidating decision-outcome comparability. The adapter emits `rankingPerformed: false`; a downstream decision-maker may inspect the matched outcomes and Pareto vectors but cannot infer a universal scalar score.

This envelope is the intended integration boundary for:
- #984/#985/#987 acquisition plans;
- #998 decision assurance and abstention;
- #727 sequential observation policies;
- #214 pilot/scale/defer choices;
- the EIV repair-side scorer.

The repair scorer now emits per-world alternative outcome arrays directly. The envelope adapter validates the shared comparison identity, but the actual #987/#998 source-run export, adapter population, source artifact signature verification and run-manifest verification remain integration work owned by the respective upstream owners and #347/#338.

### Run the adapter

```sh
cargo run --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin compare_alternatives -- benchmarks/evidence-intervention-value/v0.1/comparison/fixture.json
```

Its eight synthetic alternatives prove only that identical evidence/context/context-specific-world/policy/evaluator identities are admitted to comparison, a changed world-set digest is blocked, context/world cross-wiring is rejected, rejection and abstention remain blocked, unknown costs are not zero, currency mismatch is isolated to the money axis, and the oracle stays outside the operational candidate set. It performs no ranking and makes no claims about actual #987 or #998 production runs.

## Synthetic fixture result

The frozen oracle is constructed to show:
- Metric-only case: MAE changes from 1.0 m to 0.2 m; selected action does not change; per-world regret improvement is 0.0.
- Boundary case: the selected action changes; regret falls from 12.0 to 0.0 in the declared synthetic world.
- Stakeholder case: the resident context improves by 8.0 loss units while the steward context worsens by 7.0.
- Separate safety counterexample: the public-safety context improves regret by 2.0 loss units, yet the selected action introduces one evaluator-labelled false-safe event. The safety failure remains a separate hard outcome and cannot be offset by regret improvement.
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
cargo run --manifest-path benchmarks/evidence-intervention-value/v0.1/reference/Cargo.toml --bin compare_alternatives -- benchmarks/evidence-intervention-value/v0.1/comparison/fixture.json
```


## Competitive baseline and target ladder (snapshot: 2026-11-29)

These are **separate comparison tracks**, not one blended leaderboard.

| Track | Current industry reference | What Sol-Atlas must compare | Prospective target |
|---|---|---|---|
| GIS / Earth-observation agent workflows | Axis Spatial Spatial Agent Index v2: 48 models / 92 configurations; 25 Nov 2026 snapshot leader 86/100 (Claude Opus 5.5 max / Claude Code), GPT-6.1 Sol xhigh / Codex 82 | Re-run the same benchmark versions, task limits, tools and attempts; publish per-suite pass@1, failures, cost, time and uncertainty | ≥90/100 on the same frozen suite, with task-level bootstrap uncertainty and no output/trace integrity violation |
| Environmental analysis through real APIs | GeoNatureAgent Benchmark (2026): 93 tasks, 18 categories, 16 tools over a self-hostable API; three temperature-1 seeds; best reported Claude Sonnet 4 at 60.8% ± 0.8%, DeepSeek V3.2 at 56.3% ± 3.1% | Reproduce API surface, tool set, tasks, seeds, budgets and answer validators; add failure recovery, close-value comparison and justified refusal | ≥70% overall and ≥50% on close-value comparison tasks at equal limits, while maintaining correct abstention and source traces |
| Cross-geography generalization | Tiered spatial validation workflow (2026): random, matched-size random, coordinate clusters, graph communities, administrative holdouts, external region | Run T0–T5 using independent sites/campaigns; report scale sensitivity, residual autocorrelation, nearest-support distance, worst region and matched sample-size controls | No material random-to-external-region collapse hidden by pooled averages; calibrate or abstain on unsupported transfer tiers |
| Geostatistical prediction | ArcGIS Pro 3.6 cross-validation: bias, RMSE, average standard error, mean/RMS standardized error, 90/95% interval coverage and CRPS | Same source cohort, support and spatially held-out sites/campaigns; report every statistic separately, with uncertainty intervals | No worse than the strongest matched baseline by more than one paired standard error on RMSE/CRPS, while maintaining calibrated intervals |
| Geological conditional simulation | Seequent Leapfrog Geo 2026.2: Turning Bands conditional simulation; sample conditioning and histogram/variogram reproduction; domain/stationarity/declustering considerations | Compare only same geology, variable, domains, conditioning data and realizations; measure sample honoring, distribution and variogram reproduction | Exact honoring of conditioning samples; reproduce pre-registered domain histograms/variograms within domain-owner tolerances; no leakage across domains |
| Digital-twin integration | Bentley iTwin APIs: synchronization, source-file/run history, spatial alignment, clash detection, reality data, exports and webhooks | Integrate the same source models and synchronization deltas; test identity, alignment, lineage and downstream evidence validity across vendor boundaries | 100% of source-to-derived decision inputs trace to source/run digests; every unsupported or stale dependency is explicit |
| ETL / semantic transformation | FME Form 2026.3/2026.4: structural schema mapping plus geometry/attribute content transformation | Round-trip representative feature schemas, geometry, topology, IDs, attributes, CRS and missingness; compare before/after semantic invariants | 100% preservation of registered critical invariants; zero unexplained critical-field loss or silent coercion |
| Sensor / feature interoperability | OGC SensorThings API 2.0; OGC API Features 1.0.1 Parts 1/2; GeoSPARQL 1.1 | Conformance tests for discovery, observation lineage, CRS-by-reference, feature identity and semantic queries | 100% of declared conformance tests pass for supported profiles; unsupported extensions are explicit, never silently coerced |
| Decision assurance | No single vendor metric captures evidence rights, context-indexed actions, intervention identification and regret | Compare no-repair, expert repair, uncertainty-driven repair, decision-boundary repair, existing EVSI acquisition, repair→acquire, acquire→repair and abstention at matched total budgets | At least 20% lower regret at equal all-in budget as a **prospective stretch target**, with the site/campaign-clustered 95% interval excluding zero improvement; no increase in false-safe events |

### Interpretation guardrails

- Axis Spatial now publishes two different indexes: the **Spatial Agent Index** evaluates agent-task execution (Earth-Bench V2, GeoBenchX and GS-QA2); the broader **Spatial Intelligence Index** also includes guided workflows, vision and geospatial knowledge. Its 25 Nov 2026 text-only snapshot reports 89/100 for Claude Opus 5.5 xhigh and 86/100 for GPT-6.1 Sol medium. Do not mix its composite with the Agent Index leaderboard.
- GeoNatureAgent is a useful real-API workflow complement: 93 tasks across 18 categories and 16 tools, with repeated seeds; its authors report comparison/close-value tasks remained unsolved in their evaluation. This reveals a concrete opportunity for evidence-aware comparison and justified abstention.
- The 2026 tiered validation study is a stronger spatial-generalization comparator than random folds alone. Use its split ladder as in #986; it is a validation protocol, not another model architecture.
-- The Axis index is an agent-workflow baseline, not a claim that the best model is a better geostatistical estimator or safer engineering decision system. Its published index uses one scored attempt per task and an equal average of Earth-Bench V2, GeoBenchX and GS-QA2; the Vision view adds Vision agents. A score of 90 is a prospective challenge target, not an achieved Sol-Atlas score.
- ArcGIS's diagnostics are complementary. Do not collapse RMSE, CRPS, coverage, standardized error, decision regret and rights compliance into one scalar. ArcGIS Compare Geostatistical Layers itself supports single-criterion, weighted-rank and hierarchical-rank comparisons plus exclusions; Sol-Atlas should disclose weights and hard exclusions rather than hiding them inside a composite.
- Leapfrog's conditional simulation is not an agent pass@1 test. Match the geostatistical task and conditioning assumptions, then compare realization statistics and sample honoring.
- Bentley iTwin already provides broad vendor workflows for synchronization, source-file/run history, spatial alignment, reality capture, exports, clash validation and event webhooks. Sol-Atlas should connect to and independently qualify these systems rather than claim to replace a mature iTwin repository or engineering authoring tool.
- FME already handles structural schema remapping and content transformations of geometry and attributes. Sol-Atlas differentiation should be verifiable semantic preservation, explicit unsupported-field handling and digest-bound provenance across these transformations—not generic ETL.
- OGC SensorThings API 2.0 was published on 4 November 2026. Its standard defines a core sensor-data model, REST API and HTTP/MQTT bindings. OGC API Features Part 1 defaults to WGS 84 longitude/latitude; Part 2 supports other CRSs by reference. These are interoperability/conformance targets, not model-accuracy scores.
- A 20% regret reduction is meaningful only with the same decision contexts, action set, source cohort and total budget, measured across independent sites/campaigns. Do not count pixels or repeated samples as independent trials. Report absolute regret units, per-context outcomes and confidence intervals.
- The zero-false-safe and zero-unauthorized-evidence gates are hard constraints. No aggregate score may compensate for violating them.

### Primary external references

- [Axis Spatial — Spatial Agent Index v2 methodology](https://www.axisspatial.com/arena/methodology/agent-index) and [leaderboard snapshot](https://www.axisspatial.com/arena/agent-index), results dated 25 Nov 2026.
- [Axis Spatial — Spatial Agent Index v2](https://www.axisspatial.com/arena/agent-index), [Spatial Intelligence Index v2](https://www.axisspatial.com/arena/intelligence-index), and [methodology](https://www.axisspatial.com/arena/methodology).
- [GeoNatureAgent Benchmark (2026)](https://arxiv.org/abs/2606.12821).
- [Tiered spatial validation workflow (2026)](https://pmc.ncbi.nlm.nih.gov/articles/PMC13470112/).
- [ArcGIS Pro 3.6 — Cross Validation](https://pro.arcgis.com/en/pro-app/3.6/tool-reference/geostatistical-analyst/cross-validation.htm) and [Compare Geostatistical Layers](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/geostatistical-analyst/compare-geostatistical-layers.html).
- [Seequent Leapfrog Geo 2026.2 — Conditional Simulation](https://help.seequent.com/Geo/2026.2/en-GB/Content/consim/conditional-simulation.htm).
- [Bentley iTwin APIs](https://developer.bentley.com/apis/), [Synchronization](https://developer.bentley.com/apis/synchronization/) and [Reality Conversion](https://developer.bentley.com/apis/reality-conversion/).
- [FME 2026.4 — Transforming Data](https://docs.safe.com/fme/2026.4/html/FME-Form-Documentation/FME-Form/Workbench/transforming-data.htm) and [FME 2026.3 — Content Transformation](https://docs.safe.com/fme/2026.3/html/FME-Form-Documentation/FME-Form/Workbench/Understanding_Content_Transformation.htm).
- [OGC SensorThings API 2.0](https://docs.ogc.org/is/23-019/23-019.html), [OGC API Features](https://www.ogc.org/standards/ogcapi-features/) and [GeoSPARQL 1.1](https://www.ogc.org/standards/geosparql/).

## Claim ceiling

A passing reference validates only finite synthetic pair-scoring semantics, disposition gates, cost-vector budget checks and deterministic replay. It does not demonstrate an operational repair process, independent field identification, calibrated sensor performance, a causal field effect, cost-effectiveness, safety, legal authority, deployed model capability or SOTA superiority.

The current #1002 P-only transect remains a separate report-at-observed-support task. It is not used as an EIV decision fixture because it has no downstream action/loss functional. F/A/M remain unscored until their source boundaries become identifiable.
