---
name: git-workflow
description: >
  Git workflow rules for this repository. Load this skill whenever creating commits,
  branches, or pull requests. Covers: atomic commits following conventional commits,
  mandatory squash merge for all PRs, and one branch per feature.
---

# Git Workflow

These rules are **mandatory** for all Git operations in this repository.

---

## 1. Atomic Commits — Conventional Commits

Every commit must be **atomic**: one logical change per commit. A commit should do
one thing and do it completely.

### Format

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

| Type       | Usage                                      |
|------------|--------------------------------------------|
| `feat`     | New feature                                |
| `fix`      | Bug fix                                    |
| `refactor` | Code change that neither fixes nor adds    |
| `perf`     | Performance improvement                    |
| `test`     | Adding or updating tests                   |
| `ci`       | CI/CD changes                              |
| `docs`     | Documentation only                         |
| `chore`    | Maintenance, dependencies, tooling         |
| `build`    | Build system changes                       |
| `style`    | Formatting, whitespace (no logic change)   |

### Rules

- **One concern per commit.** Do not mix a feature with a refactor, or a fix with
  a formatting change.
- **Description** is imperative mood, lowercase, no trailing period.
  Example: `feat(simd): add avx2 vectorized sort` — not `Added AVX2...`.
- **Scope** is optional but encouraged for clarity: `feat(auth):`, `fix(parser):`.
- **Body** explains *why*, not *what*. Wrap at 100 columns.
- **Breaking changes** require `BREAKING CHANGE:` in the footer.
- Never include LLM attribution or `Co-Authored-By` tags (see `repo-guidelines`).

### Examples

```
feat(simd): add avx2 vectorized comparison loop

The scalar loop was the bottleneck on large inputs. The AVX2
version processes 8 elements per cycle and shows a 6x speedup
on the benchmark suite.
```

```
fix(parser): handle empty input without panicking

The parser assumed non-empty input and dereferenced a null
pointer. Add an explicit length check at the entry point.
```

```
refactor(buffer): extract ring buffer logic into separate module

No behavior change. Prepares for the upcoming lock-free variant.
```

---

## 2. Squash Merge — Always

**All pull requests must be squash-merged.** No merge commits, no rebase merges.

- The entire PR becomes a **single commit** on the target branch.
- The squash commit message must follow the conventional commits format (§1).
- The PR title should be written as the squash commit message — make it count.
- Individual commits within the PR are for review purposes only; they are collapsed
  into one on merge.

**Why**: keeps the main branch history clean and linear, one commit per feature/fix.

---

## 3. Branch per Feature

**Always work on a dedicated branch for each feature, fix, or change.**

### Naming convention

```
<type>/<short-description>
```

Examples:
- `feat/avx2-sort`
- `fix/parser-null-deref`
- `refactor/buffer-module`
- `ci/coverage-threshold`
- `docs/api-readme`

### Rules

- **Never commit directly to `main` / `master`.** All changes go through a PR.
- One branch = one feature/fix/chore. Do not pile unrelated changes onto one branch.
- Branch from the latest target branch before starting work.
- Delete the branch after the PR is squash-merged.
- Keep branches short-lived: merge within days, not weeks.

---

## Pre-Commit Checklist

Before committing, verify:

- [ ] Commit is atomic (one logical change)
- [ ] Message follows conventional commits format
- [ ] No LLM attribution or `Co-Authored-By` tags
- [ ] On a feature branch, not on `main`/`master`
- [ ] Branch name follows `<type>/<description>` convention
- [ ] PR is set to squash merge
