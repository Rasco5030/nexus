# Projet · Freelance Facturation

_Mis à jour : 2026-12-06 · Statut : validé (approbation anticipée, consigne de test)_

> Mémoire permanente : ce qui reste vrai d'une session à l'autre. Pour l'état courant, voir [STATE.md](STATE.md). Pour les choix et leurs raisons, voir [DECISIONS.md](DECISIONS.md).

## Vision
Une application web qui permet à un freelance de créer ses devis, d'émettre des factures conformes et de relancer les impayés sans y penser. Elle vise la simplicité plutôt que l'exhaustivité d'un logiciel comptable. Une version mobile viendra plus tard et réutilisera la même API.

## Objectifs
- **Court terme (MVP, au plus tard le 2027-02-07) :** devis → facture → PDF → envoi → relances automatiques, utilisable en production par quelques freelances bêta.
- **Moyen terme (avant le 2027-09-01) :** facturation électronique via une plateforme agréée (voir [règles de facturation](../docs/produit/regles-facturation.md)).
- **Long terme :** application mobile, ouverture commerciale (abonnement).

## Livrables et fonctionnalités attendus
Détail et critères d'acceptation : [cahier des charges](../docs/produit/cahier-des-charges.md).

## Périmètre
- **Inclus au MVP :** compte, profil émetteur, clients, devis, factures, avoirs, suivi manuel des paiements, PDF, envoi par e-mail, relances automatiques, tableau de bord simple.
- **Exclu du MVP :** application mobile, paiement en ligne, connexion bancaire, comptabilité et déclarations, multi-utilisateurs par compte, multi-devises, multi-langues, factures récurrentes, transmission à une plateforme agréée, abonnement payant.

## Hypothèses
Posées sans réponse de l'utilisateur (test automatisé). À confirmer ; chacune peut changer le plan.

| ID | Hypothèse | Si elle est fausse |
|---|---|---|
| H1 | Marché visé : freelances établis en France, interface en français, euros | Règles légales, TVA et i18n à revoir (D-0004) |
| H2 | Prestations de services surtout ; clients majoritairement professionnels (B2B) | Mentions B2C, gestion de biens et de stock |
| H3 | Régimes couverts : franchise en base de TVA et TVA réelle à taux français | Autoliquidation et export à ajouter |
| H4 | Un compte = un freelance = une entreprise | Modèle de droits à concevoir |
| H5 | Développeur disponible à temps quasi plein, environ 30 h par semaine | À 10-15 h par semaine, réduire le MVP (voir feuille de route) |
| H6 | Le développeur connaît React et Python | Ajouter 2 à 3 semaines |
| H7 | Budget d'exploitation cible : moins de 20 € par mois au lancement | Autre hébergement possible (D-0003) |
| H8 | Produit destiné à d'autres freelances, pas seulement à son auteur | Sécurité, RGPD et conformité pourraient être allégés |
| H9 | « 2 mois » = du 2026-12-07 au 2027-02-07 (9 semaines, fêtes comprises) | Replanifier |

## Contraintes
- **Budget :** hébergement à petit prix (cible H7). Toute dépense demande une validation.
- **Délais :** MVP en 2 mois.
- **Technique :** React, FastAPI, PostgreSQL (D-0001). API utilisable par un futur client mobile (D-0002).
- **Ressources :** un seul développeur.
- **Légal :** règles françaises de facturation et RGPD.

## Technologies et outils
Voir [vue d'ensemble](../docs/architecture/vue-ensemble.md).

## Conventions
- Documents du projet en français. Code (identifiants, commentaires) en anglais.
- Montants en centimes entiers, jamais en flottants.
- Dates et heures stockées en UTC ; dates légales (émission, échéance) en type `date`, fuseau Europe/Paris.
- Git : branche `main` toujours déployable, branches courtes `feat/…` et `fix/…`, messages au format Conventional Commits.
- Secrets dans `.env` (ignoré par git) ; `.env.example` ne contient que des noms de variables et des valeurs factices.

## Critères de réussite
- Un nouvel inscrit émet sa première facture PDF en moins de 10 minutes.
- Aucun trou ni doublon dans la numérotation, y compris en cas d'accès concurrents (testé).
- Aucune relance envoyée pour une facture payée, annulée ou mise en pause ; aucune relance envoyée deux fois.
- Aucun accès possible aux données d'un autre compte (testé).
- Restauration d'une sauvegarde réussie au moins une fois avant la mise en production.
- 3 à 5 freelances bêta ont émis une facture réelle.

## Risques principaux
| Risque | Probabilité | Impact | Parade |
|---|---|---|---|
| Facturation électronique : émission obligatoire pour les petites entreprises au 2027-09-01 (à vérifier) | Haute | Haut | Modèle de données compatible dès le départ, chantier planifié après le MVP (D-0005) |
| Non-conformité des factures | Moyenne | Haut | [Règles de facturation](../docs/produit/regles-facturation.md), relecture par un expert-comptable avant la bêta |
| Périmètre trop large pour 9 semaines seul | Haute | Haut | Liste de coupes décidée à l'avance dans la [feuille de route](../docs/plan/feuille-de-route.md) |
| E-mails de relance classés en spam | Moyenne | Haut | Service transactionnel, SPF/DKIM/DMARC dès la semaine 1 |
| Relance envoyée à tort | Moyenne | Haut | Vérification de l'état au moment de l'envoi, contrainte d'unicité, aperçu et pause |
| Perte de données sur un serveur unique | Faible | Très haut | Sauvegardes quotidiennes hors serveur, restauration testée |
| Le développeur est aussi l'exploitant | Moyenne | Moyen | Déploiement en une commande, surveillance minimale |

## Glossaire
- **Devis :** offre chiffrée, acceptée ou refusée par le client.
- **Émettre :** attribuer le numéro définitif à une facture ; elle devient immuable.
- **Avoir :** document qui annule ou réduit une facture émise.
- **Relance :** message de rappel lié à une facture impayée.
- **PA :** plateforme agréée de facturation électronique (anciennement PDP).
- **Factur-X :** format hybride, PDF lisible avec données XML intégrées.
