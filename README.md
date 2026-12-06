# NEXUS · Project Intelligence System

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](scripts/nexus.py)
[![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-d97757.svg)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version](https://img.shields.io/github/v/tag/Rasco5030/nexus?label=version)](CHANGELOG.md)

**A Claude Code skill that designs, organizes and remembers your projects across sessions.**

NEXUS turns Claude Code into a project director for any kind of project: a video game, a SaaS app, a website, a business launch, a research study, a creative work, an automation system. It works out the organization the project actually needs, creates it, and keeps a **persistent, file-based memory**. You can close a conversation, open a new one weeks later, and pick up exactly where you left off without re-explaining anything.

> Organization, persistent memory, intelligent autonomy, human control over important decisions.

### Quick start

```bash
git clone https://github.com/Rasco5030/nexus.git ~/.claude/skills/nexus
cd your-project && claude
> /nexus A booking app for a small yoga studio: classes, waitlist, Stripe payments.
```

NEXUS asks a few questions, proposes an architecture, and creates it once you approve. From then on, every new session starts already knowing where the project stands. Guide en français : [docs/fr/DEMARRAGE.md](docs/fr/DEMARRAGE.md).

## Who is it for

Anyone who runs long projects with Claude Code and is tired of:
- re-explaining the project at the start of every conversation;
- losing decisions and context to compaction or a closed tab;
- folder structures that are either chaotic or rigid boilerplate;
- an assistant that either asks permission for everything or quietly changes strategic choices.

## How it works

```
 one-time install            once per project                   every session afterwards
┌────────────────┐   /nexus init   ┌───────────────────────┐   automatic   ┌──────────────────────┐
│ ~/.claude/     │ ──────────────▶ │ CLAUDE.md (NEXUS block)│ ────────────▶ │ state already loaded │
│  skills/nexus  │  understand →   │ .nexus/  (memory)      │  CLAUDE.md +  │ rules already known  │
└────────────────┘  analyze →      │ .claude/settings.json  │  hooks        │ Claude keeps the     │
                    design →       │   (hooks)              │               │ memory up to date    │
                    approve →      │ your domain folders    │               └──────────────────────┘
                    create         └───────────────────────┘
```

1. **Install** the skill once (below).
2. **Initialize** a project with `/nexus` and describe it in your own words. NEXUS asks only the questions that change the structure, analyzes domains, modules, dependencies and risks, and proposes an architecture. **You approve it**, then it creates it.
3. **Work normally.** The project's own `CLAUDE.md` carries the NEXUS rules and imports the live state, so every new session starts informed, **without invoking the skill**. Claude updates the memory as work happens.
4. Use `/nexus` again only for heavier operations: audit, architecture changes, a session handoff, adopting an existing project.

### See it in action

This is what Claude receives automatically at the start of a new session in [`examples/freelance-invoicing-app`](examples/freelance-invoicing-app), a project NEXUS set up from a five-line brief (in French) during the end-to-end tests. Nobody had to re-explain anything:

```text
[NEXUS] Freelance Facturation · phase: cadrage terminé, développement non commencé · STATE.md updated: 2026-12-06 (today)
Awaiting user approval (1): do not act on these until the user decides.
  - D-0008 : quels fournisseurs payants (serveur, e-mail, sauvegardes, domaine) et quand ? Demandé le 2026-12-06.
Git: branch master, 9 uncommitted file(s) outside .nexus, no commits yet
```

Browse that example to see the full memory NEXUS writes: [`STATE.md`](examples/freelance-invoicing-app/.nexus/STATE.md), the [decision register](examples/freelance-invoicing-app/.nexus/DECISIONS.md) and its [decision sheets](examples/freelance-invoicing-app/.nexus/decisions), and the [module contracts](examples/freelance-invoicing-app/.nexus/modules).

### What NEXUS creates in a project

```
your-project/
├── CLAUDE.md                 # your rules + a compact NEXUS block that imports .nexus/STATE.md
├── .claude/settings.json     # SessionStart + PreCompact hooks (merged with yours)
├── .nexus/
│   ├── INDEX.md              # map of the project: every folder and doc, with its purpose
│   ├── PROJECT.md            # permanent memory: vision, goals, scope, constraints, conventions
│   ├── STATE.md              # operational state: next action, in progress, blockers, approvals, handoff
│   ├── DECISIONS.md          # decision register (one row per decision)
│   ├── decisions/D-0001-*.md # one sheet per decision: context, options, decision, consequences
│   ├── ISSUES.md             # open problems, then solved ones with solution and lesson
│   ├── modules/<id>.md       # only if the project needs modules: contract, dependencies, claims
│   ├── journal/YYYY-MM.md    # session history and archives, read on demand
│   └── bin/nexus.py          # local copy of the checker and hooks (works without the skill)
└── …your domain folders, designed for this project (no fixed template)
```

### Memory layers

| Layer | Where | Loaded |
|---|---|---|
| Permanent (vision, constraints, decisions, contracts) | `PROJECT.md`, `decisions/`, `modules/` | on demand |
| Operational (state, next action, blockers, approvals) | `STATE.md` (≤ 100 lines) | **every session**, via the CLAUDE.md `@import` |
| History (journal, solved issues, superseded decisions) | `journal/`, `ISSUES.md` | on demand |
| Transmission | STATE "Next action" + "Handoff", hooks pulse | every session |

### Automatic mechanisms (all native Claude Code features)

| Mechanism | Effect |
|---|---|
| `CLAUDE.md` block + `@.nexus/STATE.md` import | Rules and current state in context from the first message; re-read from disk after compaction |
| `SessionStart` hook | Short dynamic pulse: STATE age, git status, approvals pending, module claims, staleness warning; re-orientation note after compaction |
| `PreCompact` hook | Tells the compaction summary what to preserve and to list what is **not yet saved** to `.nexus/` |
| `Stop` hook (opt-in) | If files changed after the last STATE update, asks Claude once to update the memory before ending the turn |
| `nexus.py check` | Lint: register vs files, module dependencies, interface version mismatches, cycles, broken links, possible secrets, stale state |

### Governance

Claude works autonomously on progress tracking, documentation, validated solutions and minor fixes. It **must ask** before a change of direction or core technology, a major architecture change, dropping a validated feature, changing an accepted decision, spending money, deleting important data, or any irreversible action. A request always comes with the problem, the options, their pros and cons, and a recommendation. It is recorded as a `proposed` decision and under "Awaiting approval" until you answer.

## Installation

Requirements: Claude Code, `python3` (3.9+), `git` (recommended).

```bash
git clone https://github.com/Rasco5030/nexus.git ~/.claude/skills/nexus
```

Or, from a clone somewhere else: `./install.sh` (creates a symlink at `~/.claude/skills/nexus`).
Check it: in Claude Code, type `/nexus`. It should answer that no NEXUS project was found and offer to start one.
The CLI works on its own too: `python3 ~/.claude/skills/nexus/scripts/nexus.py --version` prints `nexus 1.0.0`.

**Update:** `git -C ~/.claude/skills/nexus pull`. Projects keep their own copy of the CLI in `.nexus/bin/`; to refresh it, run `python3 ~/.claude/skills/nexus/scripts/nexus.py init --name "<project name>"` again in the project. Init is non-destructive: existing memory files are kept.

**Uninstall:** `rm -rf ~/.claude/skills/nexus` (or remove the symlink). Initialized projects keep working: their memory, CLAUDE.md block and hooks do not depend on the skill.

## Usage

| You say | NEXUS does |
|---|---|
| `/nexus` + a description of your project | Init: understand → analyze → propose → (your approval) → create |
| `/nexus` in an existing project | Adopt: audit first, integrate without moving or deleting anything without approval |
| `/nexus status` | Where are we, what's next, what's waiting for you |
| `/nexus audit` | Consistency audit (memory vs reality, modules vs each other, decisions vs code) |
| `/nexus handoff` | Saves everything needed for the next session |
| `/nexus evolve …` | Impact analysis + proposal for an architecture or strategy change |
| *(nothing)* | Day-to-day work: the project's CLAUDE.md keeps the memory alive |

Plain language works too: "where are we on this project?", "prepare the handoff", "check that the modules are consistent".

**First time in a project:** Claude Code runs project hooks only after you accept the folder's trust prompt. Without hooks, the CLAUDE.md import still loads the state; you lose only the dynamic pulse and the compaction instructions.

## Repository layout

| Path | Role |
|---|---|
| `SKILL.md` | Entry point: mode routing, invariants (kept short; loaded when the skill is invoked) |
| `references/` | Detailed procedures, loaded only when a mode needs them (progressive disclosure) |
| `templates/en`, `templates/fr` | Skeletons of the core memory files and of the CLAUDE.md block |
| `scripts/nexus.py` | Deterministic CLI: `init`, `status`, `check`, `hook` (stdlib only) |
| `tests/test_nexus.py` | Unit and integration tests of the CLI |
| `tests/e2e/run_e2e.py` | End-to-end scenarios driving the real `claude -p` (uses model credits) |
| `docs/` | Architecture notes, test report, French quick-start guide |
| `examples/` | A real project initialized by NEXUS during the end-to-end tests |

## Testing

```bash
python3 -m unittest discover -s tests -v          # fast, offline
python3 tests/e2e/run_e2e.py /tmp/nexus-e2e        # real Claude Code sessions, costs usage
```

See [docs/TESTING.md](docs/TESTING.md) for the scenarios and the latest results.

## Limits

- Hooks inform and nudge; they cannot write the memory themselves. Keeping it current relies on Claude following the CLAUDE.md rules (tested end to end, but not guaranteed on every turn). The optional `Stop` hook and `check` catch drift.
- Closing a session in the middle of work without a handoff loses whatever was not yet written; the next session's pulse flags a stale STATE.
- Semantic contradictions between modules are found by Claude during an audit, not by the static checker (which covers structural ones).
- Parallel sessions coordinate through module claims and re-reading shared files before writing. There is no real locking.

## License

[MIT](LICENSE)

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
