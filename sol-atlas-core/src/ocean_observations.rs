// Copyright (C) 2024-2026 Tristan Stoltz / Luminous Dynamics
// SPDX-License-Identifier: AGPL-3.0-or-later
// Commercial licensing: see COMMERCIAL_LICENSE.md at repository root

//! Read-only projection of an OCF Ocean Observation Manifest into Sol Atlas.
//!
//! This module is deliberately not an authority or scientific-validation
//! boundary. Callers must verify the Mycelix evidence artifact and apply the
//! OCF schema/cross-field validator before projecting a manifest. This module
//! enforces display-safety invariants: public access only, finite WGS84 point
//! coordinates and results, explicit QC scheme, and pressure/depth semantics.

use serde::{Deserialize, Serialize};
use serde_json::Value;

/// Stable OCF profile identifier accepted by this projection.
pub const OCF_OCEAN_OBSERVATION_PROFILE_ID: &str =
    "urn:luminous-dynamics:ocf:ocean-observation-manifest";
pub const OCF_OCEAN_OBSERVATION_PROFILE_VERSION: &str = "1.0.0";

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct OceanObservationPoint {
    pub manifest_id: String,
    pub observation_id: String,
    pub phenomenon_start: String,
    pub phenomenon_end: String,
    pub result_time: String,
    pub longitude: f64,
    pub latitude: f64,
    pub observed_property_uri: String,
    pub observed_property_label: String,
    pub cf_standard_name: Option<String>,
    pub value: f64,
    pub unit: String,
    pub procedure_kind: String,
    pub procedure_description: String,
    pub vertical_coordinate: Option<OceanVerticalCoordinate>,
    pub platform_id: String,
    pub platform_kind: String,
    pub owner_organization: String,
    pub operator_organization: String,
    pub sensor_id: String,
    pub calibration_status: String,
    pub source_qc_scheme: String,
    pub source_qc_value: Option<String>,
    pub source_qc_meaning: Option<String>,
    pub measurement_uncertainty: Option<OceanUncertainty>,
    pub representativeness_uncertainty: Option<OceanUncertainty>,
    pub source_network: String,
    pub source_dataset_uri: String,
    pub source_file_uri: String,
    pub source_file_sha256: String,
    pub source_record_id: String,
    pub access_classification: String,
    pub license: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct OceanVerticalCoordinate {
    /// Exactly one of pressure, depth, or height. Never infer one from another.
    pub coordinate_type: String,
    pub value: f64,
    pub unit: String,
    pub vertical_datum_uri: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct OceanUncertainty {
    pub status: String,
    pub standard_uncertainty: Option<f64>,
    pub unit: Option<String>,
    pub method_uri: Option<String>,
    pub notes: Option<String>,
}

impl OceanObservationPoint {
    /// Convert the display coordinate to Sol Atlas' Y-up unit-sphere position.
    pub fn unit_sphere_position(&self) -> [f32; 3] {
        crate::geo::lat_lon_to_xyz(self.latitude, self.longitude, 1.0)
    }
}

/// Parse an already schema-validated OCF manifest for public display.
///
/// Non-public records are rejected instead of being projected and then hidden
/// later. This is a defence-in-depth display policy; actual artifact access
/// must still be authorized by Mycelix and the artifact store.
pub fn parse_public_ocf_observation(json: &str) -> Result<OceanObservationPoint, String> {
    let root: Value = serde_json::from_str(json)
        .map_err(|error| format!("invalid OCF manifest JSON: {error}"))?;

    let profile_id = string_at(&root, &["profile", "id"])?;
    let profile_version = string_at(&root, &["profile", "version"])?;
    if profile_id != OCF_OCEAN_OBSERVATION_PROFILE_ID
        || profile_version != OCF_OCEAN_OBSERVATION_PROFILE_VERSION
    {
        return Err("unsupported OCF ocean observation profile identifier/version".into());
    }

    let access_classification = string_at(&root, &["access", "classification"])?;
    if access_classification != "public" {
        return Err("non-public OCF observations cannot be projected into the public globe".into());
    }

    let (phenomenon_start, phenomenon_end) =
        time_support(root.get("observation").and_then(|v| v.get("phenomenon_time")))?;
    let geometry = get_at(&root, &["observation", "feature_of_interest", "geometry"])?;
    if geometry.get("type").and_then(Value::as_str) != Some("Point")
        || geometry.get("crs").and_then(Value::as_str) != Some("OGC:CRS84")
    {
        return Err("Sol Atlas ocean point projection requires Point / OGC:CRS84 geometry".into());
    }
    let coordinates = geometry
        .get("coordinates")
        .and_then(Value::as_array)
        .ok_or_else(|| "feature geometry coordinates must be an array".to_string())?;
    if coordinates.len() != 2 {
        return Err("feature geometry requires exactly [longitude, latitude]".into());
    }
    let longitude = finite_number(&coordinates[0], "longitude")?;
    let latitude = finite_number(&coordinates[1], "latitude")?;
    if !(-180.0..=180.0).contains(&longitude) || !(-90.0..=90.0).contains(&latitude) {
        return Err("WGS84 longitude/latitude is outside its valid range".into());
    }

    let value = number_at(&root, &["observation", "result", "value"])?;
    let vertical_coordinate = parse_vertical_coordinate(
        root.get("observation").and_then(|v| v.get("vertical_coordinate")),
    )?;
    let source_flag = get_at(&root, &["quality", "source_flag"])?;
    let source_qc_scheme = string_at(source_flag, &["scheme"])?;
    if !matches!(
        source_qc_scheme,
        "argo_profile_qc" | "iode_qc" | "qartod" | "not_reported"
    ) {
        return Err(format!("unsupported source QC scheme: {source_qc_scheme}"));
    }
    let (source_qc_value, source_qc_meaning) = if source_qc_scheme == "not_reported" {
        (None, None)
    } else {
        (
            source_flag.get("value").and_then(Value::as_str).map(str::to_owned),
            source_flag.get("meaning").and_then(Value::as_str).map(str::to_owned),
        )
    };

    let source_file_sha256 = string_at(
        &root,
        &["provenance", "source_file", "digest", "value"],
    )?;
    if source_file_sha256.len() != 64
        || !source_file_sha256
            .bytes()
            .all(|byte| byte.is_ascii_hexdigit() && !byte.is_ascii_uppercase())
    {
        return Err("source file digest must be 64 lowercase hexadecimal SHA-256 characters".into());
    }

    Ok(OceanObservationPoint {
        manifest_id: string_at(&root, &["manifest_id"] )?,
        observation_id: string_at(&root, &["observation", "id"] )?,
        phenomenon_start,
        phenomenon_end,
        result_time: string_at(&root, &["observation", "result_time"] )?,
        longitude,
        latitude,
        observed_property_uri: string_at(
            &root,
            &["observation", "observed_property", "uri"],
        )?,
        observed_property_label: string_at(
            &root,
            &["observation", "observed_property", "label"],
        )?,
        cf_standard_name: optional_string_at(
            &root,
            &["observation", "observed_property", "cf_standard_name"],
        ),
        value,
        unit: string_at(&root, &["observation", "result", "unit"] )?,
        procedure_kind: string_at(&root, &["observation", "procedure", "kind"] )?,
        procedure_description: string_at(
            &root,
            &["observation", "procedure", "description"],
        )?,
        vertical_coordinate,
        platform_id: string_at(&root, &["platform", "id"] )?,
        platform_kind: string_at(&root, &["platform", "kind"] )?,
        owner_organization: string_at(&root, &["platform", "owner_organization"] )?,
        operator_organization: string_at(&root, &["platform", "operator_organization"] )?,
        sensor_id: string_at(&root, &["sensor", "id"] )?,
        calibration_status: string_at(&root, &["sensor", "calibration", "status"] )?,
        source_qc_scheme,
        source_qc_value,
        source_qc_meaning,
        measurement_uncertainty: parse_uncertainty(
            root.get("uncertainty").and_then(|v| v.get("measurement")),
            "measurement uncertainty",
        )?,
        representativeness_uncertainty: parse_uncertainty(
            root.get("uncertainty").and_then(|v| v.get("representativeness")),
            "representativeness uncertainty",
        )?,
        source_network: string_at(
            &root,
            &["provenance", "source_dataset", "network"],
        )?,
        source_dataset_uri: string_at(
            &root,
            &["provenance", "source_dataset", "uri"],
        )?,
        source_file_uri: string_at(&root, &["provenance", "source_file", "uri"] )?,
        source_file_sha256,
        source_record_id: string_at(&root, &["provenance", "source_record_id"] )?,
        access_classification,
        license: optional_string_at(&root, &["access", "license"]),
    })
}

fn get_at<'a>(root: &'a Value, path: &[&str]) -> Result<&'a Value, String> {
    path.iter().try_fold(root, |value, key| {
        value
            .get(*key)
            .ok_or_else(|| format!("missing required OCF field: {}", path.join(".")))
    })
}

