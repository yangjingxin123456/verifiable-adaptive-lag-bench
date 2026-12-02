"""Stage 3: ASIC Resource Admission Gate, Bounded Hash Policy Selection & RoCEv2 Ordering Check."""
from dataclasses import dataclass
from typing import List, Optional
from .telemetry_audit import TelemetrySample


@dataclass(frozen=True)
class ResourceBudget:
    """Platform ASIC forwarding/counter table budget snapshot."""
    bridge_fid_used: int
    bridge_fid_max: int = 16384
    rif_counters_used: int = 512
    rif_counters_max: int = 2048
    min_headroom_ratio: float = 0.05

    def has_headroom(self) -> bool:
        fid_free = (self.bridge_fid_max - self.bridge_fid_used) / self.bridge_fid_max
        rif_free = (self.rif_counters_max - self.rif_counters_used) / self.rif_counters_max
        return fid_free >= self.min_headroom_ratio and rif_free >= self.min_headroom_ratio


@dataclass(frozen=True)
class ActionCandidate:
    allowed: bool
    policy_id: Optional[int]
    reason: str


class BoundedPolicySelector:
    """Selects from K=8 bounded deterministic hash policies subject to ASIC budget & RoCEv2 ordering."""

    def __init__(self, num_policies: int = 8, max_steps_per_episode: int = 7):
        self.num_policies = num_policies
        self.max_steps_per_episode = max_steps_per_episode
        self._tried: List[int] = []

    def reset(self, initial_policy: int = 0) -> None:
        self._tried = [initial_policy]

    def select_next(
        self,
        sample: TelemetrySample,
        budget: ResourceBudget,
        enforce_rocev2_flowlet: bool = True,
    ) -> ActionCandidate:
        if not budget.has_headroom():
            return ActionCandidate(False, None, "ASIC_RESOURCE_HEADROOM_EXCEEDED")

        if len(self._tried) - 1 >= self.max_steps_per_episode:
            return ActionCandidate(False, None, "ESCALATION_STEP_BUDGET_EXHAUSTED")

        if enforce_rocev2_flowlet and sample.min_flowlet_gap_us <= sample.max_queue_diff_us:
            return ActionCandidate(False, None, "ROCEV2_FLOWLET_ORDERING_GUARD")

        for pid in range(self.num_policies):
            if pid not in self._tried:
                self._tried.append(pid)
                return ActionCandidate(True, pid, f"SELECT_BOUNDED_POLICY_{pid}")

        return ActionCandidate(False, None, "ALL_BOUNDED_POLICIES_EXHAUSTED")
