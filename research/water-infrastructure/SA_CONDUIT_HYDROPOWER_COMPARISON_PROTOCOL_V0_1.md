# South African conduit hydropower — comparative screening protocol v0.1

**Parent:** Sol-Atlas SA-CONDUIT-HYDRO-001 (#675).  
**Status:** source-admission and comparative method proposal; no site has been qualified.

## Research thesis

First recover energy from existing, legitimate water flows and pressure drops where this does not impair water delivery, treatment, ecological releases or downstream users. Do not begin by assuming that new dams, river diversions or impoundments are the best opportunity.

The WRC South African Hydropower Atlas (TT 916/23) identifies water-treatment works, wastewater-treatment works, pressure-reducing stations on gravity-fed bulk systems, irrigation canals, rivers, weirs and existing releases as distinct opportunity archetypes. It explicitly notes that some early potential estimates rely on assumptions and limited data. Its pumped-storage headline is not equivalent to bankable generation potential. https://www.wrc.org.za/?mdocs-file=64809

## Archetypes — separate candidate classes

1. **Pressure-reducing stations / gravity conduits:** recover part of a required pressure drop through a turbine or pump-as-turbine in a fail-safe bypass arrangement. Preserve downstream minimum and maximum pressure, transient safety and service continuity.
2. **Water-treatment works:** assess only verified hydraulic grade and flows at specific inlet/outlet locations; treatment quality and process control are hard constraints.
3. **Wastewater-treatment works:** assess verified discharge flow/head, solids, fouling, corrosion, maintenance access and effluent compliance. Energy recovery cannot compromise treatment.
4. **Irrigation canals / existing weirs:** require seasonal flow, head, sediment, debris, fish passage, irrigation reliability, measurement-weir accuracy and environmental-flow constraints.
5. **River hydrokinetic:** zero-head kinetic conversion requires measured velocity distribution, swept area, blockage, device curve, flood/debris survival and ecological assessment; mean velocity alone is insufficient.
6. **Existing dam outlet/release:** consider only energy recovery from an already authorized/required release. Do not assume additional discharge or altered environmental release timing.
7. **Pumped storage:** separate storage service from primary generation; include pumping input, generating output, reservoir active storage, evaporation, conveyance, geology, rights, ecology and transmission.

## Screening physics

For a pressurized or low-head site, the gross hydraulic power bound is:

`P_h = rho g Q H_net`

Electrical output is:

`P_e = rho g Q H_net eta_t eta_g eta_d`

where `Q` is measured flow, `H_net` is net available head after hydraulic losses, and efficiencies are operating-point-specific. Use time-series `Q(t)`, `H(t)` and equipment efficiency maps to estimate energy; do not multiply peak flow/head by 8,760 hours.

For variable operation:

`E_year = integral over valid operating intervals of P_e(t) dt`

Report missingness, seasonal coverage, outages, bypass operation, maintenance, and uncertainty. A single spot flow measurement is not an annual energy estimate.

## Required evidence before ranking

- Exact asset and measurement boundary; coordinates/generalized location, operator and rights.
- Time-aligned flow and upstream/downstream pressure/head at suitable resolution, calibrated meters and clock QA.
- Flow/head duration curves and seasonal/drought/flood operation.
- Pipe/canal/weir geometry, material, condition, hydraulic grade, losses, surge/transient analysis and bypass/fail-safe design.
- Required delivery pressure/flow, treatment process constraints, water quality, environmental flow and downstream obligations.
- Equipment performance map across actual duty range, not peak-efficiency headline.
- Grid interconnection/export constraints, protection, islanding and power quality where applicable.
- Capex, civil works, maintenance, replacement, downtime, operator capability and lifecycle cost.
- Independent professional review and all relevant water-use/environmental/land approvals.

If flow, head, rights or service constraints are unknown, the site is an unranked evidence gap, not a zero-potential site.

## Matched comparator ladder

For each archetype and exact duty envelope compare:

- no energy-recovery retrofit / existing PRV or outlet baseline;
- pressure-reducing valve baseline with existing control requirements;
- PAT / modular PAT under manufacturer or independently measured curves;
- purpose-designed turbine family where head/flow justify it;
- variable-speed pumping / operational optimization where it is the actual alternative;
- efficiency and demand-side measures that may avoid more energy at lower lifecycle cost;
- storage or grid alternatives only when the service being compared is identical.

Do not compare a turbine's peak efficiency with a system's annual efficiency. Compare annual net kWh, service quality, water losses, availability, lifecycle cost, embodied/civil works, environmental effects and operational risk.

## Benchmark lanes and metrics

- **Hydraulic resource:** flow/head duration curves, net head, hydraulic power, seasonal completeness and uncertainty.
- **Energy conversion:** net kWh/year, capacity factor, part-load efficiency, availability, bypass fraction and measured parasitic load.
- **Water-service protection:** pressure/flow floor breaches, interruptions, water-quality events and transient limits. These are hard gates, not weighted penalties.
- **Economics:** lifecycle NPV/LCOE only with transparent price year, discount rate, capex, O&M, replacement, avoided energy tariff and export assumptions.
- **Environmental/social:** ecological flow, fish passage, sediment, land/rights, access, downstream users and community distribution.
- **Evidence quality:** meter calibration, duration coverage, data gaps, independent review and uncertainty interval coverage.

## Proposed acceptance gates (not achieved)

1. Zero accepted design cases that violate operator-required service or environmental-flow constraints.
2. 100% of annual energy estimates use time-resolved flow/head and explicit availability, not peak extrapolation.
3. Report net output after bypass, conversion losses, parasitic loads and downtime.
4. Hold out at least one season or operational regime for model validation where sufficient records exist.
5. Compare candidates under matched hydraulic duty and equivalent service obligations.
6. Do not call a candidate bankable or construction-ready without rights, geotechnical/civil, environmental, grid and professional engineering qualification.

## Claim ceiling

The WRC atlas is a discovery resource, not a site-specific measured resource assessment. This protocol defines evidence requirements and comparison lanes only. It does not estimate additional national MW, endorse a site, or establish economic feasibility.
