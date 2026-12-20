# Water systems industry and SOTA benchmark review — 18 December 2026

**Purpose:** Define fair, falsifiable competitive targets for Hydra-Atlas / Blue Renaissance. Never compare headline scores across different tasks, datasets, splits, boundaries, control volumes, evidence classes or service denominators.

## What industry already does well

### Distribution hydraulics

EPA EPANET is the reference engine, not a target to replace. It already performs extended-period hydraulic and water-quality simulation for pressurized networks with pipes, nodes, pumps, valves, tanks and reservoirs. It supports pressure-dependent demand, variable-speed pumps, energy/cost, demand patterns, tank state, source tracing and water age. Hydra-Atlas should pin and call EPANET/WNTR through adapters, not implement a second hydraulic solver.

Use the WaterBenchmarkHub progression:

| Network | Approximate published size | Purpose |
|---|---|---|
| Net3 | 91 junctions, 121 pipes, 3 tanks, 2 pumps, 2 reservoirs | Smoke and exact-reference reproduction |
| C-Town | 388 junctions, 444 pipes, 1 reservoir, 7 tanks, 11 pumps, 4 valves | Mid-size operational/controller comparison |
| E-Town | 2,859 junctions, 3,198 pipes, 6 reservoirs, 4 tanks, 7 pumps, 15 valves | Scale-out |

Bind exact INP bytes/digest, solver version, unit system, controls, demands, patterns, time steps and initial state. Missing pump curves, elevations, valve state or demand information blocks/abstains rather than using guessed defaults.

### Leakage detection: synthetic detection is not field localization

A May 2026 unified learning-architecture benchmark generated over 47,000 EPANET/WNTR Net3 scenarios. It reported leak detection above 95% while localization remained the harder problem. This is a useful synthetic benchmark, not a utility field trial.

A 15 October 2026 Water Research study on transient leak diagnosis illustrates the simulation-to-field gap. On an expanded 40-scenario experimental set at a different PRV set pressure, transfer learning improved the best reported classification accuracy from 30.00% to 62.50% and leak-location MAE from 18.44 m to 6.57 m. This is promising but remains a small experimental corpus, not a universal performance guarantee.

**Implication:** score detection, pipe localization, distance-to-true-leak, leak-size regression, calibration, false dispatch, abstention and confirmed repair savings separately. Random splits of near-duplicate simulated scenarios do not establish field generalization.

### Pump and network control: data efficiency is a competitive axis

A 1 October 2026 Water Research study reported a data-driven model-free controller validated in simulation, lab hardware, real-time execution and a small WDS. It reported under 4% MAPE using 200 samples, over 99% fewer samples than its MPC comparator and 90% lower compute on the studied small WDS while maintaining its prescribed service bounds. These results are specific to that article's configurations.

A 15 September 2026 WDS scheduling-agent study reported over 70% MAE reduction, 4% energy/pressure-fluctuation reduction and over 99% pressure satisfaction in its studied setting. Again, these are study-specific, not field guarantees.

**Implication:** compare utility runbooks, rule-based control, MPC, model-free controllers and adaptive agents on identical demand traces, hydraulic models, sensor budgets, time steps, hardware and initial states. Service-floor violations are hard gates; energy/compute improvement cannot compensate for inadequate pressure or demand.

### Catchment hydrology

A 2026 Water Resources Research study benchmarked 47 conceptual rainfall-runoff models across 159 watersheds; 141 met its stated plausibility threshold. It found major model/catchment variability and weaker model performance in hot semi-arid catchments. That was a Peninsular India study, so its numeric performance is not transferable to South Africa. Its methodological lesson is important: skill envelopes and model selection must be catchment-/climate-specific, with dry and regulated systems explicitly held out.

Compare climatology, persistence, seasonal-naive, conceptual model ensembles, process models and ML/hybrid methods with grouped-catchment and time-forward holdouts. Report high flows, low flows, drought, peak timing, volume bias, uncertainty coverage and data gaps separately.

### Observation interoperability

OGC SensorThings API 2.0 was approved on 14 September 2026 and published on 4 November 2026. It provides a geospatial observation model and HTTP/MQTT bindings aligned to OGC Observations, Measurements and Samples. OGC WaterML 2.0 provides hydrological observation/time-series exchange. HydroServer is an open-source SensorThings-based system for sensor data collection, storage, management and sharing; current published API docs describe SensorThings v1.1, so v2 compatibility must be tested, not assumed.

