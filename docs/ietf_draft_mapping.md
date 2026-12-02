# Clause-by-Clause Mapping to `draft-yang-rtgwg-verifiable-adaptive-lag-00`

| IETF Draft Section | Requirement Summary | Reference Implementation Module |
| :--- | :--- | :--- |
| Section 3.1 (Stage 1) | Direct telemetry schema, monotonicity, freeze rejection | `controller/telemetry_audit.py` |
| Section 3.2 (Stage 2) | 3-poll persistence gating & Single-Flow Safe Abstention | `controller/persistence_gate.py` |
| Section 3.3 (Stage 3) | ASIC table/counter admission gate & RoCEv2 `Delta_t > Delta_Q_max` guard | `controller/bounded_selector.py` |
| Section 3.4 (Stage 4) | Cooldown net-utility check & `O(m^2 log m / eps)` active stateful readback | `controller/readback_certifier.py` |
| Section 3.5 (Stage 5) | Escalation Stop & Four-Plane Verified Stateful Rollback (`<= 2` epochs) | `controller/four_plane_rollback.py` |
| Section 4 (Evaluation) | AB/BA paired 30-seed W1–W4 workloads + Chaos faults F1–F4 | `chaos_bench/lag_simulator.py`, `chaos_bench/run_ab_ba_paired.py` |
