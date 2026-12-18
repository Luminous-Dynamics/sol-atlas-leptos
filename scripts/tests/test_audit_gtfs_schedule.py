"""Synthetic offline tests for the GTFS Schedule intake auditor."""
from __future__ import annotations

import csv
import sys
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_gtfs_schedule import audit_feed  # noqa: E402


def make_feed(path: Path, *, end_date: str = "20270131", invalid_route_ref: bool = False,
              duplicate_trip: bool = False, invalid_time: bool = False,
              sequence_order: bool = True, include_feed_info: bool = True, include_calendar: bool = True,
              decreasing_times: bool = False, start_date: str = "20261201") -> Path:
    tables = {
        "agency.txt": [
            ["agency_id", "agency_name", "agency_url", "agency_timezone"],
            ["A1", "Synthetic Transit", "https://example.test", "Africa/Johannesburg"],
        ],
        "stops.txt": [
            ["stop_id", "stop_name", "stop_lat", "stop_lon"],
            ["S1", "Synthetic Central", "-26.2", "28.0"],
            ["S2", "Synthetic East", "-26.1", "28.1"],
        ],
        "routes.txt": [
            ["route_id", "agency_id", "route_type"],
            ["R1", "A1", "2"],
        ],
        "trips.txt": [
            ["route_id", "service_id", "trip_id"],
            ["R1", "WK", "T1"],
        ],
        "stop_times.txt": [
            ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"],
            ["T1", ("25:00:00" if sequence_order else "25:20:00") if not invalid_time else "25:70:00", ("25:00:00" if sequence_order else "25:20:00"), "S1", "1" if sequence_order else "2"],
            ["T1", "24:20:00" if decreasing_times else ("25:20:00" if sequence_order else "25:00:00"), "24:20:00" if decreasing_times else ("25:20:00" if sequence_order else "25:00:00"), "S2", "2" if sequence_order else "1"],
        ],
        "calendar.txt": [
            ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date", "end_date"],
            ["WK", "1", "1", "1", "1", "1", "0", "0", start_date, end_date],
        ],
    }
    if invalid_route_ref:
        tables["trips.txt"][1][0] = "MISSING"
    if duplicate_trip:
        tables["trips.txt"].append(["R1", "WK", "T1"])
    if not include_calendar:
        tables.pop("calendar.txt")
    if include_feed_info:
        tables["feed_info.txt"] = [
            ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date", "feed_end_date", "feed_version"],
            ["Synthetic Publisher", "https://example.test", "en", start_date, end_date, "test-1"],
        ]
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for filename, rows in tables.items():
            import io
            buffer = io.StringIO()
            writer = csv.writer(buffer, lineterminator="\n")
            writer.writerows(rows)
            archive.writestr(filename, buffer.getvalue())
    return path


class GTFSIntakeAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.as_of = date(2026, 12, 18)

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_feed_with_long_horizon_passes(self):
        result = audit_feed(make_feed(self.root / "valid.zip"), self.as_of)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["foreign_key_checks"]["trip_ids"], 1)
        self.assertEqual(result["coverage"]["days_from_audit_date_inclusive"], 45)
        self.assertEqual(result["errors"], [])

    def test_feed_under_seven_days_warns(self):
        result = audit_feed(make_feed(self.root / "short.zip", end_date="20261222"), self.as_of)
        self.assertEqual(result["status"], "pass_with_warnings")
        self.assertTrue(any("at least 7 days" in warning for warning in result["warnings"]))

    def test_feed_between_seven_and_thirty_days_warns(self):
        result = audit_feed(make_feed(self.root / "medium.zip", end_date="20261230"), self.as_of)
        self.assertEqual(result["status"], "pass_with_warnings")
        self.assertTrue(any("ideally 30 days" in warning for warning in result["warnings"]))

    def test_unknown_route_reference_fails(self):
        result = audit_feed(make_feed(self.root / "badref.zip", invalid_route_ref=True), self.as_of)
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any("unknown route_id" in error for error in result["errors"]))

    def test_duplicate_trip_id_fails(self):
        result = audit_feed(make_feed(self.root / "duplicate.zip", duplicate_trip=True), self.as_of)
        self.assertTrue(any("duplicate trip_id" in error for error in result["errors"]))

    def test_invalid_gtfs_time_fails(self):
        result = audit_feed(make_feed(self.root / "badtime.zip", invalid_time=True), self.as_of)
        self.assertTrue(any("invalid arrival_time" in error for error in result["errors"]))

    def test_stop_times_rows_need_not_be_pre_sorted_by_trip_sequence(self):
        result = audit_feed(make_feed(self.root / "unordered.zip", sequence_order=False), self.as_of)
        self.assertEqual(result["status"], "pass")

    def test_duplicate_stop_sequence_fails(self):
        path = make_feed(self.root / "dupseq.zip")
        with zipfile.ZipFile(path, "r") as source:
            content = {name: source.read(name) for name in source.namelist()}
        text = content["stop_times.txt"].decode().replace("S2,2", "S2,1")
        with zipfile.ZipFile(path, "w") as target:
            for name, raw in content.items():
                target.writestr(name, text.encode() if name == "stop_times.txt" else raw)
        result = audit_feed(path, self.as_of)
        self.assertTrue(any("duplicate stop_sequence" in error for error in result["errors"]))

    def test_non_monotonic_times_fail(self):
        result = audit_feed(make_feed(self.root / "decreasing.zip", decreasing_times=True), self.as_of)
        self.assertTrue(any("non-monotonic stop times" in error for error in result["errors"]))

    def test_future_start_does_not_overstate_available_horizon(self):
        result = audit_feed(make_feed(self.root / "future.zip", start_date="20270101", end_date="20270131"), self.as_of)
        self.assertEqual(result["coverage"]["days_from_audit_date_inclusive"], 31)
        self.assertTrue(any("starts 2027-01-01" in warning for warning in result["warnings"]))

    def test_feed_without_calendar_or_calendar_dates_fails(self):
        result = audit_feed(make_feed(self.root / "nocalendar.zip", include_calendar=False), self.as_of)
        self.assertTrue(any("at least one of calendar.txt" in error for error in result["errors"]))

    def test_missing_optional_feed_info_is_supported(self):
        result = audit_feed(make_feed(self.root / "noinfo.zip", include_feed_info=False), self.as_of)
        self.assertNotEqual(result["status"], "fail")
        self.assertEqual(result["feed_info"], {})

    def test_snapshot_hash_is_sha256(self):
        result = audit_feed(make_feed(self.root / "hash.zip"), self.as_of)
        self.assertEqual(len(result["snapshot_sha256"]), 64)
        self.assertTrue(all(ch in "0123456789abcdef" for ch in result["snapshot_sha256"]))


if __name__ == "__main__":
    unittest.main()
