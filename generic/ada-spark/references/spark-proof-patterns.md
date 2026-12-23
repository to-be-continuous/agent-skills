# SPARK Proof Patterns and Boundary Architecture

Use this guide when designing, structuring, and verifying SPARK packages with `gnatprove`.

## 1. Architectural Boundary: Verified Core, Thin Shell

Keep as much code as possible inside `SPARK_Mode => On`. Isolate OS, network, TLS, filesystem, C bindings, and subprocess code in small `SPARK_Mode => Off` adapter bodies.

```
[HTTP / Socket / Process I/O]   -- SPARK_Mode => Off (thin shell)
            |
            v  (bounded byte slice + validated length)
[Parser / Router / Policy Core] -- SPARK_Mode => On  (Gold/Silver proof)
            |
            v  (typed command record + Pre contracts)
[OS / Sandbox / FS Adapter]     -- SPARK_Mode => Off (thin shell)
```

Key rule:
- `SPARK_Mode => On` on a package spec does **not** activate analysis of its body. You must put `SPARK_Mode => On` on the `package body` too (or set a default pragma).
- Mark a spec `SPARK_Mode => On` with its body `SPARK_Mode => Off` when callers must prove preconditions against a trusted adapter (for example, socket I/O or FFI).
- Review and test every assumption across the `SPARK_Mode` boundary (for example, C strings, buffer lengths, error codes).

## 2. Assurance Levels (Stone -> Bronze -> Silver -> Gold -> Platinum)

| Level | Guarantee | `gnatprove` command / goal |
| --- | --- | --- |
| Stone | Valid SPARK subset | Compiles cleanly with `SPARK_Mode => On` |
| Bronze | Flow analysis: no uninitialized reads, verified `Global`/`Depends` | `alr gnatprove --mode=flow` (0 errors) |
| Silver | Absence of run-time errors (AoRTE): bounds, overflow, range, division-by-zero, ownership/leaks | `alr gnatprove --level=1` or `--level=2` (0 unproved checks) |
| Gold | Key functional properties and security invariants proved | `Pre`, `Post`, `Contract_Cases`, `Type_Invariant`, loop invariants |
| Platinum | Full formal specification matching requirements | Complete functional proof, 0 unproved VCs, 0 unjustified annotations |

Recommended workflow:
1. Run `--mode=flow` first. Fix all initialization and data-dependency issues before tackling proof checks.
2. Run `--level=1` across all SPARK units to verify AoRTE quickly.
3. Run `--level=2` (default) for contracts and counterexamples (`--counterexamples=on`).
4. Escalate to `--level=3` or `--level=4` only on hard VCs or critical security units.

Exact GNATprove level presets (SPARK User's Guide 28.0w):
- `--level=0`: `cvc5`, timeout 1s, memlimit 1000 MB, counterexamples off
- `--level=1`: `cvc5,z3,altergo`, timeout 1s, memlimit 1000 MB, counterexamples off
- `--level=2`: `cvc5,z3,altergo`, timeout 5s, memlimit 1000 MB, counterexamples on
- `--level=3`: `cvc5,z3,altergo`, timeout 20s, memlimit 2000 MB, counterexamples on
- `--level=4`: all provers, maximum effort

Avoid silent timeouts: inspect `gnatprove.out` and pass `--report=all` when auditing. Target 0 unproved VCs and minimal justified `pragma Annotate (GNATprove, Intentional, ...)`.

## 3. Contracts That Scale

- **Prefer type contracts over repeated subprogram preconditions.** Subtypes, array index bounds, and `Static_Predicate` / `Dynamic_Predicate` apply everywhere the type is used.
- **Keep `Pre` and `Post` executable.** Contracts use Ada Boolean semantics. GNATprove also proves that evaluating the contract cannot raise a runtime error.
- **Use `-gnato13` if needed for overflow-free specifications.** Code retains standard overflow checks (`1`), while assertions/contracts use mathematical unbounded integers (`3`) so you do not have to over-constrain arithmetic expressions inside `Pre`/`Post`.
- **Declare `Global` and `Depends` on public APIs.** Use `Global => null` on pure functions and stateless helpers.

Example bounded parser contract:

```ada
package API.Limits with SPARK_Mode => On is
   Max_Body_Bytes : constant := 64 * 1024;
   subtype Body_Length is Natural range 0 .. Max_Body_Bytes;
   subtype Body_Index  is Positive range 1 .. Max_Body_Bytes;
   type Byte is mod 256;
   type Byte_Array is array (Body_Index range <>) of Byte;

   type Parse_Status is (Ok, Too_Large, Invalid_Syntax, Missing_Field);

   type Parsed_Request (Valid : Boolean := False) is record
      Status : Parse_Status := Invalid_Syntax;
      case Valid is
         when True =>
            Code_Offset : Body_Index := 1;
            Code_Length : Body_Length := 0;
         when False =>
            null;
      end case;
   end record;

   procedure Slice_Ok
     (Buf    : Byte_Array;
      Offset : Body_Index;
      Length : Body_Length;
      Ok     : out Boolean)
     with Global => null,
          Post   => Ok = (Length = 0
                          or else (Offset >= Buf'First
                                   and then Offset <= Buf'Last
                                   and then Length <= Buf'Last - Offset + 1));
end API.Limits;
```

Notice `Length <= Buf'Last - Offset + 1` instead of `Offset + Length - 1 <= Buf'Last`. Subtracting avoids overflow VCs cleanly.

## 4. Loop Invariants and Termination

For loops that index arrays or accumulate state, supply:
- `pragma Loop_Invariant (...)` stating the relationship established so far (bounds, partial postcondition, unchanged elements).
- `pragma Loop_Variant (Increases => ..., Decreases => ...)` to prove termination.

## 5. Ghost Code, `Relaxed_Initialization`, and Ownership

- **`Ghost`:** Mark proof-only models, helper predicates, and lemma calls with `with Ghost`. They compile out completely in release builds (zero runtime cost).
- **`Relaxed_Initialization`:** Use on large output buffers or records populated across steps (or left uninitialized on error return). Track readiness with the ghost attribute `X'Initialized` in `Pre`/`Post`.
- **Ownership (pointers in SPARK):** Access-to-variable types follow single-owner move semantics (similar to Rust). Assignment moves ownership; borrowing is scoped; GNATprove checks for memory leaks on assignment, end of scope, and deallocation. Prefer stack arrays and bounded records first (`DYN02`), and only use ownership pointers when bounded storage cannot represent the structure.
- **`SPARKlib`:** Add `alr with sparklib` for formally verified containers (vectors, maps, sets, big integers) and proof lemmas. Do not copy SPARKlib sources manually when using Alire.

## 6. Handling `gnatprove` Messages Cleanly

- Fix flow errors first, then range/overflow/index checks, then `Pre`/`Post` failures.
- When a counterexample appears, inspect the concrete value (for example, `X = Integer'Last`). Tighten the subtype, fix the arithmetic order (subtract before compare), or add the missing `Pre`.
- Use `--no-inlining` only when contextual analysis of local contract-less helpers becomes too slow; otherwise add explicit contracts on local helpers.
- Add `gnatprove` to a nested `proof/` crate if you publish a library so downstream users do not pull the prover binary as a runtime dependency (recommended by `alire-project/ada_spark_workflow`).
