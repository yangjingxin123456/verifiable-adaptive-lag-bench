"""Stage 4: Active Stateful Read-Write Interface Certification.

Grounded in the O(m^2 log m / eps) active law-checking complexity bound for certifying
composable stateful read-write interfaces (arXiv:2611.11899).
"""
from dataclasses import dataclass
import math
import random
from typing import Callable, Dict, Tuple


@dataclass(frozen=True)
class ReadbackReport:
    certified: bool
    queries_executed: int
    mismatches: int
    reason: str


class StatefulReadbackCertifier:
    """Certifies that abstract software/SAI attributes match physical forwarding register state."""

    def __init__(self, num_state_vars: int = 4, eps: float = 0.10, constant_factor: float = 0.5):
        self.m = max(2, num_state_vars)
        self.eps = eps
        # Active sample budget proportional to O(m^2 log m / eps)
        self.sample_budget = max(8, int(math.ceil(constant_factor * (self.m ** 2) * math.log2(self.m) / self.eps)))

    def certify_state_equivalence(
        self,
        expected_state: Dict[str, int],
        read_hw_fn: Callable[[str], int],
        rng: random.Random,
    ) -> ReadbackReport:
        keys = sorted(expected_state.keys())
        mismatches = 0
        queries = 0

        # Deterministic full-register pass first + randomized readback probes up to O(m^2 log m / eps)
        for k in keys:
            queries += 1
            if read_hw_fn(k) != expected_state[k]:
                mismatches += 1

        while queries < self.sample_budget:
            k = rng.choice(keys)
            queries += 1
            if read_hw_fn(k) != expected_state[k]:
                mismatches += 1

        if mismatches > 0:
            return ReadbackReport(False, queries, mismatches, "SW_VS_HW_STATE_DIVERGENCE")
        return ReadbackReport(True, queries, 0, "CERTIFIED_EQUIVALENT")
