# verifiable-adaptive-lag-bench

**Clean-Room Verifiable Telemetry, Resource-Bounded Closed-Loop LAG Traffic Balancing, and Four-Plane Stateful Rollback Benchmark Suite for AI/HPC Ethernet Fabrics**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](#quick-start)
[![IETF Draft](https://img.shields.io/badge/IETF-draft--yang--rtgwg--verifiable--adaptive--lag--00-green.svg)](docs/ietf_draft_mapping.md)

> **Clean-Room Compliance:** This repository is a 100% independent, vendor-neutral clean-room implementation authored using only public specifications (IETF RFC 7424, RFC 9533, RFC 9534, RFC 7011, and Open Compute Project SAI concepts). It contains **zero** proprietary vendor source code, internal hardware register maps, or confidential customer traces.

---

## Overview

In 400GbE, 800GbE, and emerging 1.6TbE AI/HPC Ethernet fabrics, stateless 5-tuple Link Aggregation Group (LAG) hashing frequently causes synchronized collective elephant flows (AllReduce, AllToAll, MoE exchanges, and checkpoint writes) to collide onto a single member link while sibling links sit stranded. Naive reactive controllers often worsen production stability by thrashing on short microbursts, rotating indivisible single elephant flows (inducing lossless RoCEv2 out-of-order retransmissions), or failing silently on stale telemetry and partial ASIC register writes.

`verifiable-adaptive-lag-bench` implements and benchmarks a **five-stage verifiable control loop**:

1. **Stage 1 — Direct Telemetry Schema & Observability** (`controller/telemetry_audit.py`)
2. **Stage 2 — Telemetry Integrity Audit, 3-Poll Persistence & Single-Flow Safe Abstention** (`controller/telemetry_audit.py`, `controller/persistence_gate.py`)
3. **Stage 3 — ASIC-Resource-Bounded Policy Selection & RoCEv2 Flowlet Guard** (`controller/bounded_selector.py`)
4. **Stage 4 — Active *O(m² log m / ε)* Stateful Readback Certification** (`controller/readback_certifier.py`)
5. **Stage 5 — Escalation Stop & Four-Plane Verified Stateful Rollback** (`controller/four_plane_rollback.py`)

---

## Reproducible 30-Seed Counterbalanced AB/BA Results (W1–W4)

Run `python3 chaos_bench/run_ab_ba_paired.py` to reproduce all metrics in `results/summary_metrics.json`, `results/per_seed_records.csv`, and `results/figures/`:

| Workload Regime (30 Paired Seeds) | Static 5-Tuple Hash | Naive Dynamic Rehash | **Verifiable Adaptive (Ours)** |
| :--- | :---: | :---: | :---: |
| **W1: Synchronized AllReduce Collisions** | 97.4% skew / 232.9 ms JCT | 9.1% skew / 112.9 ms JCT (2 OOO) | **12.1% skew / 116.6 ms JCT (0 OOO; 100% rollback cert.)** |
| **W2: Bursty MoE Microbursts** | 11.9% skew / 116.1 ms JCT | 48.9% skew / 166.1 ms JCT (**171 spurious triggers**) | **11.9% skew / 116.1 ms JCT (0 spurious triggers)** |
| **W3: Single Indivisible Elephant Flow** | 98.9% skew / 235.1 ms JCT | 98.9% skew / **619.1 ms JCT (1,440 OOO)** | **100% Safe Abstention (0 rehashes, 0 OOO, 235.1 ms JCT)** |
| **W4: Lossless RoCEv2 + 120 Chaos Faults (F1–F4)** | 98.1% skew / 0% faults caught | 9.9% skew / 0% caught (**18 OOO**) | **12.9% skew / 117.7 ms JCT / 99.2% (119/120) caught / 0 OOO / 100% 4-plane rollback** |

---

## Quick Start

```bash
# 1. Run all unit & safety-invariant tests
python3 -m unittest discover -s tests -v

# 2. Reproduce the full 30-seed counterbalanced AB/BA benchmark and 300-DPI plots
python3 chaos_bench/run_ab_ba_paired.py
```

---

## Documentation & Standards Mapping

- [`docs/sai_sonic_adapter_spec.md`](docs/sai_sonic_adapter_spec.md) — Vendor-neutral OCP SAI / SONiC readback & admission-gate contract.
- [`docs/ietf_draft_mapping.md`](docs/ietf_draft_mapping.md) — Clause-by-clause mapping to `draft-yang-rtgwg-verifiable-adaptive-lag-00`.

## Citation

If you use this benchmark suite or operational model, please cite `CITATION.cff` (and the archival Zenodo DOI upon release).
