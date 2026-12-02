"""Unit and safety-invariant tests for verifiable-adaptive-lag-bench."""
import random
import unittest
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from controller import (
    TelemetrySample, TelemetryAuditor, PersistenceGate,
    ResourceBudget, BoundedPolicySelector, StatefulReadbackCertifier,
    FourPlaneRollbackManager,
)
from chaos_bench.lag_simulator import run_episode


class TestSafetyInvariants(unittest.TestCase):
    def test_frozen_counter_rejected(self):
        auditor = TelemetryAuditor(expected_members=4, max_stale_polls=2)
        rates = {0: 340.0, 1: 20.0, 2: 20.0, 3: 20.0}
        for i in range(3):
            s = TelemetrySample(i, 50.0 * (i + 1), rates, {0: 0, 1: 0, 2: 0, 3: 0}, 0.0, 0.4, 90.0, 20.0)
            res = auditor.audit(s)
        self.assertFalse(res.valid)
        self.assertEqual(res.reason, "FROZEN_COUNTER_DETECTED")

    def test_single_flow_safe_abstention(self):
        res = run_episode("W3_Single_Elephant", "verifiable_adaptive", seed=1005)
        self.assertEqual(res.rehash_actions, 0)
        self.assertEqual(res.spurious_triggers, 0)
        self.assertEqual(res.rdma_ooo_events, 0)
        self.assertGreater(res.single_flow_abstentions, 0)

    def test_w1_skew_reduction(self):
        static_res = run_episode("W1_AllReduce_Collision", "static", seed=1001)
        ours_res = run_episode("W1_AllReduce_Collision", "verifiable_adaptive", seed=1001)
        self.assertGreater(static_res.final_skew, 0.75)
        self.assertLess(ours_res.final_skew, 0.25)
        self.assertLess(ours_res.collective_jct_ms, static_res.collective_jct_ms)

    def test_w2_no_microburst_thrashing(self):
        ours = run_episode("W2_MoE_Microburst", "verifiable_adaptive", seed=1002)
        self.assertEqual(ours.rehash_actions, 0)
        self.assertEqual(ours.spurious_triggers, 0)

    def test_readback_catches_partial_write_divergence(self):
        cert = StatefulReadbackCertifier(num_state_vars=4, eps=0.10)
        expected = {f"r{i}": 3 for i in range(4)}
        actual = {"r0": 3, "r1": 3, "r2": 0, "r3": 3}  # silent partial write fault
        rep = cert.certify_state_equivalence(expected, lambda k: actual[k], random.Random(42))
        self.assertFalse(rep.certified)
        self.assertGreater(rep.mismatches, 0)

    def test_four_plane_rollback_certification(self):
        mgr = FourPlaneRollbackManager(max_recovery_epochs=2)
        ok = mgr.execute_and_verify(0, 0, 0, 0, baseline_pfc_us=20.0, post_rollback_pfc_us=21.0, epochs_elapsed=1)
        self.assertTrue(ok.success)
        fail = mgr.execute_and_verify(0, 0, 0, 2, baseline_pfc_us=20.0, post_rollback_pfc_us=21.0, epochs_elapsed=1)
        self.assertFalse(fail.success)


if __name__ == "__main__":
    unittest.main()
