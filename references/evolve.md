# Evolve: changing the architecture or a strategic decision

Projects change. NEXUS adapts the organization, but structural change is always approved by the user (governance.md).

## Triggers
- The user asks for a change of direction, technology, scope or structure.
- You notice the structure no longer fits: an overgrown module, a folder nobody uses, documents that keep duplicating each other, a new domain appearing (for example marketing in a game project).
- An audit finds that an accepted decision no longer holds.

## Procedure
1. **Impact analysis** (read-only): which decisions, modules, documents, folders, code and tasks are affected? What is reversible? What data could be lost or invalidated? Estimated effort.
2. **Proposal** in the governance shape: problem, options (always including "keep as is"), pros and cons, recommendation. For architecture changes, show the before/after tree for the affected parts only.
3. Record `D-NNNN` as `proposed`, add the item to STATE "Awaiting approval". **Wait.**
4. After approval:
   - New decision `accepted`; old decision `superseded by D-NNNN` (content untouched).
   - Moves and renames: with `git mv` when in git; update every link (`check` finds broken ones); keep a redirect line in INDEX when a well-known path moved.
   - Never delete superseded material without explicit approval: move it to an `archive/` area or rely on git history, as agreed.
   - Update PROJECT.md, INDEX.md, module sheets and contracts (version bumps), and STATE (roadmap re-prioritized).
5. Run `check`, then do a short audit of the touched area. Add a journal entry summarizing the change and its rationale.

## Growing a project
- A module grows too big → propose a split along contract lines.
- A new domain appears → propose a folder and, if warranted, a module, plus its place in INDEX.
- Small project growing into a large one → introduce modules progressively, starting with the part that needs parallel work or a stable contract.
Prefer incremental evolution to big-bang restructuring.
