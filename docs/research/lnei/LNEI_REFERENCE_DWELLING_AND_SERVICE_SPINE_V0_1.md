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

### A1. Conceptual room / AP / measurement topology

This is a zone diagram for test planning only; it is not a dimensioned floor plan or a radio-propagation prediction.

```mermaid
flowchart TB
  subgraph Home["Standalone reference dwelling — conceptual"]
    subgraph Public["Day / public rooms"]
      L["Living + dining\nP01"]
      K["Kitchen\nP02"]
    end
    subgraph Private["Private rooms"]
      B1["Bedroom 1\nP03"]
      B2["Bedroom 2\nP04"]
      B3["Bedroom 3\nP05"]
    end
    H["Hall / service route\nP06"]
    U["Utility / service cabinet"]
    O["Patio / yard\nP07 optional"]
    AP1["Wired AP-1\nLiving ceiling"]
    AP2["Wired AP-2\nHall / bedroom wing"]
    L --- K
    L --- H
    H --- B1
    H --- B2
    H --- B3
    U --- H
    AP1 --- L
    AP2 --- H
    O --- L
  end
  ISP["Fibre / ISP handoff"] --> U
  RF["Optional external radio\nonly after link budget + approvals"] -.-> U
```

The two-AP arrangement is a frozen comparison hypothesis, not a recommendation for every 110 m² house. A real installation uses the construction drawings, cable routes, AP orientation, local channel conditions and a site survey to determine coverage. If two APs cannot meet the declared service floors, the benchmark must record that result rather than quietly adding an AP only to the LNEI arm.

### A2. Reference data path

```mermaid
flowchart LR
  F["Fibre / ISP ONT"] --> R["Resident router / firewall"]
  R --> S["Managed Ethernet / PoE switch"]
  S --> A1["AP-1"]
  S --> A2["AP-2"]
  S --> W["Fixed work / TV / local host"]
  S --> OT["Building OT gateway"]
  S --> SEC["Optional security zone"]
  R --> DNS["Local DNS / local control services"]
  M["Independent metering"] -.-> S
  M -.-> R
  P["UPS / protected backup supply"] -.-> R
  P -.-> S
  RF["Optional roof radio / fixed wireless"] -.-> R
```

The diagrams intentionally keep mains distribution, battery systems, fire/life-safety circuits and any external radio installation under their own qualified design authorities. The LNEI network diagram is not a wiring diagram or installation instruction.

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

## 10. Current SOTA comparator candidates (17 December 2026 snapshot)

These are acquisition candidates, not selected products or verified compliant installations. Freeze exact local SKU, regulatory domain, hardware revision, firmware, antenna, support and type-approval evidence at acquisition.

| Role | Candidate | Published capability snapshot | Why it belongs in the comparison |
|---|---|---|---|
| B1 consumer/residential | TP-Link Deco BE85 (South African TP-Link product page) | Wi-Fi 7 BE19000 tri-band, 12 streams, optional Ethernet backhaul, 10 GbE-class ports | A current whole-home mesh benchmark with local-market product documentation |
| B2 enterprise WLAN | Ubiquiti UniFi E7 | Wi-Fi 7, 10 spatial streams, 10 GbE + 1 GbE ports, PoE++ and 43 W maximum power consumption on manufacturer spec | A currently listed South African enterprise AP candidate |
| B2 alternate | RUCKUS R770 | Wi-Fi 7 tri-radio, 8 streams (2x2 / 4x4 / 2x2), published combined maximum PHY 12.22 Gbit/s, 10 GbE uplink | High-end enterprise comparator; local exact SKU, support and quotation still required |
| B2 alternate | HPE Aruba Networking AP-735 (SKU SOH13A in the cited US datasheet) | Wi-Fi 7 triple 2x2 radio, up to 14.4 Gbit/s published peak, dual 5 GbE ports, 6 GHz support | Useful enterprise comparator candidate; South African SKU/configuration and approval remain unverified |
| B3 LNEI architecture | Initial controlled candidate: two Ubiquiti E7 APs, same exact AP SKU/firmware as B2 | Same radios and AP placement as B2; differ only in declared LNEI service-spine, local network boundary, power resilience, observability and commissioning architecture | Isolates the building/network architecture contribution from a different Wi-Fi PHY |

Manufacturer / local references:
- TP-Link South Africa Deco BE85: https://www.tp-link.com/za/home-networking/deco/deco-be85/
- Ubiquiti E7 technical specification: https://techspecs.ui.com/unifi/wifi/e7?subcategory=wifi-enterprise
- South African distributor listing for E7 (stock/price subject to change): https://nexgencomputing.co.za/collections/ubiquiti-access-points/products/ubiquiti-unifi-wifi-7-enterprise-tri-band-ap
- RUCKUS R770 product support: https://support.ruckuswireless.com/products/217-ruckus-r770
- HPE Aruba AP-735 datasheet (US variant): https://www.hpe.com/psnow/generateDDS/HPE%20Aruba%20Networking%20AP-735%20%28US%29%20Tri%20Radio%202x2%20Wi-Fi%207%20Internal%20Antennas%205-pack%20Campus%20Access%20Point%20data%20sheet-PSN1014839288ILEN.pdf

