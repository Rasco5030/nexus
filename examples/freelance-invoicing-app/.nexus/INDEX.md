# Index · Freelance Facturation

_Mis à jour : 2026-12-06_

> Carte du projet : chaque dossier et chaque document de référence, avec son rôle. À tenir à jour quand on crée, déplace ou supprime un élément.

## Mémoire du projet (`.nexus/`)
| Document | Rôle |
|---|---|
| [PROJECT.md](PROJECT.md) | Vision, périmètre, hypothèses, contraintes, conventions, risques |
| [STATE.md](STATE.md) | État opérationnel, prochaine action, passation (chargé à chaque session) |
| [DECISIONS.md](DECISIONS.md) | Registre des décisions, avec une fiche par décision dans `decisions/` |
| [ISSUES.md](ISSUES.md) | Problèmes ouverts et solutions retenues |
| `modules/` | Une fiche par module : objectifs, contrats, dépendances, état |
| `journal/` | Historique mensuel des sessions et archives |
| `bin/nexus.py` | Outil de vérification et hooks (ne pas modifier à la main) |

## Arborescence du projet
| Chemin | Rôle | Quand le lire |
|---|---|---|
| [README.md](../README.md) | Porte d'entrée du dépôt | En arrivant |
| `.env.example` | Noms des variables d'environnement, sans secrets | Installation, déploiement |
| `.gitignore` | Exclut secrets, dépendances et builds | |
| `.claude/` | Réglages : hooks NEXUS | Automatique |
| [docs/produit/cahier-des-charges.md](../docs/produit/cahier-des-charges.md) | Fonctionnalités et critères d'acceptation | Avant de développer une fonctionnalité |
| [docs/produit/regles-facturation.md](../docs/produit/regles-facturation.md) | Règles légales (non vérifiées) | Facturation, PDF, relances |
| [docs/architecture/vue-ensemble.md](../docs/architecture/vue-ensemble.md) | Composants, outils, organisation du code, API, sécurité | Avant tout travail technique |
| [docs/architecture/modele-donnees.md](../docs/architecture/modele-donnees.md) | Tables, états, invariants | Avant une migration |
| [docs/exploitation/hebergement.md](../docs/exploitation/hebergement.md) | Hébergement, coûts, sauvegardes, déploiement | Déploiement, incident |
| [docs/plan/feuille-de-route.md](../docs/plan/feuille-de-route.md) | Planning hebdomadaire et coupes | Début de semaine |

## Prévu, pas encore créé
| Chemin | Rôle | Quand |
|---|---|---|
| `backend/` | API FastAPI, worker, migrations, tests | Semaine 1 |
| `frontend/` | Application React | Semaine 1 |
| `deploy/` | Compose, Caddy, sauvegardes | Semaine 1 |
| Pages légales | Conditions, confidentialité, mentions | Avant la semaine 8 |
| Application mobile | Client de la même API | Après le MVP |

## Modules
| Module | Statut | Dépend de |
|---|---|---|
| [socle](modules/socle.md) | planned | aucun |
| [facturation](modules/facturation.md) | planned | socle |
| [relances](modules/relances.md) | planned | socle, facturation |
