import copy
import json
import unittest
from pathlib import Path

import jsonschema

from pvgis_tmy_audit import AuditError, audit_tmy_csv, audit_tmy_json, parse_offset_seconds

HERE = Path(__file__).parent
FIXTURE = HERE / "fixtures" / "official_openapi_tmy_example_trimmed.json"
MANIFEST = HERE / "fixtures" / "documentation_fixture_manifest.json"
RAW = FIXTURE.read_bytes()
PAYLOAD = json.loads(RAW)
MAN = json.loads(MANIFEST.read_text())
SCHEMA = json.loads((HERE.parents[1] / "schemas" / "pvgis-v6-tmy-capture-manifest-v0.1.schema.json").read_text())


class OffsetTests(unittest.TestCase):
    def test_sarah_offset(self):
        self.assertAlmostEqual(parse_offset_seconds("10:37.6"), 637.6)

    def test_era5_negative_offset(self):
        self.assertEqual(parse_offset_seconds("-30:00.0"), -1800.0)

    def test_clear_sky_zero(self):
        self.assertEqual(parse_offset_seconds("00:00.0"), 0.0)

    def test_reject_bad_format(self):
        for value in ["10.5", "1:60.0", "-", "", None, 30]:
            with self.subTest(value=value), self.assertRaises(AuditError):
                parse_offset_seconds(value)


