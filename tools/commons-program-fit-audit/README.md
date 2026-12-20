# Commons Program Fit Audit

A small, standalone, design-time evaluator for the synthetic Commons Program Fit benchmark.

## Scope

This tool checks whether a proposed activity-to-room programme fits declared room capabilities, current scoped capacity/access/egress evidence, pairwise co-use/time-share dispositions, and explicit transitions (setup, teardown, cleaning, inspection, operator and storage).

It is **not**:
- a room booking, calendar or resident-allocation system;
- a routing or service-window engine;
- a building/fire/acoustic/occupancy/accessibility certifier;
- a substitute for competent professionals or statutory approvals;
- proof of actual usage or delivered service.

## Run

From the repository root:

```bash
python3 -m unittest discover -s tools/commons-program-fit-audit/tests -v
python3 tools/commons-program-fit-audit/verify_programs.py
```

To emit a receipt:

```bash
python3 tools/commons-program-fit-audit/verify_programs.py \
  --receipt commons-program-fit-receipt.json
```

The receipt binds the fixture, schema and verifier SHA-256 digests and uses `COMMONS_SOURCE_SHA` (the PR head SHA on pull requests, or the pushed SHA on branch pushes); outside Actions, the source revision is reported as `UNBOUND`.

## Semantics

Disposition precedence:
1. `INVALID` — malformed identities/intervals/assignment structure.
2. `BLOCK` — a known physical, capacity, access/egress, compatibility, transition, storage or operator constraint fails.
3. `UNKNOWN` — required owner evidence is missing, stale, revoked, contradictory or wrong-scope.
4. `ACCEPT` — the declared design-time programme satisfies the bounded checks.

The report retains all applicable reason codes. A suite comparison requires all four arms and exact equality of activity basket and scope; otherwise it is `NOT_COMPARABLE`.

A passing synthetic fixture establishes only that this reference evaluator conforms to the committed golden cases. Physical, legal, operating and resident-use claims require the evidence ladder in the benchmark document.
