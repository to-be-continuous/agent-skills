---
name: factor-dev
description: >-
  Run, test, inspect, and debug Factor vocabularies and troubleshoot factor-lsp
  integration using the local Factor CLI. Use when working with .factor files,
  checking stack effects, running Factor unit tests, or diagnosing factor-lsp issues.
---

# Factor Development & `factor-lsp` Skill

Use this skill to verify Factor code, inspect vocabulary definitions, run unit tests, and troubleshoot `factor-lsp`.

## 1. Run a Factor file or expression

Run a standalone `.factor` file:

```bash
factor path/to/file.factor
```

Evaluate a quick expression against a workspace vocabulary root:

```bash
FACTOR_ROOTS="/path/to/workspace" factor -e='USING: my-vocab ; my-word .'
```

## 2. Check compilation and stack effects

Load a vocabulary without running its `MAIN:` entry point to catch parse errors, missing `USING:` imports, and stack-effect mismatches:

```bash
FACTOR_ROOTS="/path/to/workspace" factor -e='USING: vocabs.loader ; "my-vocab" require'
```

## 3. Run Factor unit tests

Execute `tools.test` on a vocabulary (which loads `<vocab>-tests.factor`):

```bash
FACTOR_ROOTS="/path/to/workspace" factor -e='USING: tools.test ; "my-vocab" test'
```

## 4. Inspect existing words and documentation

Inspect a word's definition, stack effect, and usages from the CLI:

```bash
factor -e='USING: see ; \ map see'
factor -e='USING: tools.crossref ; \ map usage .'
```

## 5. Troubleshoot `factor-lsp`

1. Verify that `factor` is reachable in `PATH`:
   ```bash
   which factor
   ```
2. Verify that `factor-lsp` can be resolved by Factor (either inside `<factor-root>/work/factor-lsp` or via `FACTOR_ROOTS`):
   ```bash
   FACTOR_ROOTS="/path/to/factor-work" factor -e='USING: vocabs.loader ; "factor-lsp" require'
   ```
3. Enable logging in Antigravity IDE by setting `factorMode.logFile` (for example `~/factor-lsp.log`) and `factorMode.trace.server` to `"messages"`, then run **Factor: Restart Language Server**.
