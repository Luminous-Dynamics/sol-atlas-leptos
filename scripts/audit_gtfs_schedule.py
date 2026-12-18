#!/usr/bin/env python3
"""Offline GTFS Schedule intake audit for Sol Atlas / South Africa 2050.

This is a focused data-readiness gate, not a complete GTFS conformance
validator. For full conformance, also run MobilityData's canonical GTFS
Validator. No network access is performed by this script.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any

REQUIRED_FILES = {
    "agency.txt": {"agency_name", "agency_url", "agency_timezone"},
    "stops.txt": {"stop_id", "stop_name"},
    "routes.txt": {"route_id", "route_type"},
    "trips.txt": {"route_id", "service_id", "trip_id"},
    "stop_times.txt": {"trip_id", "stop_id", "stop_sequence"},
}
TIME_RE = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2})$")


class FeedAuditError(ValueError):
    """Raised for unreadable or structurally unusable feed archives."""


def _read_table(archive: zipfile.ZipFile, name: str, *, required: bool = True) -> tuple[list[str], list[dict[str, str]]]:
    try:
        raw = archive.read(name)
    except KeyError:
        if required:
            raise FeedAuditError(f"missing required GTFS file: {name}")
        return [], []
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise FeedAuditError(f"{name} is not valid UTF-8: {exc}") from exc
    reader = csv.DictReader(io.StringIO(text, newline=""))
    if not reader.fieldnames:
        raise FeedAuditError(f"{name} has no CSV header")
    headers = [header.strip() for header in reader.fieldnames]
    rows: list[dict[str, str]] = []
    for line_no, row in enumerate(reader, start=2):
        if None in row:
            raise FeedAuditError(f"{name}:{line_no} has more values than the header")
        clean = {str(k).strip(): (v or "").strip() for k, v in row.items() if k is not None}
        if not any(clean.values()):
            continue
        rows.append(clean)
    return headers, rows


def _check_headers(name: str, headers: list[str], required: set[str], errors: list[str]) -> None:
    missing = required - set(headers)
    if missing:
        errors.append(f"{name} missing required columns: {', '.join(sorted(missing))}")


def _parse_gtfs_date(value: str, where: str, errors: list[str]) -> date | None:
    try:
        return datetime.strptime(value, "%Y%m%d").date()
    except (TypeError, ValueError):
        errors.append(f"{where} has invalid date {value!r}; expected YYYYMMDD")
        return None


def _valid_gtfs_time(value: str) -> bool:
    match = TIME_RE.match(value)
    if not match:
        return False
    hour, minute, second = match.groups()
    return int(hour) <= 99 and int(minute) < 60 and int(second) < 60


def _time_seconds(value: str) -> int:
    hour, minute, second = (int(part) for part in value.split(":"))
    return hour * 3600 + minute * 60 + second


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit_feed(path: Path, as_of: date, *, source_uri: str | None = None) -> dict[str, Any]:
    if not path.is_file():
        raise FeedAuditError(f"feed archive does not exist: {path}")
    if as_of < date(1900, 1, 1) or as_of > date(2200, 12, 31):
        raise FeedAuditError("audit date is outside supported range")
    if not zipfile.is_zipfile(path):
        raise FeedAuditError(f"input is not a ZIP archive: {path}")

    errors: list[str] = []
    warnings: list[str] = []
    tables: dict[str, list[dict[str, str]]] = {}
    headers_by_table: dict[str, list[str]] = {}

    try:
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
            for filename, required_columns in REQUIRED_FILES.items():
                if filename not in names:
                    errors.append(f"missing required GTFS file: {filename}")
                    tables[filename] = []
                    headers_by_table[filename] = []
                    continue
                headers, rows = _read_table(archive, filename)
                headers_by_table[filename] = headers
                tables[filename] = rows
                _check_headers(filename, headers, required_columns, errors)
            optional_columns = {
                "calendar.txt": {"service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date", "end_date"},
                "calendar_dates.txt": {"service_id", "date", "exception_type"},
                "feed_info.txt": {"feed_publisher_name", "feed_publisher_url", "feed_lang"},
            }
            for optional in ("calendar.txt", "calendar_dates.txt", "feed_info.txt"):
                headers, rows = _read_table(archive, optional, required=False)
                headers_by_table[optional] = headers
                tables[optional] = rows
                if headers:
                    _check_headers(optional, headers, optional_columns[optional], errors)
            if not tables.get("calendar.txt") and not tables.get("calendar_dates.txt"):
                errors.append("at least one of calendar.txt or calendar_dates.txt is required")
            for required_name in REQUIRED_FILES:
                if not tables.get(required_name):
                    errors.append(f"{required_name} contains no data rows")
    except (zipfile.BadZipFile, OSError) as exc:
        raise FeedAuditError(f"could not read GTFS ZIP: {exc}") from exc

    agency_rows = tables.get("agency.txt", [])
    stop_rows = tables.get("stops.txt", [])
    route_rows = tables.get("routes.txt", [])
    trip_rows = tables.get("trips.txt", [])
    stop_time_rows = tables.get("stop_times.txt", [])
    calendar_rows = tables.get("calendar.txt", [])
    calendar_date_rows = tables.get("calendar_dates.txt", [])
    feed_info_rows = tables.get("feed_info.txt", [])

    def unique_ids(rows: list[dict[str, str]], key: str, table: str) -> set[str]:
        seen: set[str] = set()
        duplicates: set[str] = set()
        for index, row in enumerate(rows, start=2):
            value = row.get(key, "")
            if not value:
                errors.append(f"{table}:{index} has empty {key}")
            elif value in seen:
                duplicates.add(value)
            else:
                seen.add(value)
        for value in sorted(duplicates):
            errors.append(f"{table} has duplicate {key}={value!r}")
        return seen

    agency_ids = unique_ids(agency_rows, "agency_id", "agency.txt") if "agency_id" in headers_by_table["agency.txt"] else set()
    if len(agency_rows) > 1 and "agency_id" not in headers_by_table["agency.txt"]:
        errors.append("agency.txt must include agency_id when more than one agency is defined")
    stop_ids = unique_ids(stop_rows, "stop_id", "stops.txt")
    route_ids = unique_ids(route_rows, "route_id", "routes.txt")
    trip_ids = unique_ids(trip_rows, "trip_id", "trips.txt")

    for index, row in enumerate(route_rows, start=2):
        agency_id = row.get("agency_id", "")
        if agency_id and (not agency_ids or agency_id not in agency_ids):
            errors.append(f"routes.txt:{index} references unknown agency_id={agency_id!r}")
        try:
            route_type = int(row.get("route_type", ""))
            if route_type < 0:
                errors.append(f"routes.txt:{index} route_type must be non-negative")
        except ValueError:
            errors.append(f"routes.txt:{index} has invalid route_type={row.get('route_type')!r}")

    service_ids: set[str] = set()
    calendar_service_seen: set[str] = set()
    for index, row in enumerate(calendar_rows, start=2):
        service_id = row.get("service_id", "")
        if not service_id:
            errors.append(f"calendar.txt:{index} has empty service_id")
        elif service_id in calendar_service_seen:
            errors.append(f"calendar.txt has duplicate service_id={service_id!r}")
        calendar_service_seen.add(service_id)
        service_ids.add(service_id)
        start = _parse_gtfs_date(row.get("start_date", ""), f"calendar.txt:{index} start_date", errors)
        end = _parse_gtfs_date(row.get("end_date", ""), f"calendar.txt:{index} end_date", errors)
        if start and end and start > end:
            errors.append(f"calendar.txt:{index} start_date is after end_date")
        for day in ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"):
            value = row.get(day, "")
            if value not in {"0", "1"}:
                errors.append(f"calendar.txt:{index} {day} must be 0 or 1")

    exception_dates: list[date] = []
    exception_keys: set[tuple[str, str]] = set()
    for index, row in enumerate(calendar_date_rows, start=2):
        service_id = row.get("service_id", "")
        if not service_id:
            errors.append(f"calendar_dates.txt:{index} has empty service_id")
        service_ids.add(service_id)
        raw_date = row.get("date", "")
        exception_date = _parse_gtfs_date(raw_date, f"calendar_dates.txt:{index} date", errors)
        if exception_date:
            exception_dates.append(exception_date)
        key = (service_id, raw_date)
        if key in exception_keys:
            errors.append(f"calendar_dates.txt has duplicate service_id/date pair {key!r}")
        exception_keys.add(key)
        if row.get("exception_type", "") not in {"1", "2"}:
            errors.append(f"calendar_dates.txt:{index} exception_type must be 1 or 2")

    for index, row in enumerate(trip_rows, start=2):
        if row.get("route_id", "") not in route_ids:
            errors.append(f"trips.txt:{index} references unknown route_id={row.get('route_id')!r}")
        if row.get("service_id", "") not in service_ids:
            errors.append(f"trips.txt:{index} references unknown service_id={row.get('service_id')!r}")

    stop_sequence_by_trip: dict[str, list[int]] = defaultdict(list)
    times_by_trip: dict[str, list[tuple[int, int, int]]] = defaultdict(list)
    for index, row in enumerate(stop_time_rows, start=2):
        trip_id = row.get("trip_id", "")
        stop_id = row.get("stop_id", "")
        if trip_id not in trip_ids:
            errors.append(f"stop_times.txt:{index} references unknown trip_id={trip_id!r}")
        if stop_id not in stop_ids:
            errors.append(f"stop_times.txt:{index} references unknown stop_id={stop_id!r}")
        arrival = row.get("arrival_time", "")
        departure = row.get("departure_time", "")
        if not arrival and not departure:
            errors.append(f"stop_times.txt:{index} must provide arrival_time or departure_time")
        for field, value in (("arrival_time", arrival), ("departure_time", departure)):
            if value and not _valid_gtfs_time(value):
                errors.append(f"stop_times.txt:{index} has invalid {field}={value!r}; expected 0-99:MM:SS")
        try:
            sequence = int(row.get("stop_sequence", ""))
            if sequence <= 0:
                errors.append(f"stop_times.txt:{index} stop_sequence must be positive")
            stop_sequence_by_trip[trip_id].append(sequence)
            if arrival and _valid_gtfs_time(arrival):
                times_by_trip[trip_id].append((sequence, _time_seconds(arrival), index))
            if departure and _valid_gtfs_time(departure):
                times_by_trip[trip_id].append((sequence, _time_seconds(departure), index))
        except ValueError:
            errors.append(f"stop_times.txt:{index} has invalid stop_sequence={row.get('stop_sequence')!r}")

    for trip_id, sequences in stop_sequence_by_trip.items():
        if len(sequences) != len(set(sequences)):
            errors.append(f"trip {trip_id!r} has duplicate stop_sequence values")
    for trip_id, events in times_by_trip.items():
        ordered_events = sorted(events, key=lambda item: (item[0], item[2]))
        previous = None
        for sequence, seconds, row_index in ordered_events:
            if previous is not None and seconds < previous[1]:
                errors.append(
                    f"trip {trip_id!r} has non-monotonic stop times at stop_sequence={sequence} (row {row_index})"
                )
                break
            previous = (sequence, seconds)

    for index, row in enumerate(stop_rows, start=2):
        lat, lon = row.get("stop_lat", ""), row.get("stop_lon", "")
        if lat or lon:
            try:
                lat_value, lon_value = float(lat), float(lon)
                if not (-90 <= lat_value <= 90 and -180 <= lon_value <= 180):
                    errors.append(f"stops.txt:{index} coordinates out of bounds")
            except ValueError:
                errors.append(f"stops.txt:{index} has non-numeric coordinates")

    calendar_starts: list[date] = []
    calendar_ends: list[date] = []
    feed_starts: list[date] = []
    feed_ends: list[date] = []
    for index, row in enumerate(calendar_rows, start=2):
        start = _parse_gtfs_date(row.get("start_date", ""), f"calendar.txt:{index} start_date", [])
        end = _parse_gtfs_date(row.get("end_date", ""), f"calendar.txt:{index} end_date", [])
        if start:
            calendar_starts.append(start)
        if end:
            calendar_ends.append(end)
    for index, row in enumerate(feed_info_rows, start=2):
        if row.get("feed_start_date"):
            d = _parse_gtfs_date(row["feed_start_date"], f"feed_info.txt:{index} feed_start_date", errors)
            if d:
                feed_starts.append(d)
        if row.get("feed_end_date"):
            d = _parse_gtfs_date(row["feed_end_date"], f"feed_info.txt:{index} feed_end_date", errors)
            if d:
                feed_ends.append(d)
    if exception_dates:
        calendar_starts.append(min(exception_dates))
        calendar_ends.append(max(exception_dates))
    base_start = min(calendar_starts) if calendar_starts else None
    base_end = max(calendar_ends) if calendar_ends else None
    coverage_start = max([d for d in (base_start, min(feed_starts) if feed_starts else None) if d]) if (base_start or feed_starts) else None
    coverage_end = min([d for d in (base_end, max(feed_ends) if feed_ends else None) if d]) if (base_end or feed_ends) else None
    if coverage_start and coverage_end and coverage_start > coverage_end:
        errors.append("declared feed_info date range does not overlap calendar service date range")
    effective_start = max(as_of, coverage_start) if coverage_start else as_of
    coverage_days = max(0, (coverage_end - effective_start).days + 1) if coverage_end else None
    if coverage_start and coverage_start > as_of:
        warnings.append(f"schedule coverage starts {coverage_start.isoformat()}, after audit date {as_of.isoformat()}")
    if coverage_end is None:
        warnings.append("could not determine schedule coverage end date")
    else:
        remaining = coverage_days if coverage_days is not None else 0
        if remaining < 7:
            warnings.append(f"schedule coverage ends in {max(0, remaining)} day(s); GTFS best practice is at least 7 days")
        elif remaining < 30:
            warnings.append(f"schedule coverage is {remaining} days; GTFS best practice is ideally 30 days")
        if coverage_end < as_of:
            warnings.append("schedule coverage is entirely stale relative to the audit date")

    feed_metadata: dict[str, str] = {}
    if len(feed_info_rows) > 1:
        warnings.append("feed_info.txt contains multiple rows; review agency/feed metadata conventions")
    if feed_info_rows:
        feed_metadata = feed_info_rows[0]

    row_counts = {name: len(rows) for name, rows in tables.items()}
    return {
        "audit_version": "0.2.0",
        "feed_path_name": path.name,
        "source_uri": source_uri,
        "snapshot_sha256": _sha256(path),
        "audited_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "audit_as_of_date": as_of.isoformat(),
        "feed_info": {k: v for k, v in feed_metadata.items() if v},
        "tables": row_counts,
        "coverage": {
            "start_date": coverage_start.isoformat() if coverage_start else None,
            "end_date": coverage_end.isoformat() if coverage_end else None,
            "days_from_audit_date_inclusive": coverage_days,
            "calendar_service_ids": len(service_ids),
        },
        "foreign_key_checks": {
            "agency_ids": len(agency_ids),
            "stop_ids": len(stop_ids),
            "route_ids": len(route_ids),
            "trip_ids": len(trip_ids),
            "service_ids": len(service_ids),
            "stop_time_rows": len(stop_time_rows),
        },
        "errors": errors,
        "warnings": warnings,
        "status": "fail" if errors else ("pass_with_warnings" if warnings else "pass"),
        "limitations": [
            "This is a focused intake audit, not full GTFS Schedule conformance validation.",
            "Coverage horizon is a date-range estimate; it does not prove that every route or day has scheduled service.",
            "It does not prove that the operator actually operates the published service.",
            "It does not validate fares, pathways, shapes, transfers, accessibility, or realtime feeds in this version.",
            "It does not replace independent ground-truth checks, operator confirmation, or MobilityData's canonical GTFS Validator.",
        ],
        "recommended_full_validator": "https://github.com/MobilityData/gtfs-validator",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed_zip", type=Path)
    parser.add_argument("--as-of-date", required=True, help="Audit reference date, YYYY-MM-DD")
    parser.add_argument("--source-uri", help="Official feed URL or source repository URL")
    parser.add_argument("--output", type=Path, help="Write JSON report here; stdout if omitted")
    args = parser.parse_args(argv)
    try:
        as_of = date.fromisoformat(args.as_of_date)
        report = audit_feed(args.feed_zip, as_of, source_uri=args.source_uri)
    except (ValueError, FeedAuditError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    payload = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        print(f"Wrote {args.output} ({report['status']})")
    else:
        print(payload, end="")
    return 1 if report["status"] == "fail" else 0


if __name__ == "__main__":
    sys.exit(main())
