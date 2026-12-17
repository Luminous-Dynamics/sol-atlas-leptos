# LNEI Reference Dwelling and Service Spine v0.1

**Parent:** [LNEI-001 #1019](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1019)  
**Qualification work:** [LNEI-RESIDENTIAL-QUAL-001 #1023](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1023)  
**Design snapshot:** 17 December 2026  
**Status:** synthetic reference profile for test planning; not a parcel design, building plan or construction authorization

## 1. Purpose

Define a repeatable building-side installation envelope for comparing residential network architectures. The reference is designed to be adaptable to Johannesburg homes while remaining independent of any real property, resident or site.

This profile composes:
- Sol-Atlas #549 CityMaker and #694 household-service requirements;
- Sol-Atlas Highveld Keep #607 / draft PRs #608 and #610 for architectural families and evidence-bounded computational design;
- Symtropy #4181 / draft PR #4183 for maintainable building-service cassettes and segregated pathways;
- LNEI #1019 / draft PR #1020 for the network/energy interface;
- LNEI policy oracle PR #1021 for declared network-policy prerequisites;
- LNEI benchmark-contract PR #1029 for matched comparison and receipt completeness.

It does not create a second GIS, building simulator, router controller, identity provider, event ledger, energy solver or MEP ontology.

## 2. Reference archetypes

Keep standalone and multi-residential cases separate. Their access, ownership and network-service boundaries are not interchangeable.

### A. Standalone reference dwelling (synthetic)

Proposed test envelope: approximately 110 m² single-storey, three-bedroom dwelling with:
- living/dining area and kitchen;
- three bedrooms;
- one bathroom and a separate service/utility area;
- one principal pedestrian entrance and one service/yard route;
- a modest external occupied/patio zone for outdoor coverage tests.

This is a benchmark topology, not a claim that 110 m² is the average Johannesburg home. Actual floorplan geometry, wall assemblies, window/door positions, occupancy and radio-attenuation data must be frozen before testing.

Reference zones: living, kitchen, bedroom-1, bedroom-2, bedroom-3, hall/service, and declared outdoor service points. The benchmark fixture's two-zone example is a software fixture only; expand the real measurement profile before lab execution.

### B. Multi-residential reference (synthetic)

A small apartment / townhouse building with:
- a shared building service room and riser;
- separate private dwelling networks;
- optional shared building OT for pumps, lighting, ventilation or water systems;
- separate common-area services (intercom, access, fire/life-safety interfaces where professionally designed);
- independently governed ISP/WAN choices where feasible.

The landlord/operator network must not become a route into residents' private devices. Shared backhaul does not imply shared household credentials, household traffic inspection or consent to telemetry.

## 3. Physical network/service spine

The building should be network-ready, not antenna-everywhere.

### Service cabinet

Reserve a secure, ventilated and accessible cabinet in a dry service/utility zone. It should provide:
- fibre termination / ISP ONT location;
- router/firewall and resident-controlled local service gateway;
- structured-cabling patch field;
- replaceable Ethernet/PoE switch;
- labelled low-voltage distribution and protected power;
- optional small local compute/storage appliance;
- equipment inventory, cable labels, service clearances and safe isolation;
- separate mounting/space for any UPS/battery equipment according to manufacturer clearances and fire/electrical requirements.

Do not place the cabinet in a hot unventilated roof void or behind permanent finishes. Do not put mains wiring, batteries, RF cabling and SELV/data into an improvised shared enclosure. Qualified electrical/fire professionals must design segregation, isolation and protection.

### Wired backbone and endpoints

New-build candidate: Cat 6A structured copper runs for appropriate Ethernet/PoE links, with fibre where distance, isolation, bandwidth or lightning/potential-difference requirements justify it. Installation quality, channel length, bend radius, separation, termination and certification need to be inspected.

Candidate drops:
- ceiling/wall AP positions derived from an RF survey, not a universal count;
- fixed work/TV locations;
- local service controller and building OT endpoints;
- optional intercom/door station and optional security-device drops;
- service cabinet to roof/service zone conduit;
- accessible spare conduits and pull strings for replacement/future fibre.

For the matched B1/B2/B3 experiment, freeze the AP count, physical placement profile, channel plan and wired-backhaul condition. Do not give LNEI more APs, better placement or more capable clients and call the result a fair comparison.

### Antenna-ready roof/service zone

Provide a weatherproof, replaceable mounting provision and protected conduit. Do not install a radio by default.

Before fitting any external antenna/radio:
- freeze exact radio SKU, antenna model, antenna gain, cable and connectors, firmware and South African regulatory domain;
- calculate EIRP using transmitter power, antenna gain and feedline losses;
- obtain configuration-specific ICASA/type-approval and spectrum evidence or a documented applicable exemption;
- assess line of sight, Fresnel clearance, wind loading, corrosion, roof membrane penetration and maintenance access;
- have structural support, bonding/earthing, surge and lightning protection designed and inspected by qualified practitioners;
- assess RF exposure and EMC for the installed geometry when required.

No single mast height, antenna gain or RF-power target applies to every dwelling. Radio placement is justified only by a measured link budget and resident service need. An integrated/indoor AP is not replaced by a roof antenna merely for appearance.

## 4. Trust zones and resident authority

Minimum logical zones:
1. Resident personal devices.
2. Building OT / energy / thermal / water equipment.
3. Optional security devices.
4. Guest / temporary devices.
5. Landlord or estate operator systems.
6. Shared community services.
7. ISP / installer administration.

A VLAN alone is not a security boundary. Use explicit firewall policy and test inter-zone paths. Discovery protocols (including mDNS) must be selectively proxied only where needed. No WAN-exposed management or shared default credentials.

Resident consent is required for cameras, microphones, telemetry, external remote support, guest access, community network sharing and energy sharing. Consent must be revocable. No facial recognition by default. No indoor camera in bedrooms, bathrooms or other private spaces. Local controls must remain available during WAN, cloud, phone-app and radio failure.

Door egress, fire/life-safety functions and electrical isolation must never depend on WLAN, a cloud service, a mobile app, an AI decision or wireless power. They need appropriately designed independent manual/hardwired paths and professional approval.

## 5. Power and resilience profile

Separate the data plane, low-voltage endpoint power and household electrical installation.

- Fibre and Ethernet form the preferred fixed backbone.
- PoE powers supported APs/sensors/intercom endpoints only within the exact switch, cable, length, thermal and device-class budget.
- Household and high-power loads remain on compliant wired AC/DC distribution.
- Optional UPS/battery backup supports a deliberately declared set of low-power communications and local-control services.
- Essential controls retain safe local operation when the network is unavailable; network uptime is not a substitute for independent safety systems.

Do not freeze an arbitrary UPS size before exact equipment is selected. Measure wall-input watts at idle, normal and peak load; include ONT, router/firewall, switch conversion losses, APs, local services and any external radio. Then size usable battery energy, inverter/UPS losses, reserve and desired runtime from actual load and manufacturer limits.

Whole-network energy records must account for gateway, switching, APs and backhaul. If one physical device implements multiple roles, record each included role but count the device's electrical consumption only once.

## 6. Matched comparison rules

- B0: ISP gateway as actually supplied/installed. It is an **as-deployed service baseline**, not an equal-resource hardware comparator.
- B1: current commercial residential Wi-Fi 7 product family.
- B2: current enterprise WLAN product family (e.g. Ubiquiti, Aruba or Ruckus; exact locally available model and licence frozen at acquisition).
- B3: LNEI reference design, using current lawful radio equipment rather than assuming a new radio PHY.

B1/B2/B3 share:
- same dwelling geometry, wall/door construction and occupied measurement points;
- same declared client hardware, client software and workload;
- same WAN service and test-server location;
- same AP count and placement constraints;
- same channel plan, width policy and RF test environment;
- wired AP backhaul;
- same test schedule, data capture, calibration and evaluation criteria.

B0 is retained for real-world “what does the resident receive today?” context; any difference in AP count or installation is disclosed, not normalized away.

## 7. Test and evidence protocol

Use Broadband Forum TR-398 Issue 4 (TR-398i4) as the current in-force residential/SOHO AP performance reference where its scope applies. Use an authorized copy, record exact executed clauses and deviations, and do not label a partial/adapted campaign as full TR-398i4 conformance.

Extend this with resident-service tests:
- per-room application goodput, latency, jitter, loss and roaming interruption;
- peak concurrent use and slow/fast client fairness;
- RF contention and neighbouring-network interference;
- WAN, DNS, cloud, gateway, AP, PoE switch, backhaul and mains/backup-power failures;
- local control availability with WAN/cloud absent;
- actual firewall negative-control tests with packet captures;
- complete network energy measurement;
- commissioning, repair, device replacement, firmware support and lifecycle cost.

Retain the LNEI evidence levels E0-E5. Vendor datasheets, caller-declared policy oracle output, synthetic tests, simulation, bench measurements, installed field results, type-approval evidence and independent replication remain distinct.

## 8. Initial equipment schedule (not a procurement BOM)

| Subsystem | Reference function | Selection rule |
|---|---|---|
| Fibre ONT / WAN handoff | ISP connection | ISP and access technology dependent |
| Router/firewall | Resident network boundary | Local management, updates, no WAN admin |
| Managed switch | Structured network / PoE | Exact endpoint budget, thermal and VLAN capability |
| Wi-Fi 7 APs | Indoor mobility | Install only after survey; freeze SKU, firmware and region |
| Structured cabling | Fixed backbone | Certified installation and test reports |
| Local service host | Local services, logging, recovery | Optional; keep essential safety independent |
| UPS / battery | Critical low-voltage continuity | Size from measured load and runtime requirement |
| Roof antenna mount/conduit | Future radio placement | Passive mounting provision until link-budget need exists |
| Optional outdoor radio | Fixed wireless backhaul | Site-surveyed; exact ICASA/type approval and EIRP review |
| Optional Thread/Matter border router | Supported low-power device fabric | Use only for qualified/needed devices; no new protocol stack |
| Metering | Whole-network energy | Calibrated meter and declared electrical boundary |

No brand/model is pre-selected in this design profile. Procurement must use current South African availability, full installed price, type-approval evidence, support lifetime, firmware update policy, warranty and replacement parts.

## 9. Acceptance and claim limits

This document is an E0/E1 synthetic reference-design profile. It does not establish:
- representative Johannesburg home geometry or radio propagation;
- actual AP count, coverage or capacity;
- any vendor's product legality or type approval;
- RF exposure or EMC compliance;
- electrical, fire, structural, lightning or building-plan compliance;
- a secure or safe installed network;
- energy savings, resilience runtime or lifecycle cost;
- LNEI superiority over commercial products.

Those claims require exact products, site-specific professional design, matched measurements, owner consent, calibrated instruments, raw evidence and independent review.
