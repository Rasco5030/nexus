---
id: socle
status: planned
depends_on: []
provides: [identite-api@1]
requires: []
claimed_by:
claimed_at:
---
# Module · Socle

_Mis à jour : 2026-12-06_

## Rôle
Comptes, authentification, profil émetteur et clients. Tous les autres modules s'appuient sur lui.

## Objectifs et périmètre
- **Inclus :** S1 à S4 du [cahier des charges](../../docs/produit/cahier-des-charges.md).
- **Exclu :** plusieurs utilisateurs par compte, connexion par un tiers, abonnement.

## Contrat (interfaces)
`identite-api@1` :
- `current_account()` : compte authentifié, depuis un cookie ou un jeton Bearer ; sinon erreur 401.
- `get_issuer_profile(account_id)` : profil, avec la liste des mentions obligatoires manquantes.
- `get_client(account_id, client_id)` : client du compte ; introuvable s'il appartient à un autre compte.
- Les clients archivés restent lisibles.

## Contraintes
Sécurité et RGPD : voir [vue d'ensemble](../../docs/architecture/vue-ensemble.md).

## Ressources
- Code prévu : `backend/app/modules/socle/`, `frontend/src/features/socle/`
- [Modèle de données](../../docs/architecture/modele-donnees.md)

## Critères de validation
- [ ] S1 à S4 conformes à leurs critères d'acceptation
- [ ] Test d'isolation entre comptes sur chaque ressource
- [ ] Authentification testée par cookie et par jeton Bearer

## État
Non commencé. Prévu en semaine 2.
