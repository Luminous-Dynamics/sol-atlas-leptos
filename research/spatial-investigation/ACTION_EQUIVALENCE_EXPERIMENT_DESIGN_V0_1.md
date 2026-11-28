# Action Equivalence and Counterfactual Spatial Experiment Design v0.1

**Status:** research specification; no executable reference or empirical qualification yet  
**Related issue:** https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/999

## 1. Paradigm

Allocate spatial computation and observations according to decision relevance, not raw prediction disagreement or uncertainty magnitude.

Two hypotheses may disagree physically but remain equivalent for a registered decision context. Conversely, a small difference at a high-consequence boundary may change the preferred intervention.

Decision equivalence is a computational partition, not deletion or merging of the underlying physical hypotheses. Preserve all original hypotheses and provenance.

## 2. Decision-equivalence relation

Let a context be (c=(S,u,\mathcal A,C,\Theta)), comprising spatial/temporal support, stakeholder utility, action set, hard constraints and a declared assumption envelope.

Let (A^*(H,c)) be the acceptable optimal action set induced by hypothesis (H) in context (c).

Define:

\[
H_i\sim_{\mathcal C}H_j
\iff
A^*(H_i,c)=A^*(H_j,c)
\quad\forall c\in\mathcal C.
\]

The context family must include registered stakeholders, relevant support revisions, and bounded assumption perturbations. Equality at one nominal utility is insufficient.

Unknown or unqualified support cannot be used as evidence of equivalence. If action sets cannot be computed for a context, report equivalence as unresolved, not true.

## 3. Decision-boundary margin

For assumption vector \(\theta\), weighted perturbation norm \(\|\cdot\|_W\), and selected action set \(A^*(\theta)\), define:

\[
M_W(\theta)=\inf_{\delta}
\{\|\delta\|_W:A^*(\theta+\delta)\ne A^*(\theta)\}.
\]

Report the perturbation coordinates, units, scaling matrix, feasible region and boundary-crossing witness. This is a sensitivity margin, not a probability or confidence level. Non-smooth, discrete or non-identifiable boundaries must be reported as such.

## 4. Counterfactual observation design

For candidate observation \(q\), compare its ability to distinguish decision classes, not merely hypotheses. Where a defensible observation model exists, report expected disposition-aware value net of total cost. Otherwise report scenario-wise discrimination bounds and worst-case regret changes without invented probabilities.

An observation can distinguish two physical hypotheses but have zero decision value if both remain in the same decision-equivalence class. Conversely, an observation that resolves a small action-sensitive corridor can have high decision value.

Count acquisition, access, delay, processing, calibration, field safety, human review and operational disruption in total cost. Correlated repeat observations must not be treated as independent evidence.

## 5. Benchmark challenge matrix

| Case | Challenge | Required invariant |
|---|---|---|
| AE-01 | Large prediction disagreement, identical actions in every context | Same decision class; no needless acquisition |
| AE-02 | Identical scalar predictions, different network topology and action | Different decision classes |
| AE-03 | Tiny corridor disagreement, catastrophic consequence | Preserve action-sensitive support |
| AE-04 | Nominal action same, stakeholder perturbation flips it | Split across context family |
| AE-05 | Observation separates hypotheses but not decision classes | Low decision value |
| AE-06 | Cheap observation separates decision classes | High value under declared costs |
| AE-07 | Correlated repeats appear discriminative only under false independence | Dependence penalty |
| AE-08 | Similar features cross a geological regime boundary | No unsupported similarity transport |
| AE-09 | Geographic proximity but different sensor processes | Acquisition-process applicability check |
| AE-10 | Target leakage into similarity features | Reject contaminated feature set |
| AE-11 | MAUP / scale perturbation changes calibration neighborhood | Report scale sensitivity |
| AE-12 | No permitted observation resolves ambiguity | Preserve ABSTAIN / irreducible ambiguity |
| AE-13 | Input permutations and duplicate hypotheses | Deterministic invariance |

## 6. Baselines and matched tournament

