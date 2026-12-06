# Règles de facturation (France)

_Mis à jour : 2026-12-06 · Statut : **non vérifié**_

> ⚠️ Rédigé à partir des connaissances générales de l'assistant, **sans vérification sur une source officielle** (recherche web non autorisée lors de l'initialisation). À contrôler sur service-public.fr, impots.gouv.fr et Légifrance, puis à faire relire par un expert-comptable avant la bêta (voir I-001 dans [ISSUES.md](../../.nexus/ISSUES.md)).

## Mentions à prévoir sur une facture
- [ ] Numéro unique, séquence chronologique continue
- [ ] Date d'émission ; date de la prestation ou de la vente
- [ ] Émetteur : nom ou raison sociale, mention « EI » pour un entrepreneur individuel, adresse, SIREN/SIRET, forme et capital pour une société, RCS ou RNE selon le cas
- [ ] Client : nom, adresse de facturation, SIREN pour un professionnel, adresse de livraison si différente
- [ ] Numéros de TVA intracommunautaire quand ils s'appliquent
- [ ] Lignes : désignation, quantité, prix unitaire HT, remise, taux de TVA
- [ ] Totaux HT, TVA par taux, TTC
- [ ] En franchise en base : mention d'exonération (« TVA non applicable, art. 293 B du CGI » ; référence à revérifier, la codification de la TVA évolue)
- [ ] Nature de l'opération (biens, services, mixte) et option de TVA sur les débits le cas échéant
- [ ] Date d'échéance, conditions d'escompte, taux des pénalités de retard
- [ ] Entre professionnels : indemnité forfaitaire de 40 € pour frais de recouvrement
- [ ] Assurance professionnelle obligatoire selon l'activité

## Mentions à prévoir sur un devis
Date, durée de validité, identité des deux parties, détail chiffré, total HT et TTC, conditions de paiement, emplacement pour l'acceptation. Certaines activités ont des exigences propres.

## Règles appliquées par le logiciel
- Un brouillon n'a pas de numéro. Le numéro est attribué à l'émission, dans la même transaction.
- Une facture émise ne se modifie ni ne se supprime ; la correction passe par un avoir.
- Les informations de l'émetteur et du client sont **copiées** dans la facture à l'émission.
- Le PDF émis est conservé tel quel, avec son empreinte SHA-256.
- Conservation des pièces : 10 ans au titre comptable.
- Arrondi : au centime, demi supérieur ; TVA calculée sur le total de chaque taux.

## Facturation électronique
Calendrier connu de l'assistant, **à confirmer** :

| Date | Obligation |
|---|---|
| 2026-09-01 | Toutes les entreprises assujetties à la TVA doivent pouvoir **recevoir** des factures électroniques ; grandes entreprises et ETI doivent en émettre |
| 2027-09-01 | PME et micro-entreprises doivent **émettre** et transmettre les données (e-reporting) |

- Pour le B2B domestique, la transmission passe par une plateforme agréée ; un PDF envoyé par e-mail ne suffira plus à partir de l'obligation d'émission.
- Formats attendus : Factur-X, UBL ou CII.
- Position retenue (D-0005) : le MVP produit des PDF et stocke des données structurées ; le raccordement à une plateforme agréée est le premier grand chantier après le MVP.
- À étudier avant mars 2027 : quelles plateformes agréées offrent une API aux éditeurs de logiciels, à quel prix, avec quel délai de raccordement.

## Autres points à vérifier
- La réglementation anti-fraude à la TVA sur les logiciels d'encaissement concerne-t-elle ce produit ?
- RGPD : mentions d'information, registre des traitements, accord de sous-traitance avec l'hébergeur et le service d'e-mail, durées de conservation.
- Relances : ton et fréquence ; une mise en demeure formelle reste une démarche manuelle.
- Clients particuliers : règles différentes (pas d'indemnité de 40 €, médiation de la consommation).
