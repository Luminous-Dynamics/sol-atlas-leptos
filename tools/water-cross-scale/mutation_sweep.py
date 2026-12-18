#!/usr/bin/env python3
"""Deterministic single-fault mutation sweep over the frozen synthetic fixture."""
from __future__ import annotations
import copy
import json
import random
from pathlib import Path
from validate import validate, ValidationError

FIXTURE = Path(__file__).resolve().parents[2] / "cross-scale" / "scenario-v0.1.json"
BASE = json.loads(FIXTURE.read_text(encoding="utf-8"))

def mutate(i: int, rng: random.Random) -> dict:
    d = copy.deepcopy(BASE)
    mode = i % 12
    edge_idx = (i * 7 + 3) % len(d["interfaces"])
    delta = rng.uniform(10.0, 100.0)
    if mode == 0:
        d["interfaces"][edge_idx]["volume_m3"] = None
    elif mode == 1:
        d["interfaces"][edge_idx]["unit"] = "litre"
    elif mode == 2:
        d["interfaces"][edge_idx]["period_ref"] = "shifted_period"
    elif mode == 3:
        d["interfaces"][edge_idx]["volume_m3"] += delta
    elif mode == 4:
        d["interfaces"][edge_idx]["id"] = "duplicate-id"
    elif mode == 5:
        d["control_volumes"][i % len(d["control_volumes"])]["storage_observed_final_m3"] += delta
    elif mode == 6:
        d["system_boundary"]["external_inflow_interface_ids"].append("source_abstraction")
    elif mode == 7:
        d["allocation_and_environment"]["authority_evidence_state"] = "unknown"
    elif mode == 8:
        d["allocation_and_environment"]["environmental_release_requirement_m3"] += delta
    elif mode == 9:
        d["distribution_balance"]["billed_authorised_consumption_m3"] += delta
    elif mode == 10:
        d["control_volumes"][i % len(d["control_volumes"])]["outflow_interface_ids"].append("unlisted-edge")
    else:
        d["period"]["duration_seconds"] += delta
    return d

def run(count: int = 10000, seed: int = 20261218) -> dict:
    rng = random.Random(seed)
    rejected = 0
    unexpected = []
    for i in range(count):
        try:
            validate(mutate(i, rng))
            unexpected.append(i)
            if len(unexpected) >= 10: break
        except ValidationError:
            rejected += 1
    return {
        "seed": seed, "mutations_attempted": count, "mutations_rejected": rejected,
        "unexpected_accept_count": len(unexpected), "unexpected_accept_indices": unexpected,
        "status": "PASS" if rejected == count and not unexpected else "FAIL",
        "scope": "single-fault deterministic mutations of one synthetic fixture; not field robustness"
    }

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--count", type=int, default=10000)
    p.add_argument("--seed", type=int, default=20261218)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    result = run(a.count, a.seed)
    print(json.dumps(result, indent=2, sort_keys=True))
    if a.output: a.output.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    raise SystemExit(0 if result["status"] == "PASS" else 2)