Compare:
- ordinary split conformal;
- GeoCP;
- GeoSIMCP;
- LSCP;
- spatial block bootstrap;
- kriging predictive variance;
- provider-native Bayesian/joint predictive samples where available;
- pointwise variance, entropy, spatial diversity and threshold/neighbourhood acquisition;
- nominal EVSI and robust EVSI;
- documented incumbent expert investigation plan.

For every tuned method, freeze feature definitions, scaling, bandwidth and hyperparameters using training/validation data only. Seal whole-site/campaign tests. Report coverage and interval width separately from decision regret. Stress MAUP, scale, abrupt regime changes, feature missingness, target leakage and acquisition-process shift.

GeoSIMCP's localized joint weighted-exchangeability assumptions are a claim boundary, not a universal spatial guarantee. Its reported empirical gains are study-specific and must be independently reproduced.

## 7. Metrics

- decision-equivalence class count and size distribution;
- false merge / false split against known-answer synthetic partitions;
- action-disagreement support and consequence-weighted support;
- decision-boundary margin and action-switch surface stability;
- decision-class discrimination per acquisition cost;
- realized regret reduction per total investigation cost;
- observation redundancy and dependence penalty;
- worst-context, worst-site and worst-stakeholder regret;
- upstream prediction calibration, coverage and width, separately.

## 8. Acceptance and claim ceiling

Require exact synthetic oracle agreement, zero false merges where registered action sets differ, zero false splits where they are identical across all registered contexts, zero silent support extrapolation, zero unauthorized evidence use, and deterministic duplicate/order invariance.

The proposed 20% regret or acquisition-cost improvement is a prospective stretch hypothesis, not an achieved result.

A synthetic pass qualifies finite deterministic behavior only. It does not establish real-world risk, statistical coverage, physical safety, stakeholder legitimacy or commercial superiority.

## 9. Architectural ownership

Compose #983/Mycelix for rights and provenance; #986/#988 for calibration and applicability; #991 for spatial functionals; #993 for disagreement and regret; #985/#987 for dependence and robust EVSI; Symthaea for hypothesis planning; Symtropy for qualified physical models.

This programme owns only equivalence partitioning, decision-boundary margin semantics and experiment-design benchmark orchestration.

## 10. Industry baseline: do not claim capabilities incumbents already provide

The comparison must start from documented product capabilities, then test exact installed versions and licenses in a reproducible tournament.

### Esri ArcGIS Pro / Geostatistical Analyst

ArcGIS Pro already exposes cross-validation diagnostics including mean error, RMSE, average standard error, standardized error, interval coverage and (for supported Empirical Bayesian Kriging workflows) CRPS. Its Compare Geostatistical Layers tool can rank candidate layers using single criteria, weighted average ranks or hierarchical criteria, with exclusion thresholds.

Therefore Sol-Atlas must not claim novelty for basic uncertainty metrics, model comparison, ranking, or threshold-based exclusion. The opportunity is to qualify cross-provider decision consequences, support completeness, rights, dependency, semantic lineage and observation value across the full decision chain.

Official documentation:
- https://pro.arcgis.com/en/pro-app/3.6/tool-reference/geostatistical-analyst/cross-validation.htm
- https://pro.arcgis.com/en/pro-app/3.3/tool-reference/geostatistical-analyst/compare-geostatistical-layers.htm

### Seequent Leapfrog Geo / Works

Leapfrog already supports geological modelling, conditional simulation and operational drillhole/borehole planning. Conditional simulation has explicit stationarity, variogram, neighbourhood and conditioning assumptions; these must be represented in the comparison rather than treated as opaque black boxes.

The opportunity is to preserve alternative geological explanations and independently qualify their action consequences and the value of discriminating surveys.

Official documentation:
- https://help.seequent.com/Geo/2026.2/en-GB/Content/consim/conditional-simulation.htm
- https://help.seequent.com/Works/2026.2/en-GB/Content/geo-models/geo-models.htm
- https://help.seequent.com/Works/2026.2/en-GB/Content/planned-drilling/groups-options.htm

### Bentley iTwin

Bentley documents iTwin as a platform for incorporating engineering data from diverse design tools into a living digital twin, aligning it with reality data and IoT-connected sensors/drones. Sol-Atlas should integrate with these workflows rather than claim to replace federation, visualization or asset lifecycle management.