**Implication:** do not write another sensor database. Add provider adapters and round-trip conformance tests for units, time zones, phenomenon/result/ingest time, qualifiers, station identity, calibration, uncertainty, datum, rights and supersession.

## Hydra-Atlas competitive wedge

Do not claim to beat EPANET at hydraulics, HydroServer at sensor ingestion, IWA at utility accounting or CAMELS at rainfall-runoff. The differentiator is the integration contract between specialized systems:

1. one versioned boundary and period across catchment, utility, customers, sewer, aquifer and receiving water;
2. internal-transfer cancellation and system-level conservation;
3. evidence class and provenance survive model/standards adapters;
4. legal authority, environmental Reserve, physical availability, observed abstraction, water quality and delivered service stay distinct;
5. independent field/outcome verification and a claim ceiling for every result.

This is an evidence-orchestrated federation of specialist models, not a monolithic digital twin that silently treats one model's output as ground truth.

## Benchmarks to beat current practice

### Composition integrity
- 100% of admitted interfaces have unique ID, valid endpoints, unit, period and provenance.
- Zero internal edges included in outer-boundary totals.
- Zero unknown-to-zero coercions.
- Zero unexplained residuals promoted to leakage or consumption.
- At least 10,000 deterministic adversarial cases per pinned validator release, with fault injections rejected and in-tolerance controls accepted. Current v0.1 exact-head Actions result: 9,286 injected faults rejected, 714 explicit in-tolerance controls accepted, zero unexpected outcomes; one synthetic fixture only, not field qualification.

### Hydraulic model composition
- Reproduce Net3, then C-Town, then E-Town.
- Record per-variable error, convergence, continuity, p50/p95/worst runtime and peak memory.
- All pinned reference fixtures inside pre-registered variable-specific tolerances.
- Zero false adequate-service classifications when the reference solver violates a pressure/demand floor.

### Leak localization and simulation-to-field transfer
- Reproduce the exact 47k+ Net3 synthetic task and the separate transient experimental task; never merge the results.
- Primary metrics: event precision/recall, PR-AUC, Top-1/Top-5 pipe hit, graph distance, leak-size MAE, calibration, false dispatch/hour, abstention and repair-confirmed savings.
- Use topology-, operating-regime- and PRV-pressure-held-out tests, plus utility/site holdout.
- Stretch target on a compatible benchmark: at least +5 percentage points Top-1 localization over the reproduced baseline without worsening p90 graph distance, false dispatch, calibration or worst-stratum outcome.

### Control and operations
- Match INP, demand traces, constraints, hardware/compute and measurement budgets.
- Hard gates: no minimum-pressure, demand sufficiency, tank-level, quality, legal allocation or environmental-flow violations.
- Optimize energy, leakage, pump starts, cost, data and compute only within feasible service trajectories.
- Report recovery time, service-deficit volume, time below threshold, energy per delivered m3 and reliability under common-cause power/water failures.

### Hydrological resilience
- Catchment-grouped/time-forward validation.
- Per-WMA and per-climate/flow-regime envelopes, including dry/ephemeral and heavily regulated systems.
- 90%/95% interval coverage and sharpness; low-flow/drought skill is mandatory.
- Hold out catchments, drought years and interventions for transfer tests.

### Field outcome and investment
- Every claimed saving traces to calibrated meters, stable boundary, pre/post comparison, repair/work-order evidence and uncertainty.
- Use BACI/matched/stepped-wedge where defensible; otherwise publish descriptive changes only.
- Measure household service continuity, quantity, quality, affordability, access burden, equity and remedy separately.
- Rights, Reserve, safety and minimum service are hard constraints, not weighted trade-offs.

## New research directions

1. **Value-of-information sensing:** choose where/when to place the next meter or sample; measure uncertainty reduction and avoided false dispatch per sensor-hour.
2. **Water-quality mass accounting:** extend volume graphs to pollutant/nutrient/salinity/pathogen mass flows; water-volume closure never proves water safety.
3. **Adaptive modular infrastructure:** compare staged reuse, local storage, pressure control, aquifer storage and supply augmentation as reversible portfolios under climate/demand shifts.
4. **Proof-carrying operating proposals:** each valve/pump/release proposal binds exact model, authority, constraints, operator consent and evidence; proposal is never actuation authority.
5. **Service-first procurement:** pay for independently measured restored service and equitable outcome, not spend, installation counts or modelled yield.

