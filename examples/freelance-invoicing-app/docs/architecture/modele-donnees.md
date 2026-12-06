# Modèle de données

_Mis à jour : 2026-12-06 · Statut : proposition initiale, à affiner avec les migrations_

> À lire avant d'écrire une migration. Une fois le code créé, les migrations Alembic font foi pour le détail des colonnes ; ce document garde les règles.

## Règles générales
- Identifiants UUID. `created_at` et `updated_at` partout.
- `account_id` sur toute table métier.
- Montants en `BIGINT` (centimes) ; quantités en `NUMERIC(12,3)` ; taux de TVA en points de base (2000 = 20 %).

## Tables par module

### socle
| Table | Contenu principal |
|---|---|
| `accounts` | e-mail, mot de passe haché, état |
| `sessions` | jeton haché, expiration, type de client |
| `issuer_profiles` | identité légale, SIREN/SIRET, adresse, régime de TVA, IBAN, conditions par défaut |
| `clients` | type (pro ou particulier), nom, SIREN, numéro de TVA, adresses, e-mails, archivé le |

### facturation
| Table | Contenu principal |
|---|---|
| `documents` | type (devis, facture, avoir), état, numéro, client, dates, totaux, devis ou facture d'origine, copies figées de l'émetteur et du client, nature de l'opération |
| `document_lines` | ordre, désignation, quantité, unité, prix unitaire, remise, taux de TVA |
| `number_sequences` | compte, type, année, dernier numéro |
| `payments` | facture, montant, date, moyen |
| `document_files` | PDF émis, empreinte SHA-256 |

### relances
| Table | Contenu principal |
|---|---|
| `reminder_plans` | scénario, par défaut ou non |
| `reminder_steps` | décalage en jours, modèle d'objet et de corps |
| `reminder_settings` | pause ou scénario choisi, par client ou par facture |
| `reminder_jobs` | facture, étape, date prévue, état, tentatives |
| `email_log` | destinataire, objet, état, identifiant du fournisseur |

`email_log` sert aussi à l'envoi des documents : l'envoi d'e-mail est un service commun placé dans `core/`.

## États
- Devis : `draft → sent → accepted | declined | expired`
- Facture : `draft → issued → partially_paid → paid` ; `issued → cancelled` uniquement par avoir total
- « En retard » n'est pas stocké : échéance dépassée et reste dû positif.
- Tâche de relance : `scheduled → sending → sent | failed | skipped`

## Invariants à tester
1. `UNIQUE (account_id, type, number)`.
2. Numéro attribué sous verrou de ligne sur `number_sequences`, dans la transaction d'émission.
3. Après émission, aucune modification des lignes ni des totaux (contrôle applicatif et déclencheur en base).
4. `UNIQUE (invoice_id, step_id)` sur `reminder_jobs`.
5. Reste dû = total TTC − paiements − avoirs. Le surpaiement est refusé au MVP.
