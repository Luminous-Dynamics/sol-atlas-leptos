# SA Solar v0.1 — local validation receipt

**Run date:** 2026-12-16  
**Environment:** Python 3.13.5, Linux; standard-library runtime; jsonschema 4.26.0 for schema qualification.

## Results

- Python unit tests: **36 passed / 0 failed**.
- Python bytecode compilation: passed.
- JSON manifest against Draft 2020-12 schema: passed.
- Schema self-check (\`Draft202012Validator.check_schema\`): passed.
- API-capture negative controls: null raw-response digest rejected.
- Documentation-fixture negative control: attempted acquisition claim rejected.
- PVGIS OpenAPI documentation fixture CLI: \`PASS_STRUCTURAL_TEMPORAL_AUDIT\`.
- Response-byte digest: \`1a529d1deea66b3e76e621db8bcd57c9c990058535c824e86352fd4f53375c98\`.
- Capture-manifest digest: \`65118ea7954c84a7fa9ff02a16231623b81051eb80ae5c9aa799cbfe1c698339\`.

## What passed means

Only the parser's structural and temporal rules passed against the trimmed official OpenAPI documentation example, plus synthetic hostile-input tests. The fixture is not an acquired response, not an Upington/Johannesburg dataset and not an observation. The time offset was parsed and preserved but not applied.

## Not performed

- No live PVGIS API request succeeded in the local container: DNS resolution to the JRC PVGIS host failed. The live OpenAPI document was inspected through web research, not archived as raw bytes.
- No South African SAWS/CSIR radiometric series were acquired.
- No Global Solar Atlas raster was acquired.
- No PVGIS vs SAM/pvlib differential run was performed.
- No local measurement accuracy, annual-energy, bankability, site-suitability or grid-deliverability claim is supported.
- GitHub Actions has not yet been inspected for this PR; queued/skipped is not a pass.

## Follow-up hardening run — 2026-12-16

- Python unit tests: **44 passed / 0 failed**.
- Exact response-byte digest matching: wrong digest rejected; matching digest admitted under the API-capture test fixture.
- Retrieval timestamp: timezone-naive value rejected.
- Documentation fixture: runtime rejects any attempt to claim a raw acquisition or response digest.
- CSV: required named GHI field, numeric/finite values, row shape and basic physical range controls tested.
- Local `compileall`: passed.
- Draft 2020-12 schema self-check and fixture validation: passed.
- The fixture remains a trimmed official PVGIS OpenAPI example, not an acquired South African API response or a ground observation.
