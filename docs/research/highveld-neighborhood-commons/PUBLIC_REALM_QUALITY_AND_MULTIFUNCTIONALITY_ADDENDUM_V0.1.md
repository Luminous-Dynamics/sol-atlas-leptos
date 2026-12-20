# Public Realm Quality, Multifunctionality, and Commons Network Addendum v0.1

**Status:** documentation-only design addendum  
**Parent:** Sol-Atlas `SHARED-AMENITY-COMMONS-001 #940` / draft PR `#941`  
**Consumers:** CityMaker #549, reference district #615, CityMorph access #555, CPTED/safety #591, landscape performance #197, amenity spatial oracle #953, temporal opportunity oracle #957, service-opportunity resilience #961/#963, service-debt metrology #965/#968, education facility profile #1010/#1011  
**Cross-owner contract:** Mycelix `HOUSING-AMENITY-COMMONS-001 #6328` / draft PR `#6329`; Symtropy `CITYKIT-SYNTH-001 #3768`; Mycelix Living-City PR `#5035`

> This addendum does not create another amenity registry, route engine, booking engine, capacity solver, landscape ledger, safety score, governance system, or maintenance system. It adds a public-realm quality and multifunctionality lens to the existing provision comparison.

## 1. Why this addendum exists

The existing #940 comparison correctly asks where a service should be provided: privately, centrally shared, across distributed shared nodes, through a private/shared hybrid, or by external providers. The #941 benchmark, #953 spatial evaluator, #957 temporal evaluator, and Mycelix #6328/#6329 operating contract already divide the problem across the right owners.

A remaining design risk is to treat the number, area, distance, or nominal existence of amenities as a sufficient proxy for a good commons. A nearby space can still be unusable because it is unsafe, uncomfortable, inaccessible, closed, over capacity, socially exclusionary, poorly programmed, or unfunded for maintenance.

The design objective is therefore not "more amenities." It is **more reliably accessible, high-quality, useful community capability per whole-life rand and per unit of land**, without weakening public rights, resident privacy, safety, or ecological performance.

## 2. Research and standards baseline

Use these sources as complementary assessment frameworks, not as a new universal score:

1. **South African DHS/CSIR Neighbourhood Planning and Design Guide (Red Book).** Its public-open-space and neighbourhood-structure guidance recommends integrating open-space networks with stormwater infrastructure, locating local parks within walking distance, locating lively exchange spaces on active routes and quiet/restorative places in quieter areas, and considering fewer but larger multifunctional spaces where these can be maintained. This is a design trade-off, not a rule to centralize everything or remove local play access.
   - DHS Red Book landing page: https://www.dhs.gov.za/node/154
   - Section F, neighbourhood layout and structure: https://www.hssonline.gov.za/assets/docs/SECTION%20F_NEIGHBOURHOOD%20LAYOUT%20AND%20STRUCTURE.pdf
   - Section G, public open space: https://www.hssonline.gov.za/assets/docs/SECTION%20G_PUBLIC%20OPEN%20SPACE.pdf

2. **UN-Habitat City-Wide Public Space Assessment Toolkit.** Use its city-wide quantity/network lens: spatial distribution, connectivity, walking-distance accessibility, public-space quantity and per-capita indicators. Its cited 400 m and 1 km walking bands are reporting lenses in the toolkit, not universal legal thresholds or sufficient proof of accessibility.
   - https://unhabitat.org/knowledge/publications/city-wide-public-space-assessment-toolkit-a-guide-for-community-led-digital-inventory-and-assessment
   - Indicator overview: https://unhabitat.org/sites/default/files/2020/07/city-wide_public_space_assessment_guide_0.pdf

3. **UN-Habitat site-specific assessment.** Retain the five dimensions and 20 indicators: use/users, accessibility, amenities/furniture, comfort/safety, and green environment. Preserve the underlying indicator vector and observations; do not collapse it into one opaque quality score.
   - https://unhabitat.org/knowledge/publications/public-space-site-specific-assessment-guidelines-to-achieve-quality-public-spaces-at-neighbourhood
   - Guidelines PDF: https://unhabitat.org/sites/default/files/2020/07/final_pssa_v.1_reviewed_compressed.pdf

