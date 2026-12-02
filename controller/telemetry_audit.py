"""Stage 1 & 2A: Telemetry Integrity Auditing (Freshness, Monotonicity & Freeze Detection).

Clean-room vendor-neutral reference implementation. Zero proprietary vendor code.
"""
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class TelemetrySample:
    """Canonical per-member LAG telemetry snapshot."""
    poll_idx: int
    timestamp_ms: float
    member_rates_gbps: Dict[int, float]
    pfc_pause_us: Dict[int, float]
    ecn_mark_ratio: float
    dominant_flow_share: float  # Fraction [0, 1] of max-loaded member carried by largest single flow
    min_flowlet_gap_us: float   # Observed inter-packet gap for RoCEv2 / RDMA streams
    max_queue_diff_us: float    # Estimated queuing delay differential Delta_Q_max across members
    corrupted_flag: bool = False


@dataclass(frozen=True)
class AuditResult:
    valid: bool
    reason: str
    normalized_skew: float
    max_load_ratio: float


class TelemetryAuditor:
    """Validates telemetry freshness, schema completeness, and counter-freeze faults."""

    def __init__(
        self,
        expected_members: int,
        link_capacity_gbps: float = 400.0,
        max_stale_polls: int = 2,
        max_poll_delay_ms: float = 250.0,
    ):
        self.expected_members = expected_members
        self.link_capacity_gbps = link_capacity_gbps
        self.max_stale_polls = max_stale_polls
        self.max_poll_delay_ms = max_poll_delay_ms
        self._last_ts_ms: Optional[float] = None
        self._last_rates: Optional[Dict[int, float]] = None
        self._identical_streak: int = 0

    def reset(self) -> None:
        self._last_ts_ms = None
        self._last_rates = None
        self._identical_streak = 0

    def audit(self, sample: TelemetrySample) -> AuditResult:
        if sample.corrupted_flag:
            return AuditResult(False, "CORRUPT_TELEMETRY_FLAG", 0.0, 0.0)

        if len(sample.member_rates_gbps) != self.expected_members:
            return AuditResult(False, "MISSING_MEMBER_COUNTER", 0.0, 0.0)

        rates = list(sample.member_rates_gbps.values())
        if any(r < 0.0 or r > self.link_capacity_gbps * 1.05 for r in rates):
            return AuditResult(False, "OUT_OF_RANGE_COUNTER", 0.0, 0.0)

        if self._last_ts_ms is not None:
            dt = sample.timestamp_ms - self._last_ts_ms
            if dt <= 0.0:
                return AuditResult(False, "NON_MONOTONIC_TIMESTAMP", 0.0, 0.0)
            if dt > self.max_poll_delay_ms:
                self._last_ts_ms = sample.timestamp_ms
                return AuditResult(False, "DELAYED_TELEMETRY_SAMPLE", 0.0, 0.0)

        # Counter-freeze detection: exact bit-identical non-zero rates across consecutive polls
        if self._last_rates is not None and max(rates) > 1.0:
            if all(abs(sample.member_rates_gbps[k] - self._last_rates[k]) < 1e-9 for k in sample.member_rates_gbps):
                self._identical_streak += 1
            else:
                self._identical_streak = 0
            if self._identical_streak >= self.max_stale_polls:
                self._last_ts_ms = sample.timestamp_ms
                return AuditResult(False, "FROZEN_COUNTER_DETECTED", 0.0, 0.0)

        self._last_ts_ms = sample.timestamp_ms
        self._last_rates = dict(sample.member_rates_gbps)

        b_max = max(rates)
        b_min = min(rates)
        skew = (b_max - b_min) / b_max if b_max > 1e-6 else 0.0
        max_load_ratio = b_max / self.link_capacity_gbps
        return AuditResult(True, "OK", skew, max_load_ratio)
