import json
import unittest
from pathlib import Path
from validate_fixture import validate

FIXTURE = Path(__file__).resolve().parents[2] / "research/water-infrastructure/AQUAFABRIC_OUTCOME_SYNTHETIC_FIXTURE_V0_1.json"

class OutcomeGateTests(unittest.TestCase):
    def setUp(self):
        self.record=json.loads(FIXTURE.read_text())

    def test_unknown_guardrails_block(self):
        errors=validate(self.record)
        self.assertTrue(any(e.startswith("blocking_guardrail:") for e in errors))

    def test_descriptive_only_cannot_claim_causal_effect(self):
        self.record["effect_estimate"]={"estimate":1.0,"lower":0.5,"upper":1.5}
        self.assertIn("causal_effect_without_counterfactual", validate(self.record))

    def test_E4_requires_preregistration(self):
        self.record["evidence_tier"]="E4"
        self.assertIn("E3_E5_requires_preregistration", validate(self.record))

    def test_effect_estimate_must_be_inside_interval(self):
        self.record["evidence_tier"]="E3"
        self.record["counterfactual"]["design"]="matched_control"
        self.record["counterfactual"]["pre_registered"]=True
        self.record["effect_estimate"]={"estimate":2.0,"lower":3.0,"upper":4.0,"confidence_level":0.95,"method":"synthetic"}
        self.assertIn("effect_estimate_outside_interval", validate(self.record))

    def test_positive_claim_requires_independent_reviewer(self):
        for gate in self.record["guardrails"]:
            self.record["guardrails"][gate]="passed"
        self.record["adjudication"]["review_status"]="accepted_with_limits"
        self.assertIn("accepted_claim_requires_independent_reviewer", validate(self.record))

if __name__ == "__main__":
    unittest.main()
