# NEXUS : guide de démarrage

## 1. Installation (une seule fois)
NEXUS est installé dans `~/.claude/skills/nexus/`. Il est disponible dans tous tes projets Claude Code.
Pour vérifier : tape `/nexus` dans n'importe quelle session.

## 2. Démarrer un projet (une fois par projet)
1. Ouvre Claude Code dans un dossier vide, créé pour le projet.
2. Tape `/nexus`, puis décris ton projet avec tes mots, comme à un associé. Exemple :
   `/nexus Je veux créer un jeu de plateforme 2D en pixel art, seul, sur PC, avec Godot. Démo jouable dans 3 mois.`
3. NEXUS te pose quelques questions, seulement celles qui changent l'organisation, avec des réponses proposées par défaut.
4. Il te présente :
   - sa compréhension du projet ;
   - les domaines, les modules et les risques ;
   - l'arborescence proposée ;
   - la feuille de route ;
   - les décisions structurantes.
   **Tu valides ou tu corriges.**
5. Il crée les dossiers et les documents, enregistre les décisions et lance une vérification.
6. À la première session suivante, Claude Code te demande si tu fais confiance au dossier. Accepte : c'est ce qui active les hooks.

## 3. Travailler au quotidien
Tu n'as rien à faire de spécial. Ouvre une session et travaille.
- Le `CLAUDE.md` du projet charge automatiquement les règles et l'état du projet.
- Claude met à jour la mémoire (`.nexus/`) au fil du travail.
- Pour savoir où en est le projet : « on en est où ? » ou `/nexus status`.
- Avant de fermer une longue session : « prépare la passation » ou `/nexus handoff`.

## 4. Les décisions importantes restent les tiennes
Changer de technologie, abandonner une fonctionnalité, modifier l'architecture, dépenser de l'argent, supprimer des données : Claude t'expose d'abord le problème, les options, leurs avantages et inconvénients, et sa recommandation. Puis il attend ta réponse. Ces demandes apparaissent dans `STATE.md`, sous « En attente de validation ».

## 5. Projet existant
Ouvre Claude Code dans le dossier du projet et tape `/nexus`. NEXUS commence par auditer l'existant. Il ne déplace, ne renomme et ne supprime rien sans ton accord. Il référence ta documentation existante plutôt que de la recopier.

## 6. Commandes utiles
| Commande | Effet |
|---|---|
| `/nexus status` | État, prochaine action, validations en attente |
| `/nexus audit` | Cohérence entre la mémoire, les modules, les décisions et la réalité |
| `/nexus handoff` | Passation complète pour la prochaine session |
| `/nexus evolve …` | Proposition argumentée de changement d'architecture ou de stratégie |
| `python3 .nexus/bin/nexus.py check` | Vérification structurelle, sans IA et instantanée |

## 7. Ce qui n'est pas automatique
- Les hooks ne s'activent qu'après l'acceptation de la confiance du dossier.
- Si tu fermes une session au milieu d'un travail sans passation, ce qui n'était pas encore écrit est perdu. La session suivante te signalera un `STATE.md` en retard.
- Le hook `Stop` (rappel de fin de tour) est optionnel. Pour l'activer : `python3 ~/.claude/skills/nexus/scripts/nexus.py init --root . --name "Nom" --stop-check`.
