---
name: piston-dev
description: >-
  Workflow for developing, proving, testing, covering, benchmarking, and
  checking CI parity in the Piston monorepo (Ada 2022 + SPARK crates and
  Rust CLI). Use whenever adding or modifying code, tests, benchmarks, or
  CI metrics in this repository.
---

# Piston Development Runbook

Read [ARCHITECTURE.md](../../../ARCHITECTURE.md) for component specs and [ci/bench-contract.md](../../../ci/bench-contract.md) for benchmark JSON rules. For general Ada/SPARK patterns, also activate the global `ada-spark` skill.

## Code Style Rules (Enforced by CI)

1. **Function length: max 40 lines** (excluding comments and blank lines).
   - Applies to Ada (`.adb`) and Rust (`.rs`) function/procedure bodies.
   - Enforced by `ci/check-function-length.py` in CI and pre-commit.
   - Split large functions into smaller helpers.

2. **SIMD when performance gain > 5%.**
   - Always benchmark before and after to confirm the gain exceeds 5%.
   - Target **AVX2** compatibility (x86-64). Use runtime feature detection
     (`is_x86_feature_detected!` in Rust, `GNAT.CPUID` or manual checks in Ada)
     with a scalar fallback for non-AVX2 CPUs.

3. **Check for existing implementations first.**
   - Before writing a new function, search the repository (`grep -r`, `alr show`,
     existing crates in `core/`, `api/`, `worker/`, `agent/`, `cli/`) to avoid
     duplicating logic that already exists elsewhere.

## Workflow for Any Code Change

1. **Design inside the verified boundary.**
   - Put domain logic, bounds checks, codecs, and state machines in `SPARK_Mode => On` specs and bodies.
   - Use constrained subtypes, modular types, and discriminated records instead of raw `Integer` or heap strings.
   - Copy `ci/alire-ci-switches.toml` into every new Ada crate's `alire.toml`.

2. **Add tests and coverage.**
   - Write unit/property tests in `<crate>/tests/` covering normal paths, edge values, and error cases.
   - Ensure `tests/` enables `gnatcov` (`stmt+decision`, Cobertura XML) so `ci/check-coverage.py` passes (`>= 90%` lines, `>= 80%` branches).
   - For Rust (`cli/`), run `cargo llvm-cov --workspace --locked --cobertura`.

3. **Add per-function benchmarks.**
   - Register every new public Ada subprogram (`src/*.ads`) in `<crate>/bench/` following `ci/bench-contract.md` (monotonic `Ada.Real_Time`, warmup, median/p95/p99, `Volatile` sink, `alloc_bytes`, `peak_rss_kb`).
   - Register every new Rust `pub fn` in `cli/benches/` (Criterion).
   - Only skip non-benchmarkable blocking I/O or entry loops with `-- bench: skip (<reason >= 8 chars>)` or `// bench: skip (<reason >= 8 chars>)`.

4. **Run local CI parity before committing.**
   ```bash
   ADA_FHS_NO_NET=1 ada-fhs /bin/sh -c '
     set -e
     ./ci/check-ada-policies.sh
     ./ci/check-gnatprove.sh
     REQUIRE_COVERAGE=1 ./ci/check-ada-build-and-cov.sh
     ./ci/run-benchmarks.sh
     python3 ./ci/check-bench-coverage.py
     python3 ./ci/compare-metrics.py --baseline ci/metrics-baseline.json
   '
   python3 ./ci/check-specs.py
   python3 ./ci/check-function-length.py
   shellcheck -S warning ci/*.sh
   ```

5. **Review metrics diffs.**
   - Inspect `reports/metrics/comparison.md` for latency, RSS, `alloc_bytes`, stack bytes, binary size, and coverage deltas.
   - Investigate any regression before updating `ci/metrics-baseline.json`.
   - Only commit an updated `ci/metrics-baseline.json` when an intentional change improves metrics or adds new functions/features after review.
