# Architecture · vue d'ensemble

_Mis à jour : 2026-12-06 · Statut : validé (approbation anticipée, consigne de test)_

> À lire avant tout travail technique. Décisions : D-0001, D-0002, D-0003, D-0006, D-0007 dans [DECISIONS.md](../../.nexus/DECISIONS.md).

## Composants

```
Navigateur (React)          Application mobile (plus tard)
        │  cookie                    │  jeton Bearer
        └──────────┬─────────────────┘
             Caddy (HTTPS, fichiers statiques)
                   │ /api/v1
             API FastAPI ──── PostgreSQL ──── Worker (relances, e-mails)
                                                   │
                                          Service d'e-mail transactionnel
```

Un monolithe modulaire : un seul code backend, deux processus (API et worker), une seule base.

## Choix techniques
| Besoin | Choix | Remarque |
|---|---|---|
| Frontend | React, TypeScript, Vite | Application monopage, pas de rendu serveur |
| Données côté client | TanStack Query, React Router | |
| Client d'API | Types générés depuis OpenAPI | Réutilisables par le mobile |
| Backend | FastAPI, Pydantic v2 | |
| Accès aux données | SQLAlchemy 2, Alembic | Toute évolution de schéma passe par une migration |
| Base | PostgreSQL | |
| PDF | WeasyPrint (HTML vers PDF) | À valider en semaine 1 : rendu et compatibilité PDF/A-3 pour Factur-X |
| Tâches planifiées | Worker Python et table de file dans PostgreSQL | Ni Redis ni Celery au MVP |
| Tests | pytest sur un vrai PostgreSQL ; Vitest ; quelques parcours Playwright | |
| Qualité | ruff, mypy, ESLint, Prettier | |
| CI | GitHub Actions | Si le dépôt est hébergé sur GitHub |

Les versions sont fixées à la création du code, avec fichiers de verrouillage.

## Organisation prévue du code
Ces dossiers seront créés en semaine 1, avec du vrai contenu.

```
backend/
  app/
    core/            configuration, base, sécurité
    modules/
      socle/         comptes, profil émetteur, clients
      facturation/   devis, factures, avoirs, paiements, PDF
      relances/      scénarios, planification, envois
    worker.py
  migrations/
  tests/
frontend/
  src/
    api/             client généré
    features/        socle/, facturation/, relances/
    shared/          composants communs
deploy/              compose.yaml, Caddyfile, scripts de sauvegarde
```

Chaque module backend expose un `service.py` : les autres modules passent par lui, jamais directement par ses tables.

## Conventions d'API
- Préfixe `/api/v1`, ressources au pluriel, JSON.
- Montants : entiers en centimes. Dates : ISO 8601.
- Erreurs : format unique `{ "code", "message", "details" }`, `code` stable.
- Pagination par curseur sur les listes.
- Actions métier explicites : `POST /invoices/{id}/issue`, et non une modification de champ `status`.
- Création et émission idempotentes (en-tête `Idempotency-Key`), utile pour le mobile.
- Un changement incompatible passe par `/api/v2` dès qu'un client mobile existe.

Les contrats entre modules sont décrits dans les [fiches de modules](../../.nexus/modules/).

## Sécurité
- Mots de passe hachés avec Argon2id.
- Sessions : jetons opaques stockés hachés, cookie `HttpOnly`, `Secure`, `SameSite=Lax` pour le web ; protection CSRF.
- Chaque requête est filtrée par `account_id` ; un test d'isolation par ressource.
- Limitation de débit sur la connexion et les envois.
- Contenu saisi par l'utilisateur échappé dans les PDF et les e-mails ; WeasyPrint ne charge aucune ressource externe.
- Les journaux ne contiennent ni mot de passe, ni jeton, ni IBAN.

## Préparer le mobile sans le construire
Règles métier côté serveur, API documentée, authentification utilisable hors navigateur. Le choix de la technologie mobile (React Native ou autre) sera une décision à part.