4. **Landscape Architecture Foundation Landscape Performance Series.** Select fit-for-purpose environmental, social, and economic metrics from its broad library (100+ metrics across 33 benefit categories); record method, baseline, scale, time, uncertainty, and evidence provenance for each chosen metric.
   - https://www.landscapeperformance.org/guide-to-evaluate-performance

5. **WHO urban green-space intervention review.** Treat health and social benefits as plausible, context-dependent outcomes that require local monitoring and inclusion. The review highlights multidisciplinary planning and the value of combining physical improvements with participation/engagement; it is not a guaranteed effect size for a particular development.
   - https://www.who.int/europe/publications/m/item/urban-green-space-interventions-and-health--a-review-of-impacts-and-effectiveness.-full-report

## 3. Spatial hierarchy: design a network, not a collection of leftover parcels

Use a context-dependent hierarchy. Do not hard-code a universal home count, plot ratio, or facility-to-population ratio into this profile.

- **Doorstep / residential cluster:** small shared thresholds, shaded seating, accessible play opportunities, garden edges, cycle parking, and quiet places. They should be overlooked and easy to maintain, but not substitute for public parks or accessible recreation.
- **Neighbourhood commons:** the everyday shared node or nodes for community rooms, study/work, active play, gardens, repair, food activities, and outdoor gathering. Use central, distributed, and hybrid alternatives in #940 rather than assuming one topology wins.
- **District / civic facilities:** larger sports, cultural, market, learning, health, and specialist facilities that serve multiple neighbourhoods. Evaluate public transport and safe walking/cycling connections, opening schedules, fees, and capacity.
- **External providers:** include verified public, nonprofit, cooperative, and commercial providers as separate provision alternatives. A directory entry or map point is not evidence of service availability.

For every scale, distinguish:
- publicly accessible public realm;
- resident/member shared property;
- invitation- or booking-controlled space;
- paid/commercial provision;
- restricted or regulated services.

Do not infer that resident ownership, a community vote, or a Mycelix membership record can change a public right, title, easement, or statutory access condition.

## 4. Facility and activity coverage

Use these as facility archetypes/capability families for completeness review. They are not requirements that every project must build.

| Family | Example capabilities | Important boundary |
|---|---|---|
| Green/public open space | play, rest, walking, informal gathering, nature contact | public access and maintenance responsibility must be explicit |
| Productive landscape | food growing, nursery, compost, outdoor learning | food yield, water source, soil safety and stewardship need separate evidence |
| Multipurpose pavilion / hall | meetings, meals, events, exhibitions, classes | simultaneous uses require occupancy, egress, acoustic and changeover checks |
| Learning and digital access | library, study, co-work, internet access, tutoring | quiet zones, opening hours, device/network support and affordability |
| Making and repair | tool library, repair café, workshop, fabrication classes | operator competence, training, guarding, ventilation, insurance and equipment lifecycle |
| Sport and movement | multi-use courts, fitness, dance, recreation | court capacity, accessible participation, lighting, noise and maintenance |
| Market and food commons | market stalls, community kitchen, food enterprise | food hygiene, operator approvals, cold chain and waste systems where applicable |
| Mobility and practical services | secure cycle parking, repair point, parcel lockers, shared mobility interface | security, accessible arrival, operating responsibilities and external transport interfaces |
| Care and support | non-clinical meeting, family support, mutual aid, community services | clinical/childcare or other regulated provision remains blocked absent qualified operator and statutory evidence |
| Blue-green infrastructure | shade, stormwater attenuation, infiltration, biodiversity, cooling | engineering and ecological performance must be independently evidenced |

## 5. Multifunctionality must be qualified, not assumed

A multipurpose space is not automatically a better space. Shared floor area can reduce duplicated capital, but incompatible activities can create noise, safeguarding, hygiene, fire/egress, privacy, structural, ventilation, accessibility, or operational conflicts.

For each proposed pair of activities, record one of:

- `CO_USE_COMPATIBLE`: concurrent operation is demonstrated within the declared occupancy and safety envelope;
- `TIME_SHARE_ONLY`: uses can share the asset at different times with validated setup, storage, cleaning, inspection, and changeover;
- `SEPARATION_REQUIRED`: physical or acoustic separation is required;
- `NOT_SUPPORTED`: the configuration is not qualified.

