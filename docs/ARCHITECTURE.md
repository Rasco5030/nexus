# NEXUS internals

Maintainer notes: why NEXUS is built the way it is.

## Design principles

1. **Judgement in prose, exactness in code.** Understanding a project, designing its structure and deciding what to record are Claude's job, guided by `SKILL.md` and `references/`. Everything that must be exact and safe is in `scripts/nexus.py`: non-destructive scaffolding, JSON merging, backups, hook output and linting.
2. **The project carries its own continuity.** Installing a personal skill does not inject anything into sessions; a skill loads only when invoked. So `init` installs into the project itself a CLAUDE.md block (native, always loaded), an `@import` of STATE.md, hooks in `.claude/settings.json`, and a copy of the CLI. Day-to-day sessions never need the skill.
3. **Progressive disclosure.** About 70 lines of SKILL.md when invoked; one reference file per mode, loaded on demand. In a project, every session pays only for the CLAUDE.md block (about 40 lines) plus STATE.md (at most 100 lines) plus a pulse of a few lines.
4. **Only native, documented mechanisms.** CLAUDE.md + imports, `SessionStart` / `PreCompact` / `Stop` hooks, skill `!` dynamic context, `${CLAUDE_SKILL_DIR}`. Each one was checked against the official docs (code.claude.com/docs, December 2026) and exercised by the end-to-end tests.
5. **Non-destructive by construction.** `init` never overwrites a file, keeps an existing NEXUS block unless `--refresh-block` is passed, backs up every file it modifies into `.nexus/backups/<timestamp>/`, and refuses to touch an invalid `settings.json`.

## Component map

```
SKILL.md ──routes──▶ references/{init,memory,continuity,governance,modules,audit,evolve,architecture-patterns}.md
   │ !`nexus.py status`  (live project brief injected when the skill is invoked)
   ▼
scripts/nexus.py init ──creates──▶ project/.nexus/*  (from templates/<lang>/)
                       ──appends─▶ project/CLAUDE.md  (NEXUS block, imports STATE.md)
                       ──merges──▶ project/.claude/settings.json (hooks → .nexus/bin/nexus.py)
                       ──copies──▶ project/.nexus/bin/nexus.py
```

## Parsing contracts (what the CLI relies on)

- STATE.md: a `Last updated: YYYY-MM-DD` / `Mis à jour : YYYY-MM-DD` line, a `Phase:` value, and `## ` headings matched by keyword (FR/EN), defined in `KW` in nexus.py.
- Decisions: files `decisions/D-NNNN-*.md` with a `Status:` / `Statut :` line; DECISIONS.md table rows that start with `| D-NNNN`.
- Modules: `modules/<id>.md` with frontmatter `id, status, depends_on, provides, requires, claimed_by, claimed_at`. Interfaces are `name@major`.
- CLAUDE.md block between `<!-- NEXUS:BEGIN` and `<!-- NEXUS:END -->`. Block-level HTML comments are stripped by Claude Code before injection, so the markers cost no context.

## Hook behaviour

| Hook | Output | Failure mode |
|---|---|---|
| `session-start` | JSON `hookSpecificOutput.additionalContext` (≤ 9,000 chars) | Silent outside a NEXUS project; any exception goes to stderr, exit 0 |
| `pre-compact` | Plain text: instructions for the compaction summary | Same |
| `stop` (opt-in) | `{"decision":"block","reason":…}` once per batch of changes (marker in `.nexus/.cache/`) | Never blocks when `stop_hook_active` is true; git only |

`NEXUS_DEBUG=1` logs each hook call to `.nexus/.cache/hooks.log` (used by the end-to-end tests).

## Extending

- New language: add `templates/<lang>/`, add the heading keywords to `KW` and the status words to the decision status map, and allow it in `--lang`.
- New check: add it to `run_checks()` with a test in `tests/test_nexus.py`.
- Bump `VERSION` in nexus.py and add a CHANGELOG entry; projects pick up the new CLI when `init` is re-run.
