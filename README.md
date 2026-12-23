# agent-skills

Skills réutilisables pour agents de coding (Antigravity, Pi Coding Agent, Mistral Vibe).

## Structure

```text
.
├── generic/              # Skills transverses (langages, workflows)
│   ├── ada-spark/        # Développement Ada 2022 / SPARK haute intégrité
│   └── factor-dev/       # Vocabulaires, tests et LSP Factor
├── projects/             # Skills spécifiques à un projet (optionnel)
└── scripts/
    └── link-skills.sh    # Lie les skills dans ~/.agents/skills/
```

## Installation locale

```bash
./scripts/link-skills.sh
```

Ce script crée des liens symboliques de `generic/*` et `projects/*` vers `~/.agents/skills/`.

## À importer ensuite

Les skills présents dans tes dépôts projets locaux (comme `git-workflow`, `piston-dev`, `ztfd`) ou dans des dépôts Git séparés (`kps-da`) n'ont pas été copiés automatiquement.
Pour en ajouter un :

```bash
cp -r /chemin/vers/mon-skill generic/   # ou projects/
git add . && git commit -m "feat: add <nom-skill> skill" && git push
```
