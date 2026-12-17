# SA-WIL-INTEROP-001 — Mycelix Craft WIL capacity projection v0.1

**Owner:** Sol Atlas (aggregate planning and decision support).  
**Authoritative source:** Mycelix Craft [CRAFT-WIL-OFFER-001 #7032](https://github.com/Luminous-Dynamics/mycelix/issues/7032), under [CRAFT-INTEGRATION-001 #6674](https://github.com/Luminous-Dynamics/mycelix/issues/6674).  
**Status:** proposed read-only interchange contract; synthetic fixture only.

## 1. Architecture decision

The employer WIL offer is **not owned by Sol Atlas**. A source audit found that Mycelix Craft already contains job-postings, apprenticeship-stake, employer-dashboard, application and work-history surfaces. Its own integration issue identifies the need to separate employer-authored offers from apprentice-accepted agreements and records the current self-as-employer/self-as-apprentice defect.

Therefore:
- **Craft owns** employer organization identity/authority references, offer revisions, capacity commitments, individual placement agreements, mentor appointments, consent, revocation, corrections, disputes and placement lifecycle events.
- **Sol Atlas owns** aggregate training-stage demand, scope/geography/time comparability, capacity analysis, bottleneck diagnosis, scenario planning and portfolio decisions.
- **Identity, Praxis, Finance and external authorities** retain their respective identity/credential, learner-progress, payment and qualification authority.
- **Craft #6694** owns candidate-to-opportunity discovery and advisory person-level matching.
- **Sol Atlas #214** remains the only shared-resource/portfolio allocator.

This contract defines only a **read-only aggregate projection** from Craft into Sol Atlas. It is not a new offer registry, job board, application system, learner record, matcher, scheduler, allocator or credential authority.

## 2. Why the separation matters

A vacancy string, expression of interest, WIL offer, qualified offer, employer commitment, reserved slot, accepted learner agreement, placement start, completed WIL, qualification and paid job are different facts.

The projection preserves those differences. It must not turn:
- an open Craft JobPosting into a WIL offer;
- an employer expression of interest into committed slots;
- a signed statement into proof that a site is safe, funded or available;
- a committed slot into a start;
- completed WIL into a qualification;
- a qualification into paid employment;
- a local/cache state into a current source-owner statement.

A snapshot is a time-bounded view of source revisions, not an independent assertion that the source remains current forever.

## 3. Projection envelope

Each snapshot binds:
- projection schema and source contract versions;
- source system identity (`mycelix-craft`), exact source revision, snapshot ID, as-of time and event/source digest;
- completeness / partiality / conflict status and explicit coverage bounds;
- aggregate rows, each grouped by task scope, qualification route, taxonomy mapping, region, period, duration and hours basis;
- separate counts for declared slots, qualified offers, committed capacity, reserved slots, started placements, completed WIL, assessment outcomes, competent-authority qualification outcomes and paid-work starts;
- supervision/equipment ceilings and shared-resource references;
- authority/currentness/scope evidence status and the source lineage/revision digests supporting the row;
- an explicit claim ceiling and no-authorization statement.

### Data minimization

The projection contains no learner name, national ID, learner record ID, profile, credential contents, candidate score, application state, personal work history or one-to-one placement record. Source offer references are opaque digests. Sol Atlas cannot join the projection back to a learner without a separate, authorized process owned by the legitimate data steward.

Geographic precision is policy-bounded. Use the coarsest geography sufficient for planning; do not publish sensitive worksite details or a named list of supervisors/learners.

## 4. Capacity semantics

Capacity counts are not interchangeable:

- `declared_slots`: employer's stated maximum, not yet qualified.
- `qualified_offer_slots`: capacity whose scope, issuer, validity, supervision, equipment, safety and support prerequisites have passed the declared policy.
- `committed_slots`: explicitly authorized employer commitment on a current offer revision.
- `reserved_slots`: committed slots held for an accepted agreement; reservation does not prove start.
- `started_slots`: placements with start evidence.
- `completed_wil_slots`: placements with completion evidence against declared tasks/hours.
- `assessed_slots`: completion routed through an assessment process; not a qualification result.
- `qualification_outcomes`: competent-authority decisions only.
- `paid_work_starts`: employment/work payment evidence from the legitimate employer/Finance source; not an inferred promise.

The composition contract computes an availability number only if source revisions, denominators, scope, time, hours and resource allocations are compatible. Unknown or conflicting inputs stay `null` / indeterminate, not zero.

### Shared resources

Supervisor hours, mentors, workshop/equipment capacity and shared facilities can be claimed by multiple offers. A repeated shared-resource ID is a conflict candidate, not independent supply. If its allocation has not been resolved by Sol Atlas #214, mark the row `requires_portfolio_allocation` and keep allocatable capacity null. This contract does not implement a second allocator.

## 5. Paradigm shift: workforce realization as a temporal capacity graph

Do not optimize enrolment counts, vacancy totals or a single skills-gap score. Model the path from funded work to durable livelihood as a time-expanded network of dependencies:

```text
funded work demand
  → training / recognition of prior learning
  → workshop + instructor capacity
  → employer WIL offer + supervision + safe worksite
  → funded learner support + access/transport
  → learner/employer/mentor agreement
  → actual start + performed work
  → assessment + competent qualification decision
  → paid work + retention
```

The critical bottleneck may be payer, mentor, worksite, transport, PPE, equipment, authorization, assessor, payment timing or evidence quality—not learner skill. Existing #267 owns bottleneck diagnosis; #214 owns allocation. This projection feeds those owners instead of creating parallel classifiers.

A multi-cohort extension should model carry-over, lead times, expiries, interruptions, mentor and assessor queues, delayed stipends, cancellation, disruptions, and recourse. It should expose uncertainty and interventions without authorizing placements or overriding external systems.

## 6. Industry and standards comparison

**Aptem** already offers learner onboarding, programme delivery, ePortfolio, progress, compliance, funding, reporting, integrations and AI-assisted administration. Do not rebuild those functions.

**W3C Verifiable Credentials Data Model 2.0**, **1EdTech Open Badges 3.0** and **Comprehensive Learner Record 2.0** support interoperable issuer/learner achievement assertions and longitudinal records. Use these for achievement exchange where appropriate. They do not themselves establish an employer's available WIL capacity, supervisor ratio or site safety.

The validated differentiation to pursue is the cross-organization boundary between employer commitments and aggregate planning: prove what is current, authorized, scoped, supervised, supported, non-duplicated and actually started—without taking over learner management or national qualification systems.

## 7. Benchmark design

### Matched baselines

- **B0:** existing provider / employer / SETA spreadsheet process, if an actual authorized process can be observed.
- **B1:** annual headcount totals with no temporal, stage or denominator reconciliation.
- **B2:** stage-only pipeline model (#1027).
- **B3:** naive sum of open job postings / expressions of interest (deliberately unsafe negative baseline).
- **B4:** static sum of qualified offers with no time-expanded queues.
- **B5:** first-come-first-served placement policy.
- **B6:** exact exhaustive / dynamic-programming oracle on tiny time-expanded cases.
- **B7:** independently configured MILP or CP-SAT using identical constraints, horizon, objective definitions and compute budget.
- **Candidate:** Craft event-sourced offer/commitment projection + Sol Atlas time-expanded cohort model + #214 shared-resource allocation.

### Hard correctness targets

- 0 unauthorized or revoked issuer capacity counted;
- 0 generic job-posting / expression-only capacity counted as committed WIL;
- 0 duplicate offer-lineage or shared resource capacity counted twice;
- 0 unknown/stale/conflicting evidence converted to zero or a false point estimate;
- 0 false promotion across committed → reserved → accepted → started → completed → assessed → qualified → paid-work;
- 100% source revision, digest, time, scope, units and denominator traceability;
- 100% deterministic replay of the same canonical source snapshot;
- 0 personal learner data in the aggregate projection;
- 100% exact agreement with hand-calculated/exhaustive tiny oracles;
- 0 mutation of Craft offer/agreement state by Sol Atlas.

### Performance and operational measures

Report projection build and query p50/p95, memory, row count, event count, conflict count and scaling by offers/cohorts/periods on named hardware. Do not invent an absolute latency target before the first reproducible baseline.

With real partners and permission, measure time from placement-ready → qualified offer → commitment → reservation → actual start; time-to-start; acceptance/start/completion rates; supervision and equipment utilization; assessor waiting time; interruption/cancellation; stipend/payment latency; qualification and first paid-work outcomes; 6/12-month retention; admin burden; correction/appeal rate; and subgroup/access coverage. Publish separate denominators, confidence intervals and missingness.

Proposed pilot hypotheses (not measured results): ≥20% lower median time from a verified placement-ready state to actual WIL start and ≥15% lower administrative effort per completed placement versus the measured incumbent process, with no degradation in safety, support/payment reliability, completion, worker voice or equity. Pre-register after a baseline period and allow null/negative results.

## 8. Synthetic projection fixture

`docs/research/fixtures/sa_wil_craft_projection_v0_1.json` exercises:
- current authorized commitment;
- expression-only offer;
- unknown issuer/currentness;
- duplicate source lineage;
- unresolved shared supervisor allocation;
- non-comparable/unmapped scope;
- started/completed/qualified/paid-work outcome separation;
- empty supply without personal records.

All values are synthetic and must never be shown as actual South African placement or employer capacity.

## 9. Existing work to compose

- [Training pipeline #1027 / PR #1028](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1028)
- [Craft WIL contract #7032 / PR #7033](https://github.com/Luminous-Dynamics/mycelix/pull/7033)
- [WIL offer analytic reference #1030 / PR #1031](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1031)
- [Capacity composition #1032 / PR #1033](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1033)
- [Portfolio allocation #214](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/214)
- [Workforce bottleneck diagnosis #267](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/267)
- [Mycelix Craft matching #6694](https://github.com/Luminous-Dynamics/mycelix/issues/6694)
- [Mycelix capability evidence #3031](https://github.com/Luminous-Dynamics/mycelix/issues/3031)
- [Mycelix community capability formation #6715](https://github.com/Luminous-Dynamics/mycelix/issues/6715)

## 10. Claim ceiling

This is a proposed read-only projection, JSON Schema and synthetic fixture. It does not establish employer participation, current WIL supply, learner readiness, placement, qualification, job creation, causal impact, legal compliance or SOTA superiority. Rust compilation, exact-head CI, independent reproduction and field outcomes are separate evidence tiers.
