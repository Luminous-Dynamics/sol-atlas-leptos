# Temporal animal opportunity graph

Status: integration design, 17 December 2026
Target repository: Luminous-Dynamics/sol-atlas-leptos
Scope: GIS and temporal resource-opportunity model; no live animal tracking integration is claimed.

## 1. Purpose

Sol-Atlas should model environmental conditions that determine whether an animal can actually access a resource. A static map pin for water, shade or shelter is not a welfare conclusion.

For a defined subject/cohort and time window, keep separate evidence for:
1. resource presence;
2. functionality and availability;
3. route reachability;
4. physical accessibility (terrain, barriers, gradients, surface);
5. suitability for species, life stage and condition;
6. capacity sufficiency under concurrent demand;
7. social access/competition;
8. observed use.

Accessibility is Supported only when all required prerequisites are Supported. A known barrier or unavailable resource Refutes access for that defined time/subject. Missing data yields Unknown.

Observed non-use does not establish inaccessibility or dispreference. Choice claims require a separate, controlled assay.

## 2. Temporal and spatial semantics

Every observation must preserve:
- event time and ingestion time;
- location geometry and spatial reference system;
- observed property and unit;
- observer/sensor identity and calibration status;
- quality and uncertainty;
- source record and transformation lineage;
- subject/cohort reference at the strictest privacy level;
- time window over which the claim applies.

Use time-indexed conditions. A trough may be functioning at 08:00 and empty at 14:00; shade changes with sun angle; a route may become impassable after rain; capacity may be sufficient for five animals but not fifty.

Do not convert a stale observation into a current claim.

## 3. OGC SensorThings 2.0 adapter

Use OGC SensorThings API 2.0 / OMS concepts for sensor and field-observation exchange where the source supports them:
- Thing / Sensor: deployed sensing device or observing system;
- Datastream: series for a defined observed property;
- ObservedProperty: water level, flow, temperature, illuminance, air quality, etc.;
- Observation: result with phenomenon time, result time and metadata;
- FeatureOfInterest: the resource, route segment, pasture area or environmental feature being observed;
- Location / HistoricalLocation: sensor or monitored feature location where appropriate.

Do not overload SensorThings identities with Mycelix subject identity or authorization. Keep animal subject references in the AWEI integration envelope and apply access policy before exposing precise coordinates.

Version/profile mappings must be explicit; do not assume every existing SensorThings server implements 2.0.

## 4. Opportunity computation

For each candidate resource, compute and retain separate outputs:
- availability status;
- reachability status;
- suitability status;
- capacity status;
- social-access status;
- overall access status (three-valued conjunction);
- observed-use status;
- age/freshness of each contributing observation.

A route solver result is model evidence, not proof of actual animal traversal. A camera record of use is event evidence, not proof that access is consistently available.

## 5. First tabletop benchmark: water and shade

Create a synthetic GIS fixture with:
- multiple water points with time-varying functionality and capacity;
- shade polygons with moving time-window coverage;
- barriers, slopes, road crossings and surface penalties;
- multiple animals/cohorts with differing mobility constraints;
- social competition and queue/capacity constraints;
- deliberately missing, stale and contradictory observations.

Required negative controls:
- resource present but nonfunctional;
- resource functional but unreachable;
- reachable but unsuitable;
- accessible path but insufficient capacity;
- observed non-use with access still Supported;
- missing observation never interpreted as absence;
- one subject's access cannot be generalized to all subjects.

## 6. Metrics

- access-state precision/recall against expert-adjudicated scenario ground truth;
- Unknown calibration and abstention rate;
- false-access claims under barriers/capacity stress;
- route feasibility calibration;
- stale-observation detection;
- worst-group performance by mobility class and cohort;
- energy, memory and offline operation;
- privacy leakage from released spatial products.

Do not optimize only shortest route. Animal-safe route costs should include surface, slope, heat exposure, crowding, traffic and disturbance, with species-specific validation.

## 7. Privacy constraints

Exact locations can expose valuable or vulnerable animals and farms. Default to local processing and coarse/aggregated spatial outputs; release exact coordinates only to authorized care agents for a stated purpose and duration.

## References

- OGC SensorThings API 2.0: https://docs.ogc.org/is/23-019/23-019.html
- WOAH Terrestrial Code, Chapter 7.1: https://www.woah.org/fileadmin/Home/eng/Health_standards/tahc/2024/en_chapitre_aw_introduction.htm