Official documentation:
- https://developer.bentley.com/itwinplatform/

### Safe Software FME

FME explicitly supports structural transformation, content transformation, geometry and attribute changes, schema mapping, and reader/writer format translation. Round-trip testing must therefore go beyond proving that an adapter can parse and serialize a file.

The Sol-Atlas test should declare expected invariants field by field, classify intentional transformations, preserve rights and lineage semantics, and fail on silent loss or unauthorized disclosure.

Official documentation:
- https://docs.safe.com/fme/2026.2/html/FME-Form-Documentation/FME-Form/Workbench/Understanding_Schema.htm
- https://docs.safe.com/fme/2026.3/html/FME-Form-Documentation/FME-Form/Workbench/Understanding_Content_Transformation.htm

### Fair tournament controls

For every product and version, record license/module, build, settings, input/output formats, supported model families, operator effort, execution time, hardware, failures, and unsupported tasks. A missing license, unavailable feature, or NOT_RUN result is not a competitor failure.

Use identical frozen inputs, support, utility, acquisition budget and sealed test cases. Publish both the native product result and any adapter/normalization layer required to compare it. Keep product-native strengths visible; Sol-Atlas should win only where the evidence demonstrates a genuine advantage.


## 11. Direct decision-/risk-aware comparators (2026-11-28)

The baseline set must include more than predictive uncertainty heuristics:

- **Utility-Directed Conformal Prediction (UDCP), ICLR 2025:** constructs conformal prediction sets using a downstream decision loss and user-specified utility while retaining its stated coverage guarantees. This is direct prior art against any broad claim that “decision-aware uncertainty” is new. Compare the prediction-set and utility contracts faithfully; do not claim the spatial action-equivalence relation is the same problem. https://proceedings.iclr.cc/paper_files/paper/2025/hash/0c6b452f1bbfb6905f6bac957d73b321-Abstract-Conference.html
- **Risk-Aware Goal-Oriented Bayesian OED, arXiv:2609.08023 (September 2026):** composes risk over posterior predictive uncertainty for a QoI, across the prediction domain, and over plausible datasets. It compares average-vs-worst-case domain aggregation and tail-sensitive dataset risk. This is a direct comparator for rare, high-consequence spatial-functional acquisition. https://arxiv.org/abs/2609.08023
- **GoBOED, arXiv:2605.26093 (May 2026):** decision-objective-directed BOED using an amortized variational posterior surrogate and differentiable convex decision layer. https://arxiv.org/abs/2605.26093
- **GBOED, arXiv:2511.07671v2 (October 2026):** generalized Bayesian / Gibbs-EIG design for robustness to outliers and likelihood/noise misspecification. https://arxiv.org/abs/2511.07671
- **GeoBCP, geoconformal 0.3.0:** the public geoconformal implementation documents posterior uncertainty over each local conformal interval, local effective sample size, posterior spread and probability of an uninformative/infinite interval. Its optional `include_test_atom=True` mode yields (+\infty) when local support cannot certify the requested level. This is a direct uncertainty-of-uncertainty and conservative-abstention baseline, not a unique Sol-Atlas novelty. https://github.com/pengtum/geoconformal

### Fair comparison rules

1. UDCP is a prediction-set method; compare its task and utility-aware coverage outputs directly, but do not pool its scores with a finite unweighted-world action-partition oracle.
2. Risk-aware gOED, GoBOED and GBOED require probabilistic priors, likelihoods and/or posterior models. Use them when those assumptions can be supplied and independently grounded. If the Sol-Atlas task is explicitly an unweighted admissible-world problem with no justified probabilities, mark the Bayesian comparator `not_comparable` for that case rather than fabricating a prior.
3. GeoBCP's local interval-reliability posterior is not equivalent to rights admission, complete spatial-functional support, cross-provider semantic integrity, or action-level decision qualification. Benchmark those dimensions separately.
4. Report four axes separately: prediction coverage/calibration; functional prediction/area coverage; decision regret/action-set agreement; and experiment-design improvement per total cost and tail risk.
5. No pooled leaderboard score may compensate a rights, safety, unknown-support or evidence-integrity violation.
