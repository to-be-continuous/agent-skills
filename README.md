# agent-skills

Skills réutilisables pour agents de coding (Antigravity, Pi Coding Agent, Mistral Vibe).

## Structure

```text
.
├── generic/                          # Skills transverses (langages, frameworks, workflows)
│   ├── ada-spark/                    # Développement Ada 2022 / SPARK haute intégrité
│   ├── django-forms/                 # Patterns Django ModelForm / validation / HTMX
│   ├── django-models/                # Patterns Django fat models / QuerySet
│   ├── django-templates/             # Patterns Django templates / partials / filters
│   ├── factor-dev/                   # Vocabulaires, tests et LSP Factor
│   ├── git-workflow/                 # Commits atomiques, branches et PR/MR
│   ├── htmx-patterns/                # Patterns HTMX pour Django
│   ├── md-to-pdf/                    # Export Markdown vers PDF
│   ├── mr-description/               # Résumé structuré de branche / MR
│   ├── ticket-workflow/              # Processus strict en 6 phases pour tickets GitLab
│   ├── zig-0-17/                     # Guide API Zig 0.17.0
│   └── zig-tiger-style/              # Conventions Zig TigerStyle
├── projects/                         # Skills spécifiques à un dépôt
│   ├── openlab-architecture/         # Architecture OpenLab V2 (RBAC, mixins, models/)
│   ├── openlab-prompt-reformulation/ # Prompt de reformulation d'issues OpenLab V2
│   ├── piston-dev/                   # Workflow Piston (Ada 2022 + SPARK + CI)
│   └── ztfd-repo-guidelines/         # Guidelines du dépôt Zig ztfd
└── scripts/
    └── link-skills.sh                # Lie les skills dans ~/.agents/skills/
```

## Installation locale

```bash
./scripts/link-skills.sh
```

Ce script crée des liens symboliques de `generic/*` et `projects/*` vers `~/.agents/skills/`.

## Exclusions volontaires

- `kps-da` (dépôt Git séparé)
- Skills tiers (`find-docs`, `find-skills`, `package-usage`, `provider-upgrade`, `pulumi-*`, `scapy-pcap`)
