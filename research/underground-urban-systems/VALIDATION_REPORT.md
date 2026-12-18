# UNDERLAND-CIVIC-PORTFOLIO-001 — Validation report v0.1

## Scope

This report covers only the research/contract slice in this directory. No parcel, site, public infrastructure geometry, construction design or professional engineering assessment is included.

## Local validation performed

- Semantic fixture checker: PASS.
- Python unit tests: 17/17 PASS.
- JSON Schema Draft 2020-12 meta-schema check on the local working copy: PASS (jsonschema 4.26.0).
- Draft 2020-12 validation of the local five-option synthetic fixture against the local schema copy: PASS.
- All tests are deterministic and use synthetic data only.

The Python unit suite includes fail-closed mutation tests for attempted promotion with UNKNOWN gates, verified-pass injection into the synthetic fixture, duplicate/missing gates, parcel reference injection, programme mismatch, fabricated metrics, duplicate adversarial case IDs and malformed requirement digests.

## Exact GitHub branch structural checks

The schema, fixture and adversarial case JSON files were fetched from the draft branch and parsed. Eleven structural/semantic invariants passed:
1. Draft 2020-12 schema header is present.
2. Exactly five alternatives O0–O4.
3. Bundle and each option are marked synthetic.
4. All five options share the identical programme binding.
5. No parcel, geometry or geographic scope is identified.
6. Each option has all ten mandatory gate IDs exactly once.
7. Every gate disposition is UNKNOWN.
8. All performance metric arrays are empty.
9. All five decisions remain HOLD with the fixed claim ceiling.
10. Twelve unique adversarial cases are present.
11. Pull request is an open draft targeting main.

## GitHub Actions status

No GitHub Actions workflow run or commit status was returned for the new draft PR head at the time of this report. No CI pass is claimed. The tests above were executed locally, not by GitHub Actions.

## Evidence / claim ceiling

This is E1 software-contract evidence only. It does not establish:
- a real site or property identity;
- title, land availability, tenure or consent;
- geological, dolomite, mine-working or groundwater conditions;
- ecological, heritage, flood or contamination status;
- fire/life-safety, ventilation, radon or accessibility qualification;
- cost, carbon, excavation quantity or operational performance;
- regulatory permission, professional approval or construction authority;
- any superiority over industry or SOTA.

## Reproduction

From this directory:

    python3 tools/validate_underland_fixture.py
    python3 -m unittest discover -s tests -v

The schema should also be validated using a pinned Draft 2020-12 JSON Schema implementation in a repository CI follow-up before this contract is treated as CI-qualified.
