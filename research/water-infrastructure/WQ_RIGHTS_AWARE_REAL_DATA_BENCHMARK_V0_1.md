# WQ-RDDB: Rights-Aware Real-Data Differential Benchmark v0.1

**Issue:** #1061  
**Parent synthetic contract:** WQ-STRB #1060  
**Claim ceiling:** RIGHTS_AWARE_SNAPSHOT_CAPTURE_ONLY until semantic adapter evaluation is completed.

## Purpose

WQ-STRB v0.1 checks synthetic semantic transformations. This work defines the next step: real-data benchmark snapshots with machine-checkable provenance and permitted-use boundaries. It does not create a new water-quality standard or duplicate the source authority's rights decisions.

The OGC Water Quality Interoperability Experiment Engineering Report 25-016 explicitly recommends using and communicating the existing OGC baseline rather than creating another standard. Its cross-tool / cross-country tests demonstrate that interoperability is practical, while recording remaining sampling and domain-coverage gaps. WQ-RDDB adds a reproducible evidence and rights envelope around such tests.

## First source: GEMStat GFQA version 3

The GEMStat archive is the first candidate because the official GEMStat 2026 update describes the Zenodo Open dataset as CC BY 4.0 and reports more than 50 million measurements, 622 parameters, about 23,000 stations across 42 countries, with data through 2024. The current Zenodo version-specific record is v3 (DOI 10.5281/zenodo.18459694), which includes submissions from 2025.

The earlier v2 version-specific record (DOI 10.5281/zenodo.14230628) explicitly identifies itself as Open / CC BY 4.0. The v3 candidate remains **not ingested** until its own version metadata, exact file list, license, attribution, and checksums are independently captured. The concept DOI and version DOI must not be conflated.

GEMStat's broader database has three sharing classes: OPEN (CC BY 4.0 or equivalent), LIMITED (CC BY-NC 4.0 equivalent / non-commercial research request), and RESTRICTED (raw records not shared). Data providers retain ownership; a policy can apply per submitted batch. Therefore rights cannot safely be inferred from a portal-wide default or from another provider's records.

**Public CI rule:** only an exact artifact whose own rights evidence confirms OPEN / CC BY 4.0 (or an explicit equivalent permission covering the intended use) may enter a distributable public CI snapshot. LIMITED, RESTRICTED, UNKNOWN, and ambiguous artifacts are excluded from fixtures, logs, generated artifacts and derived test data. A separate non-commercial workflow would require explicit scope controls and is outside v0.1.

## Second candidate: WQP / WQX 3.0 and USGS Samples API

Treat each service/profile as a separate adapter and snapshot lineage. The current WQP beta guide describes WQX 3.0 endpoints for Station and Result search. The official FAQ states that the legacy WQX 2.2 profile omits new/updated USGS discrete records after 2024-03-11; current records are available through the USGS Samples API or WQP beta. The WQP beta documents independent refresh cadences (NWIS daily, WQX weekly).

The source query, source profile, provider/organization, extraction time, response receipt, artifact digest and rights context must be pinned. API access alone does not imply commercial reuse permission. Legacy and beta profiles must not be silently merged as one observation snapshot.

## Snapshot contract

Each captured artifact must record:

- unique snapshot ID, provider and source system;
- canonical landing page, exact artifact URL, DOI/version and filename;
- retrieval timestamp, complete query/export parameters, record count and media type; when a source supplies a query receipt, preserve its request ID, URI, timestamp, total count and per-provider counts, then reconcile them with the snapshot count;
- SHA-256 and byte length of the exact raw bytes, computed from the local file by the capture utility; the operator cannot supply/override the digest. Do not substitute a mutable URL for a digest;
- source schema/profile and version;
- rights classification and scope (artifact, batch, record, provider, unknown);
- direct rights-evidence URI and attribution text;
- intended use and public-CI eligibility derived by the validator, not user-provided boolean.

