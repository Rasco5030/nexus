# Feuille de route du MVP

_Mis à jour : 2026-12-06 · Statut : validée (approbation anticipée, consigne de test)_

> Plan à 9 semaines (hypothèses H5 et H9). L'avancement courant est dans [STATE.md](../../.nexus/STATE.md). Les identifiants renvoient au [cahier des charges](../produit/cahier-des-charges.md).

| Sem. | Dates | Contenu | Vérifié quand |
|---|---|---|---|
| 1 | 7-13 déc. | Squelette, Docker Compose local, CI, essai PDF avec WeasyPrint, validation de D-0008 | Une page React appelle l'API, un PDF d'essai est généré |
| 2 | 14-20 déc. | Socle : S1, S2, S3 ; tests d'isolation | Un compte crée son profil et un client |
| 3 | 21-27 déc. (fêtes) | Devis : F1, F2 | Un devis complet en PDF |
| 4 | 28 déc.-3 janv. (fêtes) | Factures : F3, F4 ; test de concurrence | Numérotation continue prouvée par test |
| 5 | 4-10 janv. | F5, F6, F7, F8 ; premier déploiement en production sans utilisateurs | Facture reçue par e-mail depuis le serveur |
| 6 | 11-17 janv. | Relances : R1, R3, R4, worker | Scénario complet simulé avec une horloge de test |
| 7 | 18-24 janv. | R2, R5 ; F9 ; S4 | Parcours principal de bout en bout |
| 8 | 25-31 janv. | Bêta avec 3 à 5 freelances, restauration de sauvegarde, pages légales | Une vraie facture émise par une personne extérieure |
| 9 | 1-7 févr. | Corrections, éléments P2 s'il reste du temps | Critères de réussite remplis |

## En parallèle, hors code
- Semaines 1 à 3 : recruter les bêta-testeurs.
- Semaines 2 à 5 : faire vérifier les [règles de facturation](../produit/regles-facturation.md) (I-001).
- Avant la semaine 8 : conditions d'utilisation, politique de confidentialité, mentions légales.

## En cas de retard
Couper dans cet ordre : R6, F11, R7, F10, logo, puis R2 (modèles fixes non modifiables ; c'est un élément P1, donc à valider).
Ne jamais couper : numérotation, immuabilité, isolation des comptes, arrêt des relances au paiement, sauvegardes.

**Point de contrôle le 2027-01-10 :** si F4 à F8 ne sont pas terminés, proposer une réduction de périmètre.

Avec 10 à 15 h par semaine (H5 fausse), viser soit une date vers avril 2027, soit un MVP sans avoirs partiels, tableau de bord ni modèles modifiables.

## Après le MVP
1. Étude puis raccordement à une plateforme agréée et Factur-X (avant le 2027-09-01, date à confirmer).
2. Retours bêta, paiement en ligne, factures récurrentes.
3. Abonnement.
4. Application mobile.
