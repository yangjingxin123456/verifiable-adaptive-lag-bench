"""Stage 5: Escalation Stop & Four-Plane Verified Stateful Rollback."""
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class RollbackReport:
    success: bool
    planes_verified: Dict[str, bool]
    epochs_to_recover: int
    reason: str


class FourPlaneRollbackManager:
    """Verifies safe rollback across Controller, SAI Abstraction, Hardware ASIC & Transport planes."""

    def __init__(self, max_recovery_epochs: int = 2, max_pfc_us_baseline_mult: float = 1.15):
        self.max_recovery_epochs = max_recovery_epochs
        self.max_pfc_us_baseline_mult = max_pfc_us_baseline_mult

    def execute_and_verify(
        self,
        baseline_policy: int,
        controller_policy: int,
        sai_policy: int,
        hw_policy: int,
        baseline_pfc_us: float,
        post_rollback_pfc_us: float,
        epochs_elapsed: int,
    ) -> RollbackReport:
        p1 = controller_policy == baseline_policy
        p2 = sai_policy == baseline_policy
        p3 = hw_policy == baseline_policy
        p4 = post_rollback_pfc_us <= max(baseline_pfc_us * self.max_pfc_us_baseline_mult, baseline_pfc_us + 5.0)
        within_sla = epochs_elapsed <= self.max_recovery_epochs

        planes = {
            "plane1_controller": p1,
            "plane2_sai_abstraction": p2,
            "plane3_hw_registers": p3,
            "plane4_transport_stability": p4,
        }
        ok = all(planes.values()) and within_sla
        reason = "FOUR_PLANE_ROLLBACK_CERTIFIED" if ok else "ROLLBACK_VERIFICATION_FAILED_ESCALATE_TO_SRE"
        return RollbackReport(ok, planes, epochs_elapsed, reason)