Raw artifact bytes are kept outside public CI until eligibility is established. The public manifest contains digests and reproducibility metadata; it need not redistribute the raw source file. Any transformations create new derived artifacts with their own digests and inherited source/rights lineage.

## Fail-closed policy

A snapshot is eligible for this public-CI track only when all of the following hold:

1. exact artifact/version and SHA-256 are present;
2. rights classification is OPEN_CC_BY_4_0;
3. rights scope covers the exact artifact or its containing batch;
4. direct evidence URI and non-empty attribution are present;
5. intended uses include public_ci and commercial_research (or an explicit rights review signs a scoped exception).

Any other classification is excluded. A missing rights field is not the same as an open licence. An unknown or narrower rights state cannot be upgraded by downstream metadata, a successful parser, or a public download URL.

## Differential evaluation

For each eligible source slice, compare:
- source-native interpretation and metadata;
- official OGC / source profile validators where applicable;
- independent reference mapping or serializers;
- WQ-STRB semantic invariants and field-disposition ledger.

Report semantic preservation, false-PRESERVE, false-REJECT and INVESTIGATE independently. Do not collapse them into one accuracy score. A syntactically valid result with a false scientific equivalence is a failure. Evaluate held-out provider/source pairs to measure generalization beyond a single source.

## Required metamorphic invariants

- Removing or downgrading rights evidence cannot increase eligible uses.
- Replacing exact version/digest/query metadata with a mutable reference cannot preserve snapshot eligibility.
- Same bytes + same parser digest + same configuration produce the same canonical semantic digest.
- Source record IDs and specimen identities remain distinct from station IDs.
- Non-detect qualifiers, detection/quantification limits, units, method, fraction, matrix and time roles remain preserved or explicitly unresolved.
- A changed determinand URI cannot be merged because labels look similar.
- A timezone, datum, CRS, or missingness default requires an explicit versioned rule and receipt.
- Every transformation and derived file retains a verifiable source lineage.

## Targets (not measured results)

- 0 out-of-scope/licence-uncertain raw or derived records in public CI.
- 100% public snapshot coverage for artifact hash, version, retrieval/query parameters, rights evidence and attribution.
- 0 false-PRESERVE on frozen critical semantic mutations.
- 100% deterministic canonical digest repeatability for pinned bytes and pinned adapter versions.
- 0 false equivalence merges for known non-equivalent controlled URI pairs.
- Report false-REJECT and INVESTIGATE rates separately.
- Report ingestion throughput, memory, p50/p95 latency, and incremental recompute separately from semantic safety at 10^3, 10^5 and 10^6+ records.

## Scope boundary / next phases

- v0.1 captures one bounded, explicitly open GFQA v3 slice only after exact rights evidence and artifact metadata are frozen.
- WQP WQX 3.0 beta and USGS Samples API are phase 2 adapters with their own source-specific permission checks.
- No LIMITED or RESTRICTED raw records in public CI.
- No licence adjudication, laboratory certification, calibration, water-quality compliance, representativeness, pollution load, ecological status or intervention-effect inference is performed here.

## References

- OGC Water Quality Interoperability Experiment Engineering Report 25-016: https://docs.ogc.org/per/25-016/25-016.pdf
- GEMStat 2026 GFQA update: https://gemstat.org/update-gfqa/
- Current GFQA version 3 record: https://zenodo.org/records/18459694
- GFQA v2 record (Open / CC BY 4.0 details): https://zenodo.org/records/14230628
- GEMStat data policy / per-submission sharing classes: https://gemstat.org/data-gemstat/data-submission/
- WQP beta web services guide: https://waterqualitydata.us/beta/webservices_documentation/
- WQP FAQ: https://waterqualitydata.epa.gov/faqs/
- USGS dataRetrieval status: https://water.code-pages.usgs.gov/dataRetrieval/articles/Status.html
- USGS WQP modernization: https://waterdata.usgs.gov/blog/wqp-modernization/
