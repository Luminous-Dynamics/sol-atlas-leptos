#!/usr/bin/env python3
"""Fail-closed auditor for PVGIS v6 Typical Meteorological Year JSON/CSV.

This tool validates source/time-axis structure. It intentionally does not
apply PVGIS time_offset to timestamps or convert source-hour labels to UTC.
That transformation requires an explicit, independently reviewed policy.
Only Python's standard library is used at runtime.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

CLEAR_SKY_SOURCE = "CLEAR-SKY [Hofierka et al. (2002)]"
SUPPORTED_SOURCES = {"SARAH-3", "ERA5", CLEAR_SKY_SOURCE}
EXPECTED_CANONICAL_ENDPOINT = "/meteorological/typical-meteorological-year"
OFFSET_RE = re.compile(r"^(?P<sign>-?)(?P<minutes>\d{1,2}):(?P<seconds>\d{2}(?:\.\d+)?)$")
IRRADIANCE_FIELDS = {
    "global_horizontal_irradiance",
    "direct_horizontal_irradiance",
    "diffuse_horizontal_irradiance",
    "direct_normal_irradiance",
}
NONNEGATIVE_FIELDS = IRRADIANCE_FIELDS | {"wind_velocity", "surface_pressure", "surface_thermal_radiation_downwards"}
REQUIRED_SERIES = {
    "global_horizontal_irradiance",
    "direct_horizontal_irradiance",
    "diffuse_horizontal_irradiance",
    "direct_normal_irradiance",
    "dry_bulb_temperature",
    "wind_velocity",
    "wind_direction",
    "surface_pressure",
    "surface_thermal_radiation_downwards",
}
CSV_REQUIRED_COLUMNS = {
    "datetime",
    "time offset",
    "global horizontal irradiance",
    "direct horizontal irradiance",
    "diffuse horizontal irradiance",
    "direct normal irradiance",
    "dry bulb temperature",
    "wind velocity",
    "wind direction",
    "surface pressure",
    "surface thermal radiation downwards",
}


class AuditError(ValueError):
    """Input cannot be promoted under the v0.1 temporal evidence contract."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_offset_seconds(raw: Any) -> float:
    """Parse PVGIS MM:SS.z offset to signed seconds without applying it."""
    if not isinstance(raw, str):
        raise AuditError("time_offset must be a string in PVGIS MM:SS.z form")
    match = OFFSET_RE.fullmatch(raw.strip())
    if not match:
        raise AuditError(f"invalid PVGIS time_offset syntax: {raw!r}")
    minutes = int(match.group("minutes"))
    seconds = float(match.group("seconds"))
    if seconds < 0 or seconds >= 60:
        raise AuditError("time_offset seconds component must be in [0, 60)")
    total = minutes * 60.0 + seconds
    if match.group("sign") == "-":
        total = -total
    return total


def validate_source_offset(source: str, offset_seconds: float, tolerance_seconds: float = 0.11) -> None:
    if source not in SUPPORTED_SOURCES:
        raise AuditError(f"unsupported irradiance_source: {source!r}")
    if source == "ERA5" and not math.isclose(offset_seconds, -1800.0, abs_tol=tolerance_seconds):
        raise AuditError("PVGIS v6 ERA5 TMY time_offset must be -30:00.0")
    if source == CLEAR_SKY_SOURCE and not math.isclose(offset_seconds, 0.0, abs_tol=tolerance_seconds):
        raise AuditError("PVGIS v6 clear-sky TMY time_offset must be 00:00.0")
    if source == "SARAH-3" and abs(offset_seconds) > 3600.0:
        raise AuditError("PVGIS v6 SARAH-3 TMY time_offset must be within ±1 hour")


def parse_source_hour(value: Any) -> dt.datetime:
    if not isinstance(value, str):
        raise AuditError("source-hour timestamp must be a string")
    try:
        parsed = dt.datetime.fromisoformat(value)
    except ValueError as exc:
        raise AuditError(f"invalid source-hour timestamp: {value!r}") from exc
    if parsed.tzinfo is not None:
        raise AuditError("PVGIS source-hour labels must remain timezone-naive in this profile; timezone is separately bound")
    return parsed