## References

- EPA EPANET: https://www.epa.gov/water-research/epanet
- WaterBenchmarkHub Net3: https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-Net3.html
- WaterBenchmarkHub C-Town: https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-CTown.html
- WaterBenchmarkHub E-Town: https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-ETown.html
- Ranganathan et al. (May 2026), DOI 10.1016/j.jwpe.2026.110114: https://doi.org/10.1016/j.jwpe.2026.110114
- Han et al. (15 Oct 2026), DOI 10.1016/j.watres.2026.126464: https://doi.org/10.1016/j.watres.2026.126464
- Villacres et al. (1 Oct 2026), DOI 10.1016/j.watres.2026.126295: https://doi.org/10.1016/j.watres.2026.126295
- Chen et al. (15 Sep 2026), DOI 10.1016/j.watres.2026.126284: https://doi.org/10.1016/j.watres.2026.126284
- Mangukiya et al. (2026), DOI 10.1029/2026WR044753: https://doi.org/10.1029/2026WR044753
- OGC SensorThings API 2.0: https://docs.ogc.org/is/23-019/23-019.html
- OGC WaterML 2.0: https://www.ogc.org/standards/waterml/
- HydroServer (2025), DOI 10.1016/j.envsoft.2025.106637: https://doi.org/10.1016/j.envsoft.2025.106637


## Additional 2026 research update — 20 December 2026

### New physics-informed and algorithm-informed WDN models

Three relevant 2026 papers sharpen the competitive baseline:

- **PI-HydroGNN (Scientific Reports, 18 June 2026)** evaluates Net3, C-Town and Anytown using 60-day EPANET-generated scenarios. It reports study-specific gains in pump energy, leak-detection F1, pressure RMSE and pressure violations versus its selected data-driven baselines. These figures are not directly comparable to a different benchmark split or real utility trial. DOI: https://doi.org/10.1038/s41598-026-57290-y
- **Algorithm-informed GNN (Reliability Engineering & System Safety, January 2026)** pretrains graph models to emulate max-flow algorithmic reasoning, then transfers that representation to hydraulic pressure inference and leak localization under sparse sensing. This suggests a useful research lane: compare learned representations against algorithmic invariants, not just generic GNN/Transformer baselines. DOI: https://doi.org/10.1016/j.ress.2025.111494
- **PhiGIP (Water Research, October 2026)** reports global state inference from sparse pressure observations, including benchmark and real-network results. Its real-network claims and sensor density must be evaluated on their own evidence boundary; do not transfer headline accuracy to Jukskei without an equivalent measurement protocol. DOI: https://doi.org/10.1016/j.watres.2026.126386

WaterBenchmarkHub's public catalogue confirms the value of staged public reproducibility: Net3 for smoke/reference runs, C-Town for mid-size operational comparisons and E-Town for larger intermittent-supply scenarios. Exact network inventory and licensing must be pinned from the dataset version actually acquired:
- Net3: https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-Net3.html
- C-Town: https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-CTown.html
- E-Town: https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-ETown.html
- Hub and package: https://github.com/WaterFutures/WaterBenchmarkHub

### What this changes in our benchmark design

Do not set the goal as “beat the latest GNN on accuracy.” Instead:
1. Reproduce the published dataset generation and exact baselines first.
2. Split by complete topology, operating regime, leak size, pressure-control regime and time; add site-held-out tests when data access permits.
3. Compare physics-only, algorithm-informed, physics-informed GNN, Transformer, tree ensembles and hybrid residual methods under matched sensor, compute and training-data budgets.
4. Score Top-1/Top-5 localization, graph-distance error, leak-size calibration, false dispatch, abstention and performance under sensor failure—not just binary detection F1.
5. Require hydraulic/service constraints to hold on every admitted proposal; report worst-stratum performance and uncertainty, not only average accuracy.
6. Separate synthetic benchmark performance, laboratory transfer and utility field performance into distinct evidence tiers.

The defensible AquaFabric differentiation remains cross-domain evidence composition and independently adjudicated outcomes. These papers make it more important to benchmark strong specialist models fairly, not to claim that a new integrated platform replaces them.