The compatibility determination must cite the relevant qualified authority/evidence. A generic "multi-use" label is not a safety or building approval. Scheduling and reservations remain with the owner-native service/booking system; Sol-Atlas only consumes the resulting qualified windows and capacity.

## 6. Performance model: retain a vector of outcomes

Compose the existing owners rather than reimplementing them.

### A. Distribution and access
- network walking/cycling/transit distance and generalized travel burden;
- 400 m / 1 km walking bands as descriptive reference bands where appropriate;
- P50, P90, and worst-decile access burden;
- step-free route coverage and barrier locations;
- eligible population and no-access/unknown population by declared cohort;
- time-bounded effective access, including service duration, opening windows, booking rules, fees, and complete schedule coverage;
- accessible capacity reachable, counted once per facility and never treated as allocated supply.

### B. Site quality and lived experience
- use and user diversity, observed only with lawful, proportionate, privacy-preserving methods;
- accessibility and universal-design barriers;
- condition and sufficiency of amenities/furniture, toilets, drinking-water provision, shade, lighting, signage, seating, bins, drainage and play equipment;
- thermal/visual/acoustic comfort and perceived safety by day/night;
- vegetation, canopy, biodiversity, permeable area, heat exposure and stormwater performance;
- resident-reported welcome, dignity, inclusion, usability and reasons for non-use.

Use participatory walks, accessible audits, seasonal observations, voluntary surveys, and aggregate counts. Do not introduce facial recognition, individual movement histories, or inferred sensitive attributes to measure "diversity" or safety.

### C. Service capacity and continuity
- asset-qualified service units available per declared time window;
- peak demand/capacity and wait/denial exposure;
- service availability by beneficiary scope;
- alternative/fallback facilities and common-cause dependencies;
- interruption duration, restoration time, and owner-attested stable recovery;
- facility closures, maintenance state, stale evidence, and unknown capacity.

### D. Whole-life economics
- capital, land opportunity cost, finance, staffing, energy, water, cleaning, consumables, insurance, security, maintenance, replacement, reserve, and end-of-life;
- cost per scheduled open service-hour and cost per accepted used service unit, reported separately;
- costs per eligible household and per actual recipient, reported separately;
- deferred maintenance, reserve adequacy, operator dependency, and handback cost;
- staff and volunteer/stewardship effort reported separately. Unpaid labour is not zero-cost capacity and must not silently replace skilled, statutory, or safety-critical work.

### E. Environmental and co-benefit accounting
- potable and non-potable water by source, quality, permitted use, and season;
- irrigation demand, stormwater retained/infiltrated, shade, canopy, biodiversity, waste and material flows;
- energy and embodied/operational carbon;
- food output only with a declared unit, period, beneficiary scope and source evidence;
- separate outcome quantities and uncertainty. Do not double-count cooling, runoff, biodiversity, food, or health benefits in a single aggregate value.

For interaction claims, reuse the four-counterfactual method in Mycelix Living-City PR #5035 (baseline, A-only, B-only, A+B) where a causal interaction is being tested. The result is a scenario comparison, not field causality unless the design and data support that inference.

## 7. Proposed qualification gates and research targets

These are proposed targets/hypotheses, not regulatory limits or measured achievements.

**Hard gates**
- 100% of benchmark alternatives bind the same population, service, functional unit, quality, period, access rules, cost boundary, and evidence scope; otherwise `NOT_COMPARABLE`.
- 100% of spaces counted as operational have owner/operator, lawful access basis, current service window, capacity evidence, emergency/closure procedure, and funded maintenance responsibility—or remain `UNKNOWN/BLOCKED`.
- Zero double-counted capacity, zero unknown/stale/wrong-scope inputs optimistically promoted, and zero public spaces silently relabelled as member-only.
- 100% of applicable step-free/accessibility and life-safety requirements are either verified or explicitly recorded as a barrier/unknown; no inferred pass.
- 100% of facility functions in a multifunctional schedule have a qualified compatibility disposition.
- 100% of lifecycle cost comparisons disclose staffing, cleaning, utilities, maintenance, replacement and reserve assumptions; volunteer labour is separate.

