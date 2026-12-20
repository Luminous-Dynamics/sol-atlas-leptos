# Sol-Atlas Dependence-Aware Coverage Audit v0.1

A standard-library Python reference diagnostic for ordered, block-level coverage outcomes. It keeps declared lineage separate from empirical time dependence, reports HAC and moving-block-bootstrap sensitivity, screens for large two-segment shifts, and emits integrity-bound receipts.

**It does not establish statistical independence, stationarity, exchangeability, calibrated coverage, physical truth, or safety integrity.**

## Run

\`\`\`bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 -m coverage_audit.run_campaign reports/dependence-coverage-campaign.json
\`\`\`

Python 3.11+; standard library only.

## Contents

- \`coverage_audit/coverage_audit.py\` — diagnostic methods and receipt builder.
- \`coverage_audit/verify_receipt.py\` — input/receipt digest binding checker only.
- \`coverage_audit/run_campaign.py\` — deterministic IID, Markov and change-point campaign.
- \`tests/\` — frozen regression, negative-control and optimized-bootstrap parity tests.
- \`schemas/\` — Draft 2020-12 receipt schema.
- \`fixtures/\` — valid synthetic receipt and ordered sequence.
- \`reports/\` — reference Monte Carlo output.
- \`research/\` — protocol, literature comparison and integration limits.

This work complements the existing #771 Earth Observability research, the evidence-dependency graph and block-level calibration. It does not implement another EVSI engine.
