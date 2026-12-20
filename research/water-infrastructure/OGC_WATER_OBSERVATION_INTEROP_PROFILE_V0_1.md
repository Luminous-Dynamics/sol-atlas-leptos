# AquaFabric water-observation interoperability profile v0.1

**Status:** local canonical data contract and synthetic interoperability fixture. No live SensorThings endpoint, WaterML exchange, DWS data import or OGC certification is claimed.

## 1. Standards basis

- **OGC SensorThings API 2.0 (OGC 23-019):** approved 14 September 2026, published 4 November 2026. Defines a geospatial IoT data model and REST API with HTTP and MQTT protocol bindings and push notifications: https://docs.ogc.org/is/23-019/23-019.html
- **OGC WaterML 2.0 Part 1 — Timeseries, v2.0.1 (OGC 10-126r4):** standardized hydrological time-series representation built on GML and Observations & Measurements: https://www.ogc.org/standards/waterml/
- **OGC WaterML 2.0 Part 2 — Ratings, Gaugings and Sections:** useful for hydrometric rating and gauging evidence.
- **WaterML-WQ (OGC Best Practice 14-003):** an O&M / WaterML 2.0 profile for water-quality data; use as a water-quality mapping reference rather than inventing incompatible pollutant-specific payloads.

SensorThings is the API interoperability target for Things, Locations, HistoricalLocations, Datastreams, Sensors, ObservedProperties, Observations and FeaturesOfInterest. WaterML is the time-series exchange target. The AquaFabric canonical contract sits between external payloads and domain-specific evidence (water, chemistry, microbiology, One Health).

## 2. The important semantic rule: water level is not discharge

A gauge's stage/level value is not a discharge measurement. A level-to-discharge conversion is a separate derived series whose lineage must identify:
- rating-curve ID and version;
- stage datum;
- validity interval, including maintenance/shift dates;
- source stage observation;
- uncertainty method and magnitude;
- station identity and matching vertical datum.

WaterML 2.0 explicitly supports describing time-series processes and provenance, including distinguishing direct discharge measurements from level-to-discharge calculations. AquaFabric therefore never overwrites raw level observations with derived discharge or labels a derived value as directly sensed.

## 3. Canonical observation contract

Files:
- `schemas/aquafabric-water-observation-v0.1.schema.json`
- `schemas/examples/water-observation-synthetic-v0.1.json`
- `tools/validate_water_observation.py`
- `tests/test_water_observation.py`
- `.github/workflows/water-observation-validation.yml`

Each observation preserves source locator and encoding/version, retrieval timestamp, raw-payload SHA-256, local conformance status, station identity/location/CRS, procedure identity/version, phenomenon time, result time, observed property, numeric result, unit, measurement basis, quality flag, whether it is eligible for estimation, and uncertainty/derivation metadata.

### Unit domains

| Observed property | Allowed v0.1 units |
|---|---|
| Water level | m, cm |
| Discharge | m³/s, L/s |
| Rainfall | mm |
| Water temperature | °C |
| pH | pH |
| Electrical conductivity | uS/cm, mS/cm |
| Turbidity | NTU |
| Total dissolved solids | mg/L |
| Chemical concentration | mg/L, µg/L |
| Microbial indicator | CFU/100 mL, log10 CFU/100 mL, MPN/100 mL |

The local validator checks property/unit compatibility and rejects microbial/chemical unit crossover. Additional analytes and units require explicit versioned extension rather than silent coercion.

## 4. Time, quality and derivation invariants

- `phenomenon_time` and `result_time` are distinct and timezone-aware. A lab-result timestamp is not substituted for the time at which the water was sampled.
- Invalid observations cannot be marked eligible for estimation.
- Missing, rejected and suspect observations remain visible; no unknown-to-zero coercion or automatic interpolation is introduced by this exchange contract.
- A rating-curve-derived discharge observation requires a curve identifier/version, stage datum, validity interval, same-station source-level observation and uncertainty metadata. The observation time must fall within the curve's stated validity.
- A valid schema/fixture result is local profile validation only; it is not an OGC conformance certificate, sensor calibration certificate or physical measurement validation.

## 5. Adversarial acceptance tests

The path-scoped workflow tests:
1. property/unit dimension mismatches (stage vs discharge; microbial vs chemical);
2. missing rating-curve metadata;
3. expired/out-of-window rating curves;
4. vertical datum mismatch;
5. unresolved, wrong-type or cross-station stage references;
6. result-time before phenomenon-time;
7. invalid data included in estimation;
8. timezone-naive timestamps;
9. duplicate observation identifiers;
10. synthetic/field evidence class leakage.

## 6. Field-adapter sequence

1. Obtain source permission and a pinned DWS / station endpoint or WaterML export; save the raw payload unchanged and compute SHA-256.
2. Map SensorThings entity IDs and WaterML identifiers into stable source/station/procedure IDs without discarding originals.
3. Preserve raw source units/codes, then run explicit, versioned unit normalization with a round-trip receipt.
4. Separate level and discharge streams; require a reviewed rating curve for any stage-derived Q.
5. Reconcile station coordinates, datum, time zone, clock drift, sensor calibration, gaps and quality flags.
6. Only after these checks, consider observations as inputs to the cross-scale water balance or pollutant-flux estimator.

## 7. Claim ceiling

This profile tests a local canonical contract using synthetic observations. It does not establish live OGC endpoint compatibility, formal OGC certification, DWS conformance, current Jukskei station operation, calibrated discharge, actual water quality, legal compliance, or any field result.
