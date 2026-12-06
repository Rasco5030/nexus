# D-0002 · Monorepo, monolithe modulaire, API d'abord

- **Statut :** accepted
- **Date :** 2026-12-06
- **Validée par :** utilisateur (2026-12-06, approbation anticipée donnée dans la consigne de test)
- **Portée :** globale

## Contexte
Un seul développeur, 2 mois, et une version mobile plus tard.

## Options envisagées
1. **Monolithe modulaire, un dépôt, API versionnée** : simple à exploiter ; demande de la discipline entre modules.
2. **Services séparés** : isolation ; coût d'exploitation disproportionné.
3. **Monolithe sans frontières** : plus rapide au début ; difficile à faire évoluer.

## Décision
Option 1, avec trois modules : socle, facturation, relances.

## Conséquences
Aucune règle métier uniquement dans le navigateur. Les modules communiquent par leurs services.
