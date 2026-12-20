# Federated Hydrometric Evaluation Protocol v0.1

**Status:** schema and synthetic bundle for local-first benchmark reporting. No cryptographic verification or actual provider federation is implemented in v0.1.

## Design goal

Global hydrometric performance should not require every agency to export raw station records, exact station identities, coordinates or restricted laboratory data into a central repository. A provider should be able to run a frozen benchmark locally and publish a minimal receipt containing reproducible dataset and code fingerprints, broad coverage strata, holdout design, aggregate metrics, data-quality summaries and an explicit attestation state.

The receipt is not a substitute for the source data. It is a privacy-minimized statement about a local evaluation. The raw dataset remains under the provider's authority and applicable license/privacy rules.

## Receipt contents

Each receipt binds:
- immutable benchmark ID/release/commit and method ID/version/commit;
- dataset-manifest SHA-256 and provider-token SHA-256 (not the provider's real identity);
- broad continent and priority-region stratum;
- climate family, hydrologic regime and instrument family;
- station/basin/sample counts and record period;
- access class, including restricted-local and community-controlled;
- holdout design and evaluation sample/event counts;
- endpoint-specific median/p95 error, signed bias, nominal interval level, observed coverage and interval width;
- missingness, censoring, datum qualification and rating-lineage coverage;
- local data retention and explicit no-disclosure requirements for station IDs, precise coordinates and personal data.

Do not include exact station IDs, coordinates, personal data, protected community data or raw observations in the shared receipt. The provider token and dataset manifest fingerprints allow cross-release lineage without exposing the original provider identity or file contents.

## Global coverage gates

The bundle validator unions the coverage represented by unique dataset manifest fingerprints and requires:
- at least five continents;
- at least five climate families;
- at least eight hydrologic regimes;
- at least three measurement/instrument families;
- at least two priority-region strata, including Sub-Saharan Africa or MENA;
- leave-region-out evaluation on each receipt;
- one frozen benchmark release and method commit across all receipts;
- matching metric endpoints and unique dataset fingerprints.

These are minimum recruitment and evaluation gates, not proof that every basin or all communities are represented. A global claim also needs independent audit, reproducible execution, legal authority to use the data, and subgroup/worst-case reporting.

## Evidence and attestation boundary

v0.1 deliberately has **no trusted signature verification**. Attestation states are recorded for workflow planning but are not authenticated. The validator always returns:

- `coverage_thresholds_met`: whether the synthetic or federated receipt bundle satisfies the declared diversity and holdout requirements;
- `verified_global_performance_claim_eligible`: always false in v0.1;
- explicit blocking reasons, including unsigned/unverified evidence and the absence of cryptographic verification.

Even a receipt marked "independently audited" cannot be treated as verified until the audit artifact, signer identity, signing key, signature and canonical signed payload are actually validated by an independently reviewed verifier. A provider-submitted hash is a reproducibility clue, not an attestation.

## Metrics and comparability

Receipts must share frozen benchmark/method commits and the same endpoint set before being placed in one bundle. Report site- and region-level results locally where policy permits, but only send summary metrics. Do not collapse the result into one global mean: retain distributions, macro-average, worst-group result and coverage gaps. For a method comparison, require matched data rights, sample budgets, instruments, reference standards and holdout splits.

## How this improves the field

This makes global participation feasible for data custodians who cannot or should not centralize sensitive hydrometric observations. It also makes representativeness a testable condition rather than a vague label. The receipt design can later support a cryptographically verified, multi-provider benchmark while preserving local data sovereignty.

## Next requirements before a real global claim

1. Canonical payload serialization and deterministic signing.
2. Provider-held Ed25519 signing keys and a verified public-key registry.
3. Independently signed audit records for source lineage, license and local execution.
4. Reproducible container/OCI digest and benchmark commit pinning.
5. Duplicate-station / duplicate-dataset detection without disclosing raw IDs, potentially using provider-local keyed tokens.
6. Privacy review of aggregate metrics, especially small groups with re-identification risk.
7. Cross-provider calibration, instrument comparability and minimum data quality for each endpoint.

## Claim ceiling

The included bundle has eight synthetic receipts that pass the *coverage design* gate. It is not an empirical global station sample, is not signed, does not prove local data accuracy, and cannot establish global model superiority.

## Provider pseudonym and validator portability

The provider token is not a hash of an agency name, URL or short identifier. Such values can be dictionary-attacked. v0.1 requires a provider-generated random 256-bit token and publishes only its SHA-256 digest. Rotation and cross-release linkage remain provider-governed; do not use one globally stable public token if that would expose participation patterns. Dataset-manifest hashes must be computed over a canonical, privacy-reviewed manifest rather than the raw dataset or sensitive metadata.

The receipt bundle schema is self-contained: structural receipt validation is performed by the validator against the separate receipt schema. This avoids relying on network or implementation-specific relative-reference resolution. Bundle evidence class must match every receipt; synthetic and empirical receipts cannot be mixed in the same coverage calculation. Instrument families use a controlled vocabulary so that the coverage gate cannot be inflated by aliases or arbitrary strings.

## Important limits of the receipt

A hash proves byte identity only relative to a supplied payload; it does not prove that the underlying data were lawfully collected, complete, correctly calibrated, correctly located or honestly described. A provider token is a pseudonym, not proof of provider identity. An attestation status string is a declaration, not a verified signature. The v0.1 validator deliberately cannot mark any global performance claim eligible.

