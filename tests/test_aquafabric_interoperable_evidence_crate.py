"""Adversarial tests for interoperable AquaFabric evidence crates."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/aquafabric-interoperable-evidence-crate"))
from validate import validate_crate  # noqa: E402

SCHEMA = json.loads((ROOT / "schemas/aquafabric-interoperable-evidence-crate-v0.1.schema.json").read_text())
CRATE = json.loads((ROOT / "research/water-infrastructure/AQUAFABRIC_INTEROPERABLE_EVIDENCE_CRATE_V0_1.json").read_text())


class InteroperableEvidenceCrateTests(unittest.TestCase):
    def test_frozen_synthetic_ro_crate_passes(self) -> None:
        self.assertEqual(validate_crate(SCHEMA, CRATE), [])

    def test_ro_crate_root_and_descriptor_are_required(self) -> None:
        crate = copy.deepcopy(CRATE)
        crate["@graph"] = [node for node in crate["@graph"] if node["@id"] != "ro-crate-metadata.json"]
        self.assertTrue(any("ro-crate-metadata.json descriptor is required" in error for error in validate_crate(SCHEMA, crate)))

    def test_all_required_standard_contexts_are_present_as_prefix_mappings(self) -> None:
        crate = copy.deepcopy(CRATE)
        crate["@context"][1].pop("odrl")
        self.assertTrue(any("missing standard prefix mappings" in error for error in validate_crate(SCHEMA, crate)))

    def test_rights_policy_must_target_exact_source_snapshot(self) -> None:
        crate = copy.deepcopy(CRATE)
        permission = crate["@graph"][next(i for i,n in enumerate(crate["@graph"]) if n["@id"] == "#rights-policy")]["odrl:permission"][0]
        permission["odrl:target"]["@id"] = "other/source.json"
        self.assertTrue(any("permission must target exact source" in error for error in validate_crate(SCHEMA, crate)))

    def test_rights_policy_must_prohibit_raw_distribution(self) -> None:
        crate = copy.deepcopy(CRATE)
        rights = crate["@graph"][next(i for i,n in enumerate(crate["@graph"]) if n["@id"] == "#rights-policy")]
        rights["odrl:prohibition"] = []
        self.assertTrue(any("raw source distribution prohibition" in error for error in validate_crate(SCHEMA, crate)))

    def test_transformation_must_use_source_and_name_responsible_agent(self) -> None:
        crate = copy.deepcopy(CRATE)
        activity = crate["@graph"][next(i for i,n in enumerate(crate["@graph"]) if n["@id"] == "#ingest-activity")]
        activity["prov:used"] = {"@id":"unrelated.json"}
        self.assertTrue(any("prov:used must cite source snapshot" in error for error in validate_crate(SCHEMA, crate)))

    def test_derived_observation_must_keep_provenance_and_sample_link(self) -> None:
        crate = copy.deepcopy(CRATE)
        obs = crate["@graph"][next(i for i,n in enumerate(crate["@graph"]) if n["@id"] == "#normalized-observation")]
        obs["prov:wasDerivedFrom"] = {"@id":"other.json"}
        self.assertTrue(any("source derivation missing" in error for error in validate_crate(SCHEMA, crate)))

    def test_jsonld_packaging_cannot_upgrade_claim_ceiling(self) -> None:
        crate = copy.deepcopy(CRATE)
        evidence = crate["@graph"][next(i for i,n in enumerate(crate["@graph"]) if n["@id"] == "#evidence-bundle")]
        evidence["sol:claimCeiling"] = "OBSERVED"
        self.assertTrue(any("SYNTHETIC_ONLY claim ceiling" in error for error in validate_crate(SCHEMA, crate)))

    def test_slsa_reference_must_not_claim_verified_attestation(self) -> None:
        crate = copy.deepcopy(CRATE)
        attestation = crate["@graph"][next(i for i,n in enumerate(crate["@graph"]) if n["@id"] == "#build-attestation")]
        attestation["sol:attestationStatus"] = "VERIFIED"
        self.assertTrue(any("must not claim verified attestation" in error for error in validate_crate(SCHEMA, crate)))

    def test_all_local_file_references_must_resolve(self) -> None:
        crate = copy.deepcopy(CRATE)
        root = crate["@graph"][next(i for i,n in enumerate(crate["@graph"]) if n["@id"] == "./")]
        root["hasPart"].append({"@id":"receipts/not-present.json"})
        self.assertTrue(any("unresolved local reference" in error for error in validate_crate(SCHEMA, crate)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
