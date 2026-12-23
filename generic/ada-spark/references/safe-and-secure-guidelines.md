# Safe and Secure Ada/SPARK Guidelines

Source: AdaCore *Guidelines for Safe and Secure Ada/SPARK* (Release 2025-11, Patrick Rogers and Michael Frank), <https://learn.adacore.com/courses/Guidelines_for_Safe_and_Secure_Ada_SPARK/index.html>.

Apply these rules to all production Ada and SPARK code. Mark exceptions with justification comments and scope them tightly.

## 1. Dynamic Storage Management (DYN)

`DYN01` is **Required** for all high-integrity code. Select one policy from `DYN02`–`DYN05` per project.

| ID | Rule | Enforcement / Notes |
| --- | --- | --- |
| DYN01 | Common High Integrity Restrictions | Enforce `No_Anonymous_Allocators`, `No_Coextensions`, `No_Access_Parameter_Allocators`, and `Immediate_Reclamation` via `pragma Restrictions`. |
| DYN02 | Traditional Static Allocation Policy | No heap allocation or deallocation (`No_Allocators`, `No_Local_Allocators`). Prefer fixed-size stack or package-level storage for deterministic memory. |
| DYN03 | Access Types Without Allocators Policy | Allow access types for references only; disallow `new`. |
| DYN04 | Minimal Dynamic Allocation Policy | Restrict `new` to initialization phase (`No_Local_Allocators` or audited init path). |
| DYN05 | User-Defined Storage Pools Policy | Route dynamic allocation through bounded, deterministic custom `Storage_Pool` types. |
| DYN06 | Statically Determine Maximum Stack Requirements | Compile with `-fstack-usage` and `-Wstack-usage=<bytes>`. Enable `-fstack-check` for runtime stack overflow detection (GNATprove does not prove `Storage_Error` absence). |

Recommended baseline `gnat.adc` (adjust `DYN02`–`DYN05` to match your project policy):

```ada
pragma Restrictions (No_Anonymous_Allocators);
pragma Restrictions (No_Coextensions);
pragma Restrictions (No_Access_Parameter_Allocators);
pragma Restrictions (Immediate_Reclamation);
-- Add for strict zero-heap services (DYN02):
-- pragma Restrictions (No_Allocators);
-- pragma Restrictions (No_Recursion);
```

## 2. Safe Reclamation (RCL)

| ID | Rule | Notes |
| --- | --- | --- |
| RCL01 | No Multiple Reclamations | Never deallocate the same access value more than once. In SPARK, ownership tracking prevents double free statically. |
| RCL02 | Only Reclaim Allocated Storage | Only pass values allocated with `new` to `Ada.Unchecked_Deallocation`. |
| RCL03 | Only Reclaim To The Same Pool | Deallocate objects only to the storage pool that allocated them. |

## 3. Robust Programming Practice (RPP)

| ID | Rule | Level / Notes |
| --- | --- | --- |
| RPP01 | No Use of `others` in `case` Constructs | **Required.** Ada `case` is exhaustive; explicit alternatives catch newly added enum literals at compile time. |
| RPP02 | No Enumeration Ranges in `case` Constructs | List literals explicitly (e.g., `when '1' \| '2' \| '3' =>`). |
| RPP03 | Limited Use of `others` in Aggregates | **Advisory.** Do not use `others` in extension aggregates. In record/array aggregates, use `others` only for all or all-but-one components. |
| RPP04 | No Unassigned Mode-`out` Procedure Parameters | Every path must assign every `out` parameter. Enforced by SPARK flow analysis. |
| RPP05 | No Use of `others` in Exception Handlers | **Required** inside application logic. Exception: at outer task boundaries or calls across external library boundaries (ISO TR 24772-2), catch `others` to log and avoid silent task death. |
| RPP06 | Avoid Function Side-Effects | Keep functions pure (`SPARK_Mode => On` enforces no side effects on ordinary functions). |
| RPP07 | Functions Only Have Mode `in` | Use procedures for state mutation. |
| RPP08 | Limit Parameter Aliasing | Avoid passing overlapping mutable objects to multiple parameters. SPARK rejects aliasing statically. |
| RPP09 | Use Precondition and Postcondition Contracts | **Advisory.** Add `Pre`, `Post`, and `Global` (when default does not apply) on public subprograms. Prefer type-level constraints/predicates first. |
| RPP10 | Do Not Re-Verify Preconditions in Subprogram Bodies | Do not repeat caller obligations as defensive `if` checks inside proven SPARK bodies; prove them at call sites. (Keep input validation at untrusted external boundaries!) |
| RPP11 | Always Use the Result of Function Calls | Do not discard return values. |
| RPP12 | No Recursion | Prefer bounded loops so stack depth is statically bounded (`No_Recursion`). |
| RPP13 | No Reuse of Standard Typemarks | Never shadow `Integer`, `String`, `Boolean`, etc. |
| RPP14 | Use Symbolic Constants for Literal Values | Replace magic numbers with named constants or typed subtypes. |

