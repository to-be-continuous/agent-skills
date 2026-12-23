---
name: ticket-workflow
description: Strict 6-phase process to work on a GitLab ticket (feature, bug, chore) — read → identify risks → plan → implement → update docs → write MR. Use when the user asks to work on / implement / start a ticket, feature, or bug.
---

# Skill: How to work on a ticket

When given a ticket (feature request, bug, chore), follow this strict sequence.
**Never write or modify code before completing the full reading phase.**

## Phase 1 — Read before anything else

**Load documentation on demand — never read a whole readme "in full".**
Every large app readme is an *index* pointing to fragments under `<app>/doc/`, and
`doc/RBAC.md` holds only roles, mixin order and pole scoping — the rights matrix is
split into `doc/rbac/<app>.md`. Reading everything costs tens of thousands of tokens
and buries the ticket: read the index, then pull only the fragments you need.

1. Identify every Django app mentioned in the ticket (checklist, pointers, model names).
2. For each app involved, read its `readme.md` — a short index — then open **only** the
   fragments the ticket actually touches:

   | The ticket touches… | Read |
   | --- | --- |
   | Models, fields, migrations | `<app>/doc/models.md` |
   | Views, URLs, forms, templates, filters | `<app>/doc/views.md` |
   | Business logic, services | `<app>/doc/services.md` (or `stock.md`, `lifecycle.md`) |
   | Tests | `<app>/doc/tests.md` |
   | Why an existing feature works this way | `<app>/doc/decisions.md` / `features.md` |

   Apps without a `doc/` folder (`core`, `mailer`, `gateway`, `validation`, `onboarding`,
   `news`, `frontend`) keep a single readme small enough to read whole.
3. If the ticket mentions roles, permissions or access control: read `doc/RBAC.md`
   (roles, mixin order, pole scoping) **plus** `doc/rbac/<app>.md` for each app involved.
   Never read the other apps' fragments.
4. Locate and read the relevant `models.py` files to understand the actual data structures —
   not the readme summary, the real code.
5. Read existing views and url patterns in the affected apps to understand the current
   conventions (CBV vs FBV, mixin usage, url naming scheme).
6. If tests exist in the affected app, read one or two to understand the testing conventions
   (fixtures, client usage, assertion style).

If a fragment turns out to be insufficient, open another one — that is far cheaper than
reading everything up front. Never load a fragment "just in case".

**Subagents.** Prefer the three read-only Haiku agents in `.claude/agents/` (`code-locator`,
`doc-scout`, `convention-scout`) over the generic ones — they have an enforced short output
format. Each subagent pays the reading cost again, so a wide fan-out multiplies it.
If you delegate, name the exact fragments the subagent must read in its prompt, and never
tell it to "read the app readme".

Only once this reading phase is complete, move on.

## Phase 2 — Identify dependencies and risks

Before planning any implementation, explicitly state:

- **Models to create or modify** — fields, constraints, migrations needed
- **External dependencies** — other apps, services, signals this ticket touches
- **RBAC implications** — which roles are affected, where the permission check lives
- **Risks and unknowns** — anything ambiguous in the ticket or the existing code that could block implementation

If anything is ambiguous, ask one focused question rather than guessing.

## Phase 3 — Write the plan

Structure the plan in this order:

1. **Migrations** — new models or field changes, in order
2. **Business logic** — model methods, managers, signals, utilities
3. **Views** — one entry per view: class/function name, mixin stack, queryset, permission check, redirect target
4. **URLs** — new url patterns with names
5. **Templates** — one entry per template: path, extends, blocks, forms it renders
6. **Tests** — one entry per test case: what it covers, which role, expected HTTP status or behavior
7. **Notifications** — if the ticket requires it: channel (email/in-app), trigger point, recipients

Each entry must be a concrete statement ("Create `ArticleCreateView(LoginRequiredMixin, View)` in `logistics/views.py`"), not a vague intention ("Handle article creation").

## Phase 4 — Implement

Follow the plan in the order defined above. Do not skip ahead.
After each logical unit (e.g. all migrations, then all views), pause and verify the code is consistent with what was read in Phase 1 before continuing. In the best case, do a git add, git commit to track.

See the `openlab-architecture` skill for the architecture patterns and coding/test conventions to apply while implementing.

## Phase 5 — Update documentation

Before closing a ticket, update every doc file touched by the implementation:

- **App documentation** — update the **fragment** that owns the item, not the readme index:
  a new field goes in `<app>/doc/models.md`, a new URL or form in `<app>/doc/views.md`, a new
  test in `<app>/doc/tests.md`, an architecture choice in `<app>/doc/decisions.md`. Touch the
  `readme.md` index only if you added a whole new fragment. Apps without a `doc/` folder keep
  everything in their `readme.md`.
- **`doc/rbac/<app>.md`** — if the ticket introduced a new permission, role check, or changed
  who can access what, update that app's rights matrix and its "Permissions Django assignées"
  block. `doc/RBAC.md` itself only changes if a role, the mixin order, the pole scoping rule
  or a reference migration changed.
- **`doc/database_v0.md`** — if a new model or field was added, update the schema.
- **`doc/breadcrumb.md`** — if new views were added, ensure the breadcrumb pattern used is consistent with what is documented there.

Documentation is part of the ticket. A ticket is not done until the docs match the code. The `doc/` folder and each app `readme.md` remain the authoritative reference for the project.

## Phase 6 — Write the MR description

Once the implementation and documentation are complete, use the `mr-description` skill to produce the Merge Request description.

## Ground rules

- `PermissionDenied` is always raised explicitly — never silently redirect unauthorized users.
- Never invent a convention. If you're unsure how something is done in the project, re-read the code or ask.
- Tests are not optional. Every view gets at least one test for the happy path and one for the 403 case.
- Do not modify models without checking whether a migration already covers the change.
