---
name: openlab-architecture
description: OpenLab V2 architecture patterns and coding conventions — RBAC roles & mixin order, breadcrumb, models/ split packages, append-only StockMovement, mailer, gateway clients, plus logging/type-hints/tests rules. Use when implementing views, models, permissions, emails, external clients, or writing tests.
---

# Skill: OpenLab V2 architecture & conventions

Apply these patterns whenever you implement views, models, permissions, emails, external clients, or tests.

## Architecture patterns

### RBAC (roles)

Seven roles, always declared in this order in view inheritance:

```python
class MyView(LoginRequiredMixin, PermissionRequiredMixin, MyAppBaseView, CreateView):
    ...
```

| Role | `is_staff` | `is_superuser` | Notes |
| --- | :---: | :---: | --- |
| *(none)* | ✗ | ✗ | Guest |
| `Utilisateur` | ✗ | ✗ | Any authenticated user |
| `Staff` | ✓ | ✗ | Scoped to their `Pole` |
| `ChefDePole` | ✓ | ✗ | Scoped to their `Pole` |
| `Gestionnaire` | ✓ | ✓ | Superuser — bypasses all checks |

`Gestionnaire` is Django's `is_superuser` — no explicit `has_perm()` check needed.

See `doc/RBAC.md` for roles, mixin order and pole scoping. The full rights matrix is split per app in `doc/rbac/<app>.md` — read only the fragment for the app you are touching, never the whole folder.

### Breadcrumb

All views inherit from an `AppBaseView` that sets up `NavigationContextMixin`. Call `self.apply_breadcrumb(context, ...)` inside `get_context_data()` after `super()`. See `doc/breadcrumb.md` for full patterns.

### Models split

`logistics` and `schedules` split models into `models/` sub-packages with an `__init__.py` re-export. Follow this pattern when a domain grows large.

### Stock movements

`StockMovement` is an **append-only journal** — never update or delete. Current stock = `stock_quantity_db()` (SQL aggregate). Use `stock_quantity` (Python property) only for single objects.

### Mailer

Always use `get_mailer().send(...)` — never `django.core.mail` directly. In tests, always patch with `DummyMailAdapter` (enforced by `core/settings/tests.py`).

### Export / Import

Tout export de ressource appartient à `<app>/exports.py` en tant que sous-classe de `BaseExporter` (`core/io/exports/base.py`). Tout import appartient à `<app>/imports.py` en tant que classe standalone.

**Export :** override `get_headers()`, `get_queryset()`, `get_rows()`, `get_filename_base()`. Pour CSV compatible Excel FR, override `export()` et instancier `FrenchCsvFormat` (voir `TrainingQuizExporter` dans `trainings/exports.py`). La vue garde son RBAC et délègue : `return MyExporter(obj, request).export()`. Utiliser `ExportView` (`core/io`) uniquement si le RBAC = `LoginRequiredMixin` simple + format dans l'URL (`<str:format>`).

**Import :** suivre `TrainingQuizImporter` dans `trainings/imports.py` : méthodes `parse_and_validate(stream) -> (rows, errors)` utilisant `CsvFormat().parse()` (auto-détecte `,`/`;`) + `apply(...) @transaction.atomic`. Ne pas sous-classer `BaseImporter` : `import_rows()` lève `NotImplementedError`.

Voir `core/io/readme.md` pour l'architecture complète.

### Gateway / external clients

External HTTP clients inherit `AbstractAPIClient` from `gateway/clients/base.py`. The `_request()` method handles auth, retries, timeout, and logging automatically.

## Coding rules

- Follow the project formatter. Do not change file style.
- Use `logging` instead of `print`. Include error context.
- Add type hints and docstrings for public functions.
- Keep functions small; prefer composition over long scripts.
- Handle timeouts and retries where external calls exist.
- Never include secrets in code. Use environment variables or `<API_KEY>` placeholders.

### Commits

- Create a commit for each class or function implemented.
- When executing a plan, commit at each major step.
- Commit message convention, branch naming, Gitflow and SemVer: see `doc/CONTRIBUTING.md`.

## Tests

- Write a minimal test when adding new modules.
- Use fixtures or fakes; never call real services.
- Test runner: `pytest` (preferred) or `python manage.py test <app>`.
- Fixture loading: use `LogisticsFixtureTestCase` or equivalent base class per app.