## 4. Exception Usage (EXU)

| ID | Rule | Notes |
| --- | --- | --- |
| EXU01 | Do Not Raise Language-Defined Exceptions | **Required.** Never explicitly raise `Constraint_Error`, `Program_Error`, etc. |
| EXU02 | No Unhandled Application-Defined Exceptions | Every application exception must have an explicit handler. For APIs, prefer typed result records or status enums over exceptions for expected errors (e.g., bad JSON, 404). |
| EXU03 | No Exception Propagation Beyond Name Visibility | Do not let a private/local exception escape where callers cannot name it. |
| EXU04 | Prove Absence of Run-time Exceptions | Use GNATprove (Silver level) on SPARK units to prove runtime checks cannot fail. |

## 5. Object-Oriented Programming (OOP)

| ID | Rule | Notes |
| --- | --- | --- |
| OOP01 | No Class-wide Constructs Policy | Optional strict policy when static analysis of dispatching is prohibited. |
| OOP02 | Static Dispatching Only Policy | Alternative when tagged types are allowed without dynamic dispatch. |
| OOP03 | Limit Inheritance Hierarchy Depth | Keep tagged hierarchies shallow to preserve readability and maintainability. |
| OOP04 | Limit Statically-Dispatched Calls to Primitive Operations | Redispatch when a primitive calls another primitive of the same tagged type (except parent augmentation or constructors). |
| OOP05 | Use Explicit `overriding` Annotations | Always write `overriding` or `not overriding`. |
| OOP06 | Use Class-wide `Pre'Class` / `Post'Class` Contracts | Inherited preconditions combine with conjunction; postconditions with disjunction. |
| OOP07 | Ensure Local Type Consistency | Verify derived types obey parent invariants and Liskov substitutability. |

## 6. Concurrency (CON)

| ID | Rule | Notes |
| --- | --- | --- |
| CON01 | Use the Ravenscar Profile | Strictest deterministic, analyzable tasking subset (`pragma Profile (Ravenscar);`). |
| CON02 | Use the Jorvik Profile | Slightly more flexible than Ravenscar (allows relative delays, fuller protected objects) while preserving analyzability (`pragma Profile (Jorvik);`). |
| CON03 | Avoid Shared Variables for Inter-task Communication | Use `protected` objects or message passing instead of unsynchronized shared state. |

## 7. Software Engineering (SWE)

| ID | Rule | Notes |
| --- | --- | --- |
| SWE01 | Use SPARK Extensively | Default new logic to `SPARK_Mode => On`. Isolate non-SPARK I/O, OS calls, and C bindings in thin `SPARK_Mode => Off` adapters. |
| SWE02 | Enable Optional Warnings and Treat As Errors | Enable strict compiler warnings (`-gnatwa`, `-gnatwe`) and enforce them in CI (`alr build --validation`). |
| SWE03 | Use a Static Analysis Tool Extensively | Run `gnatprove` on every CI push; fix flow errors before proof checks. Add `gnatcov` coverage for non-proven boundary code. |
| SWE04 | Hide Implementation Artifacts | Keep internal representations in `private` parts and bodies. Expose narrow, strongly typed specifications. |

## 8. Quick Security Checklist for Network APIs

- Parse untrusted bytes into strongly typed, range-bounded records at the edge before entering SPARK core logic.
- Bound request body size, header count, JSON nesting depth, and string lengths up front to prevent DoS and stack/heap exhaustion.
- Keep subprocess execution, filesystem access, and network sockets in thin `SPARK_Mode => Off` boundary packages with explicit validation preconditions.
- Never disable runtime checks (`-gnatp`) on `SPARK_Mode => Off` code or unproven units.
- Do not trust SPARK proofs alone for `Storage_Error`, heap exhaustion, OS sandbox escapes, or kernel/C library bugs. Test and harden those separately.
