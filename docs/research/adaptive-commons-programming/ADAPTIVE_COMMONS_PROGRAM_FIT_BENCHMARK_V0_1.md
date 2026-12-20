# Adaptive Commons Programme Fit Benchmark v0.1

**Issue:** [COMMONS-PROGRAM-ADAPTABILITY-001 #1075](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1075)  
**Parent:** [SHARED-AMENITY-COMMONS-001 #940](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/940) / [PR #941](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/941)  
**Maturity:** SYNTHETIC_REFERENCE_CONTRACT_AND_GOLDEN_CORPUS  
**Claim ceiling:** design-time programme fit only; no physical, legal, operational or resident-use qualification.

## 1. Research update and thesis

The July 2026 OECD paper *Adaptive Communal Space in Cities* identifies social connection, environmental/resource management, local economic opportunity, cultural activity, temporal adaptability and institutional flexibility as six potential contribution areas. It emphasizes that continuity depends on legal certainty, effective governance, financial capacity and policy coordination—not spatial form alone. This benchmark therefore treats physical flexibility and institutional/operating evidence as coupled but separately owned inputs.

The OECD's 2026 social-infrastructure chapter also notes that facility provision follows settlement size, that cultural/community facilities scale less than proportionally, and that some cultural facilities operate as multifunctional hubs for learning, employment support and public services. This supports testing facility combinations and scale economies, but not assuming a single optimum for every density or settlement.

The South African DHS/CSIR Red Book recommends considering fewer, larger multifunctional open spaces where this improves maintainability, while also preserving local play access, lively exchange spaces on active routes and quiet restorative places in quieter locations. We treat this as a context-sensitive design hypothesis, not a universal mandate to centralise.

## 2. Paradigm shift

Move from **"multipurpose room = efficient"** to:

`matched activity demand + qualified physical compatibility + realistic changeover + access/egress + storage + operator capacity + whole-life cost evidence -> feasible adaptive programme`

We test the hypothesis that adaptable capability per whole-life rand can improve without sacrificing access, quality, safety, dignity or maintainability.

Multifunctionality is not intrinsically beneficial. A quiet library, supervised maker workshop, community kitchen and public meeting hall have different requirements. Concurrent co-use, sequential time-share, physical separation and dedicated rooms must be distinguished.

## 3. Scope and owner boundaries

This is a design-time programme-fit evaluator. It validates a proposed schedule/layout against declared requirements and owner-supplied evidence. It does not:
- book or reserve spaces;
- allocate residents or prioritize requests;
- implement a calendar or route engine;
- simulate/ certify structural, acoustic, fire, ventilation, hygiene, occupancy, accessibility or egress performance;
- create a second asset, maintenance, financial, resource or governance ledger;
- convert planned activity-hours into actual usage or delivered-service claims.

Compose existing owners:
- Sol-Atlas #940/#953: matched spatial provisioning and effective access.
- Sol-Atlas #956/#957: arrival-time and service-window fit.
- Sol-Atlas #959/#961/#963: service opportunity, disruption and recovery.
- Sol-Atlas #591/#592: resident safety, CPTED, privacy and life-safety lens.
- Mycelix #6328/#6329: facility asset, legal/constitutional roles, beneficiaries, access, finance, reserves, maintenance, governance and handback.
- Mycelix #5901: any actual matching/allocation.
- Symtropy #3768 and qualified building/solver owners: physical capacity and room/activity compatibility receipts.
- Mycelix Living-City PR #5035: scope-bound resource/environment outcome accounting.

Sol-Atlas consumes exact, current owner evidence. It does not make statutory determinations or certify physical conditions.

## 4. Four matched comparison arms

| Arm | Meaning |
|---|---|
| `DEDICATED_SINGLE_USE` | Specialist rooms for each activity family |
| `CONCURRENT_CO_USE` | Multiple compatible activities occupy a room at the same time |
| `SEQUENTIAL_TIME_SHARE` | A room changes between activities with explicit transition buffers |
| `HYBRID_ZONED_SHARED` | Compatible uses share one room; incompatible uses retain separate rooms/zones |

Every arm must preserve the exact same activity basket, beneficiary scope, time horizon, service quality, demand and mandatory access requirements. A mismatched arm is `NOT_COMPARABLE`.

## 5. Frozen synthetic reference basket

The v0.1 fixture uses three illustrative activities:
- quiet study: 18 people, 120 minutes;
- digital learning: 12 people, 120 minutes;
- supervised maker workshop: 8 people, 120 minutes.

These are synthetic benchmark inputs, not a recommendation for real facility sizes or actual demand. The fixture registers eight programme contexts × four arms = **32 hand-authored cases**.

| Scenario | Intended semantic test |
|---|---|
| `ALL_COMPATIBLE` | All three activities may co-use; positive controls for all arms |
| `NOISE_PRIVACY_REQUIRES_SEPARATION` | Study/digital can co-use; workshop requires separate room or time |
| `STUDY_DIGITAL_TIME_SHARE_ONLY` | No concurrent study/digital co-use; sequential use is allowed |
| `CHANGEOVER_WINDOW_TOO_SHORT` | Required transition exceeds available gap |
| `CLEANING_INSPECTION_EVIDENCE_UNKNOWN` | A missing/unknown transition record cannot be assumed complete |
| `TRANSITION_STORAGE_INSUFFICIENT` | Reconfiguration requires more storage than the room provides |
| `SHARED_HALL_ACCESS_OR_EGRESS_BLOCKED` | Shared room cannot be counted as usable while access/egress is blocked |
| `SHARED_ROOM_COMPATIBILITY_EVIDENCE_STALE` | Stale owner evidence cannot authorize co-use or time-share |

The 32 cases are a synthetic semantic fixture. No probabilities, measured costs, actual resident demand or empirical outcome are implied.

## 6. Evaluation semantics

- Programme intervals are half-open `[start,end)`; adjacent intervals do not overlap.
- Every required activity must be assigned exactly once and meet its required duration.
- Every assigned room must expose required capabilities, current scoped capacity, access and egress evidence.
- Concurrent overlap in one room requires current exact-scope `CO_USE_COMPATIBLE` evidence for every overlapping activity pair and total demand within owner-qualified capacity.
- Sequential use in one room requires current `ALLOWED` time-share evidence, an explicit transition record, sufficient gap for setup + teardown + cleaning + inspection, available storage and operator state.
- A known incompatibility or blocked access/egress yields `BLOCK`; stale/missing/revoked/wrong-scope evidence yields `UNKNOWN`; malformed/contradictory identity or intervals yield `INVALID`.
- Retain all reason codes even where a higher-precedence disposition applies.
- A dedicated layout does not need a co-use compatibility receipt for activities placed in separate rooms, but every room still needs its own capability, capacity, access and egress evidence.

## 7. Metrics to report as a vector

- qualified planned activity-hours by service functional unit;
- blocked and unknown activity-hours;
- room-hours and room-area-hours by configuration;
- peak simultaneous occupancy and capacity headroom;
- setup, teardown, cleaning, inspection and staff minutes;
- required and available storage;
- reconfiguration count and planned downtime;
- accessible and egress-qualified configuration coverage;
- facility failure dependencies from #963;
- whole-life cost per available and delivered service unit from Mycelix #6328, when exact owner records exist;
- landscape, energy, water, material and food outcomes from the appropriate owner receipts.

Do not emit one opaque adaptability or quality score. Report feasibility gates and the Pareto trade-off vector.

## 8. Acceptance targets

- 32/32 exact agreement with independently authored expected dispositions.
- Zero unsupported or stale-evidence co-use accepted.
- Zero time-share plans accepted with insufficient changeover/cleaning/inspection/storage.
- Zero access/egress failures hidden by a floor-area or utilisation benefit.
- Zero capacity double counting.
- 100% identical common comparison scope across the four arms, else `NOT_COMPARABLE`.
- At least one positive control per arm; an always-BLOCK or always-UNKNOWN implementation must fail.
- Deterministic output binds fixture, verifier and schema digests plus exact source revision.

These are synthetic software qualification targets, not physical or operational achievements.

## 9. Industry and SOTA comparison

| Reference family | Strong existing capability | Our comparative question |
|---|---|---|
| UN-Habitat site-specific public-space assessment | Five quality dimensions and 20 participatory indicators | Does the proposed programme preserve lived quality and inclusion across configurations? |
| UN-Habitat city-wide public-space toolkit | Network, distribution, access, quantity and quality | Are spaces located and connected equitably? (Reuse #940/#953) |
| DHS/CSIR Red Book | South African neighbourhood layout, public open space and social facility guidance | Is multi-use maintainable and contextually accessible? |
| OECD 2026 adaptive communal spaces | Institutional flexibility and temporal adaptation | Can communities adapt programming without losing rights, funding or continuity? |
| Room/facility scheduling tools | Time-slot and resource scheduling | Can a proposed design physically support the programme before live booking begins? |
| BIM/facility-management systems | Asset geometry, coordination and operations | Can exact compatibility, transition and evidence states be joined without making the model a substitute for inspection? |

Do not claim superiority over general room schedulers, BIM systems, routing tools or public-space standards. The potential differentiation is an evidence-bounded bridge between spatial alternatives, qualified physical compatibility, transition burden and the existing owner-native operations/lifecycle contract.

## 10. Evidence ladder

- E0: design/research contract.
- E1: frozen synthetic fixture and hand-reviewed expected dispositions.
- E2: executable verifier, adversarial tests and exact-head reproducible receipt.
- E3: real site/owner inputs and independent professional/operator review.
- E4: inspected physical reconfiguration and instrumented programme trial.
- E5: at least 12 months of actual use, cost, maintenance, accessibility and resident-experience evidence across seasons.

A schema pass or synthetic PASS cannot be represented as engineering approval or actual service delivery.

## 11. Research sources

- OECD, *Adaptive communal space in cities* (15 July 2026): https://www.oecd.org/en/publications/adaptive-communal-space-in-cities_17581d7b-en.html
- OECD, *Regions and Cities at a Glance 2026 — Social Infrastructure*: https://www.oecd.org/en/publications/oecd-regions-and-cities-at-a-glance-2026_1fc64125-en/full-report/social-infrastructure_da577bf3.html
- DHS, *Neighbourhood Planning and Design Guide (Red Book)*: https://www.dhs.gov.za/node/154
- UN-Habitat, *Public Space Site-Specific Assessment*: https://unhabitat.org/knowledge/publications/public-space-site-specific-assessment-guidelines-to-achieve-quality-public-spaces-at-neighbourhood
- UN-Habitat, *City-Wide Public Space Assessment Toolkit*: https://unhabitat.org/knowledge/publications/city-wide-public-space-assessment-toolkit-a-guide-for-community-led-digital-inventory-and-assessment
- Landscape Architecture Foundation, *Landscape Performance Guide*: https://www.landscapeperformance.org/guide-to-evaluate-performance
- WHO, *Urban green space interventions and health*: https://www.who.int/europe/publications/m/item/urban-green-space-interventions-and-health--a-review-of-impacts-and-effectiveness.-full-report

**Status:** v0.1 synthetic design contract and 32 registered expected cases. Physical, legal, operational and resident-use qualification remains out of scope until E3–E5 evidence exists.
