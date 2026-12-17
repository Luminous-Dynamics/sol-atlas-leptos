# LNEI-001 — Public Owner Crosswalk and Competitive Snapshot

**Snapshot:** 17 December 2026  
**Status:** design research; no field performance claim  
**Parent:** Sol-Atlas #1019

## 1. Existing public Luminous work reviewed

This is a targeted cross-stack review. The PRs below are still open at the time of retrieval; their public PR descriptions/diffs and stated validation records were inspected. An empty combined commit-status response is not interpreted as success or failure; use the exact PR body and Actions run for the stated evidence. A PR being open does not mean it is merged or part of main.

| Owner | PR | What it contributes | LNEI integration decision |
|---|---|---|---|
| Sol-Atlas | [#592](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/592) | Residential CPTED/life-safety research brief, matched typologies, separate crime/victimisation/perceived-safety/accessibility/privacy measures | Reuse to set resident safety and public-realm requirements; never equate cameras or gates with safety |
| Sol-Atlas | [#599](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/599) | Dependency-free Rust synthetic evidence-gate oracle; blocked/unknown/eligible-for-professional-review states; 30 frozen synthetic cases | Reuse its fail-closed evidence posture; do not interpret synthetic eligibility as real safety certification |
| Sol-Atlas | [#608](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/608) | Highveld Keep computational reference design; four spatial families, climate/site evidence boundaries, services, security, thermal, water and fabrication | Consume the house/facility envelope; LNEI only specifies network/energy interface requirements |
| Sol-Atlas | [#610](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/610) | Rust manifest checker for Highveld scenarios and parameter spaces; preserves source/unknown states and task relationships | Reuse package-integrity / fail-closed pattern for any later LNEI machine-readable interface |
| Sol-Atlas | [#594](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/594) | Construction method and robotics comparison; product-family coverage; South African build-compliance source register | Use its matched functional-unit, workflow and supply-chain comparison discipline |
| Sol-Atlas | [#605](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/605) | Lifecycle evidence-chain oracle from design through process, supply, delivery, installation, commissioning, maintenance and recovery | LNEI hardware must bind exact SKU/revision, installer, configuration, commissioning and recovery receipts |
| Sol-Atlas | [#1017](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1017) | PVGIS v6 temporal source adapter; timestamp/offset and source-capture semantics | Use for site solar / energy scenario input; never silently shift local/source time |
| Symtropy | [#8148](https://github.com/Luminous-Dynamics/symtropy/pull/8148) | REVERIE bedroom exposure programme, whole-system energy accounting, multi-occupant fairness, local-first control and moisture-safe benchmark | Directly relevant to networked thermal comfort controls; preserve separate comfort, exposure and energy outcomes |
| Symtropy | [#8057](https://github.com/Luminous-Dynamics/symtropy/pull/8057) | First-law boundary arithmetic and stricter distinction between model ledger channels and physically closed energy accounting | LNEI energy metrics must declare system boundary and meter points; no scalar "energy score" without closure |
| Symtropy | [#8126](https://github.com/Luminous-Dynamics/symtropy/pull/8126) | Balanced radial AC feasibility screen with independent pandapower comparison on one synthetic three-bus case | Potential future feeder/microgrid interface; not a substitute for unbalanced feeder/protection/interconnection studies |
| Symtropy | [#4183](https://github.com/Luminous-Dynamics/symtropy/pull/4183) | Above-ground building-services cassette protocol, segregated low-voltage/data/non-potable loops and commissioning stages | LNEI's physical service spine belongs in the cassette composition; it does not create another MEP ontology |
| Symtropy | [#1](https://github.com/Luminous-Dynamics/symtropy/pull/1) | Conservative thermodynamic primitives and pairwise heat exchange | Useful for future device heat/thermal envelope simulation; does not model radio propagation or an entire building |
| Mycelix | [#5149 issue](https://github.com/Luminous-Dynamics/mycelix/issues/5149) | Construction material and approval provenance, correction/revocation/dispute semantics | Reuse source custody, device lots, installer approvals and revocation; do not invent a new identity/ledger |
| Mycelix | [#443](https://github.com/Luminous-Dynamics/mycelix/pull/443) | Strict Ed25519 authenticity for a bounded authority-anchored transition | Relevant cryptographic precedent only; not a complete home-network PKI or device identity system |

### Important parent issues

- Sol-Atlas [#549 CITY-MAKER-001](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/549): city/building/product/service lifecycle.
- Sol-Atlas [#694 HIGHVELD-HOUSEHOLD-SERVICE-001](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/694): household service composition, climate and service continuity.
- Sol-Atlas [#837 HOME-APPLIANCE-INTEGRATION-001](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/837): resident-authorized home-service interfaces.
- Symtropy [#2721 ENERGY-SYSTEMS-STUDIO-001](https://github.com/Luminous-Dynamics/symtropy/issues/2721): Symthaea proposals, Sol-Atlas evidence/optimization, Symtropy physical twins, Mycelix provenance.
- Symtropy [#4181 ABOVEGROUND-SERVICE-CASSETTE-001](https://github.com/Luminous-Dynamics/symtropy/issues/4181): maintainable above-ground building-services modules.
- Symtropy [#3414 TESLA-WARDENCLYFFE-001](https://github.com/Luminous-Dynamics/symtropy/issues/3414): Maxwell-bounded evaluation of wireless-power propositions; no unsupported global-power effect.
- Symtropy [#3517 WPT-DYNAMIC-BIDIRECTIONAL-001](https://github.com/Luminous-Dynamics/symtropy/issues/3517): authenticated session / handover patterns for vehicle wireless power; vehicle-specific, not a residential wireless-power design.

## 2. Current standards / market snapshot

### Wi-Fi

Wi-Fi 7 (IEEE 802.11be) is the current high-performance residential/enterprise deployment baseline. Ubiquiti's Enterprise Wi-Fi 7 lineup includes tri-radio 2.4/5/6 GHz platforms, models with 10 spatial streams and a 10 GbE PoE uplink; its E7 Audience product is marketed for 1,500+ clients. These are vendor specifications/positioning, not an independent result. Exact SKU/firmware must be frozen in a matched test.

Wi-Fi 8 / IEEE P802.11bn (Ultra High Reliability) is still under development. Design the passive service spine for replaceable radios, but do not depend on unreleased Wi-Fi 8 features.

### Ambient RF power

IEEE P802.11bp (Ambient Power Communication) reached its initial working-group ballot on draft D1.0. The 30 November 2026 ballot passed with 86.6% approval; comment resolution and further specification work continue. This is a meaningful emerging standardisation direction for energy-harvesting communication devices, but it is not a published final standard or a general-purpose home power-delivery product. The near-term LNEI track is sensor-scale harvested-energy measurement only.

### Smart-home interoperability

- Matter 1.6 was released by the Connectivity Standards Alliance on 17 June 2026.
- Thread 1.4 is released and certified, with improvements to secure commissioning, network robustness and interoperability.
- They complement, rather than replace, IP network security, local service ownership, or careful device support-lifecycle management.

### PoE and wired power

IEEE 802.3bt Type 4 can provide up to 90 W at the PSE and approximately 71.3 W at the powered device under the common maximum budget. This is useful for selected APs, cameras, intercoms and edge devices; it is not a substitute for household electrical distribution.

### South African market / governance

Zenzeleni demonstrates an alternative community network operating model: local cooperatives own, govern, operate and maintain network services, with shared support and assets. LNEI should study the governance and affordability model without assuming an automatic regulatory exemption.

ICASA published the National Radio Frequency Plan 2026 on 24 July 2026. ICASA's type-approval and licensing pages distinguish equipment approval, spectrum authorization, service/network licensing and specific exemptions. A home antenna interface is not automatically permission to provide public connectivity or sell/resell communications services.

## 3. What industry already does well

| Industry category | Strengths to acknowledge | LNEI opportunity / differentiation hypothesis |
|---|---|---|
| ISP gateway / consumer mesh | Easy setup, integrated Wi-Fi, low upfront complexity | Better physical serviceability, wired backhaul readiness, local fallback and explicit privacy boundary |
| Enterprise WLAN (e.g. UniFi, Aruba, Ruckus) | RF management, tri-band/6 GHz options, central administration, high-density capability | Resident sovereignty, lower lifecycle complexity for small buildings, open interfaces and multi-vendor replacement |
| Matter / Thread ecosystem | Standardised application interoperability and low-power mesh | Evidence-bound device lifecycle, local authority and rigorous fail-safe service composition |
| PoE ecosystem | One cable for power + data to appropriate endpoints | Integrated solar/battery-backed low-voltage service zones and repairable building cassette design |
| Community networks (e.g. Zenzeleni) | Local ownership, community operation, shared assets and local capability | Compose building-ready antenna/fibre interfaces, privacy/consent, energy resilience and resident-managed services |

**We must not claim LNEI outperforms these systems until matched tests have been run.** The contribution may be in whole-building service quality, continuity, energy per useful service, lifecycle cost, privacy, repairability and governance—not a higher raw Wi-Fi throughput number.

## 4. High-value new work after this specification

1. Freeze one reference dwelling, client population, service profile and floorplan.
2. Select one Wi-Fi 7 commercial baseline and one enterprise baseline by exact SKU, firmware, license and installation geometry.
3. Define a reference VLAN / trust-zone policy and negative-control test corpus.
4. Produce the home service-cassette physical drawing and cable/PoE budgets.
5. Build an offline-first commissioning / inventory / recovery workflow by composing existing owner contracts.
6. Test a low-power RF-harvested sensor only after measured link/harvest budgets and exposure requirements are declared.
7. Integrate the PVGIS source adapter and existing thermal/energy owners for PV-powered network resilience.

## 5. Evidence discipline

The following are distinct and may not be collapsed:
- vendor specification;
- standards status / draft;
- synthetic evaluator output;
- simulation;
- bench measurement;
- installed field measurement;
- accredited/type-approval evidence;
- independent replication.

The public PR descriptions contain their own validation statements and claim ceilings. Their presence in this crosswalk does not turn their current open state into a merge or make synthetic results into physical qualification.

## 6. 17 December 2026 standards and benchmark update

### Residential WLAN performance baseline — Broadband Forum TR-398 Issue 4

The targeted v0.1 snapshot did not explicitly anchor its residential Wi-Fi testing plan to the then-current Broadband Forum residential test specification. Addendum [LNEI_SOTA_BENCHMARK_AND_DEVICE_ASSURANCE_ADDENDUM_V0_2.md](LNEI_SOTA_BENCHMARK_AND_DEVICE_ASSURANCE_ADDENDUM_V0_2.md) corrects this gap.

Broadband Forum TR-398 Issue 4 (TR-398i4), titled *Wi-Fi Residential & SOHO Performance Testing*, is listed by Broadband Forum as **In Force**, dated September 2026, superseding Issue 3 Corrigendum 1. Use the current authorized specification and applicable test clauses as the standards-aligned residential AP performance reference. LNEI must record exact clauses, testbed, deviations and outcomes; a partial/adapted test is not represented as full TR-398i4 conformance.

Official source: https://broadband-forum.org/public/technical-library/specifications/TR-398i4

TR-398i4 does not, by itself, qualify resident sovereignty, privacy, offline controls, cybersecurity, ICASA approval, RF exposure, antenna structure, lightning protection, network energy, community governance or whole-building lifecycle performance. Those remain separate LNEI benchmark dimensions.

### IoT device cybersecurity and support lifecycle

Map the LNEI manufacturer/device profile to the current NISTIR 8259 series as a design benchmark:
- NISTIR 8259 R1 (April 2026): manufacturer development and support activities.
- NISTIR 8259A: IoT device cybersecurity capability baseline.
- NISTIR 8259B: non-technical supporting capability baseline.

These are reference baselines, not South African legal mandates or a certification. Use a tailored LNEI profile with explicit device identity, configuration, data protection, interface access, update/support lifetime, vulnerability reporting, recovery and ownership-transfer controls.

Official source: https://www.nist.gov/itl/applied-cybersecurity/nist-cybersecurity-iot-program/nistir-8259-series

### Regulatory snapshot

ICASA published the National Radio Frequency Plan 2026 on 24 July 2026. ICASA's type-approval requirements and exemptions must be checked against each exact radio SKU, antenna, gain, power, firmware and indoor/outdoor configuration. A foreign approval or band allocation alone is not evidence that a configured product is approved for South African use.

Sources:
- https://www.icasa.org.za/news/2026/icasa-publishes-an-updated-national-radio-frequency-plan-2026
- https://www.icasa.org.za/pages/type-approval

### LNEI executable policy oracle follow-on

- [Sol-Atlas PR #1021](https://github.com/Luminous-Dynamics/sol-atlas-leptos/pull/1021) adds a narrow, dependency-free Rust oracle evaluating caller-declared residential network profiles. It returns only blocked / unknown / eligible-for-professional-review and does not scan or configure live routers, authenticate external evidence, test actual firewall enforcement, measure RF exposure, or certify a building/network.
- The first dedicated exact-head workflow failed at Rust formatting, before unit tests, Clippy or the frozen corpus ran. The formatting-only defects were corrected on the PR branch.
- Corrected exact branch head: `84ccca7230a8187a75dc3cd451a1a670ba58dacd`.
- Exact-head dedicated workflow runs #50111103449 (push) and #50111116584 (pull_request) passed formatting, locked unit tests, strict Clippy and the 20-case synthetic corpus. The general PR check run #50111116660 also passed fmt, native test and WASM check.
- This is E1 synthetic software evidence only. It is not a penetration test, external-document verification, ICASA determination, RF measurement or field qualification.

### Competitive comparison rule

Retain the B0/B1/B2/B3 matched comparator plan. Use TR-398i4 where applicable for radio/AP performance, then add separate resident-service, outage, security/privacy, network-energy, serviceability and lifecycle tests. Freeze all exact SKUs, firmware, antennas, channels, licenses/controllers, clients, floorplan, construction materials and test workloads before comparison. Report distributions and per-room/per-client outcomes; do not substitute PHY link rate or average RSSI for delivered service.

No LNEI SOTA superiority claim is justified until the matched B0/B1/B2/B3 campaign is physically executed, evidence captured and independently reviewed.