class JsonAuditTests(unittest.TestCase):
    def audit(self, payload=None, manifest=None, source="SARAH-3"):
        return audit_tmy_json(payload or copy.deepcopy(PAYLOAD), manifest or copy.deepcopy(MAN), source, RAW)

    def test_official_openapi_fixture_passes(self):
        report = self.audit()
        self.assertEqual(report["status"], "PASS_STRUCTURAL_TEMPORAL_AUDIT")
        self.assertEqual(report["time_offset_application"], "NOT_APPLIED; direction and timezone conversion are not inferred by this auditor")
        self.assertEqual(report["samples_per_series"], 2)

    def test_reject_missing_offset(self):
        p = copy.deepcopy(PAYLOAD); p.pop("time_offset")
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_source_manifest_mismatch(self):
        with self.assertRaises(AuditError): self.audit(source="ERA5")

    def test_reject_missing_timezone(self):
        m = copy.deepcopy(MAN); m["request"].pop("timezone")
        with self.assertRaises(AuditError): self.audit(manifest=m)

    def test_reject_invalid_timezone(self):
        m = copy.deepcopy(MAN); m["request"]["timezone"] = "Africa/Atlantis"
        with self.assertRaises(AuditError): self.audit(manifest=m)

    def test_reject_deprecated_endpoint(self):
        m = copy.deepcopy(MAN); m["canonical_endpoint"] = "/power/broadband"
        with self.assertRaises(AuditError): self.audit(manifest=m)

    def test_reject_irregular_time_axis(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["global_horizontal_irradiance"]["time"][1] = "2015-01-01 02:00:00"
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_duplicate_time(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["global_horizontal_irradiance"]["time"][1] = "2015-01-01 00:00:00"
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_timezone_embedded_in_source_label(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["global_horizontal_irradiance"]["time"][0] = "2015-01-01T00:00:00Z"
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_mismatched_series_axes(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["wind_velocity"]["time"][0] = "2015-01-01 01:00:00"
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_value_count_mismatch(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["global_horizontal_irradiance"]["values"].pop()
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_nan(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["global_horizontal_irradiance"]["values"][0] = float("nan")
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_negative_irradiance(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["global_horizontal_irradiance"]["values"][0] = -0.1
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_era5_requires_minus_30_minutes(self):
        p = copy.deepcopy(PAYLOAD); p["time_offset"] = "-30:00.0"
        m = {**MAN, "request": {**MAN["request"], "irradiance_source": "ERA5"}}
        self.assertEqual(audit_tmy_json(p, m, "ERA5", RAW)["time_offset_seconds"], -1800.0)

    def test_era5_rejects_sarah_offset(self):
        m = {**MAN, "request": {**MAN["request"], "irradiance_source": "ERA5"}}
        with self.assertRaises(AuditError): audit_tmy_json(PAYLOAD, m, "ERA5", RAW)

    def test_clear_sky_requires_zero(self):
        p = copy.deepcopy(PAYLOAD); p["time_offset"] = "00:00.0"
        m = {**MAN, "request": {**MAN["request"], "irradiance_source": "CLEAR-SKY [Hofierka et al. (2002)]"}}
        self.assertEqual(audit_tmy_json(p, m, "CLEAR-SKY [Hofierka et al. (2002)]", RAW)["time_offset_seconds"], 0.0)

    def test_reject_missing_ghi(self):
        p = copy.deepcopy(PAYLOAD); p["typical_meteorological_year"].pop("global_horizontal_irradiance")
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_missing_direct_normal_irradiance(self):
        p = copy.deepcopy(PAYLOAD); p["typical_meteorological_year"].pop("direct_normal_irradiance")
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_missing_wind_velocity(self):
        p = copy.deepcopy(PAYLOAD); p["typical_meteorological_year"].pop("wind_velocity")
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_wind_direction_out_of_range(self):
        p = copy.deepcopy(PAYLOAD); p["typical_meteorological_year"]["wind_direction"]["values"][0] = 361
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_negative_surface_thermal_radiation(self):
        p = copy.deepcopy(PAYLOAD); p["typical_meteorological_year"]["surface_thermal_radiation_downwards"]["values"][0] = -1
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_sarah_offset_outside_one_hour_rejected(self):
        p = copy.deepcopy(PAYLOAD); p["time_offset"] = "60:00.1"
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_non_monotonic_axis(self):
        p = copy.deepcopy(PAYLOAD)
        p["typical_meteorological_year"]["global_horizontal_irradiance"]["time"] = ["2015-01-01 01:00:00", "2015-01-01 00:00:00"]
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_negative_wind_speed(self):
        p = copy.deepcopy(PAYLOAD); p["typical_meteorological_year"]["wind_velocity"]["values"][0] = -0.5
        with self.assertRaises(AuditError): audit_tmy_json(p, MAN, "SARAH-3", RAW)

    def test_reject_unknown_source(self):
        with self.assertRaises(AuditError): audit_tmy_json(PAYLOAD, MAN, "made-up-source", RAW)


class CsvAuditTests(unittest.TestCase):
    HEADER = "Datetime,Time Offset,Global Horizontal Irradiance,Direct Horizontal Irradiance,Diffuse Horizontal Irradiance,Direct Normal Irradiance,Dry Bulb Temperature,Wind Velocity,Wind Direction,Surface Pressure,Surface Thermal Radiation Downwards"
    ROW = "2015-01-01 00:00:00,10:37.6,0,0,0,0,2.1,1.6,214,101325,280.4"
    ROW2 = "2015-01-01 01:00:00,10:37.6,0,0,0,0,1.8,1.5,218,101318,279.1"

    def test_official_openapi_csv_fixture_passes(self):
        fixture = HERE / "fixtures" / "official_openapi_tmy_example_trimmed.csv"
        raw = fixture.read_bytes()
        report = audit_tmy_csv(raw.decode("utf-8"), MAN, "SARAH-3", raw)
        self.assertEqual(report["status"], "PASS_STRUCTURAL_TEMPORAL_AUDIT")
        self.assertEqual(report["samples"], 2)
        self.assertEqual(report["time_offset_raw"], "10:37.6")

    def test_csv_pass(self):
        text = self.HEADER + "\n" + self.ROW + "\n" + self.ROW2 + "\n"
        self.assertEqual(audit_tmy_csv(text, MAN, "SARAH-3", text.encode())["samples"], 2)

    def test_csv_requires_offset(self):
        text = "Datetime,Global Horizontal Irradiance\n2015-01-01 00:00:00,0\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_requires_real_ghi_column(self):
        text = "Datetime,Time Offset,G(h)\n2015-01-01 00:00:00,10:37.6,0\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_requires_fixed_core_columns(self):
        text = self.HEADER.replace(",Direct Normal Irradiance", "") + chr(10) + self.ROW + chr(10)
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_wind_direction_out_of_range(self):
        text = self.HEADER + chr(10) + self.ROW.replace(",214,", ",361,") + chr(10)
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_negative_surface_thermal_radiation(self):
        text = self.HEADER + chr(10) + self.ROW.replace(",280.4", ",-0.1") + chr(10)
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_mixed_offsets(self):
        text = self.HEADER + "\n" + self.ROW + "\n" + self.ROW2.replace("10:37.6", "11:00.0") + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_gap(self):
        text = self.HEADER + "\n" + self.ROW + "\n" + self.ROW2.replace("01:00:00", "02:00:00") + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_mixed_source_manifest(self):
        text = self.HEADER + "\n" + self.ROW + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "ERA5", text.encode())

    def test_csv_rejects_duplicate_timestamps(self):
        text = self.HEADER + "\n" + self.ROW + "\n" + self.ROW + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_empty_offset(self):
        text = self.HEADER + "\n" + self.ROW.replace("10:37.6", "") + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_non_numeric_value(self):
        text = self.HEADER + "\n" + self.ROW.replace(",1.6,", ",unknown,") + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_infinite_value(self):
        text = self.HEADER + "\n" + self.ROW.replace(",1.6,", ",inf,") + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

    def test_csv_rejects_negative_ghi(self):
        text = self.HEADER + "\n" + self.ROW.replace("00:00:00,10:37.6,0,", "00:00:00,10:37.6,-0.1,") + "\n"
        with self.assertRaises(AuditError): audit_tmy_csv(text, MAN, "SARAH-3", text.encode())

class ManifestSchemaTests(unittest.TestCase):
    def test_fixture_manifest_matches_draft_2020_12_schema(self):
        jsonschema.Draft202012Validator.check_schema(SCHEMA)
        jsonschema.Draft202012Validator(SCHEMA).validate(MAN)

    def test_api_capture_requires_retrieval_time_and_raw_digest(self):
        manifest = copy.deepcopy(MAN)
        manifest["response_origin"] = "api_capture"
        manifest["retrieved_at_utc"] = "2026-12-16T18:00:00Z"
        manifest["source_capture"]["raw_snapshot_ingested"] = True
        manifest["source_capture"]["raw_response_sha256"] = "a" * 64
        jsonschema.Draft202012Validator(SCHEMA).validate(manifest)

    def test_api_capture_rejects_null_raw_digest(self):
        manifest = copy.deepcopy(MAN)
        manifest["response_origin"] = "api_capture"
        manifest["retrieved_at_utc"] = "2026-12-16T18:00:00Z"
        manifest["source_capture"]["raw_snapshot_ingested"] = True
        manifest["source_capture"]["raw_response_sha256"] = None
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.Draft202012Validator(SCHEMA).validate(manifest)

    def test_documentation_fixture_cannot_claim_acquisition(self):
        manifest = copy.deepcopy(MAN)
        manifest["source_capture"]["raw_snapshot_ingested"] = True
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.Draft202012Validator(SCHEMA).validate(manifest)


    def test_api_capture_cli_semantics_require_exact_digest(self):
        import hashlib
        manifest = copy.deepcopy(MAN)
        manifest["response_origin"] = "api_capture"
        manifest["retrieved_at_utc"] = "2026-12-16T18:00:00Z"
        manifest["source_capture"]["raw_snapshot_ingested"] = True
        manifest["source_capture"]["raw_response_sha256"] = hashlib.sha256(RAW).hexdigest()
        report = audit_tmy_json(PAYLOAD, manifest, "SARAH-3", RAW)
        self.assertEqual(report["status"], "PASS_STRUCTURAL_TEMPORAL_AUDIT")

    def test_api_capture_rejects_wrong_raw_digest(self):
        manifest = copy.deepcopy(MAN)
        manifest["response_origin"] = "api_capture"
        manifest["retrieved_at_utc"] = "2026-12-16T18:00:00Z"
        manifest["source_capture"]["raw_snapshot_ingested"] = True
        manifest["source_capture"]["raw_response_sha256"] = "a" * 64
        with self.assertRaises(AuditError):
            audit_tmy_json(PAYLOAD, manifest, "SARAH-3", RAW)

    def test_api_capture_rejects_naive_retrieval_time(self):
        import hashlib
        manifest = copy.deepcopy(MAN)
        manifest["response_origin"] = "api_capture"
        manifest["retrieved_at_utc"] = "2026-12-16T18:00:00"
        manifest["source_capture"]["raw_snapshot_ingested"] = True
        manifest["source_capture"]["raw_response_sha256"] = hashlib.sha256(RAW).hexdigest()
        with self.assertRaises(AuditError):
            audit_tmy_json(PAYLOAD, manifest, "SARAH-3", RAW)

    def test_documentation_fixture_cannot_claim_acquisition_in_runtime(self):
        manifest = copy.deepcopy(MAN)
        manifest["source_capture"]["raw_snapshot_ingested"] = True
        manifest["source_capture"]["raw_response_sha256"] = "a" * 64
        with self.assertRaises(AuditError):
            audit_tmy_json(PAYLOAD, manifest, "SARAH-3", RAW)


if __name__ == "__main__":
    unittest.main(verbosity=2)
