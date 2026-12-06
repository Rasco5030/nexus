# D-0006 · Authentification par jetons opaques stockés en base

- **Statut :** accepted
- **Date :** 2026-12-06
- **Validée par :** utilisateur (2026-12-06, approbation anticipée donnée dans la consigne de test)
- **Portée :** module : socle

## Contexte
Le web et le futur mobile doivent partager la même authentification.

## Options envisagées
1. **Jetons opaques en base (cookie sur le web, Bearer sur mobile)** : révocation immédiate, simple ; une lecture en base par requête.
2. **JWT avec rafraîchissement** : sans état ; révocation et rotation plus complexes.
3. **Service d'authentification externe** : moins de code ; dépendance et coût possible.

## Décision
Option 1.

## Conséquences
Prévoir expiration, révocation et protection CSRF.
