# Prompt — Reformulation des tickets GitLab Openlab V2

> **Mode d'emploi :** Joins le fichier `gitlab_issues.json` à ce message dans Claude.ai, ou bien une série de paragraphe décrivant les tickets
> puis envoie ce document tel quel comme premier message. Claude reformulera les tickets
> un par un en suivant les instructions ci-dessous.

---


## Documentation disponible dans le repo

| Fichier | Contenu |
|---|---|
| `doc/RBAC.md` + `doc/rbac/<app>.md` | Rôles et scoping (fichier parent) ; matrice des droits par app (fragments) |
| `doc/Sitemap.md` | Schéma de navigation (flowchart Mermaid) |
| `doc/openlab_model.md` | Modèle de données complet (ERD Mermaid) |
| `machines/readme.md` | Modèles, URL patterns, forms, tests, ER diagram |
| `logistics/readme.md` | Circuit achat, mouvements de stock, fixtures, tests |
| `projects/readme.md` | Modèles, statuts, editability, URL patterns, tests |
| `doc/breadcrumb.md` | Système de fil d'Ariane |

---

## Ta tâche

Pour **chaque ticket a créer**, produis une version reformulée avec le format suivant.

### Format de sortie par ticket

Produis un bloc JSON pour chaque ticket. Regroupe tous les tickets dans un tableau JSON.

```json
[
  {
    "iid": 13,
    "title": "Titre amélioré et précis",
    "description": "...description reformulée en Markdown..."
  },
  ...
]
```

### Structure de la description Markdown

```markdown
## Contexte
[Pourquoi ce ticket existe, quelle partie du système est concernée,
 liens avec les autres features si pertinent]

## Objectif
[Ce que la feature/fix doit accomplir — formulé du point de vue utilisateur
 ou technique selon la nature du ticket]

## Checklist
- [ ] Sous-tâche concrète et actionnable (ex: "Créer la vue `PlanningListView` dans `planning/views.py`")
- [ ] ...

## Pointeurs de documentation
- `doc/RBAC.md` + `doc/rbac/<app>.md` — si des permissions sont concernées
- `machines/readme.md` — si l'app machines est concernée
- [autres fichiers du projet pertinents pour ce ticket]

## Definition of done
- [ ] Critère fonctionnel 1
- [ ] Critère fonctionnel 2
- [ ] Tests unitaires ou d'intégration ajoutés/mis à jour
- [ ] Permissions vérifiées côté vue (si applicable)
- [ ] Documentation mise à jour (si applicable)
```

### Règles de reformulation

1. **Ne modifie pas la portée** du ticket original — reformule, n'invente pas de nouvelles fonctionnalités.
2. **Checklist actionnables** : cite les fichiers et classes Django concernés quand tu les connais avec certitude (ex : `"Ajouter `LoginRequiredMixin` dans `trainings/views.py`"`).
3. **Titre** : court, précis, en français. Si l'original est déjà bien, affine légèrement.
4. **Omets** les sections qui n'ont vraiment rien à dire (ex : pas de "Pointeurs de documentation" si le ticket est purement UX sans impact code).
5. **Tickets docs/support** (ex : #1 "charte de projet", #7 "prise en main Django") : adapte le format — la checklist sera orientée livrables documentaires plutôt que code.
6. **Tickets DevOps/CI-CD** (milestone "DevOps pipeline CI-CD") : la checklist doit mentionner les étapes pipeline GitLab CI/CD, les fichiers `.gitlab-ci.yml`, Docker, etc.

---

## Milestone

Voici les noms des milestones du projet

1. Gestion des réservations et plannings
2. Gestion des projets
3. Gestion commande et prestations
4. Gestion de stocks et matériaux
5. Gestion : API-Gateway
6. Gestion des maintenances
7. Gestion des droits et permissions
8. Gestion système de ticketing
9. Gestion des facturations
10. Gestion RH

## Label

Voici les noms des labels GitLab du projet :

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

## Exemple attendu

Pour le ticket `#35` — `"Feature : Liste Machine"` (description originale vide ou minimale) :

```json
{
  "iid": 35,
  "title": "Feature : Page liste des machines",
  "description": "## Contexte\nPage d'accueil de l'app `machines`. Accessible à tous (y compris Guest). Affiche le catalogue des machines disponibles dans le lab.\n\n## Objectif\nPermettre à n'importe quel visiteur de parcourir les machines disponibles, avec accès au détail de chaque machine.\n\n## Checklist\n- [ ] Vérifier que `MachinesHomeView` retourne bien toutes les machines avec `Machine.objects.all()`\n- [ ] Ajouter un filtre par catégorie (`MachineCategory`) via paramètre GET\n- [ ] Afficher le statut de disponibilité (`bookable`, `needs_staff`)\n- [ ] Lier chaque carte machine vers `machines:detail`\n- [ ] Template : `machines/machine_list.html` avec cards PicoCSS\n\n## Pointeurs de documentation\n- `machines/readme.md` — URL patterns, modèles, templates existants\n- `doc/RBAC.md` — confirmation que la liste est accessible en Guest\n\n## Definition of done\n- [ ] La page `/machines/` s'affiche sans être connecté (Guest)\n- [ ] Toutes les machines sont listées\n- [ ] Filtre par catégorie fonctionnel\n- [ ] Tests `MachinesHomeViewTest` mis à jour\n"
}
```