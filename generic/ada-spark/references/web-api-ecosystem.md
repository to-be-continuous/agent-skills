# Modern Ada/SPARK Web API & Tooling Ecosystem (2026)

Verified from `awesome-ada` (<https://github.com/ohenley/awesome-ada>) and the Alire catalog (<https://alire.ada.dev>). Always inspect crate maturity, license, maintenance activity, and `alr show <crate>` before committing to a dependency.

## 1. Core Toolchain Crates (Alire)

| Tool | Alire / Source | Role |
| --- | --- | --- |
| `alr` | `alire-project/alire` (v2.1.x) | Package manager, toolchain selector, build runner |
| `gnat_native` | Alire toolchain (16.1.0) | FSF GNAT compiler supporting Ada 2022 |
| `gprbuild` | Alire toolchain (26.0.1) | Multi-language GPR build system |
| `gnatprove` | Alire crate (16.2.0) | SPARK formal verifier (`cvc5`, `z3`, `alt-ergo`, `why3`); Linux needs `glibc >= 2.38` |
| `sparklib` | Alire crate (16.1.0) | Verified containers, lemmas, big integers for SPARK |
| `gnatformat` | Alire crate (26.0.0) | Official Ada formatter |
| `gnatcov` | Alire crate (26.2.1) | Statement/decision/MC/DC code coverage |
| `aunit` | Alire crate | Unit testing framework (put in `tests/` sub-crate) |
| `ada_language_server` | `AdaCore/ada_language_server` (2027.0.x) | LSP for VS Code, Neovim, Emacs |

Note on `gnatprove` dependencies: for libraries, put `gnatprove` in a nested crate so consumers do not download the prover. Put `aunit` and `gnatcov` in a nested `tests/` crate (`alire-project/ada_spark_workflow`).

## 2. HTTP / REST API Servers

| Crate / Library | Strengths | Trade-offs |
| --- | --- | --- |
| `sparrow_http` (with `sparrow_core`, `sparrow_io`, `sparrow_json`, `sparrow_crypto`, `sparrow_jwt`, `sparrow_postgres`, `sparrow_valkey`) | Modern modular web stack: non-blocking HTTP/1.1 + HTTPS server & router, allocation-free JSON reader/streaming writer | Newer ecosystem stack; verify API stability and benchmarks before production use. |
| `flyology-http` (on `flyology` runtime) | Task-aware I/O with optional lightweight fiber lane, HTTP/1.1 + opt-in HTTP/2 & HTTP/3 + WebSockets | Experimental runtime extension; verify maturity and platform support. |
| `aws` (Ada Web Server, AdaCore) | Mature production HTTP/HTTPS/WebSocket/REST framework, continuous development since 2000s, SSL support | Heavier than minimal event loops; check SSL/TLS build configuration. |
| `simple_components` (D. Kazakov) | Battle-tested TCP/HTTP servers, TLS bindings, lock-free FIFOs, pools, JSON, SQLite | Monolithic style; non-SPARK implementation. |
| `ews` (Embedded Web Server) | Lightweight HTTP server for small services | Limited features compared to AWS/sparrow. |

Benchmark note: compare candidates under realistic concurrency and payload sizes (see `stcarrez/ada-rest-api-server-benchmark`).

## 3. JSON, Text, Parsing, Config

- **`sparrow_json`**: allocation-free JSON reader and streaming writer (ideal for low-RSS APIs).
- **`jwx`** (`Componolit/jwx`): formally verified JSON library in SPARK (evaluate feature coverage vs payload shape).
- **`vaton`**: formally verified ASCII-to-number conversion in Ada/SPARK (JSON number format).
- **`vss_text` + `vss_extra`**: AdaCore's Unicode string, JSON streaming, regex, and XML libraries (replaces older monolithic `vss`).
- **`ada-toml`** (`pmderodat/ada-toml`): TOML configuration parsing.
- **`RecordFlux`** (`Componolit/RecordFlux`): generate SPARK-verified binary parsers/serializers from formal message specs.
- **`yeison` / `json-ada`**: general-purpose JSON DOM libraries (easier, more allocations).

## 4. Security, TLS, Cryptography

- **`wolfssl`**: Alire-packaged TLS 1.3 Ada wrapper (with GNATprove-friendly cleanup).
- **`sparknacl`** (`rod-chapman/SPARKNaCl`): verified SPARK re-implementation of TweetNaCl.
- **`libsparkcrypto`**, **`libkeccak`**, **`ascon-spark`**, **`spark-sip-hash`**: SPARK-verified crypto primitives.
- **`sparrow_crypto` / `sparrow_jwt`**: hashes, AEAD, Argon2id, Ed25519, JWT.
- **`ada-security`**: OAuth 2.0 client/server helpers.
- **`ratelimit-ada`**, **`backoff-ada`**, **`prometheus-ada`**: rate limiting, retries, Prometheus metrics.

## 5. OS, Processes, Linux Primitives

- **`gnatcoll-core` / `gnatcoll-bindings`**: general utilities, process spawning, pools, config, POSIX helpers.
- **`florist` / `florist-blady`**: IEEE 1003.5 POSIX bindings (Alire fork available).
- **`ada-util`**: logging, streams, process creation with pipes, encoding, serialization.
- **`inotify-ada`**: Linux filesystem watching.

## 6. Testing & Verification Utilities

- **`aunit`** or **`ahven`**: unit testing.
- **`bbt`** (`LionelDraghi/bbt`): black-box CLI/API executable tests.
- **`spat`**: SPARK Proof Analysis Tool for analyzing `gnatprove` proof timings and VCs.
- **`gnattest`**: test harness generation.
