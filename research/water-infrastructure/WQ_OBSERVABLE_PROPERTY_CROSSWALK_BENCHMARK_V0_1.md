# Water Quality Observable-Property Vocabulary Alignment Benchmark v0.1

**Issue:** #1062  
**Parent exchange contract:** #983  
**Related synthetic round-trip benchmark:** #1060  
**Claim ceiling:** SYNTHETIC_SEMANTIC_ALIGNMENT_ONLY

## Why this exists

OGC Water Quality Interoperability Experiment Engineering Report 25-016 reports that water vocabulary alignment/sharing was not addressed in the first experiment and that shared/aligned vocabularies are needed for FAIR querying across water-observation endpoints. The same report says additional sampling testing remains necessary. This is a domain gap in the existing interoperability ecosystem—not a reason to create another data-exchange standard.

I-ADOPT provides a lightweight framework to decompose observable variables into reusable machine-readable components. Its core variable model includes object of interest, property, context object, matrix and constraints. It explicitly leaves units, instruments, methods and location as separate observational metadata. This benchmark preserves that boundary.

## Core paradigm

Replace label-only and exact-URI-only matching with **relation-aware component alignment**.

Each source/target concept pair receives exactly one relation. Directional labels are defined from the source concept toward the target concept: NARROWER means the target is narrower than the source; BROADER means the target is broader than the source:
- EXACT
- EQUIVALENT
- NARROWER
- BROADER
- RELATED
- NOT_EQUIVALENT
- UNRESOLVED
- NOT_COVERED

Only EXACT and reviewed EQUIVALENT mappings permit query-concept alignment. EQUIVALENT additionally requires identical decomposed components (object of interest, property, context object, matrix and constraints); an approval receipt cannot override a component mismatch. That does not automatically authorize numerical aggregation: units, methods, fractions, instruments, time roles and provenance remain independent comparability gates.

An unreviewed proposed mapping is not a valid equivalence. Missing evidence defaults to UNRESOLVED. A broader/narrower/related relation is never silently promoted to equality.

## Variable decomposition

The benchmark represents:
- object of interest / entity;
- property / characteristic;
- context object (optional);
- matrix;
- constraints (e.g. species, fraction, depth, size class, operational definition).

It keeps independent measurement metadata outside this decomposition:
- unit and dimensional conversion;
- analytical or observation method;
- fraction / sample treatment where the source model expresses it independently;
- instrument and calibration;
- sampling feature, specimen and location;
- observation, sampling, analysis and ingest time;
- provenance and rights.

This avoids overloading a variable vocabulary with information that belongs to measurement, sample, method or geospatial models.

## Frozen synthetic corpus

Ten mapping pairs cover:
- exact same URI and vocabulary version;
- reviewed cross-vocabulary equivalence with evidence;
- nitrate vs total nitrogen;
- dissolved vs total copper;
- same display label with different source/target meaning;
- both directional cases (nitrate → broader nitrogen-species concept; total nitrogen → narrower nitrate concept);
- surface-water vs groundwater matrix;
- missing matrix;
- same observable property while method comparability remains unresolved;
- proposed but unreviewed cross-vocabulary map.

The current corpus is a method contract only. Its example URIs and panel evidence are synthetic placeholders and must not be represented as endorsed real-world mappings.

## Evidence receipt

Every mapping assertion includes source/target URI, vocabulary ID/version, human label and definition, decomposed component signature, relation, any rule ID/version, review authority/status and evidence URI. No score can offset a contradictory component.

## Benchmark and metrics

Targets (not measured results):
- zero false EQUIVALENT on frozen non-equivalent pairs;
- 100% exact relation-label accuracy on the synthetic gold corpus;
- 100% rule/version/evidence/reviewer coverage for EQUIVALENT;
- zero implicit equivalence for UNRESOLVED, NARROWER, BROADER, RELATED or NOT_COVERED;
- report precision, recall, false merge, false split and unresolved rates separately;
- leave-one-vocabulary and leave-one-provider-out evaluation;
- query-result precision/recall and false inclusions for approved shared-concept queries.

Do not improve recall by promoting uncertain mappings to equivalence. Report coverage separately from correctness.

## Baselines

Compare the same frozen pair set under:
1. label/string similarity;
2. exact URI + version equality;
3. unreviewed nearest-term mapping;
4. reviewed component-based I-ADOPT alignment;
5. the benchmark's fail-closed relation validator.

OGC OMS / SensorThings / WaterML-WQ remain exchange/observation baselines; I-ADOPT remains the observable-property framework. This project measures mapping evidence quality across them, not replacement performance.

## Limits

This is a synthetic mapping contract. It does not establish chemical identity, measurement equivalence, lab method equivalence, unit conversion validity, water-quality status, regulatory compliance, or real data-provider vocabulary mappings. Real crosswalks require controlled vocabulary versions, explicit definitions, domain review and source/licence evidence.

## References

- OGC Water Quality Interoperability Experiment Engineering Report 25-016: https://docs.ogc.org/per/25-016/25-016.pdf
- I-ADOPT framework overview and current activity: https://i-adopt.github.io/overview.html
- RDA I-ADOPT recommendations: https://www.rd-alliance.org/groups/interoperable-descriptions-observable-property-terminology-wg-i-adopt-wg/outputs/
- OMS / ISO 19156: https://www.ogc.org/standards/om/
- OGC SensorThings API 2.0: https://docs.ogc.org/is/23-019/23-019.html
