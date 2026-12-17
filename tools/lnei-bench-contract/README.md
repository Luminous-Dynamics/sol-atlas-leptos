# LNEI Benchmark Contract

A Rust-first, strict, fail-closed checker for declared LNEI residential-network comparison manifests.

## Scope

The tool checks:
- exact B0/B1/B2/B3 comparator identity and roles;
- B1/B2/B3 matched AP count, placement, channel plan and wired backhaul;
- exact hardware/SKU/firmware/antenna identification;
- declared radio approval and product-support evidence states;
- scenario and run-matrix completeness;
- calibration and raw-measurement references;
- complete declared-zone measurements and valid numeric ranges;
- whole-network energy boundaries (gateway, switching, APs and backhaul);
- security negative-control evidence and unauthorized-flow outcomes;
- higher evidence-tier prerequisites for field and independent-replication records;
- strict typed JSON with unknown-field and duplicate-struct-field rejection.

B0 is deliberately labelled an **as-deployed baseline**. It may have a different AP count or backhaul. B1/B2/B3 are the matched candidates; their AP count, placement, channel plan and wired-backhaul condition must agree. Reports must not describe B0 as a matched hardware comparison.

## Usage

```sh
cargo run --locked --manifest-path tools/lnei-bench-contract/Cargo.toml --   tools/lnei-bench-contract/fixtures/design_only_valid.json
```

Exit codes: 0 = eligible for professional review or unknown; 1 = blocked; 64 = usage; 66 = file read error. Unknown is a valid evidence disposition, not a pass.

## Evidence rules

- Design phase contains no measurement runs.
- Lab phase runs use E3 and require calibration, raw-capture and measurement-record digests.
- Field phase runs use E4 and require site and resident-consent evidence references.
- Replication phase runs use E5 and require independent reviewer and review-record references.
- Every declared scenario must have a completed run for each comparator before a measurement campaign is eligible for review.
- Scenario S09/security_negative_controls requires a test-corpus digest, packet-capture digest and positive attempted-flow count. Any observed unauthorized success blocks the campaign.
- Every measured run must cover every declared zone and report per-zone goodput, latency, jitter, loss and tested/passing point counts.
- The network-energy boundary explicitly includes gateway, switching, access points and backhaul. Integrated devices can declare more than one role.

## Non-claims

The tool validates caller-declared records. It does not authenticate supplier documents, calibrate instruments, execute iperf/TR-398 tests, inspect packet captures, test live firewall rules, scan RF, determine ICASA legality, certify safety, calculate statistical significance or prove superiority. A successful result means only **eligible for professional review**. Synthetic fixtures are E1 software tests, not field performance.

The TR-398i4 declaration records the intended method and source custody; it does not grant access to the copyrighted specification or create a conformance certificate. Full conformance claims require the authorized test method and appropriate testing/reporting.
