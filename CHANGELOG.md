# Changelog

All notable changes to NEXUS. Format: [Keep a Changelog](https://keepachangelog.com/), versions: SemVer.

## [1.0.0] - 2026-12-05
### Added
- Skill `nexus` with eight modes (init, adopt, status, resume, update, audit, handoff, evolve) and natural-language routing.
- Progressive-disclosure references: init/adopt, memory routing, continuity, governance, modules, audit, evolve, domain heuristics.
- Project memory core `.nexus/` (INDEX, PROJECT, STATE, DECISIONS + sheets, ISSUES, modules, journal), templates in English and French.
- `scripts/nexus.py`: non-destructive `init` (backups, settings merge, CLAUDE.md block with STATE import), `status`, `check` (structural lint), `hook` (SessionStart pulse, PreCompact summary instructions, opt-in Stop nudge).
- Unit/integration tests (stdlib unittest) and end-to-end scenarios A to H driving `claude -p`.
