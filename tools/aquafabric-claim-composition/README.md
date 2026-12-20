# AquaFabric claim-ceiling composition reference

This is a cross-stage integration contract. It consumes pinned result semantics from HSACB, XSWC and AIOB; it does not rerun or replace those validators. The artifact-verification step binds the numeric PR, its advertised `refs/pull/<number>/head`, the frozen commit SHA and each exact Git blob. If an upstream PR head moves, the verifier fails and requires a deliberate manifest refresh.

## Run

```sh
python -m pip install jsonschema==4.26.0
python tools/aquafabric-claim-composition/verify_upstream_artifacts.py
python tools/aquafabric-claim-composition/validate.py
python -m unittest discover -s tests -p "test_aquafabric_claim_composition.py" -v
```

## Dispositions

- METHOD_TEST_ONLY: the synthetic method path is behaving as declared; no field claim is supported.
- ELIGIBLE_FOR_INDEPENDENT_REVIEW: prerequisites for the requested claim class are represented; the claim remains NOT_ESTABLISHED.
- INVESTIGATE: one or more required dimensions remain unknown or incomplete.
- BLOCKED: a known hard gate, prohibited scope, or category error prevents the requested claim.

The gate vector preserves source applicability, rights/purpose, measurement, physical accounting and outcome-identification status independently. It does not emit an aggregate score.

## Important boundary

An eligibility result is not a scientific finding, causal conclusion, statutory approval, engineering certification or field result. The positive controls are synthetic policy records only. Production claim approval remains with the relevant source owners, competent authorities, qualified professionals and independent reviewers.