### Important comparison design

B2 and B3 should initially use the same E7 AP hardware and firmware, with the same count, placement, wired backhaul, channel plan, client population and workloads. B3 can then differ in the LNEI physical service spine, local gateway/firewall policy, trust-zone design, local-first services, backup power boundary and resident-controlled commissioning. This deliberately tests whether LNEI improves service continuity, privacy, energy, installation, recovery and lifecycle outcomes without claiming to have invented a better radio.

B1 remains a distinct consumer mesh product comparison; use wired Ethernet backhaul for the matched test. B0 remains the actual as-deployed ISP baseline and is clearly labelled unmatched if its AP count/backhaul differs.

### South African 6 GHz qualification

ICASA publicly states that lower 6 GHz RLAN/Wi-Fi use is licence-exempt over 5925–6425 MHz under the relevant Annexure B amendment, while equipment type approval, EMC and safety requirements continue to apply. This does **not** mean every 6 GHz-capable foreign SKU, channel width, antenna or power configuration is automatically permitted. Freeze country code, channel, bandwidth, EIRP, antenna, firmware and type-approval evidence for the exact installed product. Sources:
- ICASA lower 6 GHz notice (23 May 2023): https://www.icasa.org.za/news/2023/icasa-releases-more-spectrum-for-wi-fi-services-in-the-lower-6ghz-band
- ICASA type approval: https://www.icasa.org.za/pages/type-approval
- ICASA NRFP 2026 notice: https://www.icasa.org.za/news/2026/icasa-publishes-an-updated-national-radio-frequency-plan-2026

Vendor peak PHY rates, claimed coverage area and maximum client counts are not acceptance criteria. The matched campaign uses authorized TR-398i4 procedures where applicable, then reports per-room/per-client application goodput, latency, jitter, loss, roaming, outage behaviour, whole-network Wh/day, security outcomes, repair time and ZAR lifecycle cost.

## 11. Luminous owner composition — expanded 17 December crosswalk