**Comparative research hypotheses**
- Test central, distributed, hybrid, private-duplication, and external-provider alternatives under matched demand and function, including phased occupancy and disruption cases.
- In contexts where a distributed/hybrid option is feasible, test the #940 P90 access-burden hypothesis against central-only provision without worsening any mandatory cohort floor.
- Quantify the trade between fewer/larger multifunctional spaces and distributed local access; do not assume one dominates.
- Seek lower whole-life cost per delivered service unit without reducing quality, inclusion, resilience, or access. Report the frontier, not one composite score.
- Report seasonal and time-of-day performance; annual averages must not hide heat, rain, darkness, or closed-hour failures.

## 8. Benchmark extensions to consider after v0.1

Do not change frozen #940/#953/#957 fixtures or expected results in this addendum. Proposed follow-on case families for owner review:

1. central hub is cheaper but creates a worst-decile access penalty;
2. small distributed parks improve local access but have unfunded maintenance;
3. a large multi-use commons co-locates stormwater, shade, play, food growing and gathering, with each physical benefit separately evidenced;
4. an outdoor event overlaps quiet study / residential acoustic constraints;
5. a workshop shares a hall only under time-separated safe changeover;
6. the community kitchen is accessible by location but unavailable during the household's usable hours;
7. a public park's route is formally short but has a missing step-free segment;
8. a facility is open but its capacity is already committed or under maintenance;
9. a nominally shared facility uses a member-only booking rule but is represented as public access;
10. volunteer caretaker time conceals the true operating cost and statutory maintenance duties;
11. a public-space improvement shifts risk or access barriers to adjacent streets/neighbourhoods;
12. sensor-rich observation improves energy management but crosses the privacy boundary.

Each case must identify the owning system, functional unit, evidence state, expected disposition, and claim ceiling. Cases remain synthetic until independently reviewed.

## 9. Owner map and integration rules

| Concern | Owner | Sol-Atlas role |
|---|---|---|
| Site/public-realm location, network, catchments, spatial alternatives | Sol-Atlas / CityMorph | canonical spatial comparison and distribution |
| Public-space quality / landscape performance | Sol-Atlas #197 and #591, with sourced site observations | project-specific indicator selection and evidence projection |
| Amenity asset, beneficiary, access policy, budget, reserve, maintenance, governance, handback | Mycelix #6328/#6329 | consume exact owner-native service/asset outputs |
| Booking/matching/allocation | Mycelix #5901 and applicable owner contracts | no booking or priority assignment in Sol-Atlas |
| Physical capacity, utilities and compatibility evidence | Symtropy #3768 and specialist qualified solvers | consume scoped accepted outputs |
| Household/asset/service design alternatives | Symthaea #6032 and relevant design owners | consume proposals; no self-authorization |
| Energy/water/food/material interaction and conservation | Mycelix Living-City #5035 and resource owners | consume source-scoped outcomes; no duplicate ledger |
| School/education facility | Sol-Atlas #1010/#1011 | reuse as a facility-specific profile |
| Reference district composition | Sol-Atlas #615/#616 | bind facility services into the same explicit district scope |

Do not treat a linked issue, schema, synthetic pass, UI, map marker, or calendar entry as a real operating facility or statutory approval.

## 10. Evidence ladder and claim ceiling

- **E0:** concept, design hypothesis, source inventory.
- **E1:** frozen synthetic cases with independently reviewed expected dispositions.
- **E2:** reproducible independent evaluator and exact-head receipt.
- **E3:** rights-cleared site data, professional review, operating authority and cost evidence.
- **E4:** inspected/commissioned physical space with instrumented accessibility, comfort, safety, water, energy and capacity tests.
- **E5:** sustained post-occupancy evidence across seasons, maintenance cycles, and resident experience.
- **E6:** replication across sites and tenure/governance models with matched functional units.

This addendum is E0 research/design documentation. It adds no live Johannesburg measurements, physical qualification, municipal approval, resident-consent evidence, or demonstrated cost/performance superiority.
