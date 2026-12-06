# Cahier des charges du MVP

_Mis à jour : 2026-12-06 · Statut : validé (approbation anticipée, consigne de test)_

> À lire avant de développer une fonctionnalité. Priorités : **P1** indispensable, **P2** coupable si le planning dérape.

## Utilisateur cible
Freelance en France, seul dans son entreprise, qui facture quelques clients par mois et oublie ou repousse les relances (hypothèses H1 à H4 dans [PROJECT.md](../../.nexus/PROJECT.md)).

## Parcours principal
Inscription → profil d'entreprise → client → devis → envoi → acceptation → facture → émission → envoi → échéance → relances → paiement enregistré.

## Fonctionnalités

### Compte et référentiel (module [socle](../../.nexus/modules/socle.md))
| ID | Prio | Fonctionnalité | Critère d'acceptation |
|---|---|---|---|
| S1 | P1 | Inscription, connexion, déconnexion, mot de passe oublié | Le lien de réinitialisation expire et ne sert qu'une fois |
| S2 | P1 | Profil émetteur (identité, SIREN/SIRET, adresse, régime de TVA, IBAN, logo P2) | L'émission d'une facture est refusée si une mention obligatoire manque |
| S3 | P1 | Clients : créer, modifier, rechercher, archiver | Un client déjà facturé ne peut pas être supprimé |
| S4 | P1 | Export et suppression des données du compte (RGPD) | L'export contient clients, documents et paiements ; la suppression respecte la conservation légale |

### Devis et factures (module [facturation](../../.nexus/modules/facturation.md))
| ID | Prio | Fonctionnalité | Critère d'acceptation |
|---|---|---|---|
| F1 | P1 | Devis avec lignes, TVA, remise globale, date de validité | Totaux identiques à l'écran, dans l'API et sur le PDF |
| F2 | P1 | États du devis : brouillon, envoyé, accepté, refusé, expiré | Acceptation enregistrée manuellement par le freelance |
| F3 | P1 | Conversion d'un devis accepté en facture | La facture reprend les lignes et garde le lien avec le devis |
| F4 | P1 | Émission avec numérotation continue | Aucun trou ni doublon sous accès concurrents ; facture émise non modifiable |
| F5 | P1 | Avoir total ou partiel | La facture d'origine reste intacte ; le reste dû est recalculé |
| F6 | P1 | PDF conforme | Contient les mentions de [règles de facturation](regles-facturation.md) |
| F7 | P1 | Envoi du document par e-mail | L'échec d'envoi est visible et rejouable |
| F8 | P1 | Paiements, totaux ou partiels, saisis à la main | Le statut passe à « partiellement payée » puis « payée » |
| F9 | P1 | Tableau de bord : en attente, en retard, encaissé sur le mois | Les montants correspondent à la liste filtrée |
| F10 | P2 | Export CSV pour le comptable | Ouvrable dans un tableur, encodage correct |
| F11 | P2 | Acompte sur devis | La facture de solde déduit l'acompte |

### Relances (module [relances](../../.nexus/modules/relances.md))
| ID | Prio | Fonctionnalité | Critère d'acceptation |
|---|---|---|---|
| R1 | P1 | Scénario par défaut : J-3, J+1, J+7, J+15, J+30 par rapport à l'échéance | Activé par défaut, désactivable |
| R2 | P1 | Modèles de messages modifiables avec variables | Aperçu avec les vraies données avant activation |
| R3 | P1 | Pause ou désactivation par facture et par client | Aucun envoi tant que la pause est active |
| R4 | P1 | Arrêt automatique au paiement ou à l'avoir total | Vérifié au moment de l'envoi, pas seulement à la planification |
| R5 | P1 | Historique des envois par facture | Date, destinataire, étape, résultat |
| R6 | P2 | Scénarios différents par client | Le scénario du client prime sur le scénario par défaut |
| R7 | P2 | Relance manuelle immédiate | Comptée dans l'historique |

## Exigences transverses
- Interface utilisable sur un écran de téléphone (en attendant l'application mobile).
- Toutes les fonctions accessibles par l'API ; aucune règle métier uniquement dans le navigateur.
- Isolation stricte entre comptes.
- Accessibilité de base : navigation au clavier, libellés des champs, contrastes.

## Hors périmètre
Voir « Périmètre » dans [PROJECT.md](../../.nexus/PROJECT.md).
