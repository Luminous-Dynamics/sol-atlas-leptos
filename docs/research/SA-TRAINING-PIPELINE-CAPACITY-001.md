# SA-TRAINING-PIPELINE-001 — Time-dependent training-to-paid-work capacity v0.1

**Tracking:** [Sol-Atlas #1027](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1027)  
**Status:** synthetic contract/fixture; not a South African workforce forecast.

## Thesis and paradigm shift

Move from annual enrolment targets and static occupation matching to **funded-work pull plus time-dependent training-pipeline capacity**. Starting with funded infrastructure demand, estimate how many people can reach each required task capability, where, when and under which capacity constraints.

A registration, course completion, workplace placement, qualification, practical capability demonstration, paid-work start and retained job are distinct states. Do not collapse them into one "skills pipeline" count.

### Why this matters in South Africa

DHET Minister's keynote at the Inside Education Summit on 20 April 2026 estimate annual artisan need at about 30,000 against output around 20,000, and state targets of 37,000 registrations in 2026, 29,000 annual qualifiers within two years, and over 200,000 work-based-learning opportunities. These are estimates and targets, not achieved outcomes.

DHET/GTAC's *Statistics on Post-School Education and Training in South Africa: 2024* reports 22,094 artisanal programme registrations in 2024/25. A National Planning Commission draft monitoring report reports 16,273 artisanal programme completions in 2024/25 against a 26,500 target. These are different measures/cohort boundaries; do not subtract them to infer conversion.

DHET reported about 21,000 TVET students placed in workplaces annually for WIL. The World Bank's August 2026 skills-pipeline review identifies programme alignment, fragmented accountability, insufficient workplace learning and delayed stipends as issues. OECD's 2026 South Africa review also identifies TVET admission, throughput, certification, trainer and internship bottlenecks.

Sources:
- [DHET Minister's Inside Education Summit keynote, 20 Apr 2026](https://www.dhet.gov.za/SiteAssets/Media%20Advisory%20and%20Statement%202026/Ministers%20remarks%20at%20the%20National%20Education%20Summit%202026%20%28002%29.pdf)
- [DHET closing-2026 / planning-2027 statement, 14 Dec 2026](https://www.dhet.gov.za/SiteAssets/Media%20Advisory%20and%20Statement%202026/CLOSING%20THE%202026%20ACADEMIC%20YEAR%20AND%20PLANS%20FOR%20THE%202027%20ACADEMIC%20YEAR.pdf)
- [DHET Revised Annual Performance Plan 2026/27](https://www.dhet.gov.za/Strategic%20Plans/Annual%20Perfomance%20Plans/DEPARTMENT%20OF%20HIGHER%20EDUCATION%20AND%20TRAINING%20REVISED%20APP%202026-27.pdf)
- [DHET/GTAC Statistics on PSET 2024](https://gtac.gov.za/wp-content/uploads/2026/05/Statistics-on-Post-School-Education-and-Training-in-South-Africa-2024.pdf)
- [National Planning Commission NDP Monitoring Draft, Feb 2026](https://www.nationalplanningcommission.org.za/assets/Documents/NDP%20Monitoring%20Final%20Draft%20Report%2017%20February%202026%20Final.pdf)
- [World Bank, From Demand to Delivery, 14 Aug 2026](https://www.worldbank.org/en/news/feature/2026/08/14/from-demand-to-delivery-strengthening-south-africas-digital-skills)
- [DHET WIL statement, 11 Jun 2026](https://www.gov.za/news/speeches/minister-buti-manamela-developments-regarding-modernising-qualifications-11-jun-2026)
- [OECD South Africa small-enterprise capacity review, 2026](https://www.oecd.org/en/publications/overcoming-financial-and-capacity-barriers-to-empower-small-scale-enterprises-in-south-africa_acc7ded7-en.html)

These sources motivate better flow/capacity accounting; they do not establish a local occupation shortage or a causal training effect.

## Model scope

This profile models one aggregate cohort per pathway on a fixed declared stage schedule. Stages are:

1. intake/admission;
2. foundational preparation, where required;
3. theory/classroom learning;
4. workshop/practical learning;
5. workplace-based learning / supervised placement;
6. assessment/trade test;
7. qualification decision by the competent authority;
8. funded paid work.

Each stage carries a period, capacity slots, evidence status, lag, lower/upper transition yield and resource references. The output is a lower/upper throughput envelope and the first binding stage.

For the tiny v0.1 reference:
- stage throughput is min(arrivals, capacity slots);
- transition bounds use integer floor arithmetic in basis points;
- unknown required capacity remains indeterminate;
- the fixed schedule does not roll backlog into later quarters or select individual learners;
- shared-resource requests are exported, not allocated here.

This is an input to Sol-Atlas #214, which owns portfolio-wide shared-resource allocation, staging and Pareto evaluation.

## Admission, payment and safety gates

A funded-work pathway requires evidenced downstream demand and payer. If demand and payer are absent, and no separately approved strategic-training rationale exists, return `do_not_expand`. Unknown demand or payer returns `indeterminate`.

If productive work is in the pathway, payment and safety protections are mandatory. Delayed/absent payment, failed safety evidence or non-viable job conditions block the affected productive-work stage. Training activity is not automatically a job.

Retention is only observed after the relevant 6/12/24-month window. Lost-to-follow-up is unknown, not retained and not failed.

## Compose existing owners; do not duplicate

- Sol-Atlas [#214 portfolio optimisation](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/214): consumes time-phased task capacity; owns shared-resource allocation. No second optimizer.
- Sol-Atlas [#267 workforce bottleneck diagnosis](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/267): diagnoses why work is blocked; no second shortage classifier.
- Sol-Atlas workforce evidence/outcome/chain work (#271–#285 family): source quality, denominators, outcomes, additionality and claim ceilings; no second source registry.
- Mycelix [EMB-SKILL-001 #3031](https://github.com/Luminous-Dynamics/mycelix/issues/3031): bounded capability evidence; no second skill taxonomy or credential authority.
- Mycelix [Johannesburg civic/paid-work portfolio #5015](https://github.com/Luminous-Dynamics/mycelix/issues/5015): local work demand and worker protections.
- Symthaea [HUMAN-TOOL-001 #7983](https://github.com/Luminous-Dynamics/symthaea/issues/7983): optional matched human+AI repair-workbench intervention evaluation, not qualification authority.
- DHET, SETAs, QCTO, NAMB, SAQA, providers and employers retain their statutory and operational roles.

## Synthetic benchmark cases

The fixture contains 12 `SYNTHETIC_TEST_ONLY` cases: absent funded work; workshop bottleneck; mentor/placement bottleneck; trade-test bottleneck; delayed stipend; non-viable job conditions; shared assessor competition; foundational prerequisite; non-comparable source denominators; equipment/instructor shock; historical paid-work/retention observations; unknown capacity.

## Baselines and SOTA protocol

- B0: incumbent provider/employer planning, only if supplied by a real partner.
- B1: annual target / seat-count extrapolation.
- B2: static occupation-taxonomy matching (reference vocabulary, not local task readiness).
- B3: transparent stage-capacity / cohort-flow arithmetic.
- B4: hand-calculated exact oracle on tiny instances.
- Candidate: bounded time-dependent pipeline profile composed with existing portfolio and diagnosis systems.

A superiority claim requires matched dataset/version, cohort definition, geography, cutoff, held-out split, comparator configuration, resource budget, outcome denominator, uncertainty and independent reproduction. Synthetic oracle agreement is contract conformance, not SOTA.

## Metrics and gates

Synthetic gates: 100% stock/flow accounting consistency; exact oracle agreement on tiny instances; zero expansion from idle seats alone without funded demand or an approved strategic rationale; zero unpaid productive placements accepted as compliant; zero promotion of registration/completion/credential/placement into paid work or retention; unknown/mismatched evidence stays indeterminate/not-comparable; deterministic canonical output; shared-resource demands are explicit and never silently double-counted.

Empirical measures, only after authorized data access: stage throughput and queue age; time-to-capability by scope/region; stage capacity utilization; mentor/instructor/workshop/assessor constraints; interval coverage on chronological grouped holdouts; paid-work conversion, payment latency and retention with full denominators; cost per independently verified qualification; cost per additional sustained paid FTE job-year only with credible counterfactual/additionality analysis.

## Claim ceiling

This is a synthetic planning/evidence contract. It does not estimate an actual South African artisan shortage, predict an individual's future, certify qualifications, authorize regulated work, guarantee employment, or establish causal impact. Real use requires authorized representative aggregate data, worker/student participation, privacy protection and independent follow-up.


## Current WIL placement bottleneck — 14 December 2026

The Minister has stated that about 29,000 N6 / NC(V) Level 4 completers still need workplace placement to graduate or progress. This aggregate is not a verified order book: the public statement does not provide a case-level readiness, occupation, geography, funding or availability breakdown. It is, however, a strong signal that the next high-value bottleneck to qualify may be employer-side placement capacity and supervision—not simply more training seats.

The proposed response is to qualify *placement offers* as capacity claims: task/occupation scope, locality, number of learners, availability dates, mentor/supervisor hours, worksite and equipment access, payment/stipend funding, safety, transport/accommodation conditions and actual start/completion outcomes. An employer expression of interest is not a committed slot; a committed slot is not an accepted placement; an accepted placement is not proof that the learner started; a start is not a qualification or paid job.

The government has announced a March 2027 national WIL engagement and work on "One Learner, One Record". This project should provide interoperable, evidence-bound contracts and independent capacity/outcome evaluation, not create a duplicate learner record or national placement marketplace.

## Cross-repository WIL source boundary — 17 Dec 2026

The training pipeline consumes aggregate, time-phased demand. It does not own employer offers, learner records or individual matching. A source audit found that Mycelix Craft already owns job-posting, apprenticeship and employer-facing surfaces, and its integration issue #6674 calls for a separate employer-authored offer and one-learner agreement.

- Canonical employer offer / commitment / placement agreement: [Mycelix Craft #7032](https://github.com/Luminous-Dynamics/mycelix/issues/7032) / [draft PR #7033](https://github.com/Luminous-Dynamics/mycelix/pull/7033).
- Privacy-preserving aggregate source projection into Sol Atlas: [SA-WIL-INTEROP-001 #1034](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1034) / [draft PR #1035](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1035).
- Sol Atlas #1030 is a synthetic analytical/qualification reference, not the authoritative employer-offer registry.
- #214 remains the only shared-resource allocator; Craft #6694 retains person-level advisory matching.

