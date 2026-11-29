# Evidence Intervention Value v0.1

**Status:** research specification; synthetic decision-bearing oracle not yet implemented  
**Programme:** [EVIDENCE-INTERVENTION-VALUE-001 #1003](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1003)  
**Stacked on:** [Earth Observability source-attribution PR #1002](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1002)

## 1. Why this benchmark exists

Spatial investigation currently has distinct benchmark owners for prediction uncertainty, decision value of new observations, robust/sequential acquisition, context-indexed action equivalence, and component-substitution diagnostics.

A missing decision problem sits between diagnosis and acquisition:

> Given a defect in evidence already held, should the system repair that evidence, acquire something new, defer, or abstain—and what downstream decision consequence justifies that choice?

This benchmark is an adapter around existing owners. It defines the comparison contract; it does not create another planner, inference engine, rights verifier, dependency graph, receipt algebra, or geospatial transformation engine.

The intended paradigm shift is from *uncertainty reduction as the default objective* to *decision-relevant intervention selection over the evidence lifecycle*.

## 2. Distinguish four intervention classes

| Class | Meaning | Owner / constraint |
|---|---|---|
| Repair | Correct an already-held evidence component without expanding its support | This benchmark; P/F/A/M axis must be identifiable |
| Acquire | Obtain a new observation or source record | Existing #984/#985/#987 EVSI owners |
| Defer / abstain | Preserve an unresolved state until required support or authority exists | Existing assurance / decision-reliance contract |
| Oracle substitution | Replace one component with evaluator reference values to diagnose an upper bound | Evaluator-only; never a purchasable repair or candidate capability |

### Component axes

P/F/A/M follows #1002: measurement values; spatial frame/registration; source-feature association; temporal assembly. An axis is eligible only when the source contains an independently bound, typed intervention boundary. Missing boundary = `NOT_IDENTIFIABLE`, not zero effect.

An oracle component replacement and an operational repair are not interchangeable. The former asks “how much error is attributable to this layer under a controlled diagnostic?” The latter asks “what authorized process can actually repair this layer, using what evidence, at what cost and delay?”

## 3. Matched intervention contract

For baseline evidence bundle E and repair transformation Tᵣ, freeze the following across the pair:

- source cohort and source ancestry;
- observation/sample identities, spatial and temporal support, resolution and missingness;
- purpose, jurisdiction, permissions, safety constraints and evidence availability;
- decision context family, stakeholders, utility/constraint tables and action set;
- policy, model/build/configuration, query, evaluation horizon and compute budget.

Exactly one declared component may differ. A transformation that changes sample count, observation identity, support extent, query, utility, model version or time cutoff is not a one-factor repair. Reclassify it as a different intervention or reject the pair.

For temporal repair M, the upstream P/F/A bundle digest must be identical. For P repair, the sample IDs, observation IDs, units, acquisition history and missingness remain fixed. For F repair, raw observations and source associations remain fixed. For A repair, the source inventory and geometry remain fixed.

Candidate-visible input must never include evaluator truth, oracle-arm names, expected action labels or hidden reference identifiers. Candidate and evaluator artifacts use separate files, permissions and digests.

## 4. Decision consequence

The same registered decision functional must evaluate the baseline and repaired conditions. Where #1001 is available, reuse its context-indexed action signatures and equivalence partitions. Reuse #991/#993 for functional and disagreement semantics.

For context c and evaluator world ω:

```text
Regret(E,c,ω) = Loss(action(E,c), ω)
                - min_a Loss(a, ω)

RepairEffect(Tᵣ,c,ω) = Regret(E,c,ω)
                       - Regret(Tᵣ(E),c,ω)
```

The action-selection rule, loss function and evaluator world must be identical across the pair. With tied acceptable actions, report the realized action's regret plus the minimum and maximum regret over the acceptable action set; do not hide tie-breaking effects.

Report per context and per evaluator world:
- action set before and after repair;
- action-set switch and decision-equivalence class;
- realized regret change, and min/max set regret where ties exist;
- false-safe / adverse-action events and abstention changes;
- measurement/registration/association error change, separately from decision gain;
- operator time, acquisition/access/processing cost, delay, compute, disruption and safety constraints.

### No unsupported scalar net-benefit

Regret or utility units cannot be subtracted from dollars, operator-hours or latency by default. Keep a multi-axis Pareto frontier. A scalar net value is valid only when the conversion function is predeclared, stakeholder-approved and dimensionally coherent. If no defensible scenario probabilities exist, report scenario-wise intervals and worst-case regret; do not synthesize a probability-weighted mean.

## 5. Identification status is part of the result

A matched pair is not automatically a real-world causal estimate. Every result declares one identification class:

- `SYNTHETIC_CONTROLLED`: a deterministic, known-answer intervention with frozen non-target inputs;
- `RANDOMIZED_FIELD`: randomized assignment of eligible repair where ethical and operationally feasible;
- `QUASI_EXPERIMENTAL`: documented design and assumptions supporting a field effect estimate;
- `ASSOCIATIONAL_ONLY`: observed before/after or cross-site comparison without sufficient intervention identification;
- `NOT_IDENTIFIABLE`: confounding, missing reference truth, unbound component interface or incomplete pair.

Synthetic oracle substitution validates evaluator mechanics, not field causality. A field repair claim needs an identification strategy, independently held-out reference units, and site/campaign-level uncertainty. Pixels and repeated records from one campaign are not independent units.

## 6. Adversarial challenge matrix

| Case | Expected evaluator behaviour |
|---|---|
| RMSE improves, action and regret do not | Report prediction gain; decision value is zero |
| Small measurement correction crosses a high-consequence boundary | Preserve action switch and consequence |
| Nominal stakeholder improves, another registered stakeholder worsens | Report context-specific trade-off; no hidden averaging |
| Oracle repair is effective but no permitted operational procedure exists | Oracle upper bound only; operational repair unavailable |
| Repair and model change are bundled | Reject matched attribution |
| Repair adds samples or fills missingness | Reclassify as acquisition; reject as repair |
| Candidate receives evaluator truth | Fail leakage control |
| Repeated records share a source ancestor | Preserve common-cause dependency; no independence credit |
| Reference truth or support is unavailable | `NOT_EVALUATED` / `NOT_IDENTIFIABLE` |
| Repair cost or delay dominates | Show Pareto trade-off; acquisition/defer/abstain may win |
| Repair and later acquisition are redundant | Compare repair→acquire and acquire→repair under the same total budget |
| Component effects interact | Report interaction; do not force an additive decomposition |

## 7. Baselines and matched tournament

At the same task, support, source cohort, policy and resource budget, compare:

1. incumbent / no repair;
2. eligible expert corrective workflow;
3. random eligible repair;
4. largest raw error or RMSE reduction;
5. largest predictive-variance / entropy reduction;
6. action-boundary- or decision-functional-aware repair;
7. new-observation policy from #984/#985/#987;
8. repair→acquire and acquire→repair sequences;
9. defer / abstain;
10. evaluator-only oracle substitution (upper bound, excluded from candidate rankings).

The benchmark does not prescribe the winning policy. It measures whether the intervention that improves a prediction metric also improves the registered decision, for the available budget and authority envelope.

## 8. Scorecard: keep axes separate

| Axis | Measures |
|---|---|
| Component fidelity | MAE, RMSE, bias; registration residual; association precision/recall where identifiable |
| Uncertainty | proper scores, interval coverage and width, local support diagnostics |
| Decision | action-set disagreement, regret, false-safe rate, worst-context and worst-site regret |
| Intervention efficiency | decision improvement versus cost, delay, operator-hours, compute and disruption |
| Governance | rights denials, missingness preservation, revocation/revalidation and unsupported-action rates |
| Reproducibility | exact source/build digests, frozen contexts/policy, candidate/evaluator separation, deterministic replay, full attempt denominator |

No composite leaderboard may compensate for rights failure, unsafe false-safe decisions, missing-source support, or semantic corruption. Do not pool different modalities, spatial supports, geological domains or decision families into one headline accuracy score.

## 9. External comparison boundaries

- **Axis Spatial Spatial Agent Index v2** is a useful file-based GIS/Earth-observation workflow comparator. Its current methodology uses one pass@1 attempt per task across Earth-Bench V2, GeoBenchX and GS-QA2, with a separate vision-agent view. It reports task-level cost/time and explicitly notes task-sample uncertainty. It is not a benchmark of operational evidence repair, rights, field calibration or repair-vs-acquisition economics. Compare the same model/harness on the same tasks and limits; publish the benchmark version and attempt denominator.
- **ArcGIS Pro Geostatistical Analyst** provides leave-one-out cross-validation metrics including bias, RMSE, standardized errors, interval coverage and CRPS, plus weighted/hierarchical ranking and exclusion criteria. Sol-Atlas should match these prediction/metrology baselines rather than replace them.
- **Seequent Leapfrog Geo** offers conditional simulation using Turning Bands and conditioning, with histogram/variogram reproduction and explicit requirements around stationarity, domains and declustering. Compare geology/estimation workflows in their domain; do not conflate these with agent pass@1 or decision-repair performance.
- **LSCP** reports finite-sample marginal coverage under spatial exchangeability and asymptotic conditional coverage with stationarity and spatial mixing. GeoSIMCP / GeoBCP similarly require stated localized weighting/support assumptions. Never imply unconditional protection under arbitrary spatial dependence.
- **Utility-Directed Conformal Prediction**, goal-driven BOED and risk-aware goal-oriented OED already show that prediction uncertainty and experimental design can be decision-directed. The novelty boundary here is not generic decision awareness, EVSI, or risk-aware acquisition. It is the *matched comparison of existing-evidence repair, new acquisition and abstention*, with source-component isolation, context-indexed consequences and feasible repair economics.

## 10. Prospective gates (not achieved results)

- Every non-target paired field is byte-identical or exactly equal under its typed canonical representation.
- Zero evaluator-truth leakage to candidate inputs.
- Zero sample/support/missingness expansion under a repair label.
- All unidentifiable axes explicitly remain `NOT_IDENTIFIABLE`.
- Exact agreement with an independent small decision oracle on synthetic cases.
- At least one synthetic counterexample where error reduction has zero decision value, and one where a small repair changes an action.
- 100% deterministic replay of frozen reference fixtures.
- Held-out site/campaign validation and a preregistered identification design before field effect or cost-effectiveness claims.

No percentage improvement target is set yet: effect size, sample size, independent unit and conversion between decision loss and intervention cost must be grounded first.

## 11. Current fixture boundary

The current #1002 P-only transect has six present proxy measurements and five unobserved positions. Its query asks only for measured values at present supports; it deliberately forbids interpolation and makes no engineering action. It can support a component-fidelity diagnostic but **cannot** supply downstream regret. The EIV benchmark therefore requires a separate, explicitly synthetic, decision-bearing fixture with its own fixed action set, loss table and evaluator truth. F/A/M remain unscored until the relevant source boundaries are independently identifiable.

## References

- [Axis Spatial — Spatial Agent Index v2 methodology](https://www.axisspatial.com/arena/methodology/agent-index)
- [ArcGIS Pro 3.6 — Cross Validation](https://pro.arcgis.com/en/pro-app/3.6/tool-reference/geostatistical-analyst/cross-validation.htm)
- [ArcGIS Pro — Compare Geostatistical Layers](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/geostatistical-analyst/compare-geostatistical-layers.html)
- [Seequent Leapfrog Geo 2026.2 — Conditional Simulation](https://help.seequent.com/Geo/2026.2/en-GB/Content/consim/conditional-simulation.htm)
- [Jiang & Xie (2026) — LSCP, PMLR 306](https://proceedings.mlr.press/v306/jiang26at.html)
- [Cortes-Gomez et al. (2025) — Utility-Directed Conformal Prediction, ICLR](https://proceedings.iclr.cc/paper_files/paper/2025/hash/0c6b452f1bbfb6905f6bac957d73b321-Abstract-Conference.html)
- [Jakeman et al. (2026) — Risk-Aware Goal-Oriented Bayesian OED](https://arxiv.org/abs/2609.08023)
- [Go et al. (2026) — Goal-driven Bayesian OED under Model Uncertainty](https://arxiv.org/abs/2605.26093)
- [Henkel et al. (2026) — Geostatistical active learning for groundwater nitrate](https://doi.org/10.1016/j.envsoft.2026.107091)