fn string_at(root: &Value, path: &[&str]) -> Result<String, String> {
    get_at(root, path)?
        .as_str()
        .filter(|value| !value.trim().is_empty())
        .map(str::to_owned)
        .ok_or_else(|| format!("OCF field must be a non-empty string: {}", path.join(".")))
}

fn optional_string_at(root: &Value, path: &[&str]) -> Option<String> {
    path.iter()
        .try_fold(root, |value, key| value.get(*key))
        .and_then(Value::as_str)
        .map(str::to_owned)
}

fn number_at(root: &Value, path: &[&str]) -> Result<f64, String> {
    finite_number(get_at(root, path)?, &path.join("."))
}

fn finite_number(value: &Value, label: &str) -> Result<f64, String> {
    let number = value
        .as_f64()
        .ok_or_else(|| format!("OCF field must be numeric: {label}"))?;
    if !number.is_finite() {
        return Err(format!("OCF field must be finite: {label}"));
    }
    Ok(number)
}

fn time_support(value: Option<&Value>) -> Result<(String, String), String> {
    match value {
        Some(Value::String(instant)) if !instant.trim().is_empty() => {
            Ok((instant.clone(), instant.clone()))
        }
        Some(Value::Object(interval)) => {
            let start = interval
                .get("start")
                .and_then(Value::as_str)
                .filter(|value| !value.trim().is_empty())
                .ok_or_else(|| "phenomenon_time.start must be a non-empty timestamp".to_string())?;
            let end = interval
                .get("end")
                .and_then(Value::as_str)
                .filter(|value| !value.trim().is_empty())
                .ok_or_else(|| "phenomenon_time.end must be a non-empty timestamp".to_string())?;
            Ok((start.to_owned(), end.to_owned()))
        }
        _ => Err("phenomenon_time must be an ISO timestamp or start/end interval".into()),
    }
}

