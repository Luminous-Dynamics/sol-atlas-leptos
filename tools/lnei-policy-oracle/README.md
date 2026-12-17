# LNEI Policy Oracle v0.1

A standalone, dependency-free Rust evaluator over a **declared residential network profile**.

## What it does

- Checks declared device ownership and support-lifecycle evidence.
- Rejects default credentials and WAN-exposed administration.
- Checks required trust-zone declarations, segmentation and declared unauthorized cross-zone flows.
- Requires authenticated commissioning, local essential controls and manual egress.
- Preserves unknown/revoked radio approval, spectrum and exposure states.
- Requires opt-in consent when telemetry is enabled.
- Requires an authorization evidence state for shared/public network service modes.
- Blocks intentional far-field power transmission in occupied areas in this first deployment profile.
- Returns only `blocked`, `unknown` or `eligible_for_professional_review`.

## What it does not do

It does **not** scan a live router, inspect firewall rules, authenticate vendor evidence, verify a type-approval certificate, measure RF emissions/exposure, prove legal status, test emergency egress, detect actual network intrusion or certify a home as safe/secure/compliant. The declared booleans and evidence states are input assertions. A later source-specific adapter would need to authenticate exact evidence and inspect the relevant device/configuration; a physical lab test is required for RF, cybersecurity and building outcomes.

`eligible_for_professional_review` means only that the declared profile satisfies this finite policy contract. It does not mean secure, lawful, safe, approved or fit for occupancy.

## Run

From this directory:

```sh
cargo fmt --check
cargo test --locked
cargo clippy --locked --all-targets -- -D warnings
cargo run --locked
```

The CLI emits one JSON summary. The frozen corpus contains 20 synthetic cases. The expected output distribution in the frozen source is 12 blocked, 7 unknown, 1 eligible. The CLI and tests compute the result from the current corpus; do not treat the fixture distribution as field performance.

## Architecture

The oracle deliberately owns no network stack, controller, identity registry, energy ledger, spatial engine or authorization service. It checks declared facts and consumes owner-native evidence states. Device identity and signer authority must eventually come from Mycelix; actual installed hardware, firmware and service states must be bound to exact product/lifecycle receipts; spatial and building envelope constraints remain with Sol-Atlas/Symtropy and qualified professionals.
