# Prompt — OpenLab V2 GitLab Ticket Reformulation

> **How to use:** Attach `gitlab_issues.json` to this message in Claude.ai, or paste a set of paragraphs that describe the tickets.
> Then send this document as-is as the first message. Claude will rewrite each ticket
> one by one according to the instructions below.

---


## Available Repository Documentation

| File | Content |
|---|---|
| `doc/RBAC.md` + `doc/rbac/<app>.md` | Roles and scoping (parent file); rights matrix per app (fragments) |
| `doc/Sitemap.md` | Navigation diagram (Mermaid flowchart) |
| `doc/openlab_model.md` | Full data model (Mermaid ERD) |
| `machines/readme.md` | Models, URL patterns, forms, tests, ER diagram |
| `logistics/readme.md` | Purchase workflow, stock movements, fixtures, tests |
| `projects/readme.md` | Models, statuses, editability, URL patterns, tests |
| `doc/breadcrumb.md` | Breadcrumb system |

---

## Your Task

For **each ticket to create**, produce a rewritten version in the format below.

### Output Format per Ticket

Produce one JSON object for each ticket. Group all tickets into a single JSON array.

```json
[
  {
    "iid": 13,
    "title": "Improved and specific title",
    "description": "...rewritten description in Markdown..."
  },
  ...
]
```

### Markdown Description Structure

```markdown
## Context
[Why this ticket exists, which part of the system it affects,
and links to related features when relevant]

## Objective
[What the feature or fix must do — written from a user
or technical perspective based on the ticket type]

## Checklist
- [ ] Concrete, actionable subtask (for example, "Create `PlanningListView` in `planning/views.py`")
- [ ] ...

## Documentation Pointers
- `doc/RBAC.md` + `doc/rbac/<app>.md` — if permissions are affected
- `machines/readme.md` — if the machines app is affected
- [other project files relevant to this ticket]

## Definition of Done
- [ ] Functional criterion 1
- [ ] Functional criterion 2
- [ ] Unit or integration tests added or updated
- [ ] View-level permissions verified (if applicable)
- [ ] Documentation updated (if applicable)
```

### Reformulation Rules

1. **Do not change the scope** of the original ticket. Rewrite it; do not invent new features.
2. **Actionable checklists:** Name the relevant Django files and classes when you know them with certainty (for example: `"Add `LoginRequiredMixin` in `trainings/views.py`"`).
3. **Title:** Keep it short, specific, and in English. If the original title is already clear, refine it slightly.
4. **Omit empty sections:** Remove sections that add no value (for example, omit "Documentation Pointers" if a ticket is purely UX with no code impact).
5. **Documentation and support tickets** (for example, #1 "project charter" or #7 "Django onboarding"): Adapt the format so the checklist targets documentation deliverables instead of code.
6. **DevOps and CI/CD tickets** (milestone "DevOps CI/CD pipeline"): Include GitLab CI/CD pipeline stages, `.gitlab-ci.yml`, Docker, and related steps in the checklist.

---

## Milestones

These are the project milestone names:

1. Reservations and schedule management
2. Project management
3. Orders and services management
4. Stock and materials management
5. API-Gateway management
6. Maintenance management
7. Rights and permissions management
8. Ticketing system management
9. Billing management
10. HR management

## Labels

These are the GitLab label names in the project:

1. critical
2. bug
3. feature
4. CI-CD
5. Good to start
6. LowPriority
7. RGPD
8. UX
9. confirmed
10. design
11. discussion
12. documentation
13. enhancement
14. fun
15. support


---

## Expected Example

For ticket `#35` — `"Feature: Machine List"` (with an empty or minimal original description):

```json
{
  "iid": 35,
  "title": "Feature: Machine list page",
  "description": "## Context\nHome page of the `machines` app. Accessible to everyone (including Guest). Shows the catalog of available machines in the lab.\n\n## Objective\nAllow any visitor to browse available machines and open the detail view for each machine.\n\n## Checklist\n- [ ] Verify that `MachinesHomeView` returns all machines with `Machine.objects.all()`\n- [ ] Add a category filter (`MachineCategory`) through a GET parameter\n- [ ] Show availability status (`bookable`, `needs_staff`)\n- [ ] Link each machine card to `machines:detail`\n- [ ] Template: `machines/machine_list.html` with PicoCSS cards\n\n## Documentation Pointers\n- `machines/readme.md` — URL patterns, models, and existing templates\n- `doc/RBAC.md` — confirms Guest access to the list\n\n## Definition of Done\n- [ ] The `/machines/` page loads without login (Guest)\n- [ ] All machines appear in the list\n- [ ] Category filter works\n- [ ] `MachinesHomeViewTest` tests are updated\n"
}
```
