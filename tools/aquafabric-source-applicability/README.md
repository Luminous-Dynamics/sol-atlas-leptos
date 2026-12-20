# AquaFabric source applicability reference

HSACB v0.1 is a metadata-only, task-relative applicability gate. It distinguishes nominal sampling cadence from the actual observation period covered by a product. It does not validate source payloads or estimate hydrological quantities.

## Run

\`\`\`sh
python -m pip install jsonschema==4.26.0
python tools/aquafabric-source-applicability/validate.py
python -m unittest discover -s tests -p "test_hydro_source_applicability.py" -v
\`\`\`

The evaluator checks the Draft 2020-12 schema, frozen source/task oracle cases and exact disposition/reason codes. The test suite adds adversarial and monotonicity checks.

## Contract

- \`SCREENING_CANDIDATE\`: metadata is not contradictory to the bounded screening task.
- \`INVESTIGATE\`: required metadata, version, licence, coverage or evidence state remains incomplete.
- \`REJECT\`: a known prohibited scope, region or support mismatch makes the task inadmissible.

Every result is capped at \`SOURCE_METADATA_SCREENING_ONLY\`. The Python implementation is a reference/benchmark harness consistent with adjacent repository schema tests; it is not a production Sol-Atlas runtime. Production implementation should be Rust-first after the contract has been reviewed and frozen.
