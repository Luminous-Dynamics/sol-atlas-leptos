# PVGIS v6 TMY temporal audit tool

Standard-library runtime auditor for PVGIS v6 Typical Meteorological Year JSON/CSV. The test suite uses the pinned JSON Schema validator in \`requirements-test.txt\`.

## Local tests

\`\`\`bash
python3 -m pip install -r tools/pvgis-v6-audit/requirements-test.txt
python3 -m unittest discover -s tools/pvgis-v6-audit -p 'test_*.py' -v
\`\`\`

## Audit the trimmed official documentation fixture

\`\`\`bash
python3 tools/pvgis-v6-audit/pvgis_tmy_audit.py \\
  --format json \\
  --response tools/pvgis-v6-audit/fixtures/official_openapi_tmy_example_trimmed.json \\
  --manifest tools/pvgis-v6-audit/fixtures/documentation_fixture_manifest.json \\
  --source SARAH-3 \\
  --output /tmp/pvgis-v6-audit.json
\`\`\`

The expected status is \`PASS_STRUCTURAL_TEMPORAL_AUDIT\`. This is not a South African sample or ground validation.

## Critical invariant

The auditor parses and records \`time_offset\` but never applies it. PVGIS v6 publishes source-hour labels and the irradiance shift separately. Do not join PV output to load/tariff/outage data until the exact offset direction, timezone, and interval convention have an explicit reviewed transformation policy.
