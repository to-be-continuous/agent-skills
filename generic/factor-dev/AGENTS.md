# Factor Coding Conventions

Follow these conventions when writing or reviewing Factor (`.factor`) files:

1. **Vocabulary structure**: Start each file with `USING:` (sorted vocabularies, ending with `;`) followed by `IN: <vocab-name>`. Keep helper words inside `<PRIVATE ... PRIVATE>`.
2. **Explicit stack effects**: Always declare stack effects `( in1 in2 -- out )` on every word (`:`, `::`, `M:`, `GENERIC:`) and verify that every branch of `if`, `cond`, and `case` produces the same stack height.
3. **Prefer combinators over stack shuffling**: Use `bi`, `tri`, `bi@`, `bi*`, `dip`, `keep`, `cleave`, `spread`, `each`, `map`, and `filter` instead of long chains of `swap`, `rot`, `over`, and `pick`.
4. **Short, composable words**: Factor words should stay concise (typically 3 to 10 lines). Extract sub-operations into named private words when stack manipulation gets complex.
5. **Standard companion files**: Place tests in `<vocab>-tests.factor` using `tools.test` (`unit-test`) and documentation in `<vocab>-docs.factor` using `help.markup` and `help.syntax`.
6. **Syntax precision**: Tokens are whitespace-delimited. Always put spaces around `(`, `)`, `[`, `]`, `{`, `}`, `;`, and after `!` in line comments.
