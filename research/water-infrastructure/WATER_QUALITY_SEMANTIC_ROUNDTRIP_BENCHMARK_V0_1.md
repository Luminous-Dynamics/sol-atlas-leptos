# Water Quality Semantic Round-Trip Benchmark (WQ-STRB) v0.1

**Benchmark ID:** `WATER-QUALITY-SEMANTIC-ROUNDTRIP-001`  
**Status:** synthetic semantic-interoperability contract  
**Claim ceiling:** `SYNTHETIC_INTEROPERABILITY_ONLY`  
**Frozen corpus:** 14 cases; 21 semantic fields (4 PRESERVE, 3 INVESTIGATE, 7 REJECT)

## 1. Purpose

WQ-STRB tests whether water-quality observations retain their scientific meaning when represented across common exchange models. It is deliberately narrower than a water-quality platform, laboratory information system, sensor service, hydrological model, or regulatory assessment.

The central test is not “did the serializer emit valid XML/JSON?” It is:

> After a round trip, can a downstream consumer make exactly the same scientifically supportable statement about what was sampled, what was measured, when it was measured, how it was measured, in which matrix/fraction, with what unit and qualifier, and under what provenance/rights?

A syntactically valid conversion that changes a non-detect into zero, a discrete specimen into a continuous series, a concentration into a mass load, or a local time into an invented UTC timestamp is a semantic failure.

## 2. Standards positioning

WQ-STRB is designed to complement, not replace, standards conformance:

