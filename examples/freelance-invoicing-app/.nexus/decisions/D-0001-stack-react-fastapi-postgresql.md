# D-0001 · Stack React, FastAPI, PostgreSQL

- **Statut :** accepted
- **Date :** 2026-12-06
- **Validée par :** utilisateur (2026-12-06, approbation anticipée donnée dans la consigne de test)
- **Portée :** globale

## Contexte
La stack a été demandée par l'utilisateur. Il faut fixer le socle avant d'écrire du code.

## Options envisagées
1. **React (TypeScript, Vite) + FastAPI + PostgreSQL** : stack demandée, API documentée automatiquement ; deux langages à maintenir.
2. **Next.js seul** : un seul langage ; contraire à la demande.
3. **Django avec gabarits** : très rapide à produire ; API mobile à ajouter ensuite.

## Décision
Option 1. TypeScript et Vite sont des précisions ajoutées à la demande.

## Conséquences
Types du frontend générés depuis le schéma OpenAPI. SQLAlchemy et Alembic côté backend.
