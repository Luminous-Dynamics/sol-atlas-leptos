# AquaFabric Interoperable Evidence Crate Profile v0.1

**Issue:** #1070  
**Status:** synthetic profile / mapping contract  
**Claim ceiling:** SYNTHETIC_ONLY

## Purpose

This profile makes AquaFabric/Sol-Atlas evidence bundles portable without inventing a new universal provenance, rights, observation, or software-attestation standard. It composes existing vocabularies and adds only the domain-specific claim-ceiling and receipt-binding terms needed by the water-evidence workflow.

## Standards ownership

- **RO-Crate 1.3.0** packages the research object, files, datasets, software and metadata descriptor. The root Dataset and `ro-crate-metadata.json` establish the crate envelope.
- **PROV-O** describes source entities, transformation activities, generated entities and responsible agents. Use `prov:used`, `prov:wasGeneratedBy`, `prov:wasDerivedFrom`, `prov:wasAssociatedWith`, `prov:wasAttributedTo` as appropriate.
- **ODRL 2.2** expresses permissions, prohibitions, duties and constraints on exact assets. A public URL is not itself a permission; the policy must identify target asset, assigner, assignee, action and purpose/time/scope constraints where relevant.
- **SLSA 1.2 / in-toto** describe build provenance for validators, adapters, capsule runners and software artifacts. Distinguish a build attestation from a provider's runtime claim and from cryptographic verification.
- **OGC OMS / SensorThings / WaterML** own observation, sampling, result and feature semantics.
- **I-ADOPT** owns observable-property component decomposition and mapping relations.
- **Sol-Atlas extension** adds source snapshot linkage, receipt dependency IDs, non-compensatory gate vectors, modality/support and maximum claim ceiling. It does not redefine the standards above.

## JSON-LD profile

The profile uses the RO-Crate 1.3 JSON-LD context plus explicit PROV-O, ODRL, SOSA and Sol-Atlas prefix mappings. SLSA's provenance predicate URI is recorded as an attestation predicate identifier, not incorrectly treated as a general RDF namespace. Plain JSON projections may be used in constrained clients, but the JSON-LD graph is the semantic exchange form.

Every receipt must be a `prov:Entity` or be linked to one. Every transformation is a `prov:Activity` that uses input entities, is associated with an agent/software agent, and generates output entities. Rights policy targets the exact source artifact or batch; its purpose is constrained independently of the observation claim.

Software build provenance uses SLSA's attestation predicate reference and exact binary/source/lockfile digests. A URL to the SLSA standard is only a reference: it does not establish that a particular binary has verified provenance.

## Canonical digest rules

Do not insert a document's own digest into the bytes being hashed without a defined envelope scheme. v0.1 separates:
1. canonical payload bytes (the content being committed);
2. payload SHA-256;
3. receipt envelope containing payload SHA-256, receipt ID, schema/profile version, issuer and parent receipt IDs.

JSON-LD semantic equivalence is not byte equivalence. A payload digest is computed over a versioned canonical JSON or RDF dataset representation and records the canonicalization algorithm/version. v0.1 fixture hashes are synthetic placeholders; no cryptographic attestation is asserted.

## Sol-Atlas profile extension

Extension terms include:
- `sol:sourceSnapshot` — exact snapshot entity;
- `sol:rightsPolicy` — ODRL policy entity;
- `sol:sampleLineage` — validated sample graph entity;
- `sol:observableProperty` — reviewed property mapping receipt;
- `sol:measurement` — qualified measurement receipt;
- `sol:claimCeiling` — maximum supported evidence class;
- `sol:claimStatus` — never upgraded beyond NOT_ESTABLISHED by bundle composition alone;
- `sol:gateVector` — separate non-compensatory gate statuses.

Use versioned profile URIs. Do not reuse local property names for standard terms when an existing PROV-O / ODRL / SOSA term applies.

## Conformance requirements

- RO-Crate root Dataset and metadata descriptor exist and describe the same crate.
- All referenced files/entities resolve or are explicitly declared external URI resources.
- Receipt IDs are unique; parent receipt IDs form a closed, acyclic dependency graph.
- PROV-O activities have valid used/generated entity references and associated responsible agents where required.
- ODRL policy targets the exact source artifact/batch and expresses action/purpose constraints. Missing, expired or unknown policy remains unknown/prohibited, never inferred permissive.
- SLSA provenance is attached to software artifacts and is not confused with scientific data provenance or runtime execution.
- OMS/SOSA observation links to sample/feature and observed property; unit, procedure, result time and sample support remain distinct.
- Sol-Atlas claim ceiling is non-compensatory and cannot be upgraded by serialization or successful parsing.

## Limits

PROV-O is a provenance model, not proof that provenance assertions are true. ODRL is a machine-readable rights/policy expression, not legal adjudication of the assigner's authority. RO-Crate packages research objects but does not certify their science. SLSA provides software supply-chain provenance, not runtime truth. A provider-signed statement is still a provider assertion.

## Fixture

The included JSON-LD graph is synthetic. It demonstrates the mapping only, and deliberately labels the SLSA attestation as a reference-only unverified record. The source fixture is marked synthetic and the claim ceiling remains SYNTHETIC_ONLY / NOT_ESTABLISHED.

## References

- RO-Crate 1.3.0 (published 2026-06-22): https://w3id.org/ro/crate/1.3
- W3C PROV-O: https://www.w3.org/TR/prov-o/
- W3C ODRL Information Model 2.2: https://www.w3.org/TR/odrl-model/
- SLSA Specification 1.2: https://slsa.dev/spec/v1.2/
- SLSA Build Provenance 1.2: https://slsa.dev/spec/v1.2/build-provenance
- OGC OMS / ISO 19156: https://www.ogc.org/standards/om/
- OGC SensorThings API 2.0: https://docs.ogc.org/is/23-019/23-019.html
- I-ADOPT: https://i-adopt.github.io/overview.html