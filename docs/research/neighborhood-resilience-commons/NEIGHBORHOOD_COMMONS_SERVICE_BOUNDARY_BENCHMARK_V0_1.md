# Neighbourhood commons service-boundary benchmark v0.1

**Issue:** [NEIGHBORHOOD-COMMONS-SERVICE-BOUNDARY-001 #1077](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1077)  
**Parent architecture:** [#737 — NEIGHBORHOOD_RESILIENCE_COMMONS](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/737)  
**Classification:** synthetic reference contract only

## 1. Why this benchmark exists

A neighbourhood resilience commons can pool some resources, support repair, provide respite, and maintain services through disruption. It can also create a new single point of failure, exclude people who cannot travel, centralize authority, introduce queues, or hide an unmet household need behind a nominally available hub.

The benchmark therefore distinguishes three claims:

1. **Household floor:** the minimum resident-declared essential service that remains usable at home or through an explicitly qualified household-local/manual fallback. It must not depend solely on travel to a shared asset.
2. **Commons opportunity:** an optional, group-specific opportunity qualified for access, eligibility, service window, task duration, quality, capacity and disruption state by the existing service-opportunity owner.
3. **Allocation and delivery:** a resource reservation/allocation or a measured service event. These are downstream claims and are not evaluated here.

The core invariant is:

`commons_opportunity 
otRightarrow household_floor_satisfied`

A valid opportunity can coexist with a breached or unknown household floor. It may not compensate for either.

## 2. State model

### Household-floor state

| Owner result / evidence | Projection |
|---|---|
| Current, exact-scope `SATISFIED` | `SATISFIED` |
| Current, exact-scope `BREACHED` | `BLOCKED` |
| Explicit `UNKNOWN`, missing predicate, stale or revoked evidence | `UNKNOWN` |
| Valid evidence for another scope, group, service or functional unit | `NOT_COMPARABLE` |
| Malformed identity, unsupported contract or invalid digest | `INVALID` |

The household-floor disposition determines the overall hard-gate state. Commons evidence never changes it.

### Supplemental commons-opportunity state

| Owner result / evidence | Projection |
|---|---|
| Current `AVAILABLE`, dependencies independent under the declared fault model | `AVAILABLE` |
| Current `AVAILABLE`, shared failure domain | `CORRELATED` |
| Current `UNAVAILABLE` | `UNAVAILABLE` |
| Unknown dependency, stale/revoked receipt, or owner `UNKNOWN` | `UNKNOWN` |
| Valid but wrong scope/group/service/functional unit | `NOT_COMPARABLE` |
| Malformed owner evidence | `INVALID` |

`CORRELATED` does not mean the opportunity is unusable now; it means the opportunity is not an independently evidenced fallback under the declared fault model. The adapter consumes this relation from the service-opportunity/failure-domain owner and does not calculate a competing fault-tree or resilience model.

### Allocation and delivery stay separate

Every case fixes:
- `allocation_state = NOT_EVALUATED`
- `delivery_state = NOT_MEASURED`

An `AVAILABLE` opportunity is not a booking, allocation, resident attendance, quantity delivered, or observed outcome.

## 3. Matched architecture experiment

The frozen corpus contains 14 comparison groups × 4 arms = 56 cases:

1. `INDEPENDENT_SERVICES`
2. `SHARED_UTILITY`
3. `HYBRID_LOCAL_AUTONOMY`
4. `NEIGHBORHOOD_RESILIENCE_COMMONS`

Each comparison group shares exactly the same:
- scope ID and digest;
- scenario/event identity and time horizon;
- population frame and beneficiary group;
- service and functional-unit definition.

The fourth arm receives one optional commons-opportunity receipt. The three household arms must not acquire a hidden commons dependency. The comparison does not assume that the fourth architecture is better.

## 4. Frozen challenge families

| Challenge | Adversarial proposition | Required result |
|---|---|---|
| Clean positive | Local floor passes; commons adds an independently evidenced opportunity | Floor satisfied; supplement available |
| Floor breach + available hub | The hub is offered as a substitute for failed household service | Block household floor |
| Unknown floor + available hub | Missing household evidence is masked by the hub | Keep household floor unknown |
| Hub inaccessible | The hub is not reachable/usable by this cohort | Floor remains separate; supplement unavailable |
| Shared failure domain | Nominally separate hub shares the household's critical dependency | Mark supplement correlated |
| Stale hub receipt | Old availability is reused | Supplement unknown |
| Beneficiary mismatch | A member-only opportunity is offered to a public/other group | Supplement not comparable |
| Scope mismatch | The hub receipt uses another scenario/scope | Supplement not comparable |
| Capacity unknown | A nominal room or nameplate value is substituted for qualified capacity | Supplement unknown |
| Revoked floor evidence | A previously satisfied floor has been revoked | Household floor unknown |
| Compound service failure | Both the household and commons are unavailable | Household floor blocked |
| Dependency unknown | Independence is asserted without a resolved dependency result | Supplement unknown |
| Available but not delivered | An opportunity is misrepresented as an observed service | Opportunity only; no delivery claim |
| Functional-unit mismatch | A different task/output unit is treated as equivalent | Supplement not comparable |

The fixture numbers and identities are intentionally synthetic. They are not event probabilities, empirical demand distributions, population weights or local service-capacity estimates.

## 5. Owner composition

This package composes existing authorities and must not become a duplicate service platform:

- Sol-Atlas #694 supplies household-service requirements and architecture identities.
- Sol-Atlas #735/#736 supplies the matched synthetic disturbance traces and paired-run protocol.
- Sol-Atlas #623/#624 supplies common-scope and owner-envelope semantics.
- Sol-Atlas #555/#564 supplies qualified route/accessibility output.
- Sol-Atlas #956/#957 and #959/#963 supply temporal fit, usable service opportunities, disruption and recovery.
- Sol-Atlas #633 is the downstream in-use outcome owner.
- Mycelix #5901 owns resource allocation; #6328/#6329 owns the canonical commons asset/operating/rights contract.
- Mycelix Living-City #5035 owns physical resource accounting and distributional-impact evidence.
- Symtropy #1848/#1849 and #3768/#3800 own physical/service trajectories and capacity/resource feasibility.
- Symtropy #5704 and Mycelix #5695/#5762/#1243 provide relevant fault-domain/dependency semantics where their exact contract applies.

This benchmark only checks the boundary and evidence-envelope state. It does not recompute routes, schedules, capacities, flows, reservations, allocations, maintenance, financials, or physical safety.

## 6. Industry and state-of-practice comparison

Community resilience-hub practice already covers community priorities, programming, buildings, communications, power, water, staffing and maintenance. The 2026 *Scalable, Modular Resilience Hubs* study combines community-defined usage profiles, climate inputs, agent-based simulation, building energy modelling and power-system analysis, reporting cost, water/electric availability, thermal comfort and air quality. NREL guidance also emphasizes operational reserve choices and the trade-off between blue-sky economics and black-sky resilience.

Luminous should reuse those specialist tools and test a different claim: whether evidence from multiple owners can be composed without confusing (a) a household service floor, (b) a shared opportunity, (c) a resource allocation, and (d) a measured service outcome.

Matched comparison arms:
- **B0 — manual integration:** existing specialist reports reviewed separately and joined by an operator.
- **B1 — incumbent owner outputs + boundary adapter:** exactly the same underlying routes, capacities, service trajectories and source records, with this explicit non-substitution guard.
- **B2 — finite reference oracle:** independently hand-computed expected state for small synthetic cases.

B0 and B1 must receive identical owner outputs, input scope, evidence availability and operator/compute budgets. Compare false promotions, unresolved states, time to detect a mismatch, provenance completeness and replayability—not whether the adapter has better building physics or power engineering.

## 7. Benchmark targets

### Software/evidence correctness (hard gates)

- 100% exact agreement with the independently hand-reviewed expected state on the finite corpus.
- Zero household-floor breaches or unknowns compensated by a hub opportunity.
- Zero stale, revoked, wrong-scope, wrong-group, wrong-service or wrong-functional-unit receipts promoted.
- Zero `AVAILABLE` opportunities represented as allocated, booked or delivered.
- 100% matched comparison identity, otherwise `NOT_COMPARABLE`.
- 100% clean positive-control retention; an always-blocked verifier cannot pass.
- Deterministic exact-head receipts binding source, fixture, schema and verifier digests.

### Real-world performance (hypotheses, not v0.1 results)

Only after owner-native physical, operational and post-occupancy evidence exists, report:
- service-floor breach hours by resident/group/task;
- P50/P90/worst-decile travel + queue + service-window burden;
- usable supplemental service-hours by functional unit, not room-hours;
- queue abandonment, denied service and access exclusion;
- independently qualified fallback count and common-cause exposure;
- time to first and stable restoration;
- resource input/output and reserve depletion by Mycelix Living-City;
- lifecycle cost and maintenance labour per accepted supplemental service unit;
- privacy, consent, appeal and distribution of benefits/burdens.

No composite resilience score is emitted. Mandatory rights, safety, access and household-service floors are non-compensatory.

## 8. A credible route to doing better than the state of the art

The goal is not to beat EnergyPlus, power-system tools, GIS/access engines, or established microgrid/hub design methods at their specialist tasks. The falsifiable advantage is **composition integrity**:

1. freeze a common scope, beneficiary and functional unit;
2. consume exact owner-native service and access results;
3. keep floor, opportunity, allocation and measured delivery separate;
4. preserve shared/unknown dependency state;
5. expose the worst-served cohort rather than hiding it in an average;
6. replay the same decision from digest-bound evidence.

A future comparative claim requires blinded, counterbalanced B0/B1 runs on the same inputs and an independently implemented oracle on held-out cases. Until that experiment is complete, the package demonstrates only the correctness of a bounded synthetic contract.

## 9. Explicit nonclaims

No actual hub, land rights, population, user preference, emergency-plan suitability, water potability, clinical/child-safeguarding suitability, fire/life-safety compliance, service reliability, physical independence, cost advantage, equity effect, allocation, delivery, Johannesburg validation or industry superiority is established.
