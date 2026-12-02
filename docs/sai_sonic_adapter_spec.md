# Vendor-Neutral OCP SAI / SONiC Adapter Contract

This specification defines a thin, vendor-neutral adapter layer decoupling closed-loop LAG verification logic from switch-specific silicon drivers. It relies solely on public Open Compute Project (OCP) Switch Abstraction Interface (SAI) concepts and SONiC `STATE_DB` / `COUNTERS_DB` patterns.

## 1. Canonical Telemetry Contract (`TelemetrySample`)
- **Per-Member Byte/Packet Counters:** Monotonically non-decreasing 64-bit counters sampled with explicit monotonic timestamps (`timestamp_ms`) and active member-set bitmask.
- **Congestion & Lossless Signals:** Per-priority PFC pause duration (`pfc_pause_us`), ECN marking fraction (`ecn_mark_ratio`), and hardware drop reason counters.
- **Freeze Detection Invariant:** Missing, delayed (`dt > max_poll_delay_ms`), or bit-identical non-zero counters across `>= 2` polls MUST transition the controller into `OBSERVATION_ONLY` mode rather than being interpreted as zero load.

## 2. Resource Admission Pre-Check Contract (`ResourceBudget`)
Before issuing any `SAI_LAG_ATTR_*` or `SAI_HASH_ATTR_*` mutation, the adapter queries platform availability via SAI object-availability APIs (e.g., `sai_object_type_get_availability`):
- Bridge/FID table headroom `>= 5%`
- Router-Interface (RIF) / LAG counter pool headroom `>= 5%`
If either headroom threshold fails, mutation is rejected with `ASIC_RESOURCE_HEADROOM_EXCEEDED`.

## 3. Active Stateful Readback & Four-Plane Rollback Contract
- **Readback Certification:** After any hash-seed or weighted-member write, the adapter executes active readback probes over SAI attributes and hardware forwarding registers (`O(m^2 log m / eps)` query budget) to catch silent partial writes before declaring convergence.
- **Four-Plane Rollback Verification:** Rollback succeeds only when (1) controller state, (2) SAI/SONiC `APPL_DB`/`ASIC_DB`, (3) hardware register readback, and (4) post-rollback PFC/queue stability all confirm restoration within `<= 2` cooldown epochs.
