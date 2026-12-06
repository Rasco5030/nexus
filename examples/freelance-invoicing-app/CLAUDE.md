<!-- NEXUS:BEGIN v1 · section gérée par NEXUS : modifiable, mais garder ces deux marqueurs -->
## NEXUS · mémoire et organisation du projet

**Freelance Facturation** : Application web pour freelances : devis, factures et relances de paiement

Les fichiers de `.nexus/` sont la source de vérité du projet. La conversation ne l'est jamais : ce qui n'est pas écrit dans `.nexus/` sera perdu à la prochaine session.

@.nexus/STATE.md

### Où trouver quoi
- `.nexus/INDEX.md` : carte du projet (dossiers, documents, rôle de chacun)
- `.nexus/PROJECT.md` : vision, objectifs, périmètre, contraintes, conventions (mémoire permanente)
- `.nexus/STATE.md` : état opérationnel, chargé automatiquement ci-dessus
- `.nexus/DECISIONS.md` + `.nexus/decisions/` : registre des décisions
- `.nexus/ISSUES.md` : problèmes ouverts et solutions retenues
- `.nexus/modules/` : une fiche par module, s'il y en a
- `.nexus/journal/AAAA-MM.md` : historique ; à ne lire qu'en cas de besoin

### Règles permanentes
1. **Lecture.** L'état est déjà chargé. Lis `PROJECT.md` avant tout travail structurant. Ne lis le reste qu'au besoin : fiche du module concerné, décision citée.
2. **Mise à jour au fil de l'eau.** Dès qu'un fait durable apparaît, écris-le au bon endroit, sans attendre la fin de session :
   - tâche finie ou commencée, prochaine action → `STATE.md`
   - problème rencontré ou résolu → `ISSUES.md`
   - choix structurant → décision `D-XXXX`
   - nouvelle contrainte ou convention → `PROJECT.md`
   - nouveau dossier ou document → `INDEX.md`
   Mets à jour la date « Mis à jour » de chaque fichier modifié.
3. **Autonomie.** Tu peux, sans demander : mettre à jour l'avancement et la documentation, consigner les solutions validées, corriger des incohérences mineures, et créer les documents déjà prévus par l'architecture validée.
4. **Validation obligatoire.** Demande avant d'agir pour : un changement de direction, d'objectif ou de technologie structurante ; une modification importante de l'architecture ; l'abandon d'une fonctionnalité validée ; la modification d'une décision acceptée ; une dépense ; une suppression ou un remplacement de données importantes ; toute action irréversible.
   Pour demander : expose le problème, les options avec leurs avantages et inconvénients, et ta recommandation, puis attends. Note la demande sous « En attente de validation » dans `STATE.md`.
5. **Non destructif.** Ne supprime ni n'écrase aucun fichier sans accord. Vérifie les chemins. Préserve le travail non commité.
6. **Secrets.** N'écris jamais de mot de passe, de clé ou de jeton dans `.nexus/` ou dans la documentation. Indique seulement où ils se trouvent (par exemple `.env`, ignoré par git).
7. **Budget de contexte.** `STATE.md` reste sous 100 lignes. Archive ce qui est terminé dans `journal/`, en gardant les décisions et les leçons.
8. **Passation.** Avant de terminer une session, ou quand le contexte devient lourd : mets à jour `STATE.md` (sections « Prochaine action » et « Passation »), puis ajoute une entrée au journal du mois.
9. **Modules en parallèle.** Avant de travailler sur un module, vérifie qu'il n'est pas réservé (`claimed_by`), puis réserve-le. Libère-le à la fin.
10. **Outils.** Pour vérifier la cohérence : `python3 .nexus/bin/nexus.py check`. Pour une initialisation, un audit, une évolution d'architecture ou une reprise complexe : `/nexus`.

### Règles propres au projet
- Montants en centimes entiers, jamais de flottants.
- Une facture émise est immuable ; correction par avoir uniquement.
- Toute requête métier est filtrée par `account_id`, avec un test d'isolation.
- Aucune règle métier uniquement dans le frontend (futur client mobile).
- Aucun e-mail vers une adresse réelle hors production.
- Les règles légales de `docs/produit/regles-facturation.md` ne sont pas vérifiées tant que I-001 est ouvert.
<!-- NEXUS:END -->
