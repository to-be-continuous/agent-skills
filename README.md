# agent-skills

Reusable skills for coding agents (Antigravity, Pi Coding Agent, Mistral Vibe).

## Structure

```text
.
├── generic/                          # Cross-project skills (languages, frameworks, workflows)
│   ├── ada-spark/                    # High-integrity Ada 2022 / SPARK development
│   ├── django-forms/                 # Django ModelForm, validation, and HTMX patterns
│   ├── django-models/                # Django fat models and QuerySet patterns
│   ├── django-templates/             # Django templates, partials, and filters patterns
│   ├── factor-dev/                   # Factor vocabularies, tests, and LSP
│   ├── git-workflow/                 # Atomic commits, branches, and PR/MR rules
│   ├── htmx-patterns/                # HTMX patterns for Django
│   ├── md-to-pdf/                    # Markdown to PDF export
│   ├── mr-description/               # Structured branch and MR summary
│   ├── ticket-workflow/              # Strict 6-phase process for GitLab tickets
│   ├── zig-0-17/                     # Zig 0.17.0 API guide
│   └── zig-tiger-style/              # Zig TigerStyle conventions
├── projects/                         # Repository-specific skills
│   ├── openlab-architecture/         # OpenLab V2 architecture (RBAC, mixins, models/)
│   ├── openlab-prompt-reformulation/ # OpenLab V2 issue reformulation prompt
│   ├── piston-dev/                   # Piston workflow (Ada 2022 + SPARK + CI)
│   └── ztfd-repo-guidelines/         # Guidelines for the ztfd Zig repository
└── scripts/
    └── link-skills.sh                # Links skills into ~/.agents/skills/
```

## Local Installation

```bash
./scripts/link-skills.sh
```

This script creates symbolic links from `generic/*` and `projects/*` to `~/.agents/skills/`.

## Intentional Exclusions

- `kps-da` (separate Git repository)
- Third-party skills (`find-docs`, `find-skills`, `package-usage`, `provider-upgrade`, `pulumi-*`, `scapy-pcap`)