- Sol-Atlas [#549 CityMaker](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/549), [#694 Highveld Household Service](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/694), [#837 Home Appliance Integration](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/837): resident-defined home service context, physical dwelling interfaces and service composition.
- Sol-Atlas [#607 Highveld Keep](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/607) / [PR #608](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/608) / [PR #610](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/610): synthetic architectural families, site/climate uncertainty, package integrity and safety review gates.
- Sol-Atlas [#593 Heat Retrofit Atlas](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/593), [#611 Weather Qualification](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/611), [#633 In-Use Outcomes](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/633): climate inputs, retrofit mapping and post-occupancy performance.
- Symthaea [#10322 HOME-SVC-001](https://github.com/Luminous-Dynamics/symthaea/issues/10322): verified, repairable household-service appliance portfolio. Its [#10329 HeatBank](https://github.com/Luminous-Dynamics/symthaea/issues/10329), [#10330 AirCare](https://github.com/Luminous-Dynamics/symthaea/issues/10330), [#10341 household-service metrology](https://github.com/Luminous-Dynamics/symthaea/issues/10341), [#10342 household-utility coordination](https://github.com/Luminous-Dynamics/symthaea/issues/10342), [#10358 repair qualification](https://github.com/Luminous-Dynamics/symthaea/issues/10358) and [#10445 service continuity](https://github.com/Luminous-Dynamics/symthaea/issues/10445) are direct owners of the corresponding appliance/service and measurement problems.
- Symtropy [#4181 Aboveground Service Cassette](https://github.com/Luminous-Dynamics/symtropy/issues/4181) / [PR #4183](https://github.com/Luminous-Dynamics/symtropy/pull/4183): reusable physical service spine, segregated utilities, maintainability, installation and commissioning.
- Symtropy [PR #8148 REVERIE](https://github.com/Luminous-Dynamics/symtropy/pull/8148): occupant exposure, multi-person comfort/fairness, moisture-safe controls, local-first operation and measured whole-system energy.
- Symtropy [PR #8057](https://github.com/Luminous-Dynamics/symtropy/pull/8057): first-law boundary semantics; reuse for actual network and building energy accounting rather than creating a second scalar "efficiency" ledger.
- Mycelix [#5149 construction provenance](https://github.com/Luminous-Dynamics/mycelix/issues/5149), [#2328 Hearth physical-effect admission](https://github.com/Luminous-Dynamics/mycelix/issues/2328) and [#2879 Home Assistant/Matter integration](https://github.com/Luminous-Dynamics/mycelix/issues/2879): construction/device provenance, resident authority and bounded local execution. Do not add a second identity provider, home automation controller or authorization engine.

LNEI owns only its building-side network/antenna/energy interface, explicit trust-zone and network service requirements, matched comparison protocol and the narrow benchmark manifest checker. The responsible physical/system owners retain their own authority and qualification boundaries.

## 12. Resident security, privacy and OT qualification profile

Security is a resident-safety and service-continuity property, not a premium add-on. It must be designed into the physical cabinet, logical architecture, firmware lifecycle, installer workflow and household operating procedures.

### 12.1 Complementary standards and guidance

| Reference | Appropriate LNEI use | Important limitation |
|---|---|---|
| NISTIR 8259 R1 (2026) | Manufacturer security-support activities before sale and across support lifecycle | Guidance, not South African law or certification |
| NISTIR 8259A / 8259B | Device cybersecurity capabilities and non-technical manufacturer/support capabilities | Baselines to tailor; do not imply all devices meet them |
| ETSI EN 303 645 V3.1.3 (2024-09) | Consumer IoT baseline for connected home devices and their services | Consumer IoT scope; not a complete building-OT or network-security programme |
| IEC 62443-4-2:2019 + COR1:2022 | Component-level technical security requirements for building OT / automation components where applicable | Does not by itself qualify the full deployed system or assign a system security level |
| IEC 62443-2-1:2024 | Asset-owner security programme for managed building/estate/community OT | Requires an actual operating programme, not just a device checklist |
| NIST CSF 2.0 | Organisation-level cyber-risk governance and communication | Outcome framework; does not prescribe or certify implementation |

Sources:
- NISTIR 8259 series: https://www.nist.gov/itl/applied-cybersecurity/nist-cybersecurity-iot-program/nistir-8259-series
- ETSI EN 303 645: https://www.etsi.org/deliver/etsi_en/303600_303699/303645/03.01.03_60/en_303645v030103p.pdf
- IEC 62443-4-2: https://webstore.iec.ch/en/publication/34421
- IEC 62443-2-1: https://webstore.iec.ch/en/publication/62883
- NIST CSF 2.0: https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20

### 12.2 Non-compensatory resident requirements

- No default/shared credentials; unique commissioning and administrative credentials.
- No WAN-exposed router/AP/controller administration.
- MFA for privileged remote management where supported; local administrator access remains resident-controlled.
- Separate resident, guest, building OT, optional security, landlord/operator and service-provider trust zones; firewall policy is tested, not inferred from VLAN creation.
- No cloud-only essential local controls; internet, DNS, vendor cloud, mobile app and individual AP failures are tested.
- Local owner-approved manual access and safe egress never depend on WLAN, cloud, mobile phone, an AI model or RF power.
- Secure boot, signed updates, anti-rollback and supported recovery are preferred product requirements where the equipment provides them; unsupported capabilities are recorded, not silently assumed.
- Every device has an identified owner, exact model/revision, firmware, support end date or support policy, update route, vulnerability disclosure channel, recovery/reset path and end-of-life handling. Missing values remain Unknown and block handover.
- Installer/service-provider permissions are time-bounded, task-scoped and revocable. Building operator access does not imply resident LAN or personal-data access.
- Telemetry, cameras, microphones, remote support, guest sharing and energy/network sharing are separately opt-in and revocable. No facial recognition by default.
- Local event logs are minimised, access-controlled, time-bounded and exportable by the resident or lawful operator. Do not create resident traffic inspection or household behaviour analytics as a default feature.
- Service cabinets, outdoor radios, roof mounts, batteries and utility isolation points are protected from casual tampering but remain serviceable and do not obstruct emergency access.

### 12.3 Threat and negative-control set

The physical pilot should include controlled tests for:
- unauthorized resident-to-OT, guest-to-resident, operator-to-resident, and security-to-personal-device flows;
- rogue access point / unauthorized gateway / device impersonation;
- default credential, weak commissioning, replayed credential and revoked administrator;
- expired, unsigned, downgraded or unsupported firmware; failed update and recovery;
- vendor-cloud, DNS, internet and mobile-app outage;
- stolen/resold device and household ownership transfer;
- technician access after the maintenance window expires;
- AP compromise or PoE-switch failure while local utility services remain isolated;
- denial of telemetry/camera consent and revocation of previously granted consent.

Acceptance is zero successful unauthorized cross-zone flows in the frozen test corpus, with raw packet captures and declared enforcement points. This is a finite test result, not proof of universal security. Any observed unauthorized success blocks the security gate.

### 12.4 Physical and cyber common-mode failures

Treat a shared service cabinet, central switch, router, roof radio, UPS or controller as a potential common-mode failure. Document which services are lost when each is disconnected or compromised. A single central controller must not become the sole authority for emergency egress, fire alarm, fire separation, electrical protection, pump overpressure or other life-safety functions.

A security control that makes a building impossible to exit, or a privacy feature that disables a necessary safety alert, is unacceptable. Physical safety and statutory approval remain with qualified professionals and the relevant authorities.
