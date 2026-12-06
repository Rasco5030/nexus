---
id: relances
status: planned
depends_on: [socle, facturation]
provides: []
requires: [identite-api@1, factures-api@1]
claimed_by:
claimed_at:
---
# Module · Relances

_Mis à jour : 2026-12-06_

## Rôle
Planifie et envoie les rappels de paiement. C'est la différence principale avec un simple générateur de factures.

## Objectifs et périmètre
- **Inclus :** R1 à R7 du [cahier des charges](../../docs/produit/cahier-des-charges.md).
- **Exclu :** SMS, courrier recommandé, recouvrement, mise en demeure automatique.

## Contrat (interfaces)
N'expose rien aux autres modules. Consomme `identite-api@1` et `factures-api@1`, sans lire directement leurs tables.

## Contraintes
- L'état et le reste dû sont relus juste avant chaque envoi.
- Une étape n'est envoyée qu'une fois par facture ; en cas de doute après une panne, ne pas renvoyer et signaler.
- Après une interruption du worker, ne pas envoyer en rafale les étapes manquées : au plus une relance par facture et par jour.
- Envois en jours ouvrés, en journée (Europe/Paris).

## Ressources
- Code prévu : `backend/app/modules/relances/`, `backend/app/worker.py`, `frontend/src/features/relances/`
- [Modèle de données](../../docs/architecture/modele-donnees.md)

## Critères de validation
- [ ] Scénario complet testé avec une horloge simulée
- [ ] Aucun envoi après paiement, avoir total ou pause
- [ ] Pas de doublon avec deux workers lancés en même temps
- [ ] Reprise après panne testée

## État
Non commencé. Prévu en semaines 6 et 7.
