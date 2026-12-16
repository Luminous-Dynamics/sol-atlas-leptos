# SA Solar validation plan v0.1

## Validation layers

1. **API structure:** exact PVGIS v6 response schema, path, query, response metadata and raw SHA-256.
2. **Temporal alignment:** source hour, time offset, timezone, interval aggregation and missing-data treatment.
3. **Resource model:** GHI, DNI, DHI and POA compared to quality-controlled instruments at matched time/plane/units.
4. **PV conversion:** DC/AC power, thermal response, inverter clipping, parasitic losses, availability and degradation compared against matched SAM/pvlib/PVGIS model runs.
5. **Plant outcome:** interval meter and SCADA output at inverter/plant boundary, with configuration and curtailment states recorded.
6. **Project deliverability:** producer-side POC, contractual export, network constraints and curtailment evidence from #519/#332; never inferred from resource validation.

## Data splitting

- Preserve entire stations or sites as blind spatial holdouts.
- Preserve contiguous full seasons/years as blind temporal holdouts.
- If a source dataset uses a station for calibration, it is not an independent holdout.
- Resolve shared upstream products: SARAH3 in PVGIS and CMSAF SARAH may share a family; they are not independent merely because endpoint names differ.
- Use nested validation: calibrate on training sites, select model variants on validation sites, and publish only on untouched test sites/years.

## Metrics

For irradiance: MBE, rMBE, MAE, RMSE, normalized RMSE with named denominator, correlation, quantile errors, coverage, interval score and skill relative to persistence/clear-sky baselines. Report by season, climate regime, source and station.

For PV: energy bias, nMAE/nRMSE, AC clipping hours/energy, DC/AC ratio, temperature-related losses, soiling, availability, curtailment and missing telemetry. Compare exact system boundaries.

For storage/application value: self-consumption, peak import reduction, unserved essential energy, curtailment absorption, round-trip throughput/loss, cycle/degradation exposure and net cost under the same dispatch constraints. These metrics belong downstream of resource/PV validation.

## Preregistered SOTA target

Only after a lawful, independent dataset exists, test whether a candidate calibration/ensemble improves relative nRMSE by at least 10% against the strongest matched eligible baseline on the whole-site/contiguous-time test cohort, while preserving interval calibration and not materially worsening any declared climatic stratum. This is a stretch goal, not a current result. Use paired bootstrap intervals by site/year, not hourly iid resampling.

## Claim ceilings

Structural API conformance does not establish irradiance accuracy. Irradiance accuracy does not establish PV power accuracy. PV model accuracy does not establish plant reliability or grid deliverability. Meter digests do not establish calibration. A passing synthetic fixture is not a field result.

## Additional ingestion gates

Before a PVGIS response is admitted, compare its manifest's `raw_response_sha256` to the exact bytes consumed by the auditor and require an explicit UTC-offset retrieval timestamp. CSV admission requires the declared GHI field and finite numeric weather values; no missing/non-finite value is filled with zero. These checks qualify file structure and provenance only, not calibration or measurement accuracy.
