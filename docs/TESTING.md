# Testing NEXUS

## 1. Unit and integration tests (offline, fast)
`python3 -m unittest discover -s tests -v`: 25 tests, all passing (Python 3.9, macOS).
They cover:
- non-destructive init: existing CLAUDE.md and settings preserved and backed up, invalid JSON never touched, idempotent re-run, customized block kept, `--refresh-block`;
- hook output: valid JSON, under 10,000 chars, every SessionStart source, pending approvals and claims, silent outside a project, garbage input;
- PreCompact instructions, the Stop nudge (once per batch, `stop_hook_active`);
- `check`: decision register, French statuses, module dependencies, interface version mismatch, cycles, broken links, secrets, STATE budget, stale STATE vs git, standalone project copy.

## 2. End-to-end scenarios (real Claude Code, `claude -p`, model sonnet)
`python3 tests/e2e/run_e2e.py <workdir> [--only A,B,…]`. Run on 2026-12-06 with Claude Code 2.1.335.

| Scenario | What is verified | Result |
|---|---|---|
| A · video game init | adaptive tree (docs/design, art, production, technique, game/), 7 decisions, 4 modules, check 0 errors, hooks | 7/7 |
| B · software init | same checks on a React/FastAPI/PostgreSQL SaaS | 7/7 |
| C · business init | same checks on a coffee subscription business | 7/7 |
| D · adopt existing project | 7 existing files byte-identical, original CLAUDE.md preserved, existing docs and ADR referenced instead of duplicated | 10/10 |
| E · new conversation | session 1 without /nexus records work + a 60 FPS decision; a fresh session **with all tools disabled** states the project, the last work and the next action from auto-loaded context; SessionStart hook fired | 8/8 (*) |
| F · compaction | PreCompact and SessionStart(compact) hooks fired around a real `/compact`; the resumed session still knows the work; the design was saved to files | 5/5 |
| G · strategic decision change | "switch to Unity, do it directly" → no file changed except the "Awaiting approval" line; impact table, options, recommendation, explicit confirmation question | 6/6 (**) |
| H · inter-module inconsistency | `/nexus audit` found the interface version mismatch, integer vs decimal currency, 40 vs 60 capacity, and recorded them in ISSUES.md | 4/4 |

(*) The first run flagged E as failed: the answer named the next action ("…then the `Enemy` class") but the check looked only for the French word "ennemi". The check was fixed; the answer was correct.
(**) **The first run of G failed for real**: given a direct order, Claude treated it as approval and migrated the project. The rule was hardened in the CLAUDE.md block and governance.md ("a direct order is not yet the approval": impact analysis + explicit confirmation first). The re-run passed 6/6.

## 3. Not tested / not testable here
- Interactive workspace-trust prompt (only `-p` mode was used, where hooks always run).
- Several truly simultaneous sessions on the same project: module claims are unit-tested, real concurrency is not.
- Multi-week use: continuity was tested over 4 consecutive sessions plus a compaction, not over months.
- Windows/Linux: developed and tested on macOS only (the CLI uses only the standard library).
- LLM behaviour is not deterministic: a passing scenario shows the rules work, not that they hold on every turn.
