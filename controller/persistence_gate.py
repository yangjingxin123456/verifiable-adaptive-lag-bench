"""Stage 2B: Multi-Poll Persistence Gating & Single-Flow Safe Abstention."""
from dataclasses import dataclass
from .telemetry_audit import TelemetrySample, AuditResult


@dataclass(frozen=True)
class GateDecision:
    trigger_action: bool
    abstained_single_flow: bool
    reason: str
    persistence_count: int


class PersistenceGate:
    """Requires P consecutive polls above skew threshold and enforces Single-Flow Safe Abstention."""

    def __init__(
        self,
        skew_threshold: float = 0.30,
        min_load_floor: float = 0.40,
        required_polls: int = 3,
        single_flow_dominance_threshold: float = 0.80,
    ):
        self.skew_threshold = skew_threshold
        self.min_load_floor = min_load_floor
        self.required_polls = required_polls
        self.single_flow_dominance_threshold = single_flow_dominance_threshold
        self._streak: int = 0

    def reset(self) -> None:
        self._streak = 0

    def evaluate(self, sample: TelemetrySample, audit: AuditResult) -> GateDecision:
        if not audit.valid:
            self._streak = 0
            return GateDecision(False, False, f"AUDIT_BLOCKED:{audit.reason}", 0)

        if audit.max_load_ratio < self.min_load_floor or audit.normalized_skew <= self.skew_threshold:
            self._streak = 0
            return GateDecision(False, False, "BELOW_SKEW_OR_LOAD_FLOOR", 0)

        self._streak += 1
        if self._streak < self.required_polls:
            return GateDecision(False, False, "PERSISTENCE_WAIT", self._streak)

        # Single-Flow Safe Abstention: per-flow hashing cannot split one indivisible elephant flow
        if sample.dominant_flow_share >= self.single_flow_dominance_threshold:
            return GateDecision(False, True, "SINGLE_FLOW_SAFE_ABSTENTION", self._streak)

        return GateDecision(True, False, "PERSISTENT_MULTI_FLOW_SKEW", self._streak)
