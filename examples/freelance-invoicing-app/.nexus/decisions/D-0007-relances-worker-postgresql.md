# D-0007 · Relances : worker dédié et file dans PostgreSQL

- **Statut :** accepted
- **Date :** 2026-12-06
- **Validée par :** utilisateur (2026-12-06, approbation anticipée donnée dans la consigne de test)
- **Portée :** module : relances

## Contexte
Les relances doivent partir à date, sans doublon, sur un petit serveur.

## Options envisagées
1. **Worker Python + table de file (verrou `SKIP LOCKED`)** : aucune brique en plus, état visible en base ; reprises à écrire.
2. **Celery + Redis** : outillage mûr ; deux briques à exploiter.
3. **Cron seul** : très simple ; suivi des échecs fragile.

## Décision
Option 1.

## Conséquences
Contrainte d'unicité par facture et par étape ; surveillance du worker.
