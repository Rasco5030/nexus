# Registre des décisions · Freelance Facturation

_Mis à jour : 2026-12-06_

> Une ligne par décision. Le détail (contexte, options, conséquences) est dans `decisions/D-XXXX-titre.md` (modèle : [decisions/_TEMPLATE.md](decisions/_TEMPLATE.md)).
> Statuts : `proposed` (en attente de l'utilisateur) · `accepted` · `superseded` (remplacée par D-YYYY) · `rejected` · `deprecated`.
> Une décision acceptée ne se modifie jamais : on en crée une nouvelle qui la remplace, après validation.

| ID | Date | Décision | Statut | Portée |
|---|---|---|---|---|
| [D-0001](decisions/D-0001-stack-react-fastapi-postgresql.md) | 2026-12-06 | Stack React, FastAPI, PostgreSQL | accepted | globale |
| [D-0002](decisions/D-0002-monolithe-modulaire-api-first.md) | 2026-12-06 | Monorepo, monolithe modulaire, API d'abord | accepted | globale |
| [D-0003](decisions/D-0003-hebergement-vps-docker-compose.md) | 2026-12-06 | Hébergement : un serveur virtuel en UE avec Docker Compose | accepted | globale |
| [D-0004](decisions/D-0004-marche-france-euros.md) | 2026-12-06 | Marché initial : France, français, euros | accepted | globale |
| [D-0005](decisions/D-0005-facturation-electronique-apres-mvp.md) | 2026-12-06 | Facturation électronique : préparée au MVP, raccordée ensuite | accepted | module : facturation |
| [D-0006](decisions/D-0006-sessions-jetons-opaques.md) | 2026-12-06 | Authentification par jetons opaques stockés en base | accepted | module : socle |
| [D-0007](decisions/D-0007-relances-worker-postgresql.md) | 2026-12-06 | Relances : worker dédié et file dans PostgreSQL | accepted | module : relances |
| [D-0008](decisions/D-0008-fournisseurs-et-depenses.md) | 2026-12-06 | Fournisseurs payants : serveur, e-mail, sauvegardes, domaine | proposed | globale |
