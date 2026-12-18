# UNDERLAND-CIVIC-PORTFOLIO-001 — Research slice v0.1

**Owner:** Sol-Atlas  
**Tracking issue:** https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1046  
**Status:** research / contract-first; synthetic fixtures only

This programme compares five equivalent urban-service alternatives and asks where selective subsurface development creates public value after geological, ecological, legal, social, safety and lifecycle constraints are accounted for.

## Start here

1. Programme charter: UNDERLAND_CIVIC_PORTFOLIO_001.md
2. Benchmark protocol: UNDERLAND_Q_BENCHMARK_V0_1.md
3. Ownership and reuse boundaries: OWNER_CROSSWALK_V0_1.md
4. South African data and coordination context: SOUTH_AFRICA_CONTEXT_AND_DATA.md
5. Strict option/bundle schema: schemas/underland-option-v0.1.schema.json
6. Five-option fixture: fixtures/underland-five-option-synthetic-v0.1.json
7. Adversarial case manifest: fixtures/underland-adversarial-cases-v0.1.json
8. Local semantic checker: tools/validate_underland_fixture.py
9. Tests: tests/test_underland_contract.py

## Five alternatives

- O0 — adaptive reuse / surface-first / no new underground space.
- O1 — shallow earth-sheltered buildings around open courts.
- O2 — hybrid garden-threshold civic cluster.
- O3 — limited underground public/service connections where justified.
- O4 — deep underground civic or technical facilities, retained as a high-burden comparator.

Every fixture is synthetic and non-geographic. All real-site gate states are UNKNOWN, no parcel or geometry is identified, no performance metric is fabricated, and every option remains HOLD.

## Local validation

Run:

    python3 tools/validate_underland_fixture.py
    python3 -m unittest discover -s tests -v

The semantic checker uses the Python standard library. The JSON Schema is Draft 2020-12 and should additionally be checked with an independently pinned JSON Schema validator in CI before this slice is treated as repository-qualified.

## Claim ceiling

This slice is contract/schema/fixture research. It is not a parcel assessment, geotechnical finding, legal opinion, community-consent record, life-safety case, environmental approval, cost estimate, SOTA result, buildability decision or construction authority.
