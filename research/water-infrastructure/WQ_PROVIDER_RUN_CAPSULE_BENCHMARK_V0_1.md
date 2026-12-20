# Provider-Run Water-Quality Benchmark Capsule Contract v0.1

**Issue:** #1066  
**Claim ceiling:** SYNTHETIC_CAPSULE_POLICY_ONLY

## Motivation

#1061 excludes rights-uncertain and non-public raw records from distributable CI. Providers may nevertheless authorize a bounded local evaluation. Move the reproducible evaluator to the data, not the data to our infrastructure.

## Paradigm

**Data-local evaluation with bounded evidence export.** Source bytes remain under provider custody. A reviewed evaluator runs against an opaque provider-local snapshot under an explicit, time-bounded purpose and rights receipt. Only provider-approved report classes may leave the environment.

A successful v0.1 receipt means the declared policy and execution envelope passed structural and consistency checks. It does not prove that the provider data are correct, that the provider is honest, or that the sandbox resisted every attack.

## Capsule bindings

The authority receipt is scoped to the exact opaque provider-local snapshot ID and is purpose-specific. LIMITED rights only authorize non-commercial research in this policy profile. The manifest binds benchmark fixture/oracle digests; evaluator source, built artifact and lockfile digests; toolchain/build provenance; provider namespace and opaque local snapshot ID; provider-local HMAC commitment (salt stays provider-side); policy issuer, purpose, permitted operations/exports, validity and signature envelope; sandbox runtime, network/mount restrictions and quotas; output classes, suppression threshold, digest and receipt.

## Export rules

Row-level records, raw identifiers and free text are non-exportable. Output classes must be explicitly permitted by the policy receipt. Network is disabled by default with an empty endpoint allowlist. Inputs are read-only and host filesystem access is denied.

Every output cell below the declared threshold must be suppressed and have a null aggregate value. The fixture uses a minimum threshold of 10 as a contract default; policy can require more. This is not a universal privacy guarantee: rare categories, differencing, repeated queries and high-dimensional aggregates can leak information even when each cell meets the threshold.

Providers may authorize LIMITED or RESTRICTED local inputs for a specific purpose only when the authority receipt explicitly allows that execution and output. No permission is inferred by this validator.

## Trust model and limits

The v0.1 validator checks the signature-envelope structure, exact snapshot-scope binding and signature length, and binds receipt IDs/digests; it does **not** cryptographically verify Ed25519 signatures or provide a hardened sandbox. Those require a canonical signed payload, trusted-key registry, verified signature implementation and hardened runner in a later milestone.

Threats include malicious evaluators, provider-side tampering, covert output channels, timing/storage side channels, aggregate inference and false provider attestations. Mitigations include source review, reproducible builds, no-network execution, read-only mounts, quotas, output allowlists, suppression, query budgets, dual-run/independent audit and provider-side review. Hardware-backed attestation, TEEs and zero-knowledge proofs are optional future research, not v0.1 guarantees.

## Synthetic fixture and targets

The fixture models one provider-local LIMITED / non-commercial research run, exporting aggregate metrics, disposition counts and software provenance. A rare cell of 3 records is suppressed.

Targets (not results): 0 raw rows/IDs/free text exported; 0 export under missing, expired, revoked or mismatched policy; 100% digest/receipt binding; 0 unapproved network egress; 100% suppression below threshold; deterministic output digest for fixed deterministic inputs/runtime; and 0 output fields outside explicit allowlists.

## Phases

1. v0.1 schema, policy/export contract and synthetic adversarial validator.
2. v0.2 canonical payload signing and Ed25519 verification with pinned trusted keys.
3. v0.3 Rust-first sandbox runner with Nix reproducible build, network/mount/resource enforcement and provider-local execution.
4. v0.4 red-team output-channel and repeated-query leakage suite.

Mycelix remains the authority/purpose/rights owner. Sol-Atlas validates evidence envelopes and claim ceilings; it cannot grant rights or make legal determinations.

## References

- OGC Water Quality Interoperability Experiment Engineering Report 25-016: https://docs.ogc.org/per/25-016/25-016.pdf
- GEMStat per-submission OPEN/LIMITED/RESTRICTED policy: https://gemstat.org/data-gemstat/data-submission/
- Nix build model: https://nix.dev/manual/nix/2.34/store/building
- SLSA provenance: https://slsa.dev/spec/v1.1/provenance