fn parse_vertical_coordinate(value: Option<&Value>) -> Result<Option<OceanVerticalCoordinate>, String> {
    let Some(value) = value else {
        return Ok(None);
    };
    if value.is_null() {
        return Ok(None);
    }
    let coordinate_type = string_at(value, &["coordinate_type"])?;
    let unit = string_at(value, &["unit"])?;
    let numeric_value = number_at(value, &["value"])?;
    match coordinate_type.as_str() {
        "pressure" if unit != "dbar" => {
            return Err("pressure coordinates must remain in dbar; do not relabel as depth".into());
        }
        "depth" | "height" if unit != "m" => {
            return Err("depth/height coordinates must use metres".into());
        }
        "pressure" | "depth" | "height" => {}
        _ => return Err(format!("unsupported vertical coordinate type: {coordinate_type}")),
    }
    let vertical_datum_uri = optional_string_at(value, &["vertical_datum_uri"]);
    if matches!(coordinate_type.as_str(), "depth" | "height")
        && vertical_datum_uri.as_deref().unwrap_or("").is_empty()
    {
        return Err("depth/height coordinates require an explicit vertical datum".into());
    }
    Ok(Some(OceanVerticalCoordinate {
        coordinate_type,
        value: numeric_value,
        unit,
        vertical_datum_uri,
    }))
}

