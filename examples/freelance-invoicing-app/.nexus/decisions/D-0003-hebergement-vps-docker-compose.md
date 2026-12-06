# D-0003 · Hébergement : un serveur virtuel en UE avec Docker Compose

- **Statut :** accepted
- **Date :** 2026-12-06
- **Validée par :** utilisateur (2026-12-06, approbation anticipée donnée dans la consigne de test)
- **Portée :** globale

## Contexte
Hébergement à petit prix demandé ; données personnelles et comptables.

## Options envisagées
1. **Serveur virtuel + Docker Compose + Caddy** : coût faible et prévisible ; exploitation et sauvegardes à la charge du développeur.
2. **Plateforme gérée avec base managée** : moins d'exploitation ; coût plus élevé qui grandit avec l'usage.
3. **Offres gratuites combinées** : coût nul ; mises en veille, limites et sauvegardes incertaines.

## Décision
Option 1. Le choix du fournisseur et tout achat restent à valider (D-0008).

## Conséquences
Sauvegardes hors serveur et restauration testée obligatoires avant la production.
