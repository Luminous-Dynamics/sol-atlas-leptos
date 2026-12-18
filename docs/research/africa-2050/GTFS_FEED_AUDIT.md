# South African GTFS Schedule intake audit

This local utility is a focused source-readiness gate for a GTFS Schedule ZIP. It is designed to be run against an operator-published feed or a clearly labeled community feed once a snapshot is available.

## Run

```bash
python scripts/audit_gtfs_schedule.py /path/to/feed.zip \
  --as-of-date 2026-12-18 \
  --source-uri https://publisher.example/feed.zip \
  --output gtfs-audit.json
```

## Checks

- Required core GTFS files and core columns.
- Optional calendar, calendar_dates and feed_info header requirements when present.
- Empty core tables.
- Unique agency/stop/route/trip identifiers and referential integrity.
- Route type numeric/non-negative.
- Valid calendar dates, weekday flags, service references and exception records.
- GTFS times in the 0-99 hour range (e.g. 25:00:00 is valid).
- Positive and unique stop_sequence values; stop-time chronology is checked in sequence order, not source-file row order.
- Coordinate ranges when supplied.
- Estimated date coverage against the feed calendar and declared feed_info interval; at least 7 days is a warning threshold and 30 days is the preferred best-practice target.
- SHA-256 of the exact ZIP snapshot.

## Critical limitations

This utility is not a full GTFS Schedule validator. It does not validate every optional GTFS table, fare rules, pathways, transfers, shapes, accessibility semantics, translations, realtime feeds, operational truth, or whether the timetable is still in force. Coverage is a declared date-range estimate, not proof that every day or route has service.

Run MobilityData's canonical GTFS Validator as well: https://github.com/MobilityData/gtfs-validator

GTFS best practices recommend at least 7 days and ideally 30 days of static service coverage where the schedule is available. For GTFS-Realtime, apply the current official best-practice freshness and entity rules separately. Do not infer that South African operators currently publish realtime feeds because these thresholds exist.

## Tests

```bash
python -m unittest discover -s scripts/tests -v
```

The accompanying 13 tests use wholly synthetic feed ZIPs. Passing those tests proves local code behaviour on the fixtures only; it does not demonstrate conformance or quality of any South African operator/community feed.
