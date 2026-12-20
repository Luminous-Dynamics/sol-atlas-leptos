# Water Quality Sample Identity and Lineage Benchmark v0.1

**Issue:** #1063  
**Claim ceiling:** SYNTHETIC_SAMPLE_LINEAGE_ONLY

## Purpose and research basis

The OGC Water Quality Interoperability Experiment Engineering Report 25-016 says additional testing is needed for the Sampling part. Ex-situ results depend on collection procedure, location/depth, collection/analysis time and timezone, sample handling, filtration/preservation, analytical method, chemical species and fraction. This work complements the OMS sampling/observation model; it does not create another exchange standard.

## Paradigm shift

Represent water-quality results as the end of a typed, provider-namespaced event graph rather than one flat row with a sample ID. Distinguish monitoring stations, sampled features, sampling features, samples, composites, aliquots, laboratory accessions, observations/results and sensor streams.

A provider-local identifier is unique only within its namespace and entity class. Splitting, compositing, filtering and preparation create explicit lineage edges. Transfer/receipt events preserve physical identity while changing custody. Analytical procedures and reported results have their own identities, so one sample can support multiple analyses without collapsing them.

## Event vocabulary

COLLECTED, COMPOSITED, SPLIT, FILTERED, PRESERVED, TRANSFERRED, RECEIVED, PREPARED, ANALYZED and REPORTED.

Each event carries source and target entity IDs, event time, timezone evidence, optional procedure URI and actor context. Timestamp roles are not inferred. Assumed timezone is a hard reject; missing timezone evidence is INVESTIGATE.

## Frozen synthetic corpus

Fourteen cases:
- PRESERVE 7: split aliquots, composite parents, filtered aliquot, lab accession distinction, provider-local ID namespace, multiple analyses per specimen, transfer and lab receipt retaining specimen identity.
- INVESTIGATE 2: required custody events missing; timezone evidence missing.
- REJECT 5: duplicate provider-scoped identifier, result linked to station, cyclic/malformed split, assumed timezone, event chronology inversion.

The fixture is synthetic; identifiers, methods and procedures are illustrative only. It does not represent DWS, WQP or actual laboratory/sample records.

## Deterministic checks

- Entity identifier uniqueness and (entity type, provider namespace, external ID) collision.
- Event endpoint existence and event-type cardinality/type constraints.
- Split/composite lineage, cycle detection and chronology.
- Timestamp timezone evidence and required custody-event coverage.
- Result-to-sample reachability through the event graph.
- Results cannot be linked to stations, sampled features, laboratory accessions or sensor streams as physical samples.

## Targets (targets, not measured results)

- 0 false sample/specimen identity merges.
- 100% parent-child lineage preservation on split, composite and aliquot controls.
- 0 orphan or wrong-entity result links accepted.
- 0 cyclic lineages accepted.
- 0 invented time zones accepted.
- 100% event and lineage provenance completeness where declared.
- Report false-REJECT and INVESTIGATE rates separately.
- Measure graph-validation time and memory at 10^3, 10^5 and 10^6 events.

## Ownership boundaries

#983 owns the exchange and OMS integration; #1060 owns semantic round-trip preservation; #1061 owns rights-aware snapshot capture; #1062 owns observable-property vocabulary alignment; #1063 owns sample identity, event lineage and custody-chain completeness.

This benchmark does not certify legal chain of custody, representativeness, laboratory accreditation, calibration, regulatory compliance, pollutant loads or intervention effects.

## References

- OGC Water Quality Interoperability Experiment Engineering Report 25-016: https://docs.ogc.org/per/25-016/25-016.pdf
- OGC OMS / ISO 19156: https://www.ogc.org/standards/om/
- WQ IE sampling model examples: https://wmo.int/sites/default/files/2024-02/Water%20Quality%20Interoperability%20experiment.pdf
- WQP WQX 3.0 Web Services Guide: https://waterqualitydata.us/beta/webservices_documentation/
