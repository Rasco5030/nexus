---
id: facturation
status: planned
depends_on: [socle]
provides: [factures-api@1]
requires: [identite-api@1]
claimed_by:
claimed_at:
---
# Module · Facturation

_Mis à jour : 2026-12-06_

## Rôle
Cœur du produit : devis, factures, avoirs, paiements, PDF et tableau de bord.

## Objectifs et périmètre
- **Inclus :** F1 à F11 du [cahier des charges](../../docs/produit/cahier-des-charges.md).
- **Exclu :** paiement en ligne, factures récurrentes, comptabilité, transmission à une plateforme agréée.

## Contrat (interfaces)
`factures-api@1` :
- `get_invoice(account_id, invoice_id)` : numéro, client, état, date d'échéance, total, reste dû (centimes).
- `list_open_invoices()` : factures émises avec reste dû positif, tous comptes ; réservé au worker.
- `get_invoice_pdf(account_id, invoice_id)` : PDF figé à l'émission.
- Événements internes : `invoice_issued`, `payment_recorded`, `invoice_paid`, `credit_note_issued`.
- Garantie : une facture émise ne change plus ; seuls l'état et le reste dû évoluent.

## Contraintes
[Règles de facturation](../../docs/produit/regles-facturation.md) (non vérifiées, I-001). Données structurées compatibles avec un futur Factur-X (D-0005).

## Ressources
- Code prévu : `backend/app/modules/facturation/`, `frontend/src/features/facturation/`
- [Modèle de données](../../docs/architecture/modele-donnees.md)

## Critères de validation
- [ ] Numérotation continue sous émissions concurrentes
- [ ] Facture émise immuable, vérifié en base
- [ ] Jeu de cas de calcul : plusieurs taux, remises, arrondis, franchise en base
- [ ] PDF relu par un expert-comptable

## État
Non commencé. Prévu en semaines 3 à 5.
