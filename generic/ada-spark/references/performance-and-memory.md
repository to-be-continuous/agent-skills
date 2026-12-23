# Performance, Memory, and Compiler Configuration

Apply these practices to achieve low memory footprint, deterministic latency, and maximum safe native speed with GNAT.

## 1. Realistic Performance Expectations

Ada + SPARK delivers major wins over JavaScript (Node/V8) for:
- **Memory footprint (RSS):** Native binaries typically start in a few MB with no GC heap overhead and no JIT code cache.
- **Tail latency:** Zero stop-the-world GC pauses; bounded stack buffers give predictable p99/p99.9.
- **CPU-bound parsing, crypto, encoding, validation:** Native GCC code generation plus proven check elimination (`-gnatp`) matches C/Rust when data layout is clean.

Do **not** promise 300x end-to-end latency or 1% memory without profiling first:
- V8 already JIT-compiles hot JS paths.
- If an API is I/O-bound, database-bound, or spawns subprocesses/sandboxes, process spawn and syscall latency dominate runtime regardless of language.
- Measure baseline throughput, RSS, and p50/p95/p99 latency **before** optimizing.

## 2. Memory Strategy: Zero Heap on the Hot Path

- Use fixed-size stack records or pre-allocated ring/buffer pools per worker task (`DYN02` / `DYN05`).
- Avoid `Ada.Strings.Unbounded` on hot request paths because it allocates on the heap and copies frequently. Use slices (`String (First .. Last)`), bounded buffers, or streaming writers (`sparrow_json`, `vss_text`).
- **Control the secondary stack.** Returning unconstrained arrays/strings places values on GNAT's per-task mark/release secondary stack (which grows on the heap if it exceeds `Runtime_Default_Sec_Stack_Size`). On high-concurrency servers:
  - Prefer filling caller-owned `out` / `in out` buffers on hot paths.
  - Tune default size via `gnatbind -D<size>` or per-task `with Secondary_Stack_Size => ...`.
- Inspect static stack usage with `-fstack-usage` and enforce caps with `-Wstack-usage=<bytes>`. Keep `-fstack-check` enabled unless static whole-program call-graph analysis proves stack bounds.

## 3. Code Generation and Fast SPARK Idioms

- **Expression functions** (`function Foo (...) return T is (...)`) are eligible for inlining across units (even at `-O0`).
- **Return Slot Optimization (RSO):** Returning large records/arrays by value in GNAT often writes directly into the caller's slot with zero copy (see AdaCore's SPARKNaCl tuning). Verify hot loops in `-fdump-tree-all` or benchmark before switching to manual pointer passing.
- **Intrinsic bitwise ops** for checksums, hashes, and protocol framing.
- **Inlining:** Use `with Inline` together with `-O2`/`-O3` and `-gnatn`. Note that exception handlers and tasks inhibit inlining.
- **Link-Time Optimization:** Benchmark `-flto` for cross-unit inlining on release binaries.

## 4. Recommended `alire.toml` Profiles and Switches

Alire manages 3 profiles: `development` (default for root), `validation` (strict warnings + style checks for CI), and `release` (optimized for dependencies and production binaries).

```toml
[build-switches]
"*".ada_version = "Ada2022"
"*".source_encoding = "utf_8"

development.optimization = "Debug"
development.debug_info = "Yes"
development.runtime_checks = "Everything"
development.compile_checks = "Warnings"
development.contracts = "Yes"

validation.optimization = ["-O2", "-fstack-usage", "-Wstack-usage=8192", "-fstack-check"]
validation.runtime_checks = "Everything"
validation.compile_checks = "Errors"
validation.contracts = "Yes"
validation.style_checks = ["-gnatyg", "-gnatyt"]

release.optimization = ["-O3", "-gnatn", "-flto", "-fstack-check"]
release.debug_info = "No"
release.contracts = "No"
# Keep runtime checks ON for any crate/unit that is NOT fully proven in SPARK!
release.runtime_checks = "Default"
```

### Safe Check Elimination (`-gnatp`)

Only disable runtime checks (`runtime_checks = "none"` or `pragma Suppress (All_Checks)`) **inside** units that satisfy ALL of these conditions:
1. Both spec and body are `SPARK_Mode => On`.
2. `gnatprove` passes with 0 unproved checks and 0 flow errors (Silver or higher).
3. All callers (including `SPARK_Mode => Off` shell code) validate and uphold the unit's `Pre` contracts and type ranges before calling it.
4. You keep `-fstack-check` enabled (GNATprove does not check `Storage_Error`).

For mixed Ada+SPARK projects, keep checks enabled globally in `alire.toml` and suppress checks only per proven package/body, or put the proven core in a separate SPARK-only crate with `release.runtime_checks = "none"`.

## 5. Useful Inspection Flags

- `-fstack-usage`: emits `.su` files with exact per-subprogram stack frame bytes.
- `-fcallgraph-info=su`: emits callgraph decorated with stack usage.
- `-gnatR2` or `-gnatR3`: prints exact record/array memory layout and padding.
- `-gnatG`: prints expanded Ada code so you can see hidden runtime checks or secondary-stack calls.
- `-r`: lists `pragma Restrictions` that the current unit already satisfies.
