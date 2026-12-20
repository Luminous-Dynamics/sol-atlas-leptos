#!/usr/bin/env python3
"""Fail-closed cross-scale water composition validator. Standard library only."""
from __future__ import annotations
import argparse
import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any

class ValidationError(Exception):
    pass

class Blocked(ValidationError):
    pass

def exact_keys(obj: dict[str, Any], allowed: set[str], field: str) -> None:
    extra = set(obj) - allowed
    if extra:
        raise ValidationError(f"{field} has unknown fields: {sorted(extra)}")

def number(value: Any, field: str) -> float:
    if value is None:
        raise Blocked(f"{field} is unknown/null; it must not be coerced to zero")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{field} must be numeric")
    if not math.isfinite(float(value)) or float(value) < 0:
        raise ValidationError(f"{field} must be finite and non-negative")
    return float(value)

def ids(values: Any, field: str) -> list[str]:
    if not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values):
        raise ValidationError(f"{field} must be an array of non-empty IDs")
    if len(values) != len(set(values)):
        raise ValidationError(f"{field} contains duplicate IDs")
    return values

def close(a: float, b: float, absolute: float, relative: float) -> bool:
    return abs(a - b) <= absolute + relative * max(abs(a), abs(b), 1.0)

def validate(data: dict[str, Any]) -> dict[str, Any]:
    required = {"schema_version","scenario_id","evidence_class","claim_ceiling","period","volume_unit",
                "control_volumes","interfaces","system_boundary","allocation_and_environment",
                "distribution_balance","tolerances"}
    missing = required - set(data)
    if missing:
        raise ValidationError(f"missing top-level fields: {sorted(missing)}")
    exact_keys(data, required, "scenario")
    if data["schema_version"] != "0.1.0":
        raise ValidationError("unsupported schema_version")
    if data["evidence_class"] != "synthetic":
        raise Blocked("v0.1 validator admits synthetic fixtures only")
    if data["volume_unit"] != "m3":
        raise ValidationError("volume_unit must be m3")

    period = data["period"]
    exact_keys(period, {"start","end","time_basis","duration_seconds"}, "period")
    if not period.get("start") or not period.get("end") or not period.get("time_basis"):
        raise ValidationError("period must declare start, end and time_basis")
    if not isinstance(period.get("start"), str) or not isinstance(period.get("end"), str):
        raise ValidationError("period start/end must be strings")
    try:
        start = datetime.fromisoformat(period["start"].replace("Z","+00:00"))
        end = datetime.fromisoformat(period["end"].replace("Z","+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValidationError("period boundaries must be ISO-8601 datetimes") from exc
    if start.tzinfo is None or end.tzinfo is None or end <= start:
        raise ValidationError("period boundaries need timezones and start must precede end")
    duration = number(period.get("duration_seconds"), "period.duration_seconds")
    if duration <= 0 or abs(duration - (end-start).total_seconds()) > 1.0:
        raise ValidationError("period duration does not match its boundaries")

    tolerances = data["tolerances"]
    exact_keys(tolerances, {"absolute_m3","relative"}, "tolerances")
    abs_tol = number(tolerances.get("absolute_m3"), "tolerances.absolute_m3")
    rel_tol = number(tolerances.get("relative"), "tolerances.relative")
    # v0.1 admits only this frozen synthetic fixture. Tolerances are not caller-tunable.
    # Field tolerances must later be derived from independent measurement uncertainty.
    if abs_tol > 0.001 or rel_tol > 1e-9:
        raise Blocked("synthetic v0.1 tolerance ceiling exceeded; caller cannot widen acceptance")

    cvs = data["control_volumes"]
    if not isinstance(cvs, list) or not cvs:
        raise ValidationError("control_volumes must be non-empty")
    cv_by_id = {}
    for cv in cvs:
        exact_keys(cv, {"id","kind","scale","storage_initial_m3","storage_observed_final_m3",
                        "inflow_interface_ids","outflow_interface_ids"}, "control_volume")
        cid = cv.get("id")
        if not isinstance(cid, str) or not cid or cid in cv_by_id:
            raise ValidationError(f"missing or duplicate control volume id: {cid}")
        cv_by_id[cid] = cv
        number(cv.get("storage_initial_m3"), f"{cid}.storage_initial_m3")
        number(cv.get("storage_observed_final_m3"), f"{cid}.storage_observed_final_m3")
        ids(cv.get("inflow_interface_ids"), f"{cid}.inflow_interface_ids")
        ids(cv.get("outflow_interface_ids"), f"{cid}.outflow_interface_ids")

    edges = data["interfaces"]
    if not isinstance(edges, list) or not edges:
        raise ValidationError("interfaces must be non-empty")
    edge_by_id = {}
    for edge in edges:
        exact_keys(edge, {"id","from_cv","to_cv","volume_m3","unit","period_ref","flow_class"}, "interface")
        eid = edge.get("id")
        if not isinstance(eid, str) or not eid or eid in edge_by_id:
            raise ValidationError(f"missing or duplicate interface id: {eid}")
        edge_by_id[eid] = edge
        number(edge.get("volume_m3"), f"{eid}.volume_m3")
        if edge.get("unit") != "m3" or edge.get("period_ref") != "scenario_period":
            raise ValidationError(f"{eid}: wrong unit or time-period binding")
        src, dst = edge.get("from_cv"), edge.get("to_cv")
        if src is None and dst is None:
            raise ValidationError(f"{eid}: both endpoints cannot be external")
        if src is not None and src not in cv_by_id:
            raise ValidationError(f"{eid}: unknown source control volume")
        if dst is not None and dst not in cv_by_id:
            raise ValidationError(f"{eid}: unknown destination control volume")
        expected = "external_input" if src is None else ("external_output" if dst is None else "internal_transfer")
        if edge.get("flow_class") != expected:
            raise ValidationError(f"{eid}: flow class does not match endpoints")

    incoming = {cid: [] for cid in cv_by_id}
    outgoing = {cid: [] for cid in cv_by_id}
    for cv in cvs:
        cid = cv["id"]
        for eid in cv["inflow_interface_ids"]:
            if eid not in edge_by_id or edge_by_id[eid]["to_cv"] != cid:
                raise ValidationError(f"{cid}: invalid or dangling inflow reference {eid}")
            incoming[cid].append(eid)
        for eid in cv["outflow_interface_ids"]:
            if eid not in edge_by_id or edge_by_id[eid]["from_cv"] != cid:
                raise ValidationError(f"{cid}: invalid or dangling outflow reference {eid}")
            outgoing[cid].append(eid)
    for eid, edge in edge_by_id.items():
        if edge["to_cv"] is not None and incoming[edge["to_cv"]].count(eid) != 1:
            raise ValidationError(f"{eid}: destination must reference edge exactly once")
        if edge["from_cv"] is not None and outgoing[edge["from_cv"]].count(eid) != 1:
            raise ValidationError(f"{eid}: source must reference edge exactly once")

    cv_reports = {}
    for cid, cv in cv_by_id.items():
        inflow = sum(float(edge_by_id[e]["volume_m3"]) for e in cv["inflow_interface_ids"])
        outflow = sum(float(edge_by_id[e]["volume_m3"]) for e in cv["outflow_interface_ids"])
        start_storage = float(cv["storage_initial_m3"])
        observed = float(cv["storage_observed_final_m3"])
        expected = start_storage + inflow - outflow
        residual = observed - expected
        allowed = abs_tol + rel_tol * max(start_storage + inflow, observed + outflow, 1.0)
        if abs(residual) > allowed:
            raise Blocked(f"{cid}: residual {residual} m3 exceeds tolerance {allowed} m3")
        cv_reports[cid] = {"inflow_m3":inflow,"outflow_m3":outflow,"expected_final_storage_m3":expected,
                           "observed_final_storage_m3":observed,"residual_m3":residual}

    boundary = data["system_boundary"]
    exact_keys(boundary, {"initial_storage_m3","observed_final_storage_m3",
                          "external_inflow_interface_ids","external_outflow_interface_ids"}, "system_boundary")
    root_in = ids(boundary.get("external_inflow_interface_ids"), "root external inflows")
    root_out = ids(boundary.get("external_outflow_interface_ids"), "root external outflows")
    for eid in root_in:
        if eid not in edge_by_id or edge_by_id[eid]["from_cv"] is not None:
            raise ValidationError(f"root inflow {eid} is not a declared external interface")
    for eid in root_out:
        if eid not in edge_by_id or edge_by_id[eid]["to_cv"] is not None:
            raise ValidationError(f"root outflow {eid} is not a declared external interface")
    actual_in = {eid for eid,e in edge_by_id.items() if e["from_cv"] is None}
    actual_out = {eid for eid,e in edge_by_id.items() if e["to_cv"] is None}
    if set(root_in) != actual_in or set(root_out) != actual_out:
        raise ValidationError("root boundary must enumerate all and only external edges; internal transfers cannot be counted")
    start_total = sum(float(cv["storage_initial_m3"]) for cv in cvs)
    end_total = sum(float(cv["storage_observed_final_m3"]) for cv in cvs)
    declared_start = number(boundary.get("initial_storage_m3"), "root.initial_storage_m3")
    declared_end = number(boundary.get("observed_final_storage_m3"), "root.observed_final_storage_m3")
    if not close(start_total, declared_start, abs_tol, rel_tol) or not close(end_total, declared_end, abs_tol, rel_tol):
        raise Blocked("root storage does not equal the sum of nested control-volume storage")
    ext_in = sum(float(edge_by_id[e]["volume_m3"]) for e in root_in)
    ext_out = sum(float(edge_by_id[e]["volume_m3"]) for e in root_out)
    expected_end = start_total + ext_in - ext_out
    residual = end_total - expected_end
    allowed = abs_tol + rel_tol * max(start_total + ext_in, end_total + ext_out, 1.0)
    if abs(residual) > allowed:
        raise Blocked(f"system conservation residual {residual} m3 exceeds tolerance {allowed} m3")

    allocation = data["allocation_and_environment"]
    exact_keys(allocation, {"authority_evidence_state","abstraction_interface_id","abstracted_volume_m3",
                            "authorised_volume_limit_m3","environmental_release_interface_id",
                            "environmental_release_requirement_m3"}, "allocation_and_environment")
    if allocation.get("authority_evidence_state") != "synthetic_fixture_only":
        raise Blocked("authority/Reserve evidence is unknown; this is not a legal allocation determination")
    abstraction_id = allocation.get("abstraction_interface_id")
    release_id = allocation.get("environmental_release_interface_id")
    if abstraction_id not in edge_by_id or release_id not in edge_by_id:
        raise ValidationError("allocation or environment references unknown interface")
    abstracted = number(allocation.get("abstracted_volume_m3"), "abstracted_volume_m3")
    limit = number(allocation.get("authorised_volume_limit_m3"), "authorised_volume_limit_m3")
    actual_abstracted = float(edge_by_id[abstraction_id]["volume_m3"])
    if not close(abstracted, actual_abstracted, abs_tol, rel_tol):
        raise ValidationError("declared abstraction differs from its physical interface")
    if actual_abstracted > limit + abs_tol + rel_tol * max(limit, 1.0):
        raise Blocked("abstraction exceeds synthetic fixture limit")
    release = float(edge_by_id[release_id]["volume_m3"])
    requirement = number(allocation.get("environmental_release_requirement_m3"), "environmental_release_requirement_m3")
    if release + abs_tol + rel_tol * max(requirement, 1.0) < requirement:
        raise Blocked("environmental release below synthetic fixture requirement")

    dist = data["distribution_balance"]
    exact_keys(dist, {"system_input_volume_m3","billed_authorised_consumption_m3",
                      "unbilled_authorised_consumption_m3","apparent_losses_m3","real_losses_m3",
                      "residual_tolerance_m3"}, "distribution_balance")
    siv = number(dist.get("system_input_volume_m3"), "distribution.system_input_volume_m3")
    parts = sum(number(dist.get(k), f"distribution.{k}") for k in (
        "billed_authorised_consumption_m3","unbilled_authorised_consumption_m3","apparent_losses_m3","real_losses_m3"))
    dist_tol = number(dist.get("residual_tolerance_m3"), "distribution.residual_tolerance_m3")
    dist_residual = siv - parts
    if abs(dist_residual) > dist_tol:
        raise Blocked(f"distribution residual {dist_residual} m3 remains unclassified; do not promote it to real losses")
    if not close(siv, float(edge_by_id["treated_to_dma"]["volume_m3"]), abs_tol, rel_tol):
        raise ValidationError("distribution system input differs from WTW-to-DMA interface")
    nrw = sum(float(dist[k]) for k in ("unbilled_authorised_consumption_m3","apparent_losses_m3","real_losses_m3"))
    return {"status":"PASS_SYNTHETIC_COMPOSITION_ONLY","scenario_id":data["scenario_id"],
            "control_volume_count":len(cvs),"interface_count":len(edges),"control_volumes":cv_reports,
            "system_balance":{"initial_storage_m3":start_total,"external_inflow_m3":ext_in,
                              "external_outflow_m3":ext_out,"expected_final_storage_m3":expected_end,
                              "observed_final_storage_m3":end_total,"residual_m3":residual,
                              "allowed_residual_m3":allowed},
            "distribution_balance":{"system_input_m3":siv,"classified_components_m3":parts,
                                    "residual_m3":dist_residual,"non_revenue_water_m3":nrw},
            "claim_ceiling":data["claim_ceiling"]}

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = validate(json.loads(args.scenario.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, ValidationError) as exc:
        report = {"status":"BLOCKED","reason":str(exc)}
        print(json.dumps(report, indent=2, sort_keys=True))
        if args.output:
            args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.output:
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
