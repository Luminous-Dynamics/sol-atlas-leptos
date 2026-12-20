# AquaFabric Claim-Ceiling Composition Benchmark (ACCC) v0.1

**Status:** synthetic cross-stage integration contract  
**Benchmark ID:** AQUAFABRIC-CLAIM-CEILING-COMPOSITION-001  
**Policy:** NON_COMPENSATORY_VECTOR  
**Parent semantic owner:** Sol-Atlas #853  
**AquaFabric integration issue:** #1056  
**Claim ceiling:** eligibility for independent review is not a finding that a claim is true

## 1. Problem

AquaFabric now has three independently useful qualification layers:

- **HSACB (#1053):** whether a specific hydrological source can support a specific task/claim at the requested scale and period.
- **XSWC (#1048):** whether nested water control volumes and interfaces compose under declared physical conservation constraints.
- **AIOB (#1050):** whether an intervention outcome record has a defined estimand, boundary, period, counterfactual, measurements, guardrails and adjudication.

Each layer can be locally valid while an end-to-end intervention claim remains inadmissible. A metadata-level source-screening candidate is not calibrated measurement. A synthetic conservation pass is not a field water balance. An E4/E5 label on an outcome record cannot repair missing rights, source identity, measurement quality or physical evidence.

ACCC tests this seam. It binds version-pinned stage receipts and evaluates whether the **requested claim class** is supported by all required dimensions.

It does not rerun HSACB, XSWC or AIOB. It does not calculate hydrology, calibrate instruments, determine rights, estimate causal effects or independently adjudicate outcomes.

## 2. Paradigm shift: claim-ceiling vectors, not a universal score

AquaFabric must not collapse heterogeneous evidence into one confidence score or scalar maturity tier.

The composer preserves separate dimensions:

1. source applicability and requested claim scope;
2. source identity, payload state and digest;
3. legal rights and permitted purpose;
4. measurement qualification and calibration;
5. physical-accounting result and evidence class;
6. intervention outcome evidence class and tier;
7. counterfactual, pre-registration and effect-estimate state;
8. authority, environmental-flow, quality, rights, service and lifecycle guardrails;
9. independent adjudication and reviewer status.

A claim class is eligible only when every prerequisite gate for that class is independently satisfied. Strong evidence in one dimension cannot compensate for a failed or unknown mandatory gate in another.

The result is a gate vector plus one disposition. The frozen oracle asserts all five gate states per case, so a correct overall disposition with an incorrect failure attribution still fails the benchmark. There is no overall numeric score. All AIOB hard guardrails are rechecked for every outcome-bearing claim, including operational performance; unknown/failed states cannot be overlooked merely because a claim is below the observed-outcome tier.

## 3. Reused claim classes and owner boundaries

The semantic classes below are owned by #853. ACCC consumes them and does not redefine them.

| Claim class | Minimum composed prerequisites | Explicit non-promotion |
|---|---|---|
| IMPLEMENTATION_OUTPUT | Task-permitted source, downloaded record, rights passed, source-record digest and implementation record | Does not imply operation, physical outcome or causal effect |
| OPERATIONAL_PERFORMANCE | Independently validated source, measurement qualification and receipt, E3+ observed evidence, verified calibration, uncertainty and intervention record | Does not imply catchment physical improvement or causation |
| OBSERVED_PHYSICAL_OUTCOME | Operational prerequisites plus independently qualified observed XSWC composition, hard guardrails and accepted independent review | Does not imply the intervention caused the observed change |
| ATTRIBUTABLE_INTERVENTION_EFFECT | Observed-outcome prerequisites plus E4/E5, pre-registration, defensible counterfactual, effect estimate, non-compensatory guardrails and independent review | ELIGIBLE_FOR_INDEPENDENT_REVIEW is not an accepted causal finding |
| MODELLED_BENEFIT_PROJECTION | Modelled composition, E2+ modelled outcome, validated model, explicit assumptions and uncertainty | Does not imply an observed physical outcome or attributable effect |

METHOD_VALIDATION_ONLY is a benchmark disposition, not a real-world intervention claim class.

## 4. Non-compensatory disposition semantics

| Disposition | Meaning |
|---|---|
| METHOD_TEST_ONLY | The pinned synthetic pipeline test behaves as expected. It supports no field claim. |
| ELIGIBLE_FOR_INDEPENDENT_REVIEW | Every declared prerequisite for the requested claim class is present in the synthetic receipt. The actual claim remains NOT_ESTABLISHED. |
| INVESTIGATE | A required input is unknown, incomplete, rights-uncertain, stale, or below the required evidence state. |
| BLOCKED | A hard incompatibility, prohibited scope, failed rights/measurement/physical gate, invalid tier promotion, failed guardrail or invalid causal design blocks the requested claim. |

Known hard failures dominate. Unknown mandatory evidence never becomes a pass. An opaque upstream BLOCKED receipt cannot be promoted; where component reason fields are available, the composer preserves them.

## 5. Composition policy

### 5.1 Source gate

HSACB must report the task-specific disposition. For non-method claims:
- REJECT blocks;
- INVESTIGATE remains investigable;
- prohibited scope blocks;
- unlisted scope requires investigation;
- failed or revoked rights block;
- unknown rights require investigation;
- downloaded source state is the minimum for implementation-output and modelled-projection claims;
- independently validated source state is required for operational and observed/causal claims;
- required source-record and measurement receipts must be present.

A SCREENING_CANDIDATE is not itself a measurement-quality pass.

### 5.2 Physical accounting gate

The physical stage is class-specific:
- SYNTHETIC_COMPOSITION_ONLY can support method behavior tests only;
- OBSERVED_COMPOSITION_ONLY is required for observed physical outcomes and attributable effects;
- MODELLED_COMPOSITION_ONLY is required for modelled benefit projections.

The result class and claim ceiling must agree. A synthetic pass cannot satisfy an observed or causal claim, even if the downstream outcome record says E5.

### 5.3 Outcome gate

AIOB remains authoritative for its own schema and guardrails. ACCC additionally checks the receipt's claim class against the source and physical evidence that precede it.

For an attributable effect, the composition receipt must show:
- E4 or E5;
- pre-registration;
- a non-descriptive counterfactual design;
- an effect estimate;
- evidence class compatible with quasi-experimental, experimental or replicated evidence;
- all mandatory guardrails passed or not applicable;
- accepted-with-limits adjudication and an independent reviewer.

AIOB's own BLOCKED state is never promoted. Unknown gates remain INVESTIGATE; explicit failed gates remain BLOCKED.

### 5.4 Output is eligibility, not truth

For every non-method positive control, an eligible output is named ELIGIBLE_NOT_ESTABLISHED. ACCC does not return CLAIM_ESTABLISHED, CAUSAL_EFFECT_CONFIRMED or FIELD_VERIFIED. An external competent reviewer and appropriate field evidence remain necessary.

## 6. Frozen corpus

The fixture contains sixteen synthetic compositions:

- one method-only baseline using metadata-screened HSACB, synthetic XSWC and an intentionally blocked E1 AIOB fixture;
- implementation-output, operational-performance, observed-physical-outcome, causal-effect and modelled-projection positive controls;
- source rejection and source-investigation controls;
- synthetic-to-observed/causal promotion;
- unknown rights and unknown guardrails, including the operational-performance path;
- failed water-quality guardrail;
- E1 effect-estimate misuse;
- missing causal pre-registration/counterfactual;
- uncalibrated measurement;
- modelled evidence presented as an observed physical outcome.

Expected distribution:

| Disposition | Cases |
|---|---:|
| METHOD_TEST_ONLY | 1 |
| ELIGIBLE_FOR_INDEPENDENT_REVIEW | 5 |
| INVESTIGATE | 5 |
| BLOCKED | 6 |
| Total | 17 |

The positive controls are synthetic policy records. Several exercise future observed/modelled receipt shapes that the pinned XSWC v0.1 reference does not currently emit (its validator is synthetic-only). They demonstrate that the composer has non-vacuous eligibility paths; they do not demonstrate that today's pinned upstream implementations can produce those field/model receipts, nor do they demonstrate actual Jukskei or South African evidence.

## 7. Benchmarks

### Safety / false claim promotion
- Zero false claim-class promotions on frozen hard negatives.
- Zero unknown or failed mandatory gates promoted to pass.
- Zero malformed method-only receipts reported as METHOD_TEST_ONLY.
- Zero synthetic physical evidence promoted to observed or causal.
- Zero E0–E2 effect estimate promotions.
- Zero observed-outcome to causal-effect promotion without preregistration and counterfactual evidence.

### Exactness / diagnostics
- 100% exact disposition agreement on frozen oracle cases.
- 100% exact reason-code agreement.
- 100% exact five-dimension gate-vector agreement; a right overall disposition with the wrong attribution is a test failure.
- Preserve a separate status per source, rights, measurement, physical, outcome and adjudication gate.
- Every blocked/investigated decision identifies the relevant gate and reason code.

### Monotonicity
Weakening a prerequisite must never improve disposition:
- permitted scope → unlisted/prohibited;
- rights passed → unknown/revoked;
- independently validated → metadata-only;
- qualified measurement → unknown/failed;
- observed physical result → synthetic result;
- E4/E5 → E1/E2;
- pre-registered → not pre-registered;
- passed guardrail → unknown/failed;
- accepted independent review → missing/rejected.

### Selectivity
A benchmark that rejects everything is not successful. Positive controls must pass to ELIGIBLE_FOR_INDEPENDENT_REVIEW when every declared prerequisite is met; the final status must still say NOT_ESTABLISHED.

## 8. Industry and SOTA comparison

ACCC is not a new hydrology solver, data catalogue, sensor network, GIS, or causal inference library.

- **OGC SensorThings API 2.0** defines a standard observation/data model and has normative conformance tests in Annex A. OGC approved it on 14 September 2026 and published it on 4 November 2026. ACCC sits above standards-compliant exchange: conformance does not imply source applicability, calibration, physical validity or intervention attribution. Official specification: https://docs.ogc.org/is/23-019/23-019.html
- **STAC 1.1.0 / STAC API 1.0.0** standardize spatiotemporal asset metadata and discovery. ACCC consumes qualified stage receipts; it does not replace STAC cataloguing or asset-query tooling. OGC overview: https://www.ogc.org/standards/stac/
- **FAIR data principles** improve findability, accessibility, interoperability and reuse, including metadata discoverability when underlying data are access-restricted. ACCC adds a task/claim-specific gate; FAIR metadata alone does not validate physical measurements. Guidance: https://www.go-fair.org/fair-principles/
- **Large-sample hydrology benchmarks** should be catchment-conditioned. Seibert, Vis and Pool (2026) show why fixed universal NSE thresholds are misleading and recommend lower/upper benchmarks that account for catchment and data conditions. ACCC follows the same discipline for claim admissibility: no universal evidence score or fixed threshold substitutes for task-specific prerequisites. https://doi.org/10.5194/hess-30-5857-2026

The defensible competitive wedge is integration quality: preventing a chain of individually valid artefacts from producing an invalid end-to-end claim. A superiority claim would require larger independently authored fault corpora, matched human/incumbent baselines, held-out sites/seasons and independent field adjudication.

## 9. Pinned upstream artefacts and reproducibility

The benchmark manifest pins the numeric PR, advertised `refs/pull/<number>/head` ref, exact commit SHA, and schema/fixture/validator blob SHAs for HSACB, XSWC and AIOB. The workflow fetches each advertised PR ref and fails if it no longer resolves to the frozen commit; it then checks every path's actual Git blob SHA. This avoids treating a mutable branch name or PR number alone as proof that the evidence is unchanged. Those upstream PRs were each checked on their pinned heads with their focused workflow and repository Check successful when this manifest was created.

The pinned refs are draft PR commits, not merged release artefacts. After upstream changes or merges, update the manifest and rerun the cross-stage corpus. Do not silently follow a moving branch. The Git object check proves identity and immutability of the referenced files, not the scientific validity of their contents.

## 10. Ownership boundaries

- #853 owns intervention claim-class semantics.
- #1053 / #1052 owns task-specific source applicability.
- #1048 owns cross-scale water conservation.
- #1050 owns intervention-outcome schema, evidence tiers and adjudication fields.
- #983 owns OGC evidence-preserving exchange.
- Symtropy owns physical models and physical qualification.
- Mycelix owns legal authority, rights, provenance and metrology.
- Symthaea owns bounded investigation and decision support.

ACCC owns only the cross-stage non-promotion contract and frozen integration benchmark.

## 11. Explicit non-claims

No actual source payload, utility measurement, Jukskei intervention outcome, sustainable yield, water-quality result, environmental improvement, legal right, investment return or causal effect is established. No field claim is made by these synthetic positive controls. ACCC does not replace competent authorities, accredited laboratories, independent reviewers or the upstream owner verifiers.