def validate_timezone(name: Any) -> str:
    if not isinstance(name, str) or not name:
        raise AuditError("request timezone must be explicitly declared")
    try:
        ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        raise AuditError(f"unknown IANA timezone: {name!r}") from exc
    return name


def _validate_manifest(manifest: dict[str, Any], source: str, raw_bytes: bytes) -> str:
    if manifest.get("schema_version") != "0.1.0":
        raise AuditError("unsupported capture manifest schema_version")
    if manifest.get("api_version") != "6":
        raise AuditError("capture manifest must bind PVGIS API version 6")
    if manifest.get("canonical_endpoint") != EXPECTED_CANONICAL_ENDPOINT:
        raise AuditError("capture manifest must use the canonical PVGIS v6 TMY endpoint")
    request = manifest.get("request")
    if not isinstance(request, dict):
        raise AuditError("capture manifest request object is required")
    if request.get("irradiance_source") != source:
        raise AuditError("CLI source does not match manifest request.irradiance_source")
    timezone = validate_timezone(request.get("timezone"))
    location = manifest.get("location")
    if not isinstance(location, dict):
        raise AuditError("capture manifest location object is required")
    lat, lon = location.get("latitude"), location.get("longitude")
    if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
        raise AuditError("location latitude/longitude must be numeric")
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise AuditError("location latitude/longitude are out of range")
    if manifest.get("response_origin") not in {"official_openapi_example", "api_capture"}:
        raise AuditError("response_origin must be official_openapi_example or api_capture")
    capture = manifest.get("source_capture")
    if not isinstance(capture, dict):
        raise AuditError("source_capture object is required")
    if manifest.get("response_origin") == "api_capture":
        retrieved = manifest.get("retrieved_at_utc")
        if not isinstance(retrieved, str) or not retrieved:
            raise AuditError("api_capture requires retrieved_at_utc")
        try:
            retrieved_dt = dt.datetime.fromisoformat(retrieved.replace("Z", "+00:00"))
        except ValueError as exc:
            raise AuditError("retrieved_at_utc must be an ISO-8601 timestamp") from exc
        if retrieved_dt.tzinfo is None or retrieved_dt.utcoffset() != dt.timedelta(0):
            raise AuditError("retrieved_at_utc must carry an explicit UTC offset")
        expected_digest = capture.get("raw_response_sha256")
        if capture.get("raw_snapshot_ingested") is not True:
            raise AuditError("api_capture requires raw_snapshot_ingested=true")
        if not isinstance(expected_digest, str) or not re.fullmatch(r"[a-f0-9]{64}", expected_digest):
            raise AuditError("api_capture requires a lowercase 64-character raw_response_sha256")
        if expected_digest != sha256_bytes(raw_bytes):
            raise AuditError("raw_response_sha256 does not match the exact input response bytes")
    else:
        if capture.get("raw_snapshot_ingested") is not False or capture.get("raw_response_sha256") is not None:
            raise AuditError("documentation fixtures cannot claim raw response acquisition or a response digest")
    if capture.get("openapi_snapshot_ingested") is True:
        if not isinstance(capture.get("openapi_sha256"), str) or not re.fullmatch(r"[a-f0-9]{64}", capture["openapi_sha256"]):
            raise AuditError("ingested OpenAPI snapshot requires a lowercase 64-character digest")
    elif capture.get("openapi_sha256") is not None:
        raise AuditError("OpenAPI digest cannot be supplied when openapi_snapshot_ingested is not true")
    if manifest.get("claim_ceiling") is None:
        raise AuditError("claim_ceiling is required")
    return timezone


