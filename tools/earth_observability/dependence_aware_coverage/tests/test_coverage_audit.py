import random
import unittest

from coverage_audit.coverage_audit import (
    CoverageAuditError, CoverageAuditPolicy, audit_coverage_sequence,
    autocorrelations, max_split_gap, moving_block_bootstrap_interval,
    newey_west_mean_interval, wilson_interval,
)
from coverage_audit.verify_receipt import ReceiptVerificationError, verify_receipt_integrity


class CoverageAuditTests(unittest.TestCase):
    def test_wilson_known_counts(self):
        low, high = wilson_interval(95, 100)
        self.assertAlmostEqual(low, 0.8882, places=3)
        self.assertAlmostEqual(high, 0.9785, places=3)

    def test_wilson_rejects_invalid_counts(self):
        with self.assertRaises(CoverageAuditError):
            wilson_interval(101, 100)

    def test_acf_constant_sequence_is_explicit(self):
        self.assertEqual(autocorrelations([1, 1, 1, 1], 2), [1.0, None, None])

    def test_acf_lag_zero_is_one(self):
        self.assertEqual(autocorrelations([1, 0, 1, 0, 1, 0], 2)[0], 1.0)

    def test_hac_lag_zero_matches_iid_variance(self):
        seq = [1, 0, 1, 1, 0, 1, 0, 1]
        result = newey_west_mean_interval(seq, 0)
        mean = sum(seq) / len(seq)
        gamma0 = sum((x - mean) ** 2 for x in seq) / len(seq)
        self.assertAlmostEqual(result["long_run_variance"], gamma0)

    def test_positive_serial_dependence_reduces_ess(self):
        seq = ([1] * 50 + [0] * 50) * 5
        result = newey_west_mean_interval(seq, 25)
        self.assertLess(result["effective_sample_size_diagnostic"], len(seq) / 2)

    def test_hac_interval_is_bounded(self):
        result = newey_west_mean_interval([1, 0] * 100, 12)
        self.assertGreaterEqual(result["lower"], 0.0)
        self.assertLessEqual(result["upper"], 1.0)

    def test_hac_rejects_invalid_lag(self):
        with self.assertRaises(CoverageAuditError):
            newey_west_mean_interval([1, 0, 1], 3)

    def test_constant_sequence_withholds_hac_interval(self):
        result = newey_west_mean_interval([1] * 100, 10)
        self.assertTrue(result["variance_degenerate"])
        self.assertIsNone(result["lower"])
        self.assertIsNone(result["upper"])
        self.assertIsNone(result["effective_sample_size_diagnostic"])

    def test_mbb_is_deterministic(self):
        seq = [1, 1, 0, 1, 0, 1, 1, 0] * 10
        self.assertEqual(
            moving_block_bootstrap_interval(seq, 4, 100, seed=42),
            moving_block_bootstrap_interval(seq, 4, 100, seed=42),
        )

    def test_mbb_validates_length_and_replicates(self):
        with self.assertRaises(CoverageAuditError):
            moving_block_bootstrap_interval([1, 0, 1], 4, 100)
        with self.assertRaises(CoverageAuditError):
            moving_block_bootstrap_interval([1, 0, 1], 1, 49)

    def test_optimized_mbb_matches_naive_sampler(self):
        seq = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1]
        length, reps, seed, confidence = 5, 80, 991, 0.90
        rng = random.Random(seed)
        means = []
        for _ in range(reps):
            sample = []
            for _ in range((len(seq) + length - 1) // length):
                start = rng.randrange(len(seq))
                for offset in range(length):
                    sample.append(seq[(start + offset) % len(seq)])
                    if len(sample) == len(seq):
                        break
                if len(sample) == len(seq):
                    break
            means.append(sum(sample) / len(seq))
        means.sort()
        alpha = 1.0 - confidence
        expected = (
            means[int((alpha / 2) * (reps - 1))],
            means[int((1 - alpha / 2) * (reps - 1))],
        )
        result = moving_block_bootstrap_interval(seq, length, reps, confidence, seed)
        self.assertEqual((result["lower"], result["upper"]), expected)

    def test_split_screen_finds_midpoint_change(self):
        result = max_split_gap([1] * 80 + [0] * 80, 20)
        self.assertEqual(result["split_index"], 80)
        self.assertEqual(result["absolute_rate_gap"], 1.0)

    def test_split_screen_short_sequence_is_unavailable(self):
        self.assertIsNone(max_split_gap([1, 0, 1, 0], 3)["split_index"])

    def test_receipt_digests_are_stable(self):
        seq = [1, 1, 0, 1, 0, 1] * 20
        policy = CoverageAuditPolicy(hac_max_lag=4, bootstrap_block_lengths=(1, 3, 5), bootstrap_replicates=100)
        first, second = audit_coverage_sequence(seq, policy), audit_coverage_sequence(seq, policy)
        self.assertEqual(first["sequence_digest"], second["sequence_digest"])
        self.assertEqual(first["policy_digest"], second["policy_digest"])
        self.assertEqual(first["receipt_digest"], second["receipt_digest"])

    def test_duplicate_or_mismatched_block_ids_rejected(self):
        policy = CoverageAuditPolicy(hac_max_lag=2, bootstrap_block_lengths=(1, 2), bootstrap_replicates=100)
        with self.assertRaises(CoverageAuditError):
            audit_coverage_sequence([1, 0, 1, 0], policy, block_ids=["a", "b", "b", "d"])
        with self.assertRaises(CoverageAuditError):
            audit_coverage_sequence([1, 0, 1, 0], policy, block_ids=["a"])

    def test_incomplete_lineage_stays_indeterminate(self):
        policy = CoverageAuditPolicy(hac_max_lag=2, bootstrap_block_lengths=(1, 2), bootstrap_replicates=100, lineage_status="incomplete")
        receipt = audit_coverage_sequence([1, 0, 1, 1, 0, 1] * 10, policy)
        self.assertEqual(receipt["lineage_interpretation"], "LINEAGE_INDETERMINATE")

    def test_complete_lineage_is_not_statistical_independence(self):
        policy = CoverageAuditPolicy(hac_max_lag=2, bootstrap_block_lengths=(1, 2), bootstrap_replicates=100, lineage_status="complete_for_declared_scope")
        receipt = audit_coverage_sequence([1, 0, 1, 1, 0, 1] * 10, policy)
        self.assertEqual(receipt["statistical_independence_established"], False)
        self.assertEqual(receipt["lineage_interpretation"], "DECLARED_LINEAGE_SCOPE_COMPLETE_NOT_STATISTICAL_INDEPENDENCE")

    def test_constant_sequence_audit_is_inconclusive(self):
        policy = CoverageAuditPolicy(hac_max_lag=4, bootstrap_block_lengths=(1, 3, 5), bootstrap_replicates=100)
        result = audit_coverage_sequence([1] * 80, policy)
        self.assertEqual(result["block_length_disposition"], "INCONCLUSIVE_HAC_VARIANCE_OR_EFFECTIVE_SAMPLE_SIZE_INADEQUATE")

    def test_audit_requires_three_blocks_and_binary_outcomes(self):
        policy = CoverageAuditPolicy(hac_max_lag=1, bootstrap_block_lengths=(1,), bootstrap_replicates=100)
        with self.assertRaises(CoverageAuditError):
            audit_coverage_sequence([1, 1], policy)
        with self.assertRaises(CoverageAuditError):
            audit_coverage_sequence([1, 0, 2], policy)

    def test_regime_shift_triggers_screen_not_p_value(self):
        policy = CoverageAuditPolicy(target_coverage=0.95, hac_max_lag=10, bootstrap_block_lengths=(5, 10, 20), bootstrap_replicates=100)
        result = audit_coverage_sequence([1] * 100 + [0] * 100, policy)
        self.assertTrue(result["split_screen"]["triggered"])
        self.assertEqual(result["split_screen"]["interpretation"], "SCREENING_ONLY_NOT_A_P_VALUE_OR_STATIONARITY_TEST")

    def test_receipt_verifier_checks_binding_only(self):
        seq = [1, 1, 0, 1, 0, 1] * 20
        ids = [f"mission-{i:03d}" for i in range(len(seq))]
        policy = CoverageAuditPolicy(hac_max_lag=4, bootstrap_block_lengths=(1, 3, 5), bootstrap_replicates=100, lineage_status="complete_for_declared_scope")
        receipt = audit_coverage_sequence(seq, policy, block_ids=ids)
        checked = verify_receipt_integrity(receipt, seq, block_ids=ids)
        self.assertEqual(checked["status"], "INTEGRITY_AND_INPUT_BINDING_VERIFIED_ONLY")
        self.assertEqual(checked["statistical_validity"], "NOT_VERIFIED")
        self.assertFalse(checked["statistical_independence_established"])

    def test_receipt_verifier_rejects_sequence_and_order_mutations(self):
        seq = [1, 0, 1, 1, 0, 1] * 10
        ids = [f"block-{i}" for i in range(len(seq))]
        policy = CoverageAuditPolicy(hac_max_lag=3, bootstrap_block_lengths=(1, 3), bootstrap_replicates=100)
        receipt = audit_coverage_sequence(seq, policy, block_ids=ids)
        changed = list(seq)
        changed[0] = 1 - changed[0]
        with self.assertRaises(ReceiptVerificationError):
            verify_receipt_integrity(receipt, changed, block_ids=ids)
        with self.assertRaises(ReceiptVerificationError):
            verify_receipt_integrity(receipt, seq, block_ids=list(reversed(ids)))

    def test_receipt_verifier_rejects_policy_mutation(self):
        seq = [1, 0, 1, 1, 0, 1] * 10
        policy = CoverageAuditPolicy(hac_max_lag=3, bootstrap_block_lengths=(1, 3), bootstrap_replicates=100)
        receipt = audit_coverage_sequence(seq, policy)
        changed = dict(receipt)
        changed["policy"] = dict(receipt["policy"])
        changed["policy"]["target_coverage"] = 0.50
        with self.assertRaises(ReceiptVerificationError):
            verify_receipt_integrity(changed, seq)

    def test_block_length_policy_rejects_duplicates(self):
        policy = CoverageAuditPolicy(hac_max_lag=2, bootstrap_block_lengths=(1, 1), bootstrap_replicates=100)
        with self.assertRaises(CoverageAuditError):
            audit_coverage_sequence([1, 0, 1, 1, 0, 1] * 10, policy)


if __name__ == "__main__":
    unittest.main()