- **WaterML-WQ 14-003** is an OGC Best Practice/profile for single and time-series water-quality measurements using the O&M and WaterML 2.0 families. OGC classifies 14-003 as a Best Practice, not a formal OGC Implementation Standard. Its own scope explicitly does not define/harmonize the water-quality semantic vocabularies. See [OGC 14-003](https://docs.ogc.org/bp/14-003/14-003.html) and the [OGC WaterML catalogue](https://www.ogc.org/standards/waterml/).
- **Observations, Measurements, and Samples (OMS)** supplies the conceptual model for observation acts, results, features of interest, and samples. It is published jointly by OGC and ISO/TC 211 as OGC Topic 20 / ISO 19156:2023. See [OGC OMS](https://www.ogc.org/standards/om/).
- **OGC SensorThings API 2.0** is an approved OGC Standard (approval 2026-09-14; publication 2026-11-04). Its conformance tests are in normative Annex A; it is based on OMS. See the [2.0 standard](https://docs.ogc.org/is/23-019/23-019.html) and [OGC publication notice](https://www.ogc.org/announcement/sensorthings-api-version-2-0-standard/).
- The **OGC Water Quality Interoperability Experiment (WQ IE)** has already tested cross-platform integration using WaterML 2.0, SensorThings and OMS concepts, including real national and global data portals. Its purpose is to improve interoperability and shared vocabularies, not merely to compare parsers. See [GEMS/Water WQ IE](https://gemstat.org/projects/ogc-wqie/), [OGC WQ IE](https://www.ogc.org/initiatives/waterqualityie/) and its [engineering report, OGC 25-016](https://docs.ogc.org/per/25-016.pdf).

**Conformance boundary:** a WQ-STRB pass is not an OGC conformance certificate. Run the relevant official XSD/Schematron and SensorThings CITE tests separately. Conversely, passing a schema or API conformance suite does not establish that domain meaning, censoring, sampling identity, physical units, time roles, provenance, and rights survived a particular transformation.

## 3. Frozen semantic inventory

Each case dispositions every field exactly once. A disposition is one of:

- `preserved`
- `transformed_with_rule` (requires a stable rule identifier and a conversion receipt where applicable)
- `unresolved`
- `prohibited`
- `lossy`
- `not_applicable`

The 21 fields are:

1. observation kind
2. sampled feature identity
3. sampling feature/specimen/station identity
4. determinand identity URI
5. sample matrix URI
6. fraction URI
7. analytical/observation method URI
8. instrument identity
9. unit URI
10. result value
11. ordered time-series sample values
12. result qualifier / censoring state
13. phenomenon time
14. result time
15. sampling time
16. ingestion time
17. time-zone evidence
18. laboratory provenance
19. calibration provenance
20. chain-of-custody provenance
21. rights status

The ledger treats “not applicable” differently from “missing,” and “unresolved” differently from “successfully preserved.” Unknown is never silently converted to zero, UTC, a standard matrix, a method, or a positive permission.

## 4. Current adversarial corpus

| Disposition | Cases | Contract meaning |
|---|---:|---|
| PRESERVE | 4 | Meaning-preserving lab sample, sensor series, censored result, and receipt-backed unit conversion |
| INVESTIGATE | 3 | Unknown matrix, discovery-only metadata/no measurement payload, unresolved laboratory custody |
| REJECT | 7 | Non-detect-to-zero, concentration-to-load without flow/method, discrete-sample-to-series, assumed timezone, determinand merge, critical-field loss, dropped series values |
| **Total** | **14** | |

The fixture is synthetic. The labels Jukskei, DWS, laboratory and station identifiers are illustrative identifiers only, not imported observations or field evidence.

## 5. Non-compensatory decision rule

The validator emits one of:

- `PRESERVE`: no semantic invariant is violated and all required field dispositions are complete.
- `INVESTIGATE`: missing or unresolved context prevents safe interpretation, but no hard incompatibility is asserted.
- `REJECT`: a hard semantic violation or critical-field loss is present.

A high score on some fields cannot offset a critical loss in another. In particular, no aggregate confidence score can compensate for an invented result, collapsed identity, invalid time assignment, missing unit conversion receipt, or unauthorized source payload.

## 6. Baselines and comparison design

WQ-STRB includes five baseline families in the manifest:

1. **Syntax-only:** parser/schema success; does not inspect domain meaning.
2. **WaterML-WQ schema/Schematron:** official structural/profile checks for the relevant XML representation.
3. **Label-only mapping:** aligns fields by display label/name.
4. **Nearest-field mapping:** selects the closest apparent target field without requiring evidence of semantic equivalence.
5. **WQ-STRB semantic gate:** explicit typed identity, role, qualifier, units, time, provenance and rights invariants.

A fair comparison must run the exact same immutable source fixtures through each mapper. Report both valid-format output rate and semantic outcome. A mapper that emits valid output while silently corrupting meaning must not be counted as successful.

## 7. Metrics and target thresholds

These are qualification targets, not measured achievements:

| Metric | v0.1 target |
|---|---:|
| Exact field-ledger coverage | 100% |
| PRESERVE disposition accuracy | 100% |
| INVESTIGATE disposition accuracy | 100% |
| REJECT disposition accuracy | 100% |
| Reason-code set accuracy | 100% |
| Acceptance of lossy/prohibited critical fields | 0 |
| Non-detect-to-zero coercions | 0 |
| Discrete-sample-to-time-series promotions | 0 |
| Time-zone defaults without evidence | 0 |
| Concentration-to-load promotion without declared flow alignment and method | 0 |
| Unsupported determinand identity merges | 0 |
| Unit conversion without matching receipt/rule/value | 0 |
| Altered/dropped time-series sample values accepted | 0 |

v0.1 does not claim statistical superiority, operational throughput, or field accuracy. Once real source adapters are added, also report:

- semantic preservation rate by source/target pair and field;
- false-preserve rate (the safety-critical metric), false-reject rate, and investigation rate;
- round-trip drift over two or more format hops;
- conversion determinism and byte-level reproducibility of receipts;
- performance (records/s, memory, p50/p95 latency) at declared corpus sizes;
- coverage stratified by discrete sample, lab series, sensor series, non-detects, units, methods, matrices and rights classes.

## 8. Adversarial and metamorphic requirements

The frozen cases test explicit hazards. The next corpus revision should add generated mutations and invariants:

- Delete or downgrade any required semantic field: disposition cannot improve.
- Remove a required receipt: a transformed result cannot remain preserved.
- Change units without a valid dimensional conversion: reject.
- Reorder time-series samples without a declared order-independent semantic: reject or explicitly canonicalize under a rule.
- Change only a label while retaining a different concept URI: identities remain distinct.
- Duplicate a source payload with the same digest: deduplication may not collapse distinct specimens or observation events.
- Remove custody/calibration context: status cannot improve.
- Change timezone offset while preserving wall-clock text: compare instants and local context separately.

For v0.2, use property-based generation plus differential execution against at least two independent mapping implementations. Keep a frozen regression seed corpus.

## 9. Research direction: what would move beyond current practice

The defensible opportunity is **proof-carrying semantic exchange**, not another proprietary serialization:

1. **Typed observation graph.** Model observation, feature-of-interest, specimen/sampling feature, procedure, property, result, unit, time, agent, instrument, provenance and rights as separate typed objects.
2. **Transformation receipts.** Every lossy or value-changing transformation declares source/target identities, rule version, exact inputs/outputs, uncertainty propagation where relevant, software digest and authority for the transformation.
3. **Semantic invariants.** Define invariants that survive any supported encoding, including non-detect semantics, sample identity, determinand identity, time roles, unit dimensions and provenance.
4. **Non-compensatory claim ceiling.** Keep data exchange, measurement validity, rights, physical accounting and outcome inference as distinct gates. Interoperability cannot establish scientific validity.
5. **Differential conformance.** Test the same record through official validators, reference serializers, and the Sol-Atlas gate; compare semantics, not just status codes.
6. **Open real-data track.** After rights and licenses are reviewed, add public datasets from multiple jurisdictions/platforms (for example, the portals participating in the OGC WQ IE). Preserve source-specific provenance and never treat a public URL as blanket permission for arbitrary reuse.

## 10. Limitations and prohibited claims

- All v0.1 fixtures are synthetic.
- No actual DWS, Jukskei, utility, laboratory, sensor or regulatory record has been validated.
- The benchmark does not define a universal determinand vocabulary or decide analytical-method equivalence.
- It does not certify laboratory accreditation, calibration validity, currentness, representativeness, legal permission, ecological status, drinking-water compliance, pollutant load or intervention effect.
- It is not a replacement for WaterML, SensorThings, OMS, laboratory quality systems, hydrological models or regulatory review.
- A `PRESERVE` outcome is a result about the fixture transformation only, not an endorsement of the underlying measurement.

## 11. Reproduction

From the repository root:

```bash
python -m pip install jsonschema==4.26.0
python tools/water-quality-roundtrip/validate.py
python -m unittest discover -s tests -p 'test_water_quality_roundtrip.py' -v
```

The validator checks the Draft 2020-12 schema, frozen expected dispositions and reason-code sets, field-ledger completeness, and manifest/corpus count agreement. The test suite applies adversarial mutations to the frozen cases.

## 12. References

- OGC, *WaterML-WQ – an O&M and WaterML 2.0 profile for water quality data*, Best Practice 14-003 (2014): https://docs.ogc.org/bp/14-003/14-003.html
- OGC, *Observations, Measurements, and Samples* / ISO 19156:2023: https://www.ogc.org/standards/om/
- OGC, *SensorThings API 2.0*, Standard 23-019 (approved 2026-09-14; published 2026-11-04): https://docs.ogc.org/is/23-019/23-019.html
- OGC, *Water Quality Interoperability Experiment*: https://www.ogc.org/initiatives/waterqualityie/
- GEMS/Water, *OGC Water Quality Interoperability Experiment*: https://gemstat.org/projects/ogc-wqie/
- OGC, *Water Quality Interoperability Experiment Engineering Report*, 25-016: https://docs.ogc.org/per/25-016.pdf
