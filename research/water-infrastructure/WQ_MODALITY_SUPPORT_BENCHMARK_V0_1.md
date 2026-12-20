# Water Quality Modality and Support Qualification Benchmark v0.1

**Issue:** #1069  
**Claim ceiling:** SYNTHETIC_MODALITY_SUPPORT_ONLY

## Research basis

The OGC Water Quality Interoperability Experiment Engineering Report 25-016 reports that additional work is required for model-derived and remote-sensing observations across quantity, physical, chemistry and biology, and for biological observation coverage in sensor and ex-situ contexts. It recommends building on the OGC baseline rather than creating another exchange standard.

## Paradigm

Every observation must carry its modality and support. A sample, station reading, satellite footprint, model cell, basin aggregate, forecast and ecological index cannot be collapsed into a generic value/time row.

Spatial support classes: POINT, TRANSECT, AREA_FOOTPRINT, GRID_CELL, VOLUME, BASIN_AGGREGATE, SPECIMEN, COMMUNITY, UNKNOWN.

Temporal support classes: INSTANT, INTERVAL, COMPOSITE_WINDOW, FORECAST_VALID_TIME, MODEL_STEP, UNKNOWN.

A spatial/temporal support change requires a versioned transformation receipt and uncertainty propagation. Modelled and remote-derived values retain their modality claim ceiling; they are not direct observations merely because a schema or API accepts them.

## Frozen synthetic corpus

Seventeen cases: 5 preservation controls, 1 investigation case, 11 rejections/negative controls. Coverage includes in-situ points, lab specimens, remote-derived products, model runs, spatial/temporal support mismatches, forecast-time role errors, assimilation/holdout leakage, remote quality flag loss, biological taxonomic resolution, eDNA abundance and ecological-index confusion.

## Modality requirements

### Model-derived
- model URI/version, configuration digest, inputs, forcings, grid, independent validation receipt, training/calibration/assimilation/holdout partition identities;
- no partition overlap with held-out evaluation;
- time role is model step or forecast valid time, not silently renamed observation time.

### Remote-sensing-derived
- source scene/input digests, processing algorithm/version/configuration, grid/footprint and temporal compositing window;
- preserve quality flags such as cloud, aerosol, glint, saturation, shadow and mixed-pixel status;
- proxy-derived parameters must not be silently merged with laboratory determinations.

### Biological observations
- retain taxon URI and taxonomic resolution;
- eDNA detection is not abundance without a validated quantitative method;
- ecological indices remain indices and must not become individual constituent measurements.

## Deterministic rules

- model/remote evidence cannot satisfy DIRECT_OBSERVED without an explicit separately qualified observation receipt;
- incompatible support classes cannot be joined without a rule and uncertainty propagation;
- any intersection between training/calibration/assimilation and holdout partitions is a hard reject;
- quality flag loss is a hard reject for a remote-derived result;
- missing model/remote provenance is INVESTIGATE;
- unresolved spatial/temporal support is INVESTIGATE;
- taxonomic resolution cannot increase from the evidence alone;
- eDNA abundance requires a validated quantitative method;
- ecological index cannot be represented as one constituent measurement.

## Benchmark targets (targets, not results)

- 0 false promotion of model/remote outputs to direct observation;
- 0 support-incompatible aggregations accepted without explicit transform receipts;
- 100% model-run and remote-processing provenance coverage;
- 0 calibration/assimilation/holdout leakage;
- 0 genus-to-species identity promotion;
- 0 eDNA-to-abundance coercion without quantitative validation;
- 0 loss of declared remote quality flags;
- report false rejection, investigation, false promotion and support mismatch rates per modality.

## Industry positioning

Use OMS/SensorThings, source-native remote-sensing products, native model formats and existing geospatial coverage standards as baselines. This benchmark does not replace Earth-observation processing, hydrological models, ecological indices or OGC APIs. It measures evidence and claim-ceiling integrity across them.

## Limits

All v0.1 fixtures are synthetic. No satellite product, model output, biological assay, ecological condition or water-quality decision is validated by this benchmark.

## References

- OGC Water Quality Interoperability Experiment Engineering Report 25-016, Findings and standing issues: https://docs.ogc.org/per/25-016/25-016.pdf
- OGC SensorThings API 2.0: https://docs.ogc.org/is/23-019/23-019.html
- OGC OMS / ISO 19156: https://www.ogc.org/standards/om/
- I-ADOPT framework: https://i-adopt.github.io/overview.html
- OGC API - Coverages: https://ogcapi.ogc.org/coverages/