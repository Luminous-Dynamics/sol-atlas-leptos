# LNEI-001 — Luminous Network & Energy Interface v0.1

**Parent issue:** [LNEI-001 #1019](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1019)  
**Programme parents:** Sol-Atlas #549, #694, #837; Symtropy #2721, #4181  
**Status:** research/design contract; no product, installation, RF, electrical, security or regulatory qualification claimed  
**Initial context:** Johannesburg / Gauteng, South Africa; reusable beyond this region  
**Release evidence:** documentation + machine-readable benchmark contract only

## 1. Mission

Make each JPC dwelling and facility **network-ready by design** while preserving resident autonomy, privacy, offline operation, maintainability, and legal operation in South Africa.

LNEI defines the physical installation envelope, role-based technology architecture, owner interfaces, resident security and privacy requirements, radio-selection rules, and matched-service benchmark.

LNEI does **not** implement a new Wi-Fi stack, mesh protocol, smart-home controller, identity provider, electrical ledger, microgrid solver, GIS, building simulator or generic network orchestrator.

## 2. Core paradigm shifts

| Conventional approach | LNEI approach | Test |
|---|---|---|
| Add a router after construction | Design connectivity as a building service | Retrofit cost, cable routes, access and replacement |
| Install antennas ad hoc | Provide an antenna-ready service zone; fit radios only when justified | Site survey, link budget and actual service benefit |
| Maximise PHY rate / RSSI | Optimise resident-facing services and per-room experience | Application goodput, p95 latency, jitter, loss and coverage |
| Wireless mesh as the default backbone | Fibre / structured copper first; wireless links for mobility or difficult last-mile routes | Matched topology and outage tests |
| Cloud-dependent smart home | Local-first controls and graceful degradation | WAN/cloud failure exercises |
| One flat LAN | Explicit trust zones and resident-controlled sharing | Adversarial lateral-movement tests |
| RF as a household power substitute | Wired electrical distribution; PoE for appropriate endpoints; near-field charging for defined use cases | Metered energy and efficiency |
| Vendor owns the home data | Resident-controlled data, permissions, retention and portability | Consent, revocation and export tests |

## 3. Reference architecture

```text
                     Optional community / ISP point of presence
                                     |
                          fibre or qualified fixed wireless
                                     |
+--------------------------- dwelling boundary --------------------------+
|                                                                          |
|  Fibre ONT / WAN ---- Router / firewall ---- Wired core switch           |
|                              |                 |       |                 |
|                         Local services      PoE APs  PoE sensors         |
|                         / automation          |       |                 |
|                              |             Wi-Fi 7  Thread/Matter        |
|                              |                 |       |                 |
|                     Resident-controlled      mobile  low-power          |
|                     local control plane      clients devices            |
|                                                                          |
|  Optional external antenna mount / replaceable radio module              |
|  Separate low-voltage / data and mains pathways; bonding / surge design  |
|  Wired AC/DC + solar/storage + optional PoE + defined inductive docks    |
+--------------------------------------------------------------------------+
```

### 3.1 Wired foundation

- Fibre is preferred for WAN/backhaul where available.
- Use structured cabling and wired Ethernet backhaul for fixed APs, service endpoints and future expansion.
- Consider Cat 6A (or justified fibre) for new-build backbone runs; verify channel length, termination, EMC and installation quality.
- Provide service cabinet ventilation, clearance, labels, isolation and replacement access.
- Separate mains and SELV/data pathways according to applicable electrical and fire requirements.
- Use PoE for appropriately powered endpoints only. IEEE 802.3bt Type 4 is specified up to 90 W PSE output and approximately 71.3 W at a powered device in the common power budget; cable, length, temperature, switch budget and device class matter.
- Household and high-power equipment remain on compliant wired electrical distribution installed by qualified persons.

### 3.2 Antenna-ready service zone

Provide a **mounting provision, not a mandatory transmitter**:
- weatherproof and corrosion-resistant attachment point;
- structurally assessed substrate and wind loading;
- accessible, replaceable mast/bracket;
- suitable conduit to the service cabinet, with pull access and bend radius;
- bonding, earthing, surge and lightning protection designed by qualified professionals;
- RF separation from occupants, sensitive equipment and other antennas based on actual design;
- clear line-of-sight survey for any external point-to-point link;
- equipment label, radio SKU, antenna model, gain, orientation, cable loss, EIRP calculation and approval evidence.

Do not prescribe one universal mast height or antenna gain across product ranges. Site, structure, link budget, spectrum conditions and equipment certification determine the final configuration.

### 3.3 Radio roles

| Radio / protocol | Primary job | LNEI treatment |
|---|---|---|
| Wi-Fi 7 / IEEE 802.11be | High-throughput resident LAN | Current high-performance WLAN candidate; wired AP backhaul preferred |
| Wi-Fi 8 / IEEE P802.11bn | Future WLAN reliability | Watch only while standard remains in development |
| Thread 1.4 | Low-power IPv6 mesh for supported devices | Candidate sensor/actuator fabric; not a broadband backhaul |
| Matter 1.6 | Application interoperability for supported smart-home devices | Preferred interoperability option where device capabilities fit; does not replace local security or control ownership |
| BLE / NFC | Setup, commissioning and proximity | Optional; commissioning must be authenticated |
| LoRaWAN / sub-GHz | Sparse, long-range, low-rate telemetry | Optional after local spectrum, gateway availability, coverage, duty-cycle and security checks |
| Fixed wireless PTP/PtMP | Alternative backhaul where fibre unavailable | Site-surveyed and legally qualified; do not make inter-home meshing the default ISP design |
| RF energy harvesting | Tiny sensor power budgets | Research only; no room-scale or appliance power claim |

Wi-Fi 7 can use 2.4/5/6 GHz where supported and legally configured. Do not assume that every 6 GHz device, outdoor AP or high-gain antenna is permissible in South Africa. The lower 6 GHz 5925–6425 MHz band is listed by ICASA for WAS/RLAN subject to the applicable Annexure B exemption conditions and technical restrictions.

IEEE P802.11bn (Wi-Fi 8 / Ultra High Reliability) is in development; do not design a building around unreleased features. IEEE P802.11bp Ambient Power Communication has reached an initial working-group ballot for D1.0, but it remains a draft/standards-development track, not a generally deployable household power standard.

## 4. Product-range implementation

| JPC range | Passive provision | Default installed radio |
|---|---|---|
| Essential | Service cabinet, fibre/structured-cable path, one antenna-ready roof/wall route | ISP gateway + one wired AP only when needed |
| Courtyard | Cabinet, two or more wired AP drops, antenna-ready route and service access | Wi-Fi 7 AP(s); Thread/Matter border router if required |
| Estate | Multiple AP zones, structured backbone, external service zone, separate utility/security zones | Managed WLAN with redundant backhaul options |
| Living | Shared riser/fibre, per-dwelling logical/physical isolation, shared antenna/service zone | Shared building core and resident-isolated AP/service |
| Commons | Protected comms room, diverse backhaul, secure equipment zone, outdoor coverage plan | Managed network with community operator governance |

No range should install redundant radios, cameras or sensors without a resident/service requirement and a maintenance owner.

## 5. Security and resident sovereignty

### 5.1 Trust zones

Minimum logical separation:
1. Resident personal devices.
2. Building OT (HVAC, thermal storage, water pumps, meters and environmental controls).
3. Security systems (optional alarm, intercom and cameras).
4. Guest / temporary access.
5. Landlord or estate operator management.
6. Community / shared services.
7. Service-provider / installer management.

A VLAN is not by itself a security guarantee. Apply firewall policy, identity, least privilege, secure commissioning, update provenance, logging and periodic review. Restrict multicast forwarding and mDNS reflection to explicit service needs.

### 5.2 Mandatory controls

- Unique credentials; no shared default passwords.
- Strong authenticated administration; MFA for remote/privileged management where available.
- No publicly exposed router/AP administration.
- WPA3 where supported; backward-compatible modes documented and risk-assessed.
- Secure boot and signed firmware/update mechanisms where supported; vendor support lifetime recorded.
- SBOM / component inventory for LNEI-manufactured equipment.
- Patch, vulnerability-reporting, backup and recovery policy.
- Resident opt-in for external remote support, device telemetry, cameras, microphone, network sharing and energy sharing.
- No facial recognition by default; no indoor camera in private spaces as a standard feature.
- Local controls continue during WAN, DNS, cloud, mobile-app and radio outages.
- Manual egress and safe access never depend on WLAN, power beaming or a vendor cloud.
- Shared-building admin does not imply access to residents' personal LAN or personal data.
- Equipment reset, credential revocation, ownership transfer and decommissioning procedures.
- RF exposure and EMC measured/assessed for the installed configuration as required by law and applicable standards.

### 5.3 Failure and recovery modes

Test ISP loss, gateway failure, AP failure, PoE switch failure, one power domain lost, cloud outage, credential revocation, rogue AP, replay, device theft, DNS failure, mesh partition and restoration from backup.

Safety-relevant local functions must have a qualified independent fallback. A wireless sensor or AI recommendation is not the sole authority for door egress, fire/life safety, pump protection or electrical isolation.

## 6. Wireless energy boundaries

| Technology | Approved initial use | Prohibited inference |
|---|---|---|
| PoE | APs, sensors, selected access/edge devices within budget | Not whole-home power |
| Inductive / resonant near-field | Defined docks, counters, furniture and robots | Not room-scale power |
| RF harvesting | Low-duty-cycle sensors after measured energy-budget proof | Not reliable phone/appliance charging or home supply |
| Far-field RF power | Research-only with a complete safety/regulatory case | No occupant-area transmitter or power-utility claim |

For each wireless power prototype record DC input, coil/antenna drive power, delivered DC at receiver, end-to-end efficiency, distance, alignment, duty cycle, standby draw, thermal rise, foreign-object detection, fail-safe response, RF exposure and EMC. Test receiver absence, misalignment, metallic object, device identity failure, revoked session, communication loss and sensor fault.

## 7. South African legal and regulatory gates

- Use ICASA National Radio Frequency Plan 2026 and current Radio Frequency Spectrum Regulations / Annexure B for every radio configuration.
- Equipment type approval is generally required under section 35 of the Electronic Communications Act unless a specific exemption applies.
- Licence-exempt apparatus must still obey all band-specific power, antenna, indoor/outdoor, EMC and safety requirements.
- Distinguish an internal private electronic communications network from resale/provision of electronic communications services or operation of a shared community ISP. ICASA identifies PECN, ECS and small-network exemptions; obtain jurisdiction-specific professional advice before operation, resale or public offering.
- Verify building/electrical/fire requirements, lightning protection and structural support with relevant professionals.
- Do not treat a foreign certification mark or datasheet as South African type approval.

## 8. Competitive baseline and test method

### Baseline classes

- B0: ISP-supplied all-in-one gateway.
- B1: commercial wired-backhaul Wi-Fi 7 residential AP / mesh system.
- B2: enterprise WLAN solution (e.g. current Ubiquiti UniFi Enterprise Wi-Fi 7; Aruba or Ruckus candidate subject to exact SKU and licensing).
- B3: LNEI reference architecture.

Exact SKU, antenna, firmware, licences, switch, cabling, controller and support period must be frozen before testing. Compare matched floor area, wall materials, client mix, WAN service, AP count/budget and channel plan.

### Required outcomes

- Room/zone service coverage with spatial heatmap; never use average RSSI alone.
- Per-client and aggregate application goodput; distinguish LAN from WAN.
- p50/p95/p99 latency, jitter, packet loss, roaming interruption and concurrent-client distribution.
- Multi-AP airtime fairness and interference/coexistence performance.
- Local control availability while WAN/cloud is absent.
- Service recovery time after AP/router/power/backhaul failure.
- Energy Wh/day and idle watts for the full residential network.
- Installation and maintenance labour, equipment count, lifecycle cost and replacement complexity.
- Security negative controls and RF compliance evidence.
- For community backhaul: latency, availability, capacity, outage recovery, coverage equity and transparent operating cost.

### Proposed targets — hypotheses, not achieved results

- At least 95% of declared occupied indoor points meet the preregistered application-service floor in the reference test plan.
- Local interactive control-flow p95 latency below 30 ms under declared load, not including internet latency.
- Supported roaming-client interruption p95 below 150 ms on the frozen client set.
- Zero successful unauthorized cross-zone flows in the declared negative-control corpus.
- Every deployed device has a known owner, support status, firmware revision, update route and recovery/reset path; unknowns block operational handover.
- Local essential service control survives WAN/cloud failure.
- All radio configurations meet current ICASA and exposure/EMC requirements before deployment.
- No wireless-power efficiency target is set until the product use case and safe exposure envelope are fixed; report measured end-to-end efficiency instead.

## 9. Work packages

**P0 — specification and design**
- Freeze physical service-spine and roof antenna interface.
- Freeze trust-zone and resident-control model.
- Build radio/product selection register with South African type-approval status.
- Freeze the matched benchmark and service thresholds.

**P1 — reference-house prototype**
- Install fibre/structured-cable service cabinet and wired-backhaul Wi-Fi 7.
- Integrate a Thread/Matter sensor subset where justified.
- Run WAN/cloud outage, segmentation, credential revocation and power-failure exercises.
- Record whole-system energy and maintenance effort.

**P2 — shared building / Commons**
- Validate riser, tenant isolation, shared antenna zone and operator boundaries.
- Study community-owned/cooperative network operations alongside licensed ISP backhaul.
- Test coverage and affordability, not just RF performance.

**P3 — wireless-power research**
- Near-field charging dock demonstrator.
- RF-harvesting sensor budget demonstrator.
- Track P802.11bp until ratified, products exist and South African use is qualified.

## 10. Owner boundaries

- **Sol-Atlas:** spatial projection, site evidence, dwelling/facility requirements and benchmark presentation.
- **Symthaea:** candidate architecture/research recommendations and uncertainty-aware experiment selection; not self-authorizing network/energy changes.
- **Symtropy:** deterministic physical/network/energy scenarios only where model equations and scope are declared; no assertion that a simplified model is a field measurement.
- **Mycelix:** identity, consent/authority, provenance, revocation and evidence receipts; no second router controller or energy ledger.
- **Luminous Platform:** product lifecycle, BOM, firmware/SBOM and manufacturing/commissioning records.

## 11. Public standards and industry references

- ICASA NRFP 2026: https://www.icasa.org.za/legislation-and-regulations/national-radio-frequency-plan-2026
- ICASA type approval: https://www.icasa.org.za/pages/type-approval
- ICASA service licensing and exemptions: https://www.icasa.org.za/pages/services-licencing
- ICASA lower 6 GHz release (5925–6425 MHz): https://www.icasa.org.za/news/2023/icasa-releases-more-spectrum-for-wi-fi-services-in-the-lower-6ghz-band
- IEEE 802.11 working group / Wi-Fi 8 and ambient-power status: https://www.ieee802.org/11/index.shtml
- IEEE P802.11bp ambient power communication: https://standards.ieee.org/ieee/802.11bp/11592/
- CSA Matter 1.6 release (17 June 2026): https://csa-iot.org/newsroom/matter-1-6-enables-more-intuitive-setup-multi-ecosystem-experiences-and-context-driven-control/
- Thread 1.4 release: https://www.threadgroup.org/newsroom/blog/thread-14-paves-the-path-for-smart-devices-to-work-together-regardless-of-their-ecosystem-or-manufacturer
- Ethernet Alliance IEEE 802.3bt overview: https://ethernetalliance.org/wp-content/uploads/2019/12/WP_EA_Overview8023bt_V2p1_FINAL.pdf
- ICNIRP/ITU-T K.91 exposure assessment guidance: https://www.itu.int/epublications/publication/itu-t-k-91-2024-01-guidance-for-assessment-evaluation-and-monitoring-of-human-exposure-to-radio-frequency-electromagnetic-fields
- Zenzeleni community-network ownership model: https://zenzeleni.net/our-model/
- Ubiquiti UniFi Enterprise Wi-Fi 7 lineup: https://ui.com/wifi/enterprise

## 12. Claim ceiling

This document is a design and benchmark proposal. It does not establish radio legality for any unexamined model, ICASA type approval, RF exposure compliance, network performance, building code compliance, cyber-security certification, microgrid approval or safe wireless power. Synthetic tests, protocol conformance and vendor specifications are separate from installed field evidence and independent replication.
