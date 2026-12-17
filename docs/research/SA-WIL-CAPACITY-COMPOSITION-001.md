# SA-WIL-CAPACITY-COMPOSITION-001 — WIL demand/offer comparability v0.1

**Tracking:** [Sol-Atlas #1032](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1032)  
**Composes:** training-pipeline capacity [#1026](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1026), employer WIL offer capacity [#1030](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1030), and portfolio owner [#214](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/214).  
**Status:** synthetic compositional contract; no real placement supply/demand is asserted.

## Paradigm shift

Do not compare annual learner counts with raw advertised employer slots. Compare **placement-ready demand with qualified, committed employer capacity for the same task, qualification route, place, time, duration and weekly-hours basis**.

A 10-slot demand and a 10-slot offer are not comparable if the trade, qualification route, geography, start window, duration, supervision ratio or time commitment differs. An arithmetic gap is only meaningful after all required compatibility gates pass.

## Ownership

- #1026 owns stage/cohort demand and its evidence denominators.
- #1030 owns issuer/source/offer qualification, supervisor/equipment capacity and WIL lifecycle events.
- #1032 owns only the non-allocating comparability decision and gap receipt.
- #214 alone owns shared-resource allocation and portfolio selection.
- DHET One Learner, One Record, QCTO, NAMB, SAQA, SETAs, colleges and employers remain the legitimate data/qualification owners.

No personal learner information, candidate ranking, identity store or placement marketplace is created.

## Comparable lane key

A demand line and an offer are comparable only when these match or have an explicitly justified mapping:
- task-scope ID and qualification-route ID;
- declared geographic region;
- start-window overlap and current offer validity;
- minimum placement duration;
- weekly-hours normalization basis;
- evidence population and denominator;
- source freshness and issuer authority;
- committed offer state;
- safety, support/payment and access prerequisites;
- unique source lineage and non-duplicated shared resource references.

One-to-many, ambiguous, unsupported, stale or unknown mappings do not become matches through string similarity. Return not_comparable or indeterminate.

## Arithmetic

For an eligible offer:
1. supervisor-limited slots = floor(supervisor hours / required supervisor hours per learner);
2. gross feasible slots = min(advertised learner slots, supervisor-limited slots, equipment slots);
3. full-schedule-equivalent slots = floor(gross feasible slots × offered weekly hours / requested weekly hours);
4. deduplicate by exact source lineage before summing;
5. never add offers whose claimed shared resource pool is conflicted. Return requires_portfolio_allocation and defer to #214.

The demand/supply gap is reported only when demand and all counted supply are comparable and every material shared-resource conflict is resolved. An unknown offer is not zero capacity. An expression of interest is not a committed offer. A reservation is not a start.

## Synthetic cases

The frozen fixture contains 12 SYNTHETIC_TEST_ONLY cases: compatible supply above demand; comparable supply deficit; wrong task/qualification scope; wrong region; no time-window overlap; part-time full-schedule-equivalent arithmetic; duplicate intermediary lineage; shared supervisor pool overclaim; unknown issuer/source authority; safety/payment support hold; mismatched demand denominator; and demand not yet placement-ready.

Each case includes a hand-authored expected disposition and numeric gap only where the inputs justify it.

## Baselines and metrics

Baselines: raw advertised-slot sum (negative control); first matching/nearest-site heuristic; simple eligible-offer sum without lineage/pool checks; candidate compatibility-gated arithmetic; independent exact hand arithmetic on tiny fixtures.

Report separately: false eligible-capacity rate; duplicate-capacity inflation; wrong-scope/region/out-of-window inclusion; shared-resource overcommit detection; full-time-equivalent capacity error; false numeric-gap/false-certainty rate; unknown/indeterminate preservation; input-order determinism.

## Acceptance gates

- 100% agreement with hand-calculated expected dispositions/bounds on the frozen tiny fixture.
- Zero inclusion from expression-only, stale, expired, revoked or uncommitted offers.
- Zero duplicate lineage inflation.
- Zero wrong-scope, wrong-region or out-of-window matches.
- Zero supply counted beyond supervisor/equipment or declared shared-pool limits.
- Zero numeric gap when denominator, task scope, hours basis or period is not comparable.
- Unknown stays indeterminate, never zero.
- Input-order permutation yields identical canonical decisions.
- Shared-resource conflicts are delegated to #214; this layer does not choose a winner or allocate slots.

## Claim ceiling

This is an offline synthetic accounting contract. It does not establish real employer capacity, a local or national placement gap, learner readiness, qualification, employment or causal impact. Operational use requires authorised source owners, compatible population/denominator definitions, student/worker safeguards and independent outcome verification.

## Canonical offer source boundary — 17 Dec 2026

The authoritative employer offer, capacity commitment, one-learner placement agreement and lifecycle-event domain is **Mycelix Craft**, not Sol Atlas. See [CRAFT-WIL-OFFER-001 #7032](https://github.com/Luminous-Dynamics/mycelix/issues/7032) / [draft PR #7033](https://github.com/Luminous-Dynamics/mycelix/pull/7033).

Sol Atlas #1030 is a synthetic analytical/qualification reference only. This composition layer consumes the read-only, privacy-minimized aggregate projection defined in [SA-WIL-INTEROP-001 #1034](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1034) / [draft PR #1035](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1035). It performs no learner-level matching and no offer mutation. #214 remains the sole shared-resource allocator; Craft #6694 owns individual advisory matching.

