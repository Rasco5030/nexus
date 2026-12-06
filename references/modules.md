# Modules and parallel work

## When to create modules
A module is worth its overhead only if it has **all** of: a distinct responsibility, its own spec and validation criteria, a contract other parts rely on, and enough work to justify separate sessions.
- Small project (a landing page, a script, a short study): no modules. STATE and PROJECT are enough.
- Medium project: 2 to 5 modules.
- Large project: modules grouped by domain; still prefer fewer, cohesive modules over many thin ones.
Never split artificially. Splitting or merging modules later is an "evolve" operation (approval required).

## Module sheet (`.nexus/modules/<id>.md`, from `_TEMPLATE.md`)
Frontmatter (machine-checked by `nexus.py check`):
- `id`, `status` (planned | active | blocked | done | frozen | dropped)
- `depends_on: [ids]`: modules that must exist or progress first
- `provides: [interface@major]`: contracts exposed (for example `inventory-api@1`, `brand-guidelines@2`). Interfaces are not only code: a data format, a pricing grid, a visual style guide or a chapter outline can be a contract.
- `requires: [interface@major]`: contracts consumed
- `claimed_by`, `claimed_at`: lightweight lock for parallel sessions
Body: role, scope, contract details, constraints, resources (paths), validation criteria, state.

The module's actual files live in the project tree (for example `src/combat/`, `design/combat.md`). The sheet points to them; it does not duplicate them.

## What `check` catches automatically
Missing dependency, dependency on a dropped module, interface nobody provides, **major-version mismatch** between `requires` and `provides`, interface provided twice, dependency cycles, consumers not listing their provider in `depends_on`, stale claims (over 7 days).

## What only an audit catches (semantic)
Contradictions in content: two modules assuming different units, formats, rules, numbers or terminology; a contract described differently by the provider and the consumer; a module drifting from the vision. See [audit.md](audit.md).

## Contract changes
1. Change the contract in the provider's sheet.
2. Breaking change → bump the major version in `provides`. `check` then flags every consumer still on the old version.
3. Update the consumers, or open an ISSUES entry per consumer, before marking the work done.
4. If the change touches an accepted decision or another module's validated design → governance (approval).

## Parallel sessions (several conversations at once)
- **Claim** before working: set `claimed_by: <short session label, e.g. "session-combat 2026-12-05">` and `claimed_at`. Check that no one else holds it; if someone does and the claim is under 7 days old, do not work there, tell the user.
- **Shared files** (STATE.md, DECISIONS.md, ISSUES.md, INDEX.md) are append-mostly: re-read immediately before editing, change only your lines, take new IDs at write time.
- **Code**: prefer one git branch or worktree per parallel module, and merge through the user.
- **Release** the claim at handoff. Stale claims are reported by the pulse and by `check`.
- A session that discovers a cross-module issue writes it to ISSUES.md with both modules named, instead of silently editing the other module.