def _validate_series(name: str, series: Any) -> tuple[list[str], int]:
    if not isinstance(series, dict):
        raise AuditError(f"series {name!r} must be an object")
    times = series.get("time")
    values = series.get("values")
    if not isinstance(times, list) or not isinstance(values, list):
        raise AuditError(f"series {name!r} must contain time[] and values[]")
    if not times or len(times) != len(values):
        raise AuditError(f"series {name!r} must contain equal non-empty time[] and values[]")
    parsed = [parse_source_hour(item) for item in times]
    for left, right in zip(parsed, parsed[1:]):
        delta = right - left
        if delta.total_seconds() != 3600:
            raise AuditError(f"series {name!r} is not strictly contiguous hourly source time")
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise AuditError(f"series {name!r} has non-finite/non-numeric value at index {index}")
        if name in NONNEGATIVE_FIELDS and float(value) < 0:
            raise AuditError(f"series {name!r} has a negative value at index {index}")
    if name == "surface_pressure" and any(float(v) <= 0 for v in values):
        raise AuditError("surface_pressure must be strictly positive")
    if name == "wind_direction" and any(not (0.0 <= float(v) <= 360.0) for v in values):
        raise AuditError("wind_direction must be within [0, 360]")
    return times, len(values)


def audit_tmy_json(payload: dict[str, Any], manifest: dict[str, Any], source: str, raw_bytes: bytes) -> dict[str, Any]:
    timezone = _validate_manifest(manifest, source, raw_bytes)
    if not isinstance(payload, dict):
        raise AuditError("PVGIS TMY JSON root must be an object")
    offset_raw = payload.get("time_offset")
    offset_seconds = parse_offset_seconds(offset_raw)
    validate_source_offset(source, offset_seconds)
    if not isinstance(payload.get("weighting_scheme"), str) or not payload["weighting_scheme"]:
        raise AuditError("weighting_scheme is required")
    if not isinstance(payload.get("finkelstein_schafer_method"), str) or not payload["finkelstein_schafer_method"]:
        raise AuditError("finkelstein_schafer_method is required")
    tmy = payload.get("typical_meteorological_year")
    if not isinstance(tmy, dict):
        raise AuditError("typical_meteorological_year object is required")
    absent = sorted(REQUIRED_SERIES - set(tmy))
    if absent:
        raise AuditError(f"missing required TMY series: {', '.join(absent)}")
    series_summaries: dict[str, Any] = {}
    common_times: list[str] | None = None
    for name, series in sorted(tmy.items()):
        times, count = _validate_series(name, series)
        if common_times is None:
            common_times = times
        elif times != common_times:
            raise AuditError(f"series {name!r} timestamps do not match the common source-hour axis")
        series_summaries[name] = {"samples": count, "first_source_hour": times[0], "last_source_hour": times[-1]}
    return {
        "status": "PASS_STRUCTURAL_TEMPORAL_AUDIT",
        "claim_ceiling": "PVGIS v6 response structure and declared time-axis semantics only; no measurement validation or site-yield qualification",
        "api_version": "6",
        "canonical_endpoint": EXPECTED_CANONICAL_ENDPOINT,
        "irradiance_source": source,
        "request_timezone": timezone,
        "source_time_basis": "PVGIS source-hour labels retained verbatim; timezone bound separately in capture manifest",
        "time_offset_raw": offset_raw,
        "time_offset_seconds": offset_seconds,
        "time_offset_application": "NOT_APPLIED; direction and timezone conversion are not inferred by this auditor",
        "samples_per_series": len(common_times or []),
        "series": series_summaries,
        "response_sha256": sha256_bytes(raw_bytes),
        "capture_manifest_sha256": sha256_bytes(json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")),
        "limitations": [
            "Documentation fixtures are not acquired API responses or South African observations.",
            "A structural pass does not validate irradiance against a calibrated instrument.",
            "A source-hour label and time_offset are preserved; no automatic resampling or clock shift is performed.",
            "PVGIS model output is not plant-metered AC production, grid export rights, or bankability evidence."
        ]
    }


def audit_tmy_csv(csv_text: str, manifest: dict[str, Any], source: str, raw_bytes: bytes) -> dict[str, Any]:
    timezone = _validate_manifest(manifest, source, raw_bytes)
    reader = csv.DictReader(csv_text.splitlines())
    if reader.fieldnames is None:
        raise AuditError("CSV header is required")
    normalized_names = [name.strip().lower() for name in reader.fieldnames if name is not None]
    if len(normalized_names) != len(set(normalized_names)):
        raise AuditError("CSV contains duplicate column names after normalization")
    normalized = {name.strip().lower(): name for name in reader.fieldnames if name is not None}
    time_col = normalized.get("datetime")
    offset_col = normalized.get("time offset")
    ghi_col = normalized.get("global horizontal irradiance")
    missing_columns = sorted(CSV_REQUIRED_COLUMNS - set(normalized))
    if missing_columns:
        raise AuditError("PVGIS v6 TMY CSV is missing fixed required columns: " + ", ".join(missing_columns))
    rows = list(reader)
    if not rows:
        raise AuditError("CSV must contain at least one data row")
    numeric_columns = [column for key, column in normalized.items() if key not in {"datetime", "time offset"}]
    for row_index, row in enumerate(rows):
        if None in row:
            raise AuditError(f"CSV row {row_index} contains more values than declared columns")
        for column in numeric_columns:
            raw_value = row.get(column)
            if raw_value is None or not raw_value.strip():
                raise AuditError(f"CSV column {column!r} has a missing value at row {row_index}")
            try:
                numeric_value = float(raw_value)
            except ValueError as exc:
                raise AuditError(f"CSV column {column!r} has a non-numeric value at row {row_index}") from exc
            if not math.isfinite(numeric_value):
                raise AuditError(f"CSV column {column!r} has a non-finite value at row {row_index}")
            normalized_key = column.strip().lower()
            if normalized_key in {"global horizontal irradiance", "direct horizontal irradiance", "diffuse horizontal irradiance", "direct normal irradiance", "wind velocity", "surface thermal radiation downwards"} and numeric_value < 0:
                raise AuditError(f"CSV column {column!r} has a negative value at row {row_index}")
            if normalized_key == "surface pressure" and numeric_value <= 0:
                raise AuditError(f"CSV column {column!r} must be positive at row {row_index}")
            if normalized_key == "wind direction" and not (0.0 <= numeric_value <= 360.0):
                raise AuditError(f"CSV column {column!r} is outside [0, 360] at row {row_index}")
    offsets = {row.get(offset_col, "").strip() for row in rows}
    if len(offsets) != 1 or "" in offsets:
        raise AuditError("CSV Time Offset must be present and constant across the response")
    offset_raw = next(iter(offsets))
    offset_seconds = parse_offset_seconds(offset_raw)
    validate_source_offset(source, offset_seconds)
    times = [parse_source_hour(row.get(time_col, "").strip()) for row in rows]
    for left, right in zip(times, times[1:]):
        if (right - left).total_seconds() != 3600:
            raise AuditError("CSV Datetime must be strictly contiguous hourly source time")
    return {
        "status": "PASS_STRUCTURAL_TEMPORAL_AUDIT",
        "claim_ceiling": "PVGIS v6 CSV structure and declared time-axis semantics only; no measurement validation or site-yield qualification",
        "api_version": "6",
        "canonical_endpoint": EXPECTED_CANONICAL_ENDPOINT,
        "irradiance_source": source,
        "request_timezone": timezone,
        "source_time_basis": "PVGIS source-hour labels retained verbatim; timezone bound separately in capture manifest",
        "time_offset_raw": offset_raw,
        "time_offset_seconds": offset_seconds,
        "time_offset_application": "NOT_APPLIED; direction and timezone conversion are not inferred by this auditor",
        "samples": len(rows),
        "first_source_hour": times[0].isoformat(sep=" "),
        "last_source_hour": times[-1].isoformat(sep=" "),
        "response_sha256": sha256_bytes(raw_bytes),
        "capture_manifest_sha256": sha256_bytes(json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")),
        "limitations": ["CSV structural audit only; values are not independently validated.", "No offset application, timezone conversion, imputation or resampling is performed."]
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("json", "csv"), required=True)
    parser.add_argument("--response", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--source", choices=sorted(SUPPORTED_SOURCES), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    raw = args.response.read_bytes()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if args.format == "json":
        payload = json.loads(raw.decode("utf-8"))
        report = audit_tmy_json(payload, manifest, args.source, raw)
    else:
        report = audit_tmy_csv(raw.decode("utf-8-sig"), manifest, args.source, raw)
    report["input_response_path"] = args.response.as_posix()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AuditError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"AUDIT_FAIL: {exc}", file=sys.stderr)
        raise SystemExit(2)
