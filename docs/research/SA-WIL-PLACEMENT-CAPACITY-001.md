# SA-WIL-CAPACITY-001 — Employer workplace-learning capacity offers v0.1

**Tracking:** [Sol-Atlas #1030](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1030)  
**Status:** synthetic interchange / qualification contract; no live employer capacity or learner-level matching.

## 1. Thesis and paradigm shift

Treat an employer-provided workplace-learning (WIL) opportunity as a **capacity claim**, not a vacancy string or promise. A valid offer must be scoped, time-bounded, supervised, safe, supported and attributable to an authorised issuer. Its actual reservation, start, completion, qualification and paid-work outcomes are separate events.

An expression of interest is not a slot. A slot is not a commitment. A commitment is not an accepted placement. Acceptance is not a start. A start is not completion, qualification, paid employment or retention.

This profile is deliberately not:
- a national learner record or identity platform;
- a learner/job marketplace;
- a second skill taxonomy or qualification authority;
- a placement optimizer or scheduler;
- an employer compliance certification.

## 2. Why now — current South African evidence

DHET's media statement dated **14 December 2026** says colleges have identified about **29,000 people who completed N6 or NC(V) Level 4 and need a workplace placement to graduate or progress**. It calls on employers, municipalities, SOEs and public institutions to state how many learners they can host, in which occupations, where, from when and with what support. The Department plans a national WIL engagement for March 2027.

The same statement says work has begun on **One Learner, One Record**, intended to follow a person from training through workplace learning into employment. This design should interoperate with that national record, not duplicate it. The 29,000 figure is a minister-reported aggregate; it is not an individually reconciled list of placement-ready candidates, funded work orders or verified employer demand.

DHET's 11 June 2026 statement says SETAs support approximately 21,000 TVET students in workplaces annually. This is not directly comparable to the 29,000 outstanding placement need: the populations, periods, programme types, readiness, duration and denominators differ.

The revised DHET 2026/27 Annual Performance Plan identifies workplace-placement scarcity, trade-test processing delays and grant-payment turnaround as constraints.

Sources:
- [DHET closing-2026 / planning-2027 statement, 14 Dec 2026](https://www.dhet.gov.za/SiteAssets/Media%20Advisory%20and%20Statement%202026/CLOSING%20THE%202026%20ACADEMIC%20YEAR%20AND%20PLANS%20FOR%20THE%202027%20ACADEMIC%20YEAR.pdf)
- [DHET WIL programme statement, 11 Jun 2026](https://www.gov.za/news/speeches/minister-buti-manamela-developments-regarding-modernising-qualifications-11-jun-2026)
- [DHET Revised Annual Performance Plan 2026/27](https://www.dhet.gov.za/Strategic%20Plans/Annual%20Perfomance%20Plans/DEPARTMENT%20OF%20HIGHER%20EDUCATION%20AND%20TRAINING%20REVISED%20APP%202026-27.pdf)

## 3. Offer contract

Every offer binds:
- issuer identity reference, authority status, source record/revision, lineage and currentness;
- employer/site reference, declared locality and permitted location precision;
- occupation/task scope, qualification route and versioned taxonomy reference;
- validity window, start window, duration and weekly learner hours;
- number of learner slots, available supervisor hours, required supervisor hours per learner and equipment capacity;
- any shared supervisor/equipment/workshop resource claim, with period, quantity and unit;
- funding/support requirement, funding status, support model, payment status and any review needed for non-employment WIL;
- safety review, induction, PPE and insurance/compensation status;
- transport/accommodation support where required;
- distinct event counts for reservation, acceptance, start, completion, assessment, qualification and paid work.

The schema contains no learner name, identity number, personal profile or employability score. A placement referral should use a pseudonymous or authorised national-record reference provided by its legitimate data steward. That reference is outside the employer-offer object.

## 4. Capacity qualification

The synthetic qualification reference derives a conservative offer capacity:

1. Begin with advertised learner slots.
2. Bound by supervisor capacity: available supervisor-hours divided by required supervisor-hours per learner.
3. Bound by equipment/workshop slots.
4. Normalize scheduled weekly hours to the request's required weekly hours; part-time exposure must not silently count as a full schedule.
5. Require issuer authority, current source, valid time window, scope/qualification-route match, duration, safety and declared support prerequisites.
6. Detect duplicated source lineage before summing offers.
7. Detect shared-resource overcommitment and hand that decision to Sol-Atlas #214. This profile does not allocate the pool or choose which offer wins.

A qualified offer is not automatically committed capacity. Only a current, authorised commitment in the declared state can contribute to committed capacity. A committed capacity claim is not a placement start.

## 5. Lifecycle and evidence semantics

The proposed lifecycle states are:
- expression_of_interest;
- submitted_offer;
- qualified_offer;
- committed_capacity;
- reserved;
- accepted;
- started;
- interrupted;
- withdrawn;
- expired;
- completed.

Assessment, qualification and paid-work are separate event outcomes, not automatic synonyms for completed. A completed WIL period requires evidence against the declared tasks/hours. Qualification requires a decision from the competent authority. Paid-work requires payer and payment evidence. Retention requires a later follow-up observation.

Every event remains version-pinned and attributed to its legitimate source owner. A broker's cached status is not proof of external currentness; a digest proves byte identity, not source truth or employer authority.

## 6. Compose existing owners

- Sol-Atlas [#1026](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1026) — time-dependent training pipeline and aggregate capacity.
- Sol-Atlas [#214](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/214) — portfolio-wide resource allocation, staging and optimisation.
- Sol-Atlas workforce evidence and chain work — provenance, source quality and claim ceilings.
- Mycelix [#5015](https://github.com/Luminous-Dynamics/mycelix/issues/5015) — civic-service / paid-work evidence and worker protections.
- Mycelix [EMB-SKILL-001 #3031](https://github.com/Luminous-Dynamics/mycelix/issues/3031) — bounded capability evidence.
- DHET One Learner, One Record, QCTO, NAMB, SAQA, SETAs, colleges and employers remain legitimate system, data and qualification owners.

## 7. Industry comparison

Aptem's published apprenticeship-management offer already covers learner onboarding, programme compliance, personalised learning journeys, progress/ePortfolio, funding management, reporting, APIs and AI-assisted administration. It is an incumbent to integrate with, not a product to replace.

This contract targets a different boundary: **cross-employer placement capacity as independently qualified, time-valid, supervised and non-duplicated supply**. Field-service scheduling products can solve parts of resource/time matching once a valid work request exists; they do not by themselves prove that an employer's placement offer is real, compliant, funded or delivered. Direct comparison must use the same offer cases, source evidence, time window and capacity constraints.

The goal is not to beat an apprenticeship LMS at onboarding or an FSM scheduler at routing. It is to make their capacity and outcome claims interoperable and auditable across provider, employer, training and public-service boundaries.

## 8. Benchmark corpus and gates

The v0.1 fixture includes 16 synthetic cases: a fully qualified offer; expression-only; supervisor bottleneck; pending safety; unknown support funding; expired offer; task-scope mismatch; duplicate source lineage; revoked issuer; missing transport support; shared-resource overcommitment; accepted-not-started; started-with-payment delay; completed-WIL-without-qualification; a part-time offer whose full-schedule equivalent is smaller than its headcount, and an unpaid-WIL arrangement without explicit programme review.

Acceptance targets:
- zero expression-only, expired, stale, withdrawn or revoked capacity counted as committed;
- zero duplicate lineage counted twice;
- zero accepted placements counted as started without start evidence;
- zero started placements promoted to completed without task/hour evidence;
- zero completed WIL promoted to a qualification without competent-authority evidence;
- zero completed WIL or qualifications promoted to paid employment without payment evidence;
- zero shared supervisor/equipment overcommitment represented as fully allocatable capacity;
- input permutation and duplicate intermediary arrival do not change canonical totals;
- every result retains offer/source revision, issuer scope, validity window, task scope, resource units, evidence status and claim ceiling;
- unknown or stale evidence stays indeterminate rather than becoming a precise capacity estimate.

Report separate denominators for expression→qualified, qualified→committed, committed→reserved, accepted→started, started→completed, completed→assessed, assessed→qualified, and paid-work outcomes. Report supervision utilization, equipment utilization, cancellation/no-show rate, time-to-start, placement completion, payment latency and follow-up completeness. Do not collapse these into a weighted "placement success" score.

## 9. Claim ceiling

This is an offline synthetic contract and benchmark. It does not establish a real WIL shortage by locality/trade, validate an employer offer, authorize a placement, verify qualifications, guarantee paid employment or demonstrate causal job creation. Real deployment requires authorised source owners, privacy agreements, provider/employer participation, worker/student safeguards and independent outcome verification.

## Canonical source ownership correction — 17 Dec 2026

A source audit located the canonical employer WIL offer and agreement domain in **Mycelix Craft**, which already has job-posting, apprenticeship-stake, employer and work-history surfaces. Its integration issue #6674 identifies the need to separate employer-authored offers from individual learner agreements.

- Canonical offer / capacity commitment / one-learner agreement: [Mycelix Craft #7032](https://github.com/Luminous-Dynamics/mycelix/issues/7032) / [draft PR #7033](https://github.com/Luminous-Dynamics/mycelix/pull/7033).
- Read-only aggregate projection for Sol Atlas: [SA-WIL-INTEROP-001 #1034](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1034) / [draft PR #1035](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1035).

This document and its fixture are a **synthetic analytical/qualification reference**, not a canonical offer registry or write authority. Any live offer facts must be source-revision-bound projections from Craft. #1026 owns demand, #1032 owns comparability, #214 alone owns shared-resource allocation, and Craft #6694 owns individual advisory matching.