fn parse_uncertainty(
    value: Option<&Value>,
    label: &str,
) -> Result<Option<OceanUncertainty>, String> {
    let Some(value) = value else {
        return Err(format!("missing {label} component"));
    };
    let status = string_at(value, &["status"])?;
    let standard_uncertainty = match value.get("standard_uncertainty") {
        Some(Value::Number(number)) => {
            let number = number
                .as_f64()
                .ok_or_else(|| format!("{label} must be numeric"))?;
            if !number.is_finite() || number < 0.0 {
                return Err(format!("{label} must be finite and non-negative"));
            }
            Some(number)
        }
        Some(Value::Null) | None => None,
        _ => return Err(format!("{label} must be a number or null")),
    };
    let unit = optional_string_at(value, &["unit"]);
    if status == "quantified" && (standard_uncertainty.is_none() || unit.is_none()) {
        return Err(format!("{label} marked quantified without value and unit"));
    }
    if status != "quantified" && standard_uncertainty.is_some() {
        return Err(format!("{label} has a numeric value but is not marked quantified"));
    }
    if !matches!(status.as_str(), "quantified" | "not_reported" | "not_applicable") {
        return Err(format!("unsupported {label} status: {status}"));
    }
    Ok(Some(OceanUncertainty {
        status,
        standard_uncertainty,
        unit,
        method_uri: optional_string_at(value, &["method_uri"]),
        notes: optional_string_at(value, &["notes"]),
    }))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn manifest() -> Value {
        serde_json::json!({
            "profile": {
                "id": OCF_OCEAN_OBSERVATION_PROFILE_ID,
                "version": OCF_OCEAN_OBSERVATION_PROFILE_VERSION
            },
            "manifest_id": "urn:uuid:manifest-1",
            "observation": {
                "id": "urn:uuid:observation-1",
                "phenomenon_time": "2026-12-17T12:00:00Z",
                "result_time": "2026-12-17T12:01:00Z",
                "observed_property": {
                    "uri": "https://vocab.nerc.ac.uk/standard_name/sea_water_temperature/",
                    "label": "sea water temperature",
                    "cf_standard_name": "sea_water_temperature"
                },
                "procedure": {
                    "kind": "in_situ_sensor",
                    "description": "Synthetic test observation"
                },
                "feature_of_interest": {
                    "geometry": {
                        "type": "Point",
                        "coordinates": [25.0, -34.0],
                        "crs": "OGC:CRS84"
                    }
                },
                "result": {"value": 19.7, "unit": "degree_Celsius"},
                "vertical_coordinate": {
                    "coordinate_type": "pressure",
                    "value": 50.0,
                    "unit": "dbar",
                    "vertical_datum_uri": null
                }
            },
            "platform": {
                "id": "urn:platform:synthetic-1",
                "kind": "glider",
                "owner_organization": "urn:org:owner",
                "operator_organization": "urn:org:operator"
            },
            "sensor": {
                "id": "urn:sensor:ctd-1",
                "calibration": {"status": "unknown"}
            },
            "quality": {
                "source_flag": {
                    "scheme": "iode_qc",
                    "value": "1",
                    "meaning": "good_data"
                }
            },
            "uncertainty": {
                "measurement": {
                    "status": "not_reported",
                    "standard_uncertainty": null,
                    "unit": null
                },
                "representativeness": {
                    "status": "not_reported",
                    "standard_uncertainty": null,
                    "unit": null
                }
            },
            "provenance": {
                "source_dataset": {
                    "network": "synthetic",
                    "uri": "urn:dataset:synthetic-1"
                },
                "source_file": {
                    "uri": "urn:source:synthetic-1",
                    "digest": {
                        "algorithm": "sha-256",
                        "value": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                    }
                },
                "source_record_id": "synthetic-record-1"
            },
            "access": {"classification": "public", "license": "CC0-1.0"}
        })
    }

    #[test]
    fn parses_public_observation_and_preserves_source_qc() {
        let point = parse_public_ocf_observation(&manifest().to_string()).unwrap();
        assert_eq!(point.source_qc_scheme, "iode_qc");
        assert_eq!(point.source_qc_value.as_deref(), Some("1"));
        assert_eq!(point.value, 19.7);
        assert_eq!(point.vertical_coordinate.as_ref().unwrap().unit, "dbar");
        assert_eq!(point.measurement_uncertainty.as_ref().unwrap().status, "not_reported");
    }

    #[test]
    fn projects_agulhas_coordinate_to_unit_sphere() {
        let point = parse_public_ocf_observation(&manifest().to_string()).unwrap();
        let xyz = point.unit_sphere_position();
        assert!(xyz.iter().all(|component| component.is_finite()));
        let radius = xyz.iter().map(|component| component * component).sum::<f32>().sqrt();
        assert!((radius - 1.0).abs() < 1e-5);
    }

    #[test]
    fn rejects_non_public_records() {
        let mut doc = manifest();
        doc["access"]["classification"] = Value::String("controlled".into());
        assert!(parse_public_ocf_observation(&doc.to_string()).unwrap_err().contains("non-public"));
    }

    #[test]
    fn rejects_unknown_qc_scheme_instead_of_guessing() {
        let mut doc = manifest();
        doc["quality"]["source_flag"]["scheme"] = Value::String("universal".into());
        assert!(parse_public_ocf_observation(&doc.to_string()).unwrap_err().contains("QC scheme"));
    }

    #[test]
    fn does_not_convert_pressure_to_depth() {
        let mut doc = manifest();
        doc["observation"]["vertical_coordinate"]["unit"] = Value::String("m".into());
        assert!(parse_public_ocf_observation(&doc.to_string()).unwrap_err().contains("pressure"));
    }

    #[test]
    fn depth_requires_a_vertical_datum() {
        let mut doc = manifest();
        doc["observation"]["vertical_coordinate"]["coordinate_type"] = Value::String("depth".into());
        doc["observation"]["vertical_coordinate"]["unit"] = Value::String("m".into());
        doc["observation"]["vertical_coordinate"]["vertical_datum_uri"] = Value::Null;
        assert!(parse_public_ocf_observation(&doc.to_string()).unwrap_err().contains("datum"));
    }

    #[test]
    fn unknown_uncertainty_is_not_zero() {
        let point = parse_public_ocf_observation(&manifest().to_string()).unwrap();
        assert_eq!(
            point.measurement_uncertainty.as_ref().unwrap().standard_uncertainty,
            None
        );
    }

    #[test]
    fn rejects_out_of_range_coordinates() {
        let mut doc = manifest();
        doc["observation"]["feature_of_interest"]["geometry"]["coordinates"][0] = Value::from(181.0);
        assert!(parse_public_ocf_observation(&doc.to_string()).unwrap_err().contains("valid range"));
    }

    #[test]
    fn rejects_malformed_source_digest() {
        let mut doc = manifest();
        doc["provenance"]["source_file"]["digest"]["value"] = Value::String("sha256".into());
        assert!(parse_public_ocf_observation(&doc.to_string()).unwrap_err().contains("digest"));
    }

    #[test]
    fn supports_time_interval_without_collapsing_it_to_an_instant() {
        let mut doc = manifest();
        doc["observation"]["phenomenon_time"] = serde_json::json!({
            "start": "2026-12-17T12:00:00Z",
            "end": "2026-12-17T12:05:00Z"
        });
        let point = parse_public_ocf_observation(&doc.to_string()).unwrap();
        assert_ne!(point.phenomenon_start, point.phenomenon_end);
    }
}
