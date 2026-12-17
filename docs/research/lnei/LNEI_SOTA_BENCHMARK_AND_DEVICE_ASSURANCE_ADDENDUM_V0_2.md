# LNEI-001 — SOTA Benchmark and Device Assurance Addendum v0.2

**Parent:** [LNEI-001 #1019](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1019)  
**Design PR:** [#1020](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1020)  
**Snapshot:** 17 December 2026  
**Status:** evidence-grounded design and benchmark proposal; no new physical or regulatory qualification claimed

## 1. Why this addendum exists

The v0.1 crosswalk named residential Wi-Fi comparisons but did not explicitly anchor its performance campaign to the current Broadband Forum residential test specification. Broadband Forum lists **TR-398 Issue 4 (TR-398i4), Wi-Fi Residential & SOHO Performance Testing**, as in force from September 2026, superseding Issue 3 Corrigendum 1.

LNEI should therefore use TR-398i4 as its standards-aligned residential AP test reference where the scope and available test equipment apply. LNEI must not reproduce restricted test text or claim conformance from a partial subset. The exact authorized issue, test clauses, equipment, testbed, deviations and results must be recorded in the actual test report.

Official status: https://broadband-forum.org/public/technical-library/specifications/TR-398i4

This supplements, rather than replaces, the existing LNEI 10-scenario / 14-metric / 7-hard-gate benchmark. TR-398i4 addresses residential/SOHO Wi-Fi performance; it does not by itself qualify resident sovereignty, cybersecurity, offline building controls, energy use, community governance, ICASA legality, lightning protection, antenna structure or whole-building lifecycle performance.

## 2. Current technology and standards snapshot

| Area | 17 Dec 2026 position | LNEI decision |
|---|---|---|
| Wi-Fi 7 / IEEE 802.11be | Current high-performance residential/enterprise deployment generation | Reference candidate; freeze exact AP, client, firmware, bands and antenna configuration |
| Wi-Fi 8 / IEEE P802.11bn | Standards work remains in development | Future-watch only; no building dependency on unreleased functionality |
| Ambient Power Communication / IEEE P802.11bp | D1.0 initial working-group ballot closed 30 Nov 2026; task-group timeline projects further recirculation and approval work through 2028 | Not a residential power-delivery feature; sensor-scale research only |
| Matter 1.6 | Released June 2026 | Use only for supported product classes and device capabilities; it is not a security architecture |
| Thread 1.4 | Released and certified | Optional low-power IPv6 device fabric; not broadband backhaul |
| PoE / IEEE 802.3bt Type 4 | Up to 90 W PSE and about 71.3 W at the powered device under the common maximum budget | Use for appropriate APs, intercoms and edge devices; budget cable, switch thermal limits and actual endpoint draw |
| IoT cybersecurity | NISTIR 8259 R1 was published 9 Apr 2026; NISTIR 8259A/8259B remain complementary device-capability and manufacturer-support baselines | Map LNEI product requirements to a tailored manufacturer profile; not South African law or certification |
| South African radio | ICASA NRFP 2026 published 24 Jul 2026; type approval is required unless a specific exemption applies | Every radio SKU, antenna, gain, power, firmware and indoor/outdoor configuration receives a configuration-bound regulatory review |

Official reference register:
- Broadband Forum TR-398i4: https://broadband-forum.org/public/technical-library/specifications/TR-398i4
- IEEE 802.11 working group: https://www.ieee802.org/11/
- IEEE P802.11bp timeline: https://www.ieee802.org/11/Reports/tgbp_update.htm
- Matter 1.6 announcement: https://csa-iot.org/newsroom/matter-1-6-enables-more-intuitive-setup-multi-ecosystem-experiences-and-context-driven-control/
- Thread 1.4: https://www.threadgroup.org/newsroom/blog/thread-14-paves-the-path-for-smart-devices-to-work-together-regardless-of-their-ecosystem-or-manufacturer
- NISTIR 8259 series: https://www.nist.gov/itl/applied-cybersecurity/nist-cybersecurity-iot-program/nistir-8259-series
- ICASA NRFP 2026: https://www.icasa.org.za/news/2026/icasa-publishes-an-updated-national-radio-frequency-plan-2026
- ICASA type approval: https://www.icasa.org.za/pages/type-approval

## 3. What industry already does well

LNEI is not a proposal to invent a better Wi-Fi PHY. Industry products already offer tri-band Wi-Fi 7 APs, 6 GHz operation where permitted, multi-gigabit wired uplinks, high-density variants, spectrum scanning and outdoor-rated enclosures.

For example, Ubiquiti currently lists an Enterprise Wi-Fi 7 family with tri-radio 2.4/5/6 GHz models, 10 spatial streams on some products, a 10G PoE uplink, and an outdoor IP67 Campus model. Those are manufacturer-published specifications and product positioning, not independent residential performance results:
https://www.ui.com/eu/en/wifi/enterprise

Comparable test candidates should also be selected from current Aruba and Ruckus residential/enterprise-capable offerings where available in South Africa. The exact product model, regulatory domain, antenna, license, controller, firmware and support terms must be frozen before any comparison. Do not compare a flagship LNEI install against a deliberately under-provisioned ISP router and call the result SOTA.

### Matched comparator classes

- **B0 — ISP gateway:** exact ISP-supplied CPE, firmware, WAN service and default configuration documented.
- **B1 — Commercial residential Wi-Fi 7:** wired-backhaul AP/mesh system with a representative client mix.
- **B2 — Enterprise WLAN:** exact current Ubiquiti, Aruba or Ruckus candidate with license/controller and supported features documented.
- **B3 — LNEI reference:** antenna-ready building service zone, structured wired backbone, resident-separated trust zones, local-first services, documented device lifecycle and matched AP/radio budget.

The comparison must use the same dwelling geometry, construction materials, WAN service, AP count/placement budget, channel policy, client models, workload, occupancy pattern and RF environment. Report price and licensing as purchased locally in ZAR, not overseas list prices without import, tax and support assumptions.

## 4. Benchmark architecture

Run four distinct campaigns rather than collapsing everything into a single score.

### 4.1 Standards-aligned radio/AP campaign

Use the current authorized TR-398i4 test method and report:
- exact test clauses executed, omitted and not applicable;
- DUT hardware revision, regulatory domain, antennas, firmware and configuration;
- testbed geometry, attenuation, channel plan, bandwidth, client station and traffic-generator versions;
- all individual test results and deviations;
- pass/fail against the specification's own applicable criteria.

A partial or adapted run is labelled **LNEI/TR-398i4-informed**, not TR-398i4-conformant.

### 4.2 Resident-service campaign

The existing v0.1 scenarios remain: normal occupancy, peak concurrency, roaming, WAN outage, cloud outage, gateway/AP failure, power interruption, RF contention, security negative controls and community backhaul.

Supplement them with:
- per-room and per-client application goodput distributions;
- local LAN p50/p95/p99 latency, jitter and loss;
- client-class and application-class performance rather than aggregate PHY rate;
- multi-AP roaming interruption and sticky-client cases;
- co-channel, adjacent-channel and neighbouring-network contention;
- airtime fairness and latency under mixed slow/fast clients;
- service recovery and configuration restoration after single-component failure.

Do not average away dead zones or poor client cohorts.

### 4.3 Cybersecurity, privacy and lifecycle campaign

Map device requirements to NISTIR 8259 R1 manufacturer activities and the 8259A/8259B device and non-technical support baselines. Tailor the profile to the threat model; do not present the NIST documents as a South African certification.

Required test families:
- unique device identity and authenticated commissioning;
- no default credentials or WAN-exposed administration;
- least-privilege local and remote management;
- segmentation and explicit inter-zone policy, including mDNS/service-discovery exceptions;
- signed update path, rollback/recovery behaviour, supported lifetime and vulnerability-reporting path;
- firmware downgrade, stale firmware, revoked credential and device-transfer cases;
- owner/tenant/operator/service-provider authority separation;
- consent grant, denial, revocation, data export and deletion;
- WAN, DNS, vendor-cloud and phone-app loss;
- rogue AP, credential replay, unauthorized lateral movement and unauthorized controller;
- decommissioning and secure ownership transfer.

The frozen negative-control target remains **zero successful unauthorized cross-zone flows**. The test report must enumerate attempted flows, observed enforcement point and evidence source. A caller-declared boolean is not a penetration test.

### 4.4 Energy, maintainability and lifecycle campaign

Measure the complete network service, not a single AP:
- idle and active Wh/day per dwelling;
- energy per delivered service workload (e.g. successful local transactions and delivered application data);
- PoE conversion losses and switch/AP thermal derating;
- battery-backed runtime for declared essential network services;
- hardware count, installation labour, commissioning time and maintenance hours;
- licenses, support, replacement parts, firmware support and 10-year lifecycle cost assumptions;
- device substitution and recovery without replacing the entire building network.

LNEI should compete on whole-life service and repairability, not a marketing throughput claim.

## 5. Proposed stretch targets

These are engineering hypotheses, not achieved results, regulatory limits or promises to residents.

| Metric | Initial target | Hard interpretation |
|---|---:|---|
| Occupied indoor service coverage | >=95% of preregistered points meet their application-specific floor | Show every failed point and client class; no average-only pass |
| Local interactive control latency | p95 <=30 ms under declared load | LAN only; internet/WAN latency reported separately |
| Supported-client roaming interruption | p95 <=150 ms | Only supported, frozen client classes and paths |
| Unauthorized cross-zone flows | 0 successful | Any success blocks the security gate |
| Device lifecycle inventory | 100% of installed devices have owner, SKU/revision, firmware, support status, update route and recovery path | Missing/stale evidence is Unknown and blocks handover |
| Local essential service under WAN/cloud loss | All declared essential local functions remain available | Test actual loss; a diagram or configuration assertion is not proof |
| Manual egress | Independent of radio, app, WAN and ordinary network power | Separate building/fire professional qualification remains mandatory |
| Energy / lifecycle cost | Better than matched B1/B2 at equivalent delivered service | Do not set an arbitrary absolute Wh or ZAR target until the reference dwelling and service cohort are frozen |

For the first field cohort, report results per room, per client class and per test day. A later multi-home cohort should include materially different construction types and apartment/estate/standalone configurations; do not infer generalisation from one showcase house.

## 6. Paradigm shifts and differentiation

| Conventional market framing | LNEI/JPC direction | Falsifiable test |
|---|---|---|
| AP performance is the product | Delivered resident service is the product | Matched service-floor and latency distributions |
| Add antennas to improve signal | Antenna-ready, install only when a measured link budget requires it | Site survey and measured improvement |
| Wireless mesh by default | Fibre/structured copper backbone; radio for mobility and justified last mile | Capacity, fault and lifecycle comparison |
| Smart home is cloud-managed | Local-first resident control with explicit remote consent | WAN/cloud/app outage exercise |
| One flat household network | Resident, OT, security, guest, operator and provider trust zones | Frozen adversarial flow corpus |
| Vendor replacement means system replacement | Replaceable AP/radio/device modules and portable records | Time/cost for one-component substitution |
| Maximise peak speed | Optimise service reliability per ZAR, Wh and maintenance hour | Matched lifecycle benchmark |
| Community coverage is a landlord/ISP feature | Transparent resident/community governance with opt-in sharing | Consent, revocation, service equity and operator-authority tests |

## 7. Claim and evidence discipline

Preserve the LNEI evidence ladder:
- E0: design hypothesis or unresolved requirement;
- E1: schema, synthetic fixture or oracle agreement;
- E2: simulation with declared model scope;
- E3: bench/laboratory measurement;
- E4: installed field measurement in a declared site and period;
- E5: independent replication or accredited/conformity evidence where applicable.

TR-398i4 test results, vendor data sheets, synthetic oracle outputs, cybersecurity reviews, ICASA type approval, field service measurements and independent replication are different evidence classes. None substitutes for another.

No SOTA superiority claim is permitted until B0/B1/B2/B3 are run under the same frozen test plan. The likely differentiation opportunity is the combination of service quality, local-first resilience, resident sovereignty, lower maintenance burden, lifecycle energy and cost—not a new radio PHY.

## 8. Existing owner boundaries

Compose, do not duplicate:
- Sol-Atlas #549/#694/#837 for city/dwelling/service context and evidence projection.
- Sol-Atlas #592/#599 and Highveld Keep #608/#610 for CPTED/safety and architectural qualification.
- Symtropy #8148 for occupant exposure, moisture-safe and multi-occupant fairness methods.
- Symtropy #8057 for strict energy-system boundaries and explicit first-law accounting.
- Symtropy #4183 for maintainable, segregated building-service cassette design.
- Symtropy #8126 only as a narrow balanced radial AC feasibility screen; it is not a full microgrid/protection study.
- Sol-Atlas #1017 for source-bound PVGIS temporal evidence.
- Mycelix identity, provenance, consent and effect-authority owners; do not add another identity provider or generic ledger.

## 9. Claim ceiling

This addendum updates the research and benchmark plan only. It does not certify a radio, network, device, building, community ISP, electrical installation, RF exposure condition, cybersecurity posture or wireless-power system. Actual installations require configuration-bound ICASA review, qualified electrical/structural/lightning work, RF/EMC evidence as applicable, resident consent and field testing.
