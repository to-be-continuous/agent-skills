---
name: ada-spark
description: >-
  Guides high-integrity, high-performance Ada 2022 and SPARK software development
  with Alire, GPRbuild, GNATprove, GNATformat, GNATcoverage, and GNATtest.
  Use when designing, writing, reviewing, optimizing, proving, or migrating
  services or APIs (such as JavaScript/C/C++ rewrites) to Ada and SPARK.
---

# Ada 2022 & SPARK Engineering Skill

Build fast, low-memory, formally verified Ada 2022 and SPARK projects with disciplined safety boundaries and measurable performance targets.

## References (Load On Demand)

- [safe-and-secure-guidelines.md](./references/safe-and-secure-guidelines.md) — AdaCore *Guidelines for Safe and Secure Ada/SPARK* (Release 2025-11): `DYN01–06`, `RCL01–03`, `RPP01–14`, `EXU01–04`, `OOP01–07`, `CON01–03`, `SWE01–04`, plus `gnat.adc` restrictions and network API security checklist.
- [spark-proof-patterns.md](./references/spark-proof-patterns.md) — Verified-core / thin-shell architecture, Bronze/Silver/Gold/Platinum assurance levels, `gnatprove` level presets, contracts, loop invariants, `Ghost`, `Relaxed_Initialization`, ownership pointers, and `SPARKlib`.
- [performance-and-memory.md](./references/performance-and-memory.md) — Zero-heap hot paths, secondary-stack control, RSO, expression functions, `alire.toml` profiles (`utf_8`), safe `-gnatp` rules, and stack/layout inspection flags.
- [web-api-ecosystem.md](./references/web-api-ecosystem.md) — Alire crates for HTTP/REST (`sparrow_http`, `flyology-http`, `aws`, `simple_components`), JSON (`sparrow_json`, `jwx`, `vaton`, `vss_extra`), TLS/crypto (`wolfssl`, `sparknacl`), POSIX, and testing.
- [check-ada-env.sh](./scripts/check-ada-env.sh) — Checks installed Ada/SPARK tools on `PATH` and prints versions.

## Local Toolchain (Guix System + FHS Wrapper)

Run [check-ada-env.sh](./scripts/check-ada-env.sh) first if a command is missing.

On Guix System, prebuilt Alire/GNAT/SPARK glibc binaries run through `/home/paul/.local/bin/ada-fhs` (wraps `guix shell --container --emulate-fhs` with `zstd:lib`, `zlib`, `gmp`, `mpfr`, `mpc`, `openssl`, `nss-certs`, `gcc-toolchain`, and `bash`).

Installed wrappers on `PATH` (`/home/paul/.local/bin`):
- `alr` (`2.1.1`), backed by `/home/paul/.local/opt/alire/bin/alr`
- `gprbuild` (`26.0.0`), `gnatprove` (`FSF 16.2.0` with `Why3 1.8.2+git`, `alt-ergo v2.6.5`, `cvc5 1.4.2`, `z3 5.4.1`), `gnatformat` (`26.0`), `gnatcov` (`26.2`), `gnattest` (`26.2`), backed by `/home/paul/.alire/bin`
- `ada_language_server` (`2027.0.202610121`), backed by `/home/paul/.local/opt/als/bin/ada_language_server`

Key environment rules:
- Alire default toolchain is pinned to `gnat_external=16.1.0` and `gprbuild=26.0.0` (uses `/home/paul/.alire/bin` without downloading duplicates).
- Set `ADA_FHS_NO_NET=1` for offline builds and proofs.
- `ada-fhs` automatically shares `$PWD`, `~/.local`, `~/.config/alire`, `~/.cache/alire`, and `~/.alire`. Pass `ADA_FHS_SHARE=/extra/path` if a build references external directories.
- Run multiple commands in one container startup via `ada-fhs /bin/sh -c '...'` for fastest iteration.
- Binaries built inside `ada-fhs` are dynamically linked to `/lib64/ld-linux-x86-64.so.2`; run them inside `ada-fhs` on Guix System, or deploy them inside a container / standard FHS host.
- In `alire.toml`, use `"*".source_encoding = "utf_8"` (underscore, not `"UTF-8"`).

## Standard Development Workflow

1. **Profile the baseline (for rewrites).**
   Record latency (p50/p95/p99), throughput, and RSS memory of the existing service before writing Ada code. Identify whether the bottleneck is CPU, parsing, allocation, I/O, or subprocess spawning.

2. **Split the architecture into Verified Core + Thin Shell.**
   Put parsers, validators, routers, state machines, and policy checks in `SPARK_Mode => On` packages (spec **and** body). Isolate sockets, TLS, filesystem, C bindings, and subprocess execution in minimal `SPARK_Mode => Off` adapters.

3. **Initialize the Alire project.**
   ```bash
   alr init --bin my_api   # or --lib for reusable core crates
   ```
   Configure `alire.toml` with `ada_version = "Ada2022"`, `source_encoding = "utf_8"`, strict `validation` switches, and `release` switches from [performance-and-memory.md](./references/performance-and-memory.md).
   Keep test dependencies (`aunit`, `gnatcov`) in a nested `tests/` crate, and keep `gnatprove` in a nested `proof/` crate for published libraries.

4. **Model invariants in types first.**
   Use constrained subtypes, range types, modular types, discriminated records, and `Static_Predicate` / `Dynamic_Predicate` so illegal states are unrepresentable. Follow `DYN01–06`, `RPP01–14`, and `EXU01–04` from [safe-and-secure-guidelines.md](./references/safe-and-secure-guidelines.md).

5. **Format and run the validation build.**
   ```bash
   ADA_FHS_NO_NET=1 ada-fhs /bin/sh -c '
     set -e
     gnatformat -P my_api.gpr
     alr -n build --validation
   '
   ```
   Inspect `obj/validation/*.su` for stack usage and resolve all warnings (treated as errors in `validation`).

6. **Run formal verification with `gnatprove`.**
   Fix flow errors before proof errors. Escalate incrementally:
   ```bash
   gnatprove -P my_api.gpr --mode=flow
   gnatprove -P my_api.gpr --level=1
   gnatprove -P my_api.gpr --level=2 --report=all
   ```
   Check `gnatprove.out` for 0 unproved VCs and 0 unexpected skipped bodies. Use `--level=3` or `--level=4` only for hard VCs.

7. **Test, cover, build release, and benchmark.**
   - Run unit/integration tests and `gnatcov` coverage on `SPARK_Mode => Off` shell code (proof does not cover skipped bodies).
   - Build release with `alr -n build --release`.
   - Disable runtime checks (`-gnatp` / `runtime_checks = "none"`) **only** inside units that are fully `SPARK_Mode => On` and 100% proved at Silver or higher. Keep `-fstack-check` enabled.
   - Re-run the benchmark from step 1 and compare measured RSS, throughput, and tail latency.

## Completion Gates

Before declaring an Ada/SPARK change complete, verify:
- [ ] `gnatformat` applied cleanly.
- [ ] `alr -n build --validation` passes with 0 warnings/errors.
- [ ] `gnatprove --level=2 --report=all` reports 0 errors and 0 unproved checks on every `SPARK_Mode => On` unit (or each justified annotation is reviewed).
- [ ] `obj/validation/*.su` stack sizes are bounded and within target limits.
- [ ] Tests pass and cover `SPARK_Mode => Off` adapters and boundary validation.
- [ ] Release build succeeds and behaves identically to spec (plus benchmarks recorded for rewrites).
