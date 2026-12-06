# Changelog

All notable changes to NEXUS. Format: [Keep a Changelog](https://keepachangelog.com/), versions: SemVer.

## [Unreleased]
### Added
- Staleness: the pulse, `status` and `check` now count commits outside `.nexus/` since STATE.md was last committed, so same-day drift is caught (the date comparison alone missed it).
- `check` warns when a decision's status differs between DECISIONS.md and its file, and when a `proposed` decision is missing from STATE "Awaiting approval".
### Changed
- Init asks whether to enable the end-of-turn reminder (`--stop-check`) instead of leaving it unmentioned.
- New STATE.md no longer claims "`nexus.py check` passes" before anything was verified.
- DECISIONS.md wording: an accepted decision's content is never rewritten; only its status line changes when superseded.

## [1.0.0] - 2026-12-05
### Added
- Skill `nexus` with eight modes (init, adopt, status, resume, update, audit, handoff, evolve) and natural-language routing.
- Progressive-disclosure references: init/adopt, memory routing, continuity, governance, modules, audit, evolve, domain heuristics.
- Project memory core `.nexus/` (INDEX, PROJECT, STATE, DECISIONS + sheets, ISSUES, modules, journal), templates in English and French.
- `scripts/nexus.py`: non-destructive `init` (backups, settings merge, CLAUDE.md block with STATE import), `status`, `check` (structural lint), `hook` (SessionStart pulse, PreCompact summary instructions, opt-in Stop nudge).
- Unit/integration tests (stdlib unittest) and end-to-end scenarios A to H driving `claude -p`